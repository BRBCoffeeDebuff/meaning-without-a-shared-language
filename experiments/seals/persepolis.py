"""Secondary screen. Each PF text is randomized as one cluster, never each individual impression."""
from pathlib import Path
import collections, re, csv, sys, json, itertools
import numpy as np
SEED=20261220
FACETS=['left','right','upper','bottom','obverse','reverse']
def load(root,kind):
    a=json.loads((root/(kind+'.json')).read_text())
    return [dict(zip(a['fields'],r)) for r in a['rows']]
def prepare(root,old,target):
    # Compile minimal observation table from Study 190, not transcriptions.
    omitted=set(old.read_text().splitlines())
    texts={r['id']:r for r in load(root,'texts')}
    c=load(root,'contacts')
    assoc=collections.defaultdict(dict)
    focal={r['pfs'] for r in c}
    for r in c:
        a=assoc[r['pf']]
        a[r['pfs']]=('I',tuple(k for k in FACETS if r[k] in ('x','2x','3x')))
        for num,volume,where in re.findall(r'PFS ([0-9]+[a-z*]*) \((II|III)\): ([^:]*?)(?= PFS |$)',r['other']):
            if num in focal:continue
            val=tuple(k for k in FACETS if k in where.lower())
            if num in a and a[num]!=(volume,val):a[num]=(volume,())
            else:a[num]=(volume,val)
    assert set(assoc)==set(texts)
    raw=[]
    for doc in sorted(texts,key=lambda x:int(x[2:])):
        t=texts[doc]
        if doc in omitted or t['usable']!='1' or len(t['topics'].split())!=1:continue
        for s,(v,w) in sorted(assoc[doc].items()):
            if not w:continue
            raw.append([doc,s,v,'+'.join(w),t['topics'],t['section']])
    with target.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['pf','pfs','volume','surfaces','item','class']);w.writerows(raw)
    return len(raw)
def one(rows,which,match=False,omit=False,strict=False):
    docs=collections.defaultdict(list)
    for r in rows:
        if omit and r['class'] in ('J','Q','T'):continue
        docs[r['pf']].append(r)
    obs=[];groups=collections.defaultdict(list);cell=collections.defaultdict(list)
    for k,rr in docs.items():
        use=[r for r in rr if (r['volume']=='I')==(which=='focal')]
        if not use:continue
        i=len(obs)
        for a in use:groups[a['pfs']].append(i)
        obs.append(rr[0])
        # Block by whether each included seal is on the left, and by
        # the number of identified seals. Preserve all seals on a document.
        style=tuple(sorted('left' in x['surfaces'] for x in use))
        if strict:style=tuple(sorted(x['surfaces'] for x in use))
        cell[(rr[0]['item'],len(rr) if match else 0,style if match else ())].append(i)
    rng=np.random.default_rng(SEED)
    y=np.unique([r['class'] for r in obs],return_inverse=True)[1]
    Y=np.tile(y.astype(np.int16),(5000,1));mov=set()
    for v in cell.values():
        if len(set(y[v]))>1:
            Y[1:,v]=rng.permuted(Y[1:,v],axis=1)
            mov.update(v)
    scores=[];used=set();n=0;active=0
    for k,v in groups.items():
        p=[(i,j) for i,j in itertools.combinations(v,2) if obs[i]['item']!=obs[j]['item']]
        if not p:continue
        ix,iy=np.asarray(p).T
        scores.append((Y[:,ix]==Y[:,iy]).mean(axis=1))
        used.update(ix);used.update(iy)
        active+=bool(mov.intersection(v));n+=len(p)
    r=dict(docs=len(obs),paired_docs=len(used),pairs=n,groups=len(scores),movable_paired_docs=len(used&mov),active_groups=active)
    if scores:
        s=np.mean(scores,axis=0)
        r.update(observed=s[0],null_mean=s[1:].mean(),p_upper=(1+int(sum(s[1:]>=s[0]-1e-12)))/len(s),
           null_95=np.quantile(s[1:],[.025,.975]).tolist())
    return r
if __name__=='__main__':
    d=Path(__file__).parent
    if len(sys.argv)>2:
        prepare(Path(sys.argv[2]),d/'exclude195.txt',d/'pf_panel.csv')
    with (d/'pf_panel.csv').open() as f:rows=list(csv.DictReader(f))
    assert not set(x['pf'] for x in rows).intersection((d/'exclude195.txt').read_text().splitlines())
    result={'retained_PF':len(set(r['pf'] for r in rows)),'seal_text_links':len(rows)}
    for k in ['focal','companion']:
        for h,args in [('goods',()),('placement',(True,)),('full_surface',(True,False,True)),('no_JQT',(False,True)),('placement_no_JQT',(True,True))]:
            a=one(rows,k,*args);result[k+'_'+h]=a
            print(k,h,a)
    Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
