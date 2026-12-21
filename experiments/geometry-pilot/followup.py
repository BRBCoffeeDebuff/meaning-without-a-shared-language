"""Feasibility follow-up after annotation audit, not a confirmatory test."""
import argparse,json
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
import pyarrow.parquet as pq
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import average_precision_score
from run import (maya,linear,cuneiform,task,model,metrics)
def enrich(raw,rows):
    gs=pq.read_table(raw/'graphs.parquet',columns=['sign_no','occurrence_count','artefact_ids']).to_pylist()
    ds=defaultdict(list)
    for r in pq.read_table(raw/'decipherments.parquet').to_pylist():
        if r['sign_reference_resolved']:ds[r['sign_no']].append(r)
    objects=defaultdict(set);freq=Counter()
    for r in gs:
        i=r['sign_no']; objects[i].update(r['artefact_ids'] or []);freq[i]+=r['occurrence_count'] or 0
    ids=sorted(objects); a=sorted(set().union(*objects.values())); idx={x:i for i,x in enumerate(a)}
    X=np.zeros((len(ids),len(a)));ix={v:k for k,v in enumerate(ids)}
    for i,obs in objects.items():
        if obs:X[ix[i],[idx[j] for j in obs]]=1
    # Unlabeled corpus graph, transductive. All semantic labels withheld from features.
    # No artifact identity as a raw categorical predictor; neighborhood summary and SVD.
    counts=X.sum(1); art_size=X.sum(0)
    co=X@X.T;np.fill_diagonal(co,0)
    s=co.sum(1);sq=(co**2).sum(1)
    degree=(co>0).sum(1)
    embed=TruncatedSVD(n_components=12,random_state=2026).fit_transform(X)
    ctx=np.c_[np.log1p(counts),np.log1p([freq[i] for i in ids]),
              np.log1p(degree),np.log1p(s),np.log1p((X@art_size)/np.maximum(counts,1)),
              sq/np.maximum(s*s,1), np.max(co,axis=1)/np.maximum(counts,1),embed]
    for r in rows:
        i=int(r['id']);types={d['type'] for d in ds[i]}
        if 'numeric' in types:
            r['numeric']=1;r['group']='num:'+','.join(sorted({d['value'] for d in ds[i] if d['type']=='numeric'}))
        if types=={'numeric'}:r['group']='num:'+','.join(sorted({d['value'] for d in ds[i]}))
        r['context']=ctx[ix[i]]
    return rows
def cv(rows,name):
    key='category' if name=='animate' else name
    rs=[r for r in rows if r[key] is not None]
    label=lambda r: ('animate' if r[key] in ('animal','human') else 'inanimate') if name=='animate' else r[key]
    y=np.array([label(r) for r in rs]);classes=np.unique(y);groups=np.array([r['group'] for r in rs])
    # Grouped five-fold out-of-fold supervised target study, not transfer.
    folds=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=2026).split(np.zeros(len(y)),y,groups))
    z=np.stack([r['f'] for r in rs]);c=np.stack([r['context'] for r in rs])
    result={}; predictions={}
    for label,x in [('geometry',z),('frequency_only',c[:,:2]),('cooccurrence_only',c[:,2:]),('context',c),('combined',np.c_[z,c])]:
        pr=np.zeros((len(y),len(classes)))
        for tr,te in folds:
            m=model(x[tr],y[tr],np.array(['Maya']*len(tr)))
            if not np.array_equal(m.classes_,classes):raise ValueError('class missing in train folds')
            pr[te]=m.predict_proba(x[te])
        result[label]=metrics(y,pr,classes);predictions[label]=pr
    # Paired group bootstrap of fixed out-of-fold predictions. Does not capture refitting uncertainty.
    rng=np.random.default_rng(2026); groupids=np.unique(groups)
    inds={g:np.flatnonzero(groups==g) for g in groupids}
    def ap(p,ix):
        return np.mean([average_precision_score(y[ix]==cl,p[ix,j]) for j,cl in enumerate(classes)])
    comparisons=[('context','geometry'),('context','frequency_only'),('combined','geometry')]
    diffs={a+'-minus-'+b:[] for a,b in comparisons}
    for _ in range(1000):
        ix=np.concatenate([inds[groupids[k]] for k in rng.integers(len(groupids),size=len(groupids))])
        if len(np.unique(y[ix]))!=len(classes):continue
        for first,second in comparisons:diffs[first+'-minus-'+second].append(ap(predictions[first],ix)-ap(predictions[second],ix))
    cis={k:np.quantile(v,[.025,.975]).tolist() for k,v in diffs.items()}
    return dict(task=name,counts=dict(Counter(map(str,y))),groups=len(set(groups)),models=result,constant_macro_ap=1/len(classes),fixed_oof_bootstrap_difference_ci=cis)
def main():
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    m=enrich(a.raw,maya(a.raw))
    old=linear()+cuneiform()
    r=task(old+m,'numeric',['LinearB','Cuneiform'],'Maya',np.random.default_rng(2026))
    print('Numeric any reading',r,flush=True)
    cvresults=[]
    for k in ['numeric','role','animate']:
        c=cv(m,k);cvresults.append(c);print('Maya within-script',k,c['counts'],{k:round(x['macro_ap'],3) for k,x in c['models'].items()},flush=True)
    a.output.write_text(json.dumps(dict(exploratory=True,post_annotation_audit=True,numeric_any_transfer=r,maya_context_cv=cvresults),indent=2)+'\n')
if __name__=='__main__':main()
