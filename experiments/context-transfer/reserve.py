"""Fixed reduced model, prospective on the last RINAP panel only."""
import json, sys
from pathlib import Path
import numpy as np
from occurrence import SEED, FILES, corpus, groups, summarize
from replication import panel,fit_scores
from royal import leave_sign_out,pairs
PANELS={'A':'inputs_replication','B':'inputs_replication2','royal':'inputs_royal','reserve':'inputs_royal2'}
def windows(u):
    for seq in u.values():
        for i in range(len(seq)):
            yield tuple(seq[i-2:i+3]) if 2<=i<len(seq)-2 else None
def report(G,y,S,n=0):
    # The existing evaluator scores and permutes its last column. Place
    # the prespecified reduced model there. Restore descriptive names below.
    if not G:return None
    r=summarize(G,y,S[:,[0,1,3,2]],n)
    m=r['methods']
    m['full'],m['without_bigrams']=m['without_bigrams'],m['full']
    for v in m.values():v['reduced_minus_method_ci']=v.pop('full_minus_method_ci')
    return r
def by_text(G,y,S):
    scores={}
    for g in G.values():
        for k,i in g:scores.setdefault(k,[]).append(pairs(y[i],S[i,2]))
    a=np.array([np.mean(x) for x in scores.values()])
    bs=np.random.default_rng(SEED).choice(a,size=(10000,len(a))).mean(axis=1)
    return dict(texts=len(a),concordance=float(a.mean()),ci=np.quantile(bs,[.025,.975]).tolist())
def run(root,chosen):
    src=panel(root/FILES['Akkadian'])
    old=set(windows(corpus(root/FILES['Akkadian'])[0]))
    royal=set(windows(corpus(root/'inputs_royal/occakk.tsv')[0]))
    out={}
    for name in chosen:
        p=root/PANELS[name]/'occakk.tsv'
        u=corpus(p)[0]
        target=panel(p)
        X,y,index,G,n=target
        S=leave_sign_out(src,target)
        banned=old|royal if name=='reserve' else old
        top=set(sorted(u,key=lambda k:(-len(u[k]),k))[:10])
        mask=np.array([k in top for k,v in u.items() for _ in v])
        overlap=np.array([v is None or v in banned for v in windows(u)])
        r=dict(texts=n,positions=len(y),labeled_counts=np.bincount(y[y>=0]).tolist(),
               ten_largest_positions=int(mask.sum()),signs_also_supervised_in_original_source=len(set(G)&set(src[3])),
               primary=report(G,y,S,4999),text_weight=by_text(G,y,S),
               at_least_two_each=report(groups(index,y,min_each=2),y,S),
               drop_longest=report(groups(index,np.where(mask,-1,y)),y,S),
               unseen_windows=report(groups(index,np.where(overlap,-1,y)),y,S))
        out[name]=r
        print(name,r['primary']['methods']['without_bigrams'],r['primary']['permutation'],flush=True)
    return out
if __name__=='__main__':
    path=Path(sys.argv[2])
    r=run(Path(sys.argv[1]),sys.argv[3:] or list(PANELS))
    path.write_text(json.dumps(r,indent=2)+'\n')
