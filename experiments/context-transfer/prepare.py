"""Read the raw catalogues. Keep annotation and observation channels separate."""
import csv, hashlib, json, re, sys, unicodedata as ud
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from egypt_ud import gardiner
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'geometry-pilot'))
import run as pilot
import download as prior

TLA='https://huggingface.co/datasets/thesaurus-linguae-aegyptiae/tla-Earlier_Egyptian_original-v18-premium/resolve/a7ba9e9d1a74a9a0f919b024ba84dd6d643b2966/train.jsonl'
EXTRA={'early.jsonl':(TLA,'13d4f6e17e5348c4a1dcf1c02795c8401367e187eaf903da325a1cf83a998f99'),
'artefacts.parquet':(prior.BASE+'/artefacts/train-00000-of-00001.parquet','cfdf0c84e7c9574b953de583093b209eb0a9e76717e6c9b04cfe7619bb3133c7')}
def verify(p,sha):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
        raise ValueError('unexpected data: '+str(p))
def acquire(root):
    d=root/'inputs_root'
    d.mkdir(exist_ok=True,parents=True)
    for name,(url,sha) in EXTRA.items():
        if not (d/name).exists():(d/name).write_bytes(prior.get(url))
        verify(d/name,sha)
def readtsv(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))
def incidence(path):
    edges=defaultdict(set)
    for r in readtsv(path):
        if int(r['count'])>0:edges[r['unit']].add(r['sign'])
    return dict(edges)
def roles(path):
    return {r['sign']:{'role':int(r['role'])} for r in readtsv(path)}
def egyptian(d):
    gold={}
    for line in (d/'egyptian-functions.tsv').read_text().splitlines():
        code,k,value=line.split('\t');cp=int(code[2:],16)
        if k!='kEH_Func' or not 0x13000<=cp<=0x1342f:continue
        id=gardiner(chr(cp))
        g=re.fullmatch(r'logogram\s*\(([^()]+)\)',value.lower())
        p=re.fullmatch(r'phonemogram(?:\s*\([^()]+\))?',value.lower())
        if not (g or p):continue
        gloss=g[1].strip() if g else ''
        numeric=bool(gloss and pilot.number_gloss(gloss))
        gold[id]=dict(role=int(bool(g)),numeric=int(numeric),
                      verb=int(gloss.startswith('to ')) if g and not numeric else None,
                      group=re.sub('[a-z]+$','',id))
    return gold
def maya(d,meta):
    links=defaultdict(set)
    for r in pq.read_table(d/'graphs.parquet',columns=['sign_no','artefact_ids']).to_pylist():
        for unit in r['artefact_ids'] or []:links[unit].add(str(r['sign_no']))
    obj={r['artefact_id']:r for r in pq.read_table(meta/'artefacts.parquet').to_pylist()}
    assert not set(links)-set(obj)
    ann=defaultdict(list)
    for r in pq.read_table(d/'decipherments.parquet').to_pylist():
        if r['sign_reference_resolved']:ann[r['sign_no']].append(r)
    gold={}
    for r in pq.read_table(d/'signs.parquet').to_pylist():
        i=r['sign_no']; a=ann[i]; types={q['type'] for q in a}
        if not types or 'diacritic' in types:continue
        numeric='numeric' in types
        role=1 if types=={'logogram'} else 0 if types=={'phonogram'} else None
        gloss=(r['translation'] or '').strip().lower()
        values={q['value'] for q in a if (q['type']=='numeric' if numeric else True)}
        group=('N:' if numeric else 'R:')+'|'.join(sorted(values))
        gold[str(i)]=dict(role=role,numeric=int(numeric),group=group,
            strict=all(q['confidence_level']==1 for q in a),
            verb=int(gloss.startswith('to ')) if role==1 and gloss else None)
    return dict(links),gold,obj
def load(root):
    meta=root/'inputs_root';d=root/'raw_maya'
    for n,sha in prior.EXPECTED.items():verify(d/n,sha)
    for n,(_,sha) in EXTRA.items():verify(meta/n,sha)
    ea=egyptian(d);seq=set()
    for l in (meta/'early.jsonl').read_text().splitlines():
        s=tuple(gardiner(c) for c in json.loads(l)['hieroglyphs'] if 0x13000<=ord(c)<=0x1342f)
        if s:seq.add(s)
    e={str(i):set(s) for i,s in enumerate(sorted(seq))}
    m,ma,obj=maya(d,meta)
    lb=root/'inputs_linearb';b=incidence(lb/'incidence.tsv');ba=roles(lb/'roles.tsv')
    for sign,a in ba.items():
        # Keep male/female variants of one ideogram together in resampling.
        name=ud.name(chr(int(sign,16)))
        a['group']=re.search(r'B(\d+)',name)[1]
    sets={'Egypt':(e,ea),'Maya':(m,ma),'LinearB':(b,ba)}
    for name,file in [('Pyramid','egypt.tsv'),('Unas','unas.tsv')]:
        sets[name]=(incidence(root/'inputs_egypt'/file),ea)
    for site in ['KN','PY']:
        sets[site]=({k:v for k,v in b.items() if k.split()[0]==site},ba)
    for name,typ in [('Stela','stela'),('Vessel','vessel')]:
        sets[name]=({k:v for k,v in m.items() if obj[k]['type']==typ},ma)
    c=root/'inputs_cuneiform'
    if (c/'gold.tsv').exists():sets['Akkadian']=(incidence(c/'incidence.tsv'),roles(c/'gold.tsv'))
    return sets,obj
def shapes(root):
    # Reuse actual images and geometry features, without feeding readings into scores.
    d=root/'raw_maya'; out={}
    for r in pilot.egypt(d):out[('Egypt',gardiner(chr(int(r['id'],16))))]=r['f']
    for r in pilot.maya(d):out[('Maya',r['id'])]=r['f']
    font=pilot.font_for('LinearB')
    for cp in range(0x10000,0x10100):
        if ud.name(chr(cp),'').startswith('LINEAR B'):
            out[('LinearB',hex(cp))]=pilot.feature(pilot.render(cp,font))
    return out
if __name__=='__main__':
    root=Path(sys.argv[1]);acquire(root)
    if '--shapes' in sys.argv:
        v=shapes(root)
        np.savez(root/'inputs_root'/'geometry.npz',**{s+'_'+i:f for (s,i),f in v.items() if f is not None})
