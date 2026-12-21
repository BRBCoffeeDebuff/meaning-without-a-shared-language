"""Cross-script context transfer. All source and target matrices are separate."""
from pathlib import Path
import argparse, ctypes, json, hashlib
import numpy as np
from scipy.stats import rankdata
from scipy.sparse import csr_matrix
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, f1_score, confusion_matrix
from prepare import load,roles
SEED=20261220
def graph(units):
    ids=sorted(set().union(*units.values())); rid={s:i for i,s in enumerate(ids)}
    cols=sorted(units)
    M=np.zeros((len(ids),len(cols)),dtype=np.uint8)
    for j,k in enumerate(cols):
        for s in units[k]:M[rid[s],j]=1
    return ids,cols,M
def rank(x):
    return ((rankdata(x,axis=0,method='average')-.5)/len(x)-.5)*np.sqrt(12)
def features(M):
    A=csr_matrix(M,dtype=float)
    n,m=M.shape
    size=np.asarray(A.sum(axis=0)).ravel()
    f=np.asarray(A.sum(axis=1)).ravel()
    mean=(A@size)/f
    sd=np.sqrt(np.maximum(0,(A@(size**2))/f-mean**2))
    C=(A@A.T).toarray();np.fill_diagonal(C,0)
    total=C.sum(axis=1).clip(min=1)
    denom=np.sqrt(f*(m-f))
    phi=(m*C-np.outer(f,f))/np.maximum(1,np.outer(denom,denom))
    phi[denom==0,:]=0;phi[:,denom==0]=0;np.fill_diagonal(phi,0)
    raw=np.c_[f,mean,sd,(C>0).sum(axis=1),(C**2).sum(axis=1)/total**2,
              C.max(axis=1)/f,(C@f)/total/m,abs(phi).sum(axis=1)/(n-1)]
    return rank(np.round(raw,11))
def label_arrays(ids,gold,key,strict=False):
    ok=[];labels=[];groups=[]
    for j,i in enumerate(ids):
        a=gold.get(i,{})
        if a.get(key) is None or (strict and not a.get('strict',True)):continue
        ok.append(j);labels.append(int(a[key]));groups.append(a.get('group',i))
    return np.array(ok,int),np.array(labels,int),np.array(groups)
def fit(parts):
    # Weighted ridge with unpenalized intercept. Each class within each source
    # gets equal mass. No supervised target fitting, no hyperparameter search.
    X=np.vstack([x for x,y in parts]);Y=np.concatenate([y for x,y in parts])
    w=np.concatenate([.5/len(parts)/np.bincount(y)[y] for x,y in parts])
    mu=w@X;x=X-mu
    coef=np.linalg.solve(x.T@(x*w[:,None])+.1*np.eye(x.shape[1]),x.T@(w*(2*Y-1)))
    return lambda z:(z-mu)@coef
def ap(y,s):
    # End-of-tie-block precision, matching sklearn.average_precision_score
    order=np.argsort(-s); y=y[order];s=s[order];i=np.r_[np.flatnonzero(np.diff(s)),len(s)-1]
    hit=y.cumsum()[i]
    return float((np.diff(np.r_[0,hit])@(hit/(i+1)))/hit[-1])
def score(y,s):return (ap(y,s)+ap(1-y,-s))/2
def detail(y,s):
    pred=(s>0).astype(int)
    return dict(macro_ap=score(y,s),ap_1=ap(y,s),ap_0=ap(1-y,-s),auc=float(roc_auc_score(y,s)),
        balanced_accuracy=float(balanced_accuracy_score(y,pred)),f1_macro=float(f1_score(y,pred,average='macro')),
        confusion=confusion_matrix(y,pred).tolist())
def boot(y,g,preds,n=2000):
    rng=np.random.default_rng(SEED)
    ids=np.unique(g);lists=[np.where(g==k)[0] for k in ids]
    z=[]
    for _ in range(n):
        ix=np.concatenate([lists[i] for i in rng.integers(len(lists),size=len(lists))])
        if len(np.unique(y[ix]))!=2:continue
        z.append([score(y[ix],s[ix]) for s in preds.values()])
    a=np.asarray(z);keys=list(preds)
    return {k:np.quantile(a[:,keys.index('context')]-a[:,j],[.025,.975]).tolist()
            for j,k in enumerate(keys) if k!='context'}
def tail(dist,obs):
    a=np.array(dist)
    return dict(n=len(dist),mean=float(np.mean(a)),q025=float(np.quantile(a,.025)),
                q975=float(np.quantile(a,.975)),p_upper=float((1+(a>=obs-1e-12).sum())/(1+len(a))))
def shuffle(source,z,y,obs,n=999):
    rng=np.random.default_rng(SEED);res={}
    for strat in [False,True]:
        ge=[]
        bins=[np.floor(10*(x[:,0]/np.sqrt(12)+.5)) if strat else np.zeros(len(x)) for x,_ in source]
        idx=[[np.flatnonzero(b==v) for v in np.unique(b)] for b in bins]
        for _ in range(n):
            pp=[]
            for (x,t),blocks in zip(source,idx):
                u=t.copy()
                for i in blocks:u[i]=rng.permutation(t[i])
                pp.append((x,u))
            ge.append(score(y,fit(pp)(z)))
        res['frequency_deciles' if strat else 'all']=tail(ge,obs)
    return res
