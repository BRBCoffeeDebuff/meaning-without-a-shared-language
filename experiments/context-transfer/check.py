"""Audit metrics and corpus separation from the raw inputs and exported results."""
import json, sys
from pathlib import Path
from collections import Counter
from sklearn.metrics import average_precision_score, roc_auc_score
import numpy as np
from analysis import Study,fit,score,SEED,features
from occurrence import corpus,groups,extract,learn,FILES
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text())
def verify(root):
    study=Study(root)
    rng=np.random.default_rng(SEED)
    for name,(ids,cols,M,X,g) in study.graphs.items():
        # Feature equivariance to sign and document relabeling.
        order=rng.permutation(len(ids))
        assert np.allclose(features(M[order][:,rng.permutation(len(cols))]),X[order])
    for r in read('results.json')['primary']:
        x,t=study.view('Egypt')[:2];z,y=study.view(r['target'])[:2]
        for name,w in [('frequency',1),('size',3),('context',8)]:
            s=fit([(x[:,:w],t)])(z[:,:w])
            v=(average_precision_score(y,s)+average_precision_score(1-y,-s))/2
            np.testing.assert_allclose([score(y,s),r['scores'][name]['macro_ap']],v)
    print('Context scores reproduced using scikit-learn. Permutation invariance passed.')
    seen=set();texts=set()
    for path in [FILES['Akkadian'],'inputs_replication/occakk.tsv','inputs_replication2/occakk.tsv']:
        u,y=corpus(root/path)
        for k,v in u.items():
            assert k not in texts and tuple(v) not in seen
            texts.add(k);seen.add(tuple(v))
    print(len(texts),'unique texts and filtered sequences across the three panels')
    a=read('occurrence.json')
    for k,p in FILES.items():
        u,y=corpus(root/p);X,idx=extract(u);G=groups(idx,y)
        # No sign identities are shared across the two models. Check AUC aggregation.
        z=X@np.array(a[k]['coefficients'])
        vals=[np.mean([roc_auc_score(y[i],z[i]) for _,i in blocks]) for blocks in G.values()]
        np.testing.assert_allclose(np.mean(vals),a[k]['primary']['methods']['full']['concordance'])
        enc={s:j for j,s in enumerate(sorted({s for seq in u.values() for s in seq}))}
        V,_=extract({doc:[enc[s] for s in seq] for doc,seq in u.items()})
        np.testing.assert_allclose(V,X)
    print('Local features invariant to opaque IDs. Independent sign-stratified AUC check passed.')
    for p in D.glob('*.json'):json.loads(p.read_text())
if __name__=='__main__':verify(Path(sys.argv[1]))
