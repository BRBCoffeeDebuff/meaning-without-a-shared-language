"""Additional sign-level diagnostics, defined after the primary comparisons."""
from pathlib import Path
import json,sys
import numpy as np
from analysis import Study,SEED,score,detail,roles,graph,features
from prepare import pilot
from sklearn.model_selection import StratifiedGroupKFold
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'geometry-pilot'))
from followup import enrich

def rarity(a,k):
    X,y,g,f,ix=a.view(k)
    s=-f.astype(float);rng=np.random.default_rng(SEED)
    b=[];inds=[np.where(g==h)[0] for h in np.unique(g)]
    for _ in range(2000):
        ii=np.concatenate([inds[i] for i in rng.integers(len(inds),size=len(inds))])
        if len(set(y[ii]))==2:b.append(score(y[ii],s[ii]))
    return dict(counts=np.bincount(y).tolist(),macro_ap=score(y,s),
        ci=np.quantile(b,[.025,.975]).tolist(),median_units_per_role=[float(np.median(f[y==c])) for c in [0,1]],
        freq1_by_role=[int(sum((y==c)&(f==1))) for c in [0,1]],
        top_common_sound_fraction=float(np.mean(y[f>=np.quantile(f,.90)]==0)),
        top_common_types=int(sum(f>=np.quantile(f,.9))),
        all_sound_fraction=float(np.mean(y==0)))
def maya_cv(root,a):
    # Recalculate the geometry pilot's original SVD summaries on all records.
    rows=enrich(root/'raw_maya',pilot.maya(root/'raw_maya'))
    items=[r for r in rows if r['role'] is not None]
    ids,cols,M,X,gold=a.graphs['Maya']
    for r in items:assert gold[r['id']]['role']==r['role']
    out={}
    for minimum in (0,1,5):
        eligible=[r for r in items if np.expm1(r['context'][0])+.0001>=minimum]
        y=np.array([r['role'] for r in eligible]);c=np.stack([r['context'] for r in eligible]);z=np.stack([r['f'] for r in eligible])
        reading=np.array([gold[r['id']]['group'] for r in eligible]);sign=np.array([r['id'] for r in eligible])
        for key,groups in [('sign',sign),('reading',reading)]:
            values=[]
            for seed in range(2026,2036):
                folds=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=seed).split(z,y,groups))
                record={}
                for method,m in [('frequency',c[:,:2]),('shape',z),('context',c),('no_svd',c[:,:7]),('both',np.c_[z,c])]:
                    preds=np.zeros(len(y))
                    for train,test in folds:
                        model=pilot.model(m[train],y[train],np.array(['Maya']*len(train)))
                        preds[test]=model.predict_proba(m[test])[:,1]
                    record[method]=score(y,preds)
                values.append(record)
            out[key+'_'+str(minimum)]=dict(counts=np.bincount(y).tolist(),groups=len(set(groups)),seed_2026=values[0],
                    mean={k:float(np.mean([v[k] for v in values])) for k in record},
                    range={k:[min(v[k] for v in values),max(v[k] for v in values)] for k in record})
    return out
def run(root):
    a=Study(root)
    out={'rarity':{k:rarity(a,k) for k in a.graphs}}
    for k,file,base in [('PureAkkadian','inputs_cuneiform/gold_pure.tsv','Akkadian'),
                        ('StoryLabel','inputs_egypt/roles.tsv','Pyramid')]:
        a.graphs[k]=a.graphs[base][:4]+(roles(root/file),)
    for base in ['Egypt','Maya','LinearB']:
        us,gold=a.data[base];unique=sorted(set(tuple(sorted(v)) for v in us.values()))
        ids,cols,M=graph({i:set(v) for i,v in enumerate(unique)})
        a.graphs['Unique'+base]=(ids,cols,M,features(M),gold)
    out['transfers']=[a.compare([s],t) for s,t in
          [('UniqueEgypt','UniqueMaya'),('UniqueEgypt','UniqueLinearB'),('Egypt','PureAkkadian'),
           ('PureAkkadian','Maya'),('PureAkkadian','LinearB'),('StoryLabel','Maya'),('StoryLabel','LinearB'),
           ('Maya','StoryLabel'),('LinearB','StoryLabel')]]
    out['within_maya']=maya_cv(root,a)
    return out
if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])),indent=2)+'\n')
