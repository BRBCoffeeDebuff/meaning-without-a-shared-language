"""External corpus and sign holdout within cuneiform. Only observable features enter test scoring."""
from pathlib import Path
from collections import defaultdict
import json,sys
import numpy as np
from scipy.stats import rankdata
from occurrence import SEED,FILES,corpus,extract,groups,learn,summarize
from replication import panel,fit_scores
def leave_sign_out(src,target):
    # Per-sign source sufficient statistics. Averaging all except the sign
    # being scored is equivalent to refitting the weighted ridge model.
    Z,t,_,G,_=src
    A={};B={}
    for x,blocks in G.items():
        a=np.zeros((Z.shape[1],Z.shape[1]));b=np.zeros(Z.shape[1])
        for k,i in blocks:
            u=Z[i];y=t[i];w=.5/np.bincount(y)[y]
            u=u-w@u
            a+=u.T@(u*w[:,None])/len(blocks)
            b+=u.T@((2*y-1)*w)/len(blocks)
        A[x]=a;B[x]=b
    AA=sum(A.values());BB=sum(B.values())
    # Build predictions for every occurrence prior to filtering test roles.
    X,_,idx,_,_=target;by=defaultdict(list)
    for (s,k),i in idx.items():by[s].extend(i)
    S=np.full((len(X),4),np.nan)
    for col,c in enumerate([slice(0,3),slice(3,7),slice(0,19),slice(None)]):
        checked=False
        for s,ii in by.items():
            n=len(G)-int(s in G)
            a=(AA-A.get(s,0))[c,c]/n;b=(BB-B.get(s,0))[c]/n
            w=np.linalg.solve(a+.1*np.eye(len(b)),b)
            if not checked and s in G:
                np.testing.assert_allclose(w,learn(Z[:,c],t,{x:blocks for x,blocks in G.items() if x!=s}),atol=1e-10)
                checked=True
            S[ii,col]=X[ii,c]@w
    assert np.isfinite(S).all()
    return S
def pairs(y,s):
    a=y.sum();b=len(y)-a
    return float((y@rankdata(s)-a*(a+1)/2)/(a*b))
def diagnostics(G,y,scores):
    # Summarize dependence on weighting and compare methods on matched signs.
    bydoc=defaultdict(list);signs=[];block=[];counts=[]
    for s,blocks in G.items():
        measures=[]
        for k,i in blocks:
            v=np.array([pairs(y[i],v[i,-1]) for v in scores])
            bydoc[k].append(v);measures.append(v);block.append(v)
            counts.append(int(y[i].sum()*(len(i)-y[i].sum())))
        signs.append(np.mean(measures,axis=0))
    v=np.array(signs);w=np.array([np.mean(rows,axis=0) for rows in bydoc.values()])
    rng=np.random.default_rng(SEED)
    def summary(X):
        d=X[rng.integers(len(X),size=(5000,len(X)))].mean(axis=1)
        return dict(scores=X.mean(axis=0).tolist(),ci=np.quantile(d,[.025,.975],axis=0).tolist(),
             held_minus_egypt_ci=np.quantile(d[:,0]-d[:,2],[.025,.975]).tolist())
    return dict(order=['held_sign','all_signs','egypt'],sign_weight=summary(v),
          text_weight=summary(w),pair_weight=np.average(block,weights=counts,axis=0).tolist())
def run(root):
    akk=panel(root/FILES['Akkadian']);egy=panel(root/FILES['Egypt']);out={}
    for key,path in [('A','inputs_replication'),('B','inputs_replication2'),('royal','inputs_royal')]:
        if not (root/path/'occakk.tsv').exists():continue
        target=panel(root/path/'occakk.tsv')
        X,y,index,G,n=target
        S=leave_sign_out(akk,target);all_signs=fit_scores(akk,target);egypt=fit_scores(egy,target)
        r=dict(texts=n,positions=len(y),all_labeled_counts=np.bincount(y[y>=0]).tolist(),
            signs_also_supervised_in_original_source=len(set(G)&set(akk[3])),
            held_sign=summarize(G,y,S),
            at_least_two_each=summarize(groups(index,y,min_each=2),y,S,0),
            all_signs=summarize(G,y,all_signs,0),egypt=summarize(G,y,egypt,0),
            weighting=diagnostics(G,y,[S,all_signs,egypt]))
        out[key]=r
        print(key,r['held_sign']['signs'],r['held_sign']['methods'],r['held_sign']['permutation'],flush=True)
    return out
if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])),indent=2)+'\n')
