"""Post-hoc learning curves for role anchors. Never count an anchor as a test sign."""
from pathlib import Path
import sys,json
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from analysis import Study,score,fit,SEED,features,graph,rank
from scipy.sparse import csr_matrix
def predicted(x,y,v):
    if len(set(y))<2:return np.zeros(len(v))
    return make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=1000,
             class_weight='balanced',solver='liblinear',random_state=SEED)).fit(x,y).decision_function(v)
def report(a,k,sources):
    X,y,g,f,ix=a.view(k)
    M=a.graphs[k][2]
    embed=TruncatedSVD(n_components=12,random_state=2026).fit_transform(csr_matrix(M,dtype=float))[ix]
    imported=fit([a.view(s)[:2] for s in sources])(X)
    # The alignment-free features are the same in every script. Latent
    # dimensions are specific to the target. Source scores are an added feature.
    V=np.c_[X,embed]
    columns={'frequency':X[:,:1],'graph_summaries':X,'local':V,'local_plus_source':np.c_[V,imported]}
    rng=np.random.default_rng(SEED);groups=np.unique(g)
    # One randomly selected example per sampled reading or variant family.
    # Nested training sets and one fixed test set per draw for a fair comparison.
    draws=[];ids=[np.flatnonzero(g==v) for v in groups]
    for draw in range(100):
        order=rng.permutation(len(groups))
        hold=order[:max(10,len(groups)//4)]
        test=np.concatenate([ids[j] for j in hold])
        train=np.array([rng.choice(ids[j]) for j in order[len(hold):]])
        if len(set(y[test]))<2:continue
        res={'n_test':len(test),'rarity':score(y[test],-X[test,0]),'source':score(y[test],imported[test])}
        for size in (8,16,32,64,len(train)):
            tr=train[:size]
            for name,v in columns.items():
                res[name+'_'+str(size)]=score(y[test],predicted(v[tr],y[tr],v[test]))
            res['gain_'+str(size)]=res['local_plus_source_'+str(size)]-res['local_'+str(size)]
        draws.append(res)
    return dict(groups=len(groups),n=len(y),repetitions=len(draws),sources=sources,
                mean={k:float(np.mean([r[k] for r in draws])) for k in draws[0]},
                split_quantiles={k:np.quantile([r[k] for r in draws],[.1,.9]).tolist() for k in draws[0]})
def run(root):
    a=Study(root);s=['Maya','Egypt','LinearB','Akkadian']
    out={k:report(a,k,[t for t in s if t!=k]) for k in s}
    for k,r in out.items():print(k,{key:round(v,3) for key,v in r['mean'].items()},flush=True)
    gold=a.graphs['Egypt'][-1]
    for r in gold.values():
        if r.get('numeric'):r['role']=None
    out['without_egyptian_numerals']=[a.compare(['Egypt'],t) for t in ['Maya','LinearB','Akkadian']]
    return out
if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])),indent=2)+'\n')