def equal_frequency(y,f,s):
    a=[];n=0;correct=0
    for v in np.unique(f):
        x=s[(f==v)&(y==1)];z=s[(f==v)&(y==0)]
        if len(x) and len(z):
            d=x[:,None]-z[None,:];acc=(d>0)+.5*(d==0)
            a.append(acc.mean());n+=acc.size;correct+=float(acc.sum())
    return dict(strata=len(a),pairs=n,concordance=correct/n if n else None,
                mean_stratum=float(np.mean(a)) if a else None)
class Study:
    def __init__(self,root):
        self.root=root;self.data,self.obj=load(root)
        self.graphs={};self.shape={}
        for k,(u,g) in self.data.items():
            ids,cols,M=graph(u)
            self.graphs[k]=(ids,cols,M,features(M),g)
        p=root/'inputs_root'/'geometry.npz'
        if p.exists():self.shape=dict(np.load(p))
    def view(self,name,key='role',minf=1,strict=False,shape=False):
        ids,cols,M,X,g=self.graphs[name]
        ix,y,groups=label_arrays(ids,g,key,strict)
        f=M.sum(axis=1)
        keep=f[ix]>=minf
        if shape:
            available=np.array([name+'_'+s in self.shape for s in ids])
            keep&=available[ix]
            z=rank(np.stack([self.shape[name+'_'+s] for s in ids if name+'_'+s in self.shape]))
            mat=np.zeros((len(ids),z.shape[1]));mat[available]=z
            X=np.c_[X,mat]
        return X[ix[keep]],y[keep],groups[keep],f[ix[keep]],ix[keep]
    def compare(self,src,tgt,key='role',minf=1,strict=False,shape=False,tests=False):
        parts=[self.view(k,key,minf,strict,shape)[:2] for k in src]
        x,y,g,f,ix=self.view(tgt,key,minf,strict,shape)
        rep=dict(sources=src,target=tgt,task=key,min_units=minf,strict=strict,
                 source_counts=[np.bincount(y,minlength=2).tolist() for _,y in parts],
                 target_counts=np.bincount(y,minlength=2).tolist(),groups=len(set(g)))
        if any(len(set(y))<2 for _,y in parts+[(x,y)]):return rep
        methods={'frequency':slice(0,1),'size':slice(0,3),'context':slice(0,8)}
        if shape:methods.update(geometry=slice(8,None),combined=slice(None))
        scores={k:fit([(a[:,s],t) for a,t in parts])(x[:,s]) for k,s in methods.items()}
        scores.update(rarity=-x[:,0],correlation=-x[:,7])
        rep['scores']={k:detail(y,s) for k,s in scores.items()}
        rep['frequency_matched']=equal_frequency(y,f,scores['context'])
        if tests:
            rep['ci_context_minus']=boot(y,g,scores)
            rep['source_label_shuffle']=shuffle(parts,x,y,score(y,scores['context']))
        return rep
    def audit(self):
        return {k:dict(units=M.shape[1],observed_types=len(ids),edges=int(M.sum()),
                    median_inventory=float(np.median(M.sum(0))),max_inventory=int(M.sum(0).max()),
                    unique_sign_sets=int(len(np.unique(np.packbits(M.T,axis=1),axis=0))),
                    roles=np.bincount(self.view(k)[1],minlength=2).tolist())
                for k,(ids,cols,M,x,g) in self.graphs.items()}
def summarize(r):
    print('+'.join(r['sources']),'->',r['target'],r['task'],r['min_units'],'strict' if r['strict'] else '',
          r['target_counts'],{k:round(a['macro_ap'],4) for k,a in r.get('scores',{}).items()},
          'CI',np.round(r.get('ci_context_minus',{}).get('frequency',[]),3),flush=True)
def run(root,out):
    a=Study(root);audit=a.audit();print(json.dumps(audit),flush=True)
    main=[a.compare(['Egypt'],t,tests=True) for t in ['Maya','LinearB']]
    for r in main:summarize(r)
    allsets=['Egypt','Maya','LinearB']+(['Akkadian'] if 'Akkadian' in a.graphs else [])
    stress=[a.compare([s],t) for s in allsets for t in allsets if s!=t and not(s=='Egypt' and t in ['Maya','LinearB'])]
    stress+=[a.compare([s for s in allsets if s!=t],t) for t in allsets]
    stress+=[a.compare(['Egypt'],t,minf=5) for t in ['Maya','LinearB']]
    stress+=[a.compare(['Egypt'],'Maya',strict=True)]
    stress+=[a.compare([s],t) for s in ['Pyramid','Unas'] for t in ['Maya','LinearB']]
    stress+=[a.compare(['Egypt'],t) for t in ['Stela','Vessel','KN','PY']]
    secondary=[a.compare([s],t,key=key,tests=True) for s,t in [('Egypt','Maya'),('Maya','Egypt')] for key in ['numeric','verb']]
    shape=[a.compare(['Egypt'],t,shape=True) for t in ['Maya','LinearB']] if a.shape else []
    for r in stress+secondary+shape:summarize(r)
    out.write_text(json.dumps(dict(audit=audit,primary=main,sensitivity=stress,secondary=secondary,shape=shape),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();run(a.root,a.out)
