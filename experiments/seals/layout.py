"""Predict editorial classes from physical layout while withholding shared devices."""
from collections import defaultdict, Counter
from pathlib import Path
import csv,sys,re,json
import numpy as np
from persepolis import load,FACETS,SEED
D=Path(__file__).resolve().parent
def base(x):
    return re.match(r'^\d+',x)[0]
def compile_rows(root,dest):
    texts={r['id']:r['section'] for r in load(root,'texts')}
    by=defaultdict(list)
    for r in load(root,'contacts'):by[r['pf']].append(r)
    problems=Counter()
    with open(dest,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['pf','class','identifiers','layout'])
        for pf,rr in sorted(by.items(),key=lambda x:int(x[0][2:])):
            def tablet():
                devices={}
                for r in rr:
                    if r['pfs'] in devices and devices[r['pfs']]!=tuple(t for t in FACETS if r[t] in ('x','2x','3x')):return 'conflict'
                    if any(r[t] not in ('x','2x','3x','') for t in FACETS):return 'unclear'
                    devices[r['pfs']]=tuple(t for t in FACETS if r[t] in ('x','2x','3x'))
                    s=r['other']
                    if s=='—':continue
                    if not s.startswith('PFS '):return 'note'
                    for mention in re.split(r' (?=PFS )',s):
                        m=re.fullmatch(r'PFS (\d+[a-z*]*) \((?:II|III|Cat\.No\. \d+)\): (.+)',mention)
                        if not m:return 'other_unclear'
                        key,place=m.groups()
                        vals=place.replace(' edge','').split(', ')
                        if not all(t in FACETS for t in vals):return 'location'
                        loc=tuple(t for t in FACETS if t in vals)
                        if key in devices and loc!=devices[key]:return 'conflict'
                        devices[key]=loc
                if not all(devices.values()):return 'missing'
                if len(set(map(base,devices)))!=len(devices):return 'variants'
                if not texts[pf] or texts[pf]=='U':return 'U_or_unclassed'
                # Keep IDs separate. Only an unordered multiset of device footprints is scored.
                w.writerow([pf,texts[pf],' '.join(sorted(devices)),' '.join(sorted('+'.join(v) for v in devices.values()))])
                return 'retained'
            problems[tablet()]+=1
    return dict(problems)

def prepare(a,connected=False):
    ids=[{base(s) for s in r['identifiers'].split()} for r in a]
    n=len(a);slots=[' '.join(sorted(x['layout'].split())) for x in a]
    cnt=np.array([len(t) for t in ids]);same=cnt[:,None]==cnt
    yf,y=np.unique([x['class'] for x in a],return_inverse=True)
    b=np.array([[not i.isdisjoint(j) for j in ids] for i in ids])
    if connected:
        for i in range(n):
            b[b[:,i]] |= b[i]
    ok=~b
    layout=(np.array(slots)[:,None]==np.array(slots))&ok
    answer=layout.sum(1)>=3
    ref=np.where((same&ok).any(axis=1)[:,None],same&ok,ok)
    assert not np.any(ref&b) and not np.any(layout&b)
    assert ref.any(axis=1).all()
    return y,cnt,answer,layout,ref,slots,b

def test(data,connected=False,B=0):
    y,cnt,answer,layout,ref,slots,b=prepare(data,connected)
    # Score only cases where the lookup does not back off, adding the unchanged
    # baseline contribution to both scores for other cases.
    def credit(scores,true):
        top=scores.max(axis=1)
        return (scores[np.arange(len(true)),true]==top)/(scores==top[:,None]).sum(axis=1)
    Y=np.eye(y.max()+1,dtype=np.float32)[y]
    ctrl=credit(ref.astype(np.float32)@Y,y)
    full=ctrl.copy()
    full[answer]=credit(layout[answer].astype(np.float32)@Y,y[answer])
    def metrics(idx):
        return dict(n=int(idx.sum()),control=float(ctrl[idx].mean()),layout=float(full[idx].mean()),gain=float((full-ctrl)[idx].mean())) if idx.any() else None
    out=dict(all=metrics(cnt>0),answers=metrics(answer),distinct_layouts=len(set(slots)),answered_layouts=len(set(np.array(slots)[answer])),
             classes=len(set(y)),count_distribution=dict(Counter(map(int,cnt))),max_excluded=int(b.sum(1).max()),
             by_device_count={str(k):metrics(cnt==k) for k in np.unique(cnt)})
    if B:
        rng=np.random.default_rng(SEED);indices=np.tile(np.arange(len(y)),(B,1))
        for k in np.unique(cnt):
            c=cnt==k
            indices[:,c]=rng.permuted(indices[:,c],axis=1)
        # Compute counts by count group once, then subtract the excluded
        # records per case. For rare counts a global fallback is possible.
        cl=y.max()+1
        yy=y[indices];offset=np.arange(B)[:,None]*cl
        def totals(j):
            return np.bincount((yy[:,j]+offset).ravel(),minlength=B*cl).reshape(B,cl)
        def hits(i,z):
            top=z.max(axis=1)
            return (z[np.arange(B),yy[:,i]]==top)/(z==top[:,None]).sum(1)
        dist=np.zeros(B)
        for k in np.unique(cnt):
            t=totals(cnt==k)
            for i in np.flatnonzero(answer&(cnt==k)):
                assert np.all(cnt[ref[i]]==k)
                dist+=hits(i,totals(layout[i]))-hits(i,t-totals((cnt==k)&b[i]))
        dist/=len(y)
        # Independent brute-force verification of the first randomized scores.
        for ii in range(3):
            Z=Y[indices[ii]];yk=yy[ii]
            base_credit=credit(ref.astype(np.float32)@Z,yk)
            est=credit(layout[answer].astype(np.float32)@Z,yk[answer])
            np.testing.assert_allclose(dist[ii],(est-base_credit[answer]).sum()/len(y),atol=1e-10)
        out.update(p_upper=float((1+sum(dist>=out['all']['gain']-1e-10))/(B+1)),
                   shuffle_ci=np.quantile(dist,[.025,.975]).tolist(),shuffle_n=B)
    return out
def main():
    if len(sys.argv)>2:
        audit=compile_rows(Path(sys.argv[2]),D/'layout-panel.csv')
        print(audit)
    with (D/'layout-panel.csv').open() as f:a=list(csv.DictReader(f))
    main=[r for r in a if r['class'] not in ('J','Q','T')]
    out={'primary':test(main,B=4999),'connected':test(main,True),
         'all':test(a),'extra_exclusions':test([r for r in main if r['class'] not in ('H','B','C1')])}
    out['remove_each']={k:test([r for r in main if r['class']!=k])['all'] for k in sorted(set(t['class'] for t in main))}
    for k,u in out.items():
        if k!='remove_each':print(k,u['all'],u['answers'],u.get('p_upper'))
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
