"""Evaluate the frozen model on two disjoint consecutive panels."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from occurrence import corpus,extract,groups,learn,summarize,FILES
D=Path(__file__).resolve().parent
def panel(path,story=None):
    u,y=corpus(path)
    if story:
        mask=np.array([k==story for k,seq in u.items() for _ in seq])
        y=y[mask];u={story:u[story]}
    X,idx=extract(u)
    return X,y,idx,groups(idx,y),len(u)
def fit_scores(src,tgt):
    X,y,idx,g,_=src
    cuts=[slice(0,3),slice(3,7),slice(0,19),slice(None)]
    return np.stack([tgt[0][:,c]@learn(X[:,c],y,g) for c in cuts],axis=1)
def evaluate(src,tgt,lower=False):
    _,y,idx,g,n=tgt
    S=fit_scores(src,tgt)
    out=dict(texts=n,positions=len(y),labeled_counts=np.bincount(y[y>=0]).tolist(),
        primary=summarize(g,y,S),at_least_two_each=summarize(groups(idx,y,min_each=2),y,S,0))
    if lower:
        # A lower-tail p-value uses the upper-tail routine on the negative test
        # statistic. Original, unmodified predictions are reported above.
        rev=summarize(g,y,-S)
        out['p_lower']=rev['permutation']['p_upper']
        assert abs(rev['methods']['full']['concordance']+out['primary']['methods']['full']['concordance']-1)<1e-9
    return out
def run(root):
    assert hashlib.sha256((D/'occurrence.py').read_bytes()).hexdigest()=='421499c5dc317d3b55c7c2656f450fc28d27441ec0da10bed6c37393af2ece6e'
    ds={k:panel(root/v) for k,v in FILES.items()}
    expected=json.loads((D/'occurrence.json').read_text())
    for k,other in [('Egypt','Akkadian'),('Akkadian','Egypt')]:
        X,y,idx,g,_=ds[k]
        np.testing.assert_allclose(learn(X,y,g),expected[other]['coefficients'],rtol=1e-9,atol=1e-10)
    out={}
    for a,b in [('Shipwrecked','Westcar'),('Westcar','Shipwrecked')]:
        out[a+' to '+b]=evaluate(panel(root/FILES['Egypt'],a),panel(root/FILES['Egypt'],b))
    for k,suffix in [('A',''),('B','2')]:
        p=root/('inputs_replication'+suffix)/'occakk.tsv'
        if not p.exists():continue
        target=panel(p)
        for source in ['Egypt','Akkadian']:
            out[source+' to '+k]=evaluate(ds[source],target,source=='Egypt')
    for k,v in out.items():
        print(k,v['primary']['signs'],v['primary']['methods']['full'],v.get('p_lower'),flush=True)
    return out
if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])),indent=2)+'\n')
