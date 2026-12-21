"""Extract paired Ur III administrative tablet bodies and seal sections from CDLI.

The predictor should never see the body, date of publication, or catalog IDs
unless that channel is explicitly being tested. No commodity labels are assigned.
"""
import argparse
from collections import Counter
import csv, hashlib, json, re
from pathlib import Path
from urllib.request import urlopen
BASE='https://media.githubusercontent.com/media/cdli-gh/data/d66b12b065af39a57d640576b4c7e098db5dac7f/'
EXPECTED={'cdli_cat.csv':'2e3232f75325b61c4d1e788d4d8c074c6230a947aed422110f9f35a6e353d09c',
          'cdliatf_unblocked.atf':'2896ec253767fa07fcaa5424af6fc25d6a047dc30b99c95f99d57ce75384d836'}


def get(root, name):
    path=root/name
    if not path.exists():
        with urlopen(BASE+name,timeout=180) as f:
            blob=f.read()
        if hashlib.sha256(blob).hexdigest()!=EXPECTED[name]:
            raise ValueError(f'CDLI download mismatch: {name}')
        path.write_bytes(blob)
    elif hashlib.sha256(path.read_bytes()).hexdigest()!=EXPECTED[name]:
        raise ValueError(f'Cached CDLI data mismatch: {name}')
    return path


def publications(r):
    pub = r['primary_publication'].strip()
    fallback = r['designation'].strip() if pub.lower().startswith('unpublished') else pub
    m = re.match(r'^(.+?)\s+(\d+[a-zA-Z]?)\s*,', fallback)
    if m:
        series, volume = m.groups()
    else:
        series = re.split(r'\s+(?=\d)|,', fallback,1)[0].strip()
        volume = ''
    prefix = re.split(r'\s|,',fallback,1)[0]
    return pub,series,volume,prefix


def parse(z):
    body, legend, sections = [], [], []
    mode = 'other'
    for line in z.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith('@'):
            tag = line.split()[0].lower().rstrip('?!')
            if tag == '@seal':
                mode = 'legend'
            elif tag == '@tablet':
                mode = 'body'
            elif tag in {'@object','@objet','@bulla','@envelope','@tag'}:
                mode = 'other'
            sections.append(tag)
            continue
        m = re.match(r"^\d+'?\.\s+(.+)$",line)
        if m and mode == 'body':
            body.append(m[1])
        if m and mode == 'legend':
            legend.append(m[1])
    return body, legend, sections


def date_fields(text):
    m = re.fullmatch(r'([^.;\s]+)\.(\d{1,2})\.(\d{1,2})\.(\d{1,2})(?:\s+\(.*\))?',text.strip())
    return ['' if s=='00' else s for s in m.groups()] if m else ['']*4


