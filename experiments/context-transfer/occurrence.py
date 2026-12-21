"""Evaluate role rankings *within* a sign and text. A sign-constant score ties."""
from collections import defaultdict,Counter
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from prepare import readtsv
from analysis import SEED,rank,tail
FILES={'Egypt':'inputs_egypt/occegypt.tsv','Akkadian':'inputs_cuneiform/occakk.tsv'}
def corpus(path):
    rec=readtsv(path);units=defaultdict(list);labels=[]
    for row in rec:
        k=row['unit'];assert int(row['pos'])==len(units[k])
        units[k].append(row['sign']);labels.append(int(row['role']) if row['role'] else -1)
    assert [(k,x) for k,seq in units.items() for x in seq]==[(r['unit'],r['sign']) for r in rec]
    return units,np.asarray(labels)
def extract(units):
    # Only the opaque sequence reaches this function. Include unlabelled neighbors.
    f=Counter();b=Counter();prev=defaultdict(set);nxt=defaultdict(set)
    for seq in units.values():
        f.update(seq);b.update(zip(seq,seq[1:]))
        for i,j in zip(seq,seq[1:]):prev[j].add(i);nxt[i].add(j)
    obs=[];idx=defaultdict(list);n=sum(f.values())
    for k,seq in units.items():
        for i,x in enumerate(seq):
            idx[(x,k)].append(len(obs))
            pos=[i/max(1,len(seq)-1),int(i<2),int(i>=len(seq)-2)]
            near=[];other=[];joint=[]
            for off in (-2,-1,1,2):
                j=i+off;v=seq[j] if 0<=j<len(seq) else None
                near.append(f[v])
                other.extend([int(v==x),len(prev[v]),len(nxt[v])])
                if abs(off)==1:
                    c=b[v,x] if off<0 else b[x,v]
                    joint.extend([c,c*n/(f[x]*max(1,f[v]))])
            obs.append(pos+near+other+joint)
    X=rank(np.round(np.asarray(obs,float),12))
    return X,{k:np.array(v,dtype=int) for k,v in idx.items()}
def groups(index,y,min_each=1,story=None):
    out=defaultdict(list)
    for (x,k),ii in index.items():
        if story and story!=k:continue
        i=ii[y[ii]>=0]
        if np.bincount(y[i],minlength=2).min()>=min_each:out[x].append((k,i))
    return dict(out)
def learn(X,y,G):
    # Center each sign-text group at its role-balanced source mean. Subtracting
    # a constant within any target group would leave all pair comparisons unchanged.
    A=.1*np.eye(X.shape[1]);B=np.zeros(X.shape[1])
    for x,blocks in G.items():
        for k,i in blocks:
            z=X[i];t=y[i];w=.5/np.bincount(t)[t]
            z=z-w@z;w=w/(len(blocks)*len(G))
            A+=z.T@(z*w[:,None]);B+=z.T@((2*t-1)*w)
    return np.linalg.solve(A,B)
def summarize(G,y,S,randomizations=4999):
    rng=np.random.default_rng(SEED)
    bysign=[];dist=np.zeros(randomizations);used=[];pairs=0;docs=set()
    for x,blocks in G.items():
        vals=[]
        for k,i in blocks:
            docs.add(k);used.extend(i.tolist())
            t=y[i];a=int(t.sum());b=len(i)-a;pairs+=a*b
            ranks=rankdata(S[i],axis=0)
            vals.append((t@ranks-a*(a+1)/2)/(a*b))
            # Randomly assign the observed number of positives within this exact group.
            if randomizations:
                r=ranks[:,-1]
                for start in range(0,randomizations,250):
                    m=min(250,randomizations-start)
                    ri=rng.permuted(np.broadcast_to(r,(m,len(i))),axis=1)
                    dist[start:start+m]+=(ri[:,:a].sum(1)-a*(a+1)/2)/(a*b*len(blocks)*len(G))
        bysign.append(np.mean(vals,axis=0))
    V=np.array(bysign);stats=V.mean(axis=0)
    draws=V[rng.integers(len(V),size=(10000,len(V)))].mean(axis=1)
    out=dict(signs=len(G),texts=len(docs),groups=sum(map(len,G.values())),pairs=pairs,
             eligible_counts=np.bincount(y[used]).tolist(),methods={})
    for j,key in enumerate(['position','neighbor_frequency','without_bigrams','full']):
        out['methods'][key]=dict(concordance=float(stats[j]),
            ci=np.quantile(draws[:,j],[.025,.975]).tolist(),
            full_minus_method_ci=np.quantile(draws[:,-1]-draws[:,j],[.025,.975]).tolist())
    out['signs_above_half']=int((V[:,-1]>.5).sum())
    if len(V)>1:
        loo=(V[:,-1].sum()-V[:,-1])/(len(V)-1)
        out['drop_one_sign_range']=[float(loo.min()),float(loo.max())]
    if randomizations:out['permutation']=tail(dist,stats[-1])
    return out
def run(root):
    ds={};out={}
    for name,p in FILES.items():
        u,y=corpus(root/p);X,idx=extract(u)
        ds[name]=(X,y,idx,groups(idx,y))
    for source,target in [('Egypt','Akkadian'),('Akkadian','Egypt')]:
        z,t,_,train=ds[source];X,y,index,G=ds[target]
        methods=[slice(0,3),slice(3,7),slice(0,19),slice(None)]
        weights=[learn(z[:,s],t,train) for s in methods]
        S=np.stack([X[:,s]@w for w,s in zip(weights,methods)],axis=1)
        rep=dict(source=source,target=target,all_positions=len(y),all_labeled_counts=np.bincount(y[y>=0]).tolist(),
                 primary=summarize(G,y,S),coefficients=weights[-1].tolist())
        if target=='Egypt':
            rep['by_story']={story:summarize(groups(index,y,story=story),y,S,0) for story in ['Shipwrecked','Westcar']}
        rep['at_least_two_each']=summarize(groups(index,y,min_each=2),y,S,0)
        out[target]=rep
        print(source,'to',target,rep['primary'],flush=True)
    return out
if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])),indent=2)+'\n')
