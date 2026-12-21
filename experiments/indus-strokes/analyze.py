"""Exploratory audit of Study 147, using pinned public transcriptions. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CH = 'chinmaymk/indus-script/3d33c818cc1e136c8082ce96b5302b61ef0cefc2/data/processed/'
INPUTS = {
    'inscriptions.csv': ('yajnadevam/lipi/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv',
                         'b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4'),
    'transfer.csv': ('BRBCoffeeDebuff/indusLongRunningWorkflow/cff00304eaff053989f1c6a38eb8d705b2e79ed6/docs/studies/147-crossing/transfer.csv',
                     '14b4c30832136ed417a6b1ea148074313d5d35afef69a437db5e5075b2c2b033'),
    'texts.js': ('tejesh-raut/indus-valley-script/8dc5837469bc6694c05f9b310eee90b08399df9e/data/texts.js',
                 '6650e21653c81374c104a3e07b2f20bb16a5059bd47beba2d5a4e186ccbfbc7c'),
    'candidate_crosswalk.csv': (CH + 'candidate_crosswalk.csv',
                                '446b340bded5fe70b344ecfc79f6ab8a83d6b121c022a8ba267841dfed57ad44'),
    'corpus_v5.json': (CH + 'm77_verified/corpus_v5.json',
                       'a1a16f2b458d0b90658ff97b3ec1c010f63c7472f3f9e181d346f1c3958d3f7b'),
}
TALL = {f'03{i}' for i in range(1, 10)}
SHORT = {f'00{i}' for i in range(1, 10)}
TARGET = {'705', '706'}
STEM = '740-390-590'
GOOD = {'Fair', 'Good', 'Fine'}
UNKNOWN = {'Unknown', '-', ''}
ABSENT = {'000','999',''}
CLEAN = re.compile(r'\+\d{3}(?:-\d{3})*\+')

def fetch(base):
    base.mkdir(parents=True, exist_ok=True)
    for name, (path, digest) in INPUTS.items():
        f = base / name
        if not f.exists():
            with urlopen('https://raw.githubusercontent.com/' + path, timeout=90) as response:
                raw = response.read()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f'Unexpected downloaded content: {name}')
            f.write_bytes(raw)
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected local content: {name}')

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

@dataclass(frozen=True)
class Field:
    key: int
    label: str
    site: str
    carrier: str
    grade: str
    text: str
    clean: bool
    plain: bool
    seq: tuple

def fields(base):
    first = {}
    out = []
    for row in read_csv(base / 'inscriptions.csv'):
        key = int(row['id'].split('.')[0])
        if key == 6000:
            continue
        meta = first.setdefault(key, row)
        s = row['text']
        # Plain fields may have edge breaks and explicit unknown signs. Do not parse
        # slashes, alternate readings, compound punctuation or multiple lines.
        plain = bool(re.fullmatch(r'[+\]]\d{3}(?:-\d{3})*[+\[]', s))
        seq = tuple(s[1:-1].split('-')) if plain else ()
        clean = bool(row['complete']=='Y' and CLEAN.fullmatch(s) and ABSENT.isdisjoint(seq))
        out.append(Field(key, meta['cisi'], meta['site'], meta['type'].split(':')[0],
                         meta['condition'], s, clean, plain, seq))
    assert len(out) == 5679 and sum(f.clean for f in out)==3591
    assert len({f.seq for f in out if f.clean})==2157
    return out

@dataclass(frozen=True)
class Event:
    site: str
    seq: tuple
    i: int
    @property
    def before(self): return self.seq[self.i-1] if self.i else ''
    @property
    def mark(self): return self.seq[self.i]
    @property
    def sign(self): return self.seq[self.i+1]
    @property
    def after(self): return self.seq[self.i+2] if len(self.seq)>self.i+2 else ''
    @property
    def inside(self): return self.before not in ABSENT and self.after not in ABSENT
    @property
    def target(self): return self.sign in TARGET
    @property
    def triple(self): return self.mark[-1]=='3'
    @property
    def frame(self): return self.seq[:self.i]+('_',)+self.seq[self.i+1:]
    @property
    def local(self): return (self.before, '705/706' if self.target else self.sign, self.after)
    @property
    def flag(self): return (self.site,' '.join(self.frame),self.sign,self.mark)

def events(data, *, complete=True, marks=TALL, strict=False, exclude_stem=True):
    # Count an observed position once per site and distinct sequence, retaining
    # the full supporting metadata for further exclusions and aggregation.
    out = defaultdict(list)
    for f in data:
        if not f.plain or f.clean!=complete or f.site in UNKNOWN:
            continue
        if (strict and f.grade not in GOOD) or (exclude_stem and STEM in f.text):
            continue
        for i, token in enumerate(f.seq[:-1]):
            if token in marks and f.seq[i+1] not in ABSENT:
                out[Event(f.site,f.seq,i)].append(f)
    return out

def verify_reference(data, base):
    scores = read_csv(base / 'transfer.csv')
    for quality in ('all','fair_plus'):
        actual = events(data, strict=quality=='fair_plus')
        reference = [r for r in scores if r['quality']==quality]
        assert Counter(a.flag for a in actual)==Counter(
            (r['site'],r['frame'],r['following'],r['actual']) for r in reference)
    return scores

def tabulate(data, base, out):
    ref=verify_reference(data,base)
    any_known={t for v in data for t in v.seq}-ABSENT
    tall=events(data)
    broad=events(data,marks=any_known)
    partial=events(data,complete=False)
    unfiltered=events(data,complete=False, marks=any_known)
    complete_keys={f.key for f in data if f.clean}
    complete_labels={f.label for f in data if f.clean and f.label not in UNKNOWN}
    def separate(group):
        return all(f.key not in complete_keys and f.label not in complete_labels for f in group)
    def new(group):
        return {z:items for z,items in group.items() if separate(items)}
    all_local={z.local for z in events(data,marks=any_known,exclude_stem=False) if z.inside}
    controls=[]
    def compare(name, events_, keep=lambda z: True, token='033'):
        # The matched numerator is always the exact token, never the inferred value.
        rows=[z for z in events_ if keep(z)]
        def stat(match):
            obs=[z for z in rows if z.target==match]
            return sum(z.mark==token for z in obs),len(obs)
        a,b=stat(True)
        c,d=stat(False)
        controls.append(dict(sample=name, token=token, before_705_706_hits=a, before_705_706_total=b,
                             before_other_hits=c, before_other_total=d))
    compare('complete_tall',tall)
    compare('complete_tall_edge',tall,lambda z:not z.inside)
    compare('complete_tall_interior',tall,lambda z:z.inside)
    compare('interior_tall_fair_plus',events(data,strict=True),lambda z:z.inside)
    compare('interior_tall_no_Mohenjo_daro',tall,lambda z:z.inside and z.site!='Mohenjo-daro')
    compare('interior_tall_outside_two_largest_sites',tall,lambda z:z.inside and z.site not in {'Harappa','Mohenjo-daro'})
    compare('interior_tall_no_520_immediately_left',tall,lambda z:z.inside and z.before!='520')
    compare('interior_tall_no_520_anywhere',tall,lambda z:z.inside and '520' not in z.seq)
    compare('interior_tall_no_adjacent_other_bars',tall,lambda z:z.inside and
            {z.before,z.after}.isdisjoint(TALL|SHORT))
    compare('interior_tall_seals',tall,lambda z:z.inside and all(f.carrier=='SEAL' for f in tall[z]))
    compare('interior_tall_tablets',tall,lambda z:z.inside and all(f.carrier=='TAB' for f in tall[z]))
    compare('interior_tall_plus_short',events(data,marks=TALL|SHORT),lambda z:z.inside)
    compare('interior_short',events(data,marks=SHORT),lambda z:z.inside,token='003')
    compare('interior_any_known',broad,lambda z:z.inside)
    compare('complete_any_known',broad)
    compare('complete_left_520_any_known',broad,lambda z:z.before=='520')
    compare('complete_not_left_520_any_known',broad,lambda z:z.before!='520')
    compare('incomplete_tall',partial)
    compare('incomplete_tall_interior',partial,lambda z:z.inside)
    compare('incomplete_tall_interior_fair_plus',events(data,complete=False,strict=True),lambda z:z.inside)
    compare('incomplete_tall_interior_separate',new(partial),lambda z:z.inside)
    compare('incomplete_tall_interior_separate_unseen',new(partial),
             lambda z:z.inside and z.local not in all_local)
    compare('incomplete_interior_any_known',unfiltered,lambda z:z.inside)
    compare('incomplete_left_520_any_known',unfiltered,lambda z:z.before=='520')
    compare('incomplete_not_left_520_any_known',unfiltered,lambda z:z.before!='520')
    write_csv(out/'comparisons.csv',controls)
    # Exact strata using one medium per site + distinct line. Drop ambiguous media.
    matched=[]
    for label,attr in [('layout',()), ('layout_plus_left',('before',)),
                       ('layout_plus_right',('after',)), ('layout_plus_both',('before','after'))]:
        by=defaultdict(list)
        for z,vs in tall.items():
            carriers={f.carrier for f in vs}
            if z.inside and len(carriers)==1:
                k=(z.site,next(iter(carriers)),len(z.seq),z.i)+tuple(getattr(z,a) for a in attr)
                by[k].append(z)
        both=[rows for rows in by.values() if {z.target for z in rows}=={True,False}]
        targets=[z for rows in both for z in rows if z.target]
        other=[z for rows in both for z in rows if not z.target]
        expected=Fraction(0)
        for rs in both:
            n=sum(z.target for z in rs)
            expected+=n*Fraction(sum(z.triple and not z.target for z in rs),len(rs)-n)
        matched.append(dict(match=label,strata=len(both),before_705_706_hits=sum(z.triple for z in targets),
                           before_705_706_total=len(targets),before_other_hits=sum(z.triple for z in other),
                           before_other_total=len(other),expected_at_control_rate=round(float(expected),4)))
    write_csv(out/'matched.csv',matched)
    # Double-check how often tall groups are present in the first place.
    opportunities=[]
    for sign in ['700','704','705','706','707']:
        vals={(f.site,f.seq,i) for f in data if f.clean and f.site not in UNKNOWN and STEM not in f.text
              for i,t in enumerate(f.seq) if t==sign}
        prev=Counter(seq[i-1] if i else '' for site,seq,i in vals)
        after=Counter(seq[i+1] if i+1<len(seq) else '' for site,seq,i in vals)
        opportunities.append(dict(sign=sign,occurrences=len(vals),first=prev[''],
            preceding_tall=sum(prev[s] for s in TALL),preceding_033=prev['033'],
            preceding_short=sum(prev[s] for s in SHORT),following_tall=sum(after[s] for s in TALL),
            following_033=after['033']))
    write_csv(out/'opportunities.csv',opportunities)
    # Index for auditing the excluded fields. Only IDs and event flags, no inscriptions.
    records=[]
    for z,vs in unfiltered.items():
        if z.target and (z.mark in TALL or z.inside or z.before=='520'):
            for v in vs:
                records.append(dict(key=v.key,cisi=v.label,site=v.site,carrier=v.carrier,grade=v.grade,
                    position=z.i+1,sign=z.sign,mark=z.mark,interior=int(z.inside),
                    after_520=int(z.before=='520'),separate=int(separate(vs)),
                    unseen_interior_frame=int(z.local not in all_local) if z.inside else ''))
    write_csv(out/'incomplete_audit.csv',records)
    # Did the combined rule simply stand out among numerous perfect frames?
    # Include every identified token between two known neighbours regardless of height.
    def trigrams(values):
        return [z for z in values if z.before not in ABSENT]
    train,test=trigrams(broad),trigrams(unfiltered)
    by_gap,by_left,by_right=defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    for z in train:
        by_gap[z.before,z.sign][z.mark]+=1
        by_left[z.before][z.mark]+=1
        by_right[z.sign][z.mark]+=1
    def predict(counts):
        winners=[k for k,v in counts.items() if v==max(counts.values())]
        return winners[0] if len(winners)==1 else 'tie'
    screen=[]
    for (a,b),freq in sorted(by_gap.items(),key=lambda kv:(-kv[1].total(),kv[0])):
        if freq.total()<10:
            continue
        selected=[z for z in test if (z.before,z.sign)==(a,b)]
        distinct=[z for z in selected if separate(unfiltered[z])]
        screen.append(dict(left=a,right=b,n_complete=freq.total(),n_answers=len(freq),
            modal=predict(freq),modal_count=max(freq.values()),left_guess=predict(by_left[a]),
            right_guess=predict(by_right[b]),n_partial=len(selected),
            partial_hits=sum(z.mark==predict(freq) for z in selected),
            left_hits=sum(z.mark==predict(by_left[a]) for z in selected),
            right_hits=sum(z.mark==predict(by_right[b]) for z in selected),
            separate_partial=len(distinct),separate_hits=sum(z.mark==predict(freq) for z in distinct)))
    write_csv(out/'frequent_frames.csv',screen)
    summary={'all_unique_gap_contexts':len(by_gap),'complete_trigrams':len(train),
             'partial_trigrams':len(test),'frequent_contexts':len(screen)}
    for label,rows in [('all_frequent',screen),
                       ('unanimous',[r for r in screen if r['n_answers']==1]),
                       ('all_methods_answer',[r for r in screen if 'tie' not in r.values()])]:
        summary[label]={'contexts':len(rows), **{k:sum(r[k] for r in rows) for k in
             ('n_complete','n_partial','partial_hits','left_hits','right_hits',
              'separate_partial','separate_hits')}}
    for q in ('all','fair_plus'):
        for group in ('target','other'):
            rows=[r for r in ref if r['quality']==q and (r['following'] in TARGET)==(group=='target')]
            summary[q+'_'+group]=dict(n=len(rows),conditional=sum(r['prediction']==r['actual'] for r in rows),
                pooled=sum(r['pooled_prediction']==r['actual'] for r in rows),
                fallback=sum((r['pooled_prediction'] if r['prediction'] in ('none','tie')
                              else r['prediction'])==r['actual'] for r in rows))
    summary['unknown_gaps_520']=sum(1 for v in data if v.plain for i,t in enumerate(v.seq[:-2])
        if t=='520' and v.seq[i+1] in ABSENT and v.seq[i+2] in TARGET)
    for k,s in [('complete',train),('incomplete',test)]:
        vals=[z for z in s if z.before=='520' and z.target]
        summary[k+'_520_gap']={'sites':dict(Counter(z.site for z in vals)),
            'globally_distinct_lines':len({z.seq for z in vals}),
            'hits_033':sum(z.mark=='033' for z in vals)}
    for k,s in [('complete',tall),('incomplete',partial)]:
        vals=[z for z in s if z.inside and z.target]
        summary[k+'_interior_tall']={'sites':dict(Counter(z.site for z in vals)),
             'distinct_local_frames':len({z.local for z in vals}), 'signs':dict(Counter(z.sign for z in vals))}
    return summary

def catalogue_audit(data,base,out):
    # Read the reference number link as data only. Never execute JavaScript.
    obj=json.loads((base/'texts.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
    by_m=defaultdict(list)
    for row in obj['rows']:
        meta=dict(zip(obj['columns'],row,strict=True))
        by_m[str(meta['m77id'])].append(meta['id'])
    cand=defaultdict(set)
    for row in read_csv(base/'candidate_crosswalk.csv'):
        cand[row['mahadevan']].add(row['wells'][1:])
    assert cand['M336']=={'704','705','706','707'} and cand['M089']=={'033'} and cand['M211']=={'520'}
    other=json.loads((base/'corpus_v5.json').read_text(encoding='utf-8'))
    assert other['normalized_order']=='right_to_left' and len(other['rows'])==198
    # The printed edition's normalized token order runs opposite to the Wells
    # sequence in these linked examples. Test both orders and keep every match.
    result=[]
    for row in other['rows']:
        s=row['tokens']
        for i,sg in enumerate(s):
            if sg!='M336':
                continue
            for direction in (1,-1):
                j=i+direction
                if not (0<=j<len(s)) or s[j]!='M089':
                    continue
                k=i+2*direction
                gap_520=0<=k<len(s) and s[k]=='M211'
                ref=row['reference']
                keys=by_m[ref]
                hits=[v for v in data if v.key in keys and
                      re.search(('520-' if gap_520 else '')+'033-70[56]',v.text)]
                result.append(dict(reference=ref,printed_page=row['source_printed_page'],
                    direction=direction,with_M211=int(gap_520),review=row['verification'],
                    linked_keys=len(keys),agrees=int(bool(hits)),
                    complete_hit=int(any(v.clean for v in hits)),
                    cisi='|'.join(v.label for v in hits)))
    write_csv(out/'edition_audit.csv',result)
    m_gap=Counter(s[i+1] for r in other['rows'] if (s:=r['tokens']) for i in range(len(s)-2)
                  if s[i]=='M336' and s[i+2]=='M211')
    return dict(rows=len(other['rows']),m336_gap_m211=dict(m_gap),
            m336_occurrences=sum(r['tokens'].count('M336') for r in other['rows']),
            m336_then_m089=sum(r['direction']==1 for r in result),
            m089_then_m336=sum(r['direction']==-1 for r in result),
            with_m211=sum(r['with_M211'] for r in result),
            linked_agreement=sum(r['agrees'] for r in result),
            complete_matches=sum(r['complete_hit'] for r in result))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs',type=Path,default=ROOT/'.inputs')
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    args=parser.parse_args()
    fetch(args.inputs)
    args.out.mkdir(parents=True,exist_ok=True)
    data=fields(args.inputs)
    summary=tabulate(data,args.inputs,args.out)
    summary['edition_audit']=catalogue_audit(data,args.inputs,args.out)
    (args.out/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    main()