def extract(root, exclude, dest):
    dest.mkdir(exist_ok=True,parents=True)
    root.mkdir(exist_ok=True,parents=True)
    old = set(exclude.read_text(encoding='utf8').splitlines())
    prior_p = {k for k in old if re.fullmatch(r'P\d{6}',k)}
    if not prior_p:
        raise ValueError('The Study 195 exclusion file must include CDLI P numbers')
    prior_roots = set()
    cat={}
    matched=set()
    with get(root,'cdli_cat.csv').open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            p='P'+r['id_text'].zfill(6)
            if p in prior_p:
                matched.add(p)
                prior_roots.update(re.findall(r'S\d{6}',r['seal_id']))
            if r['period']=='Ur III (ca. 2100-2000 BC)' and r['genre']=='Administrative':
                if p in cat:raise ValueError('Duplicate catalog ID '+p)
                cat[p]=r
    if matched!=prior_p:
        raise ValueError('Exclusion IDs absent from catalog: '+str(sorted(prior_p-matched)[:10]))
    text=get(root,'cdliatf_unblocked.atf').read_text(encoding='utf8')
    candidates={}
    duplicates=Counter()
    for block in re.split(r'(?m)^&',text):
        doc = block[:7]
        if doc not in cat:
            continue
        duplicates[doc]+=1
        if not re.search(r'(?m)^\s*@seal(?:\s|$)',block,re.IGNORECASE):
            continue
        # If two editions exist retain the first with @seal for auditing only.
        if doc not in candidates:
            candidates[doc]=parse(block)
    rows=[]
    for doc, (body,legend,tags) in candidates.items():
        r=cat[doc]
        sid=r['seal_id'].strip()
        ids=re.findall(r'S\d{6}',sid)
        rootid=ids[0] if len(ids)==1 else ''
        prior_doc=int(doc in prior_p)
        prior_root=int(bool(set(ids)&prior_roots))
        multi=int(len(ids)>1 or tags.count('@seal')>1 or ',' in sid or ' or ' in sid)
        known=int(bool(re.fullmatch(r'S\d{6}(?:\.\d+)?',sid)))
        problems=[]
        if prior_doc:problems.append('study195_doc')
        if prior_root:problems.append('study195_root')
        if multi:problems.append('multiple_seals')
        if not known:problems.append('uncertain_id')
        if duplicates[doc]>1:problems.append('multiple_ATF_records')
        if r['object_type'] not in ('tablet','tablet & envelope'):problems.append('non_tablet')
        if not body:problems.append('no_tablet_lines')
        if not legend:problems.append('no_seal_lines')
        if tags.count('@tablet')!=1:problems.append('tablet_section_count')
        pub,series,volume,prefix=publications(r)
        reign,year,month,day=date_fields(r['date_of_origin'])
        rows.append(dict(doc=doc,seal_id=sid,seal_root=rootid,site=r['provenience'].strip(),
            reign=reign,year=year,month=month,day=day,date_of_origin=r['date_of_origin'],
            publication=pub,series=series,volume=volume,prefix=prefix,
            body=json.dumps(body,ensure_ascii=False),legend=json.dumps(legend,ensure_ascii=False),
            prior_doc=prior_doc,prior_root=prior_root,multi=multi,eligible=int(not problems),
            exclusions='|'.join(problems),object_type=r['object_type'],seal_sections=tags.count('@seal'),
            tablet_sections=tags.count('@tablet'),envelope_sections=tags.count('@envelope'),
            atf_records=duplicates[doc],designation=r['designation'],subgenre=r['subgenre'],
            alternative_years=r['alternative_years'],accounting_period=r['accounting_period'],
            dates_referenced=r['dates_referenced'],date_remarks=r['date_remarks'],
            publication_date=r['publication_date'],museum_no=r['museum_no'],
            collection=r['collection'],seal_information=r['seal_information']))
    out=dest/'ur3.tsv'
    with out.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    ok=[r for r in rows if r['eligible']]
    counts=Counter(r['seal_root'] for r in ok)
    stats=dict(study195_prior_p=len(prior_p),study195_base_collections=len(prior_roots),
        catalog_ur3_admin=len(cat),explicit_seal_records=len(rows),
        n_explicit_prior_docs=sum(r['prior_doc'] for r in rows),
        n_explicit_prior_roots_docs=sum(r['prior_root'] for r in rows),
        nonexclusive_exclusions=dict(Counter(x for r in rows for x in r['exclusions'].split('|') if x)),
        eligible=len(ok),eligible_roots=len(counts),repeated_roots=sum(k>=2 for k in counts.values()),
        dated=sum(bool(r['reign'] and r['year']) for r in ok),month=sum(bool(r['month']) for r in ok),
        sha256={k.name:hashlib.sha256(k.read_bytes()).hexdigest() for k in (out,exclude)})
    (dest/'ur3_summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--raw',type=Path,default=Path('raw'))
    p.add_argument('--exclude',type=Path,default=Path('exclude195.txt'))
    p.add_argument('--output',type=Path,default=Path('.'))
    a=p.parse_args()
    extract(a.raw,a.exclude,a.output)
