"""Each seal association contributes equally irrespective of the number of documents."""
import json,sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
from labels import dataset

SEED=20261220
def compare(rows,split=('site','time','g'),distinct='g',cross_year=False,sid='s',B=4999,contrast=False,disjoint=False):
    # Pair membership depends on the seal, good, and optional date, never on the target.
    groups=defaultdict(list);cells=defaultdict(list)
    for i,r in enumerate(rows):
        groups[(r['site'],r[sid])].append(i)
        cells[tuple(r[k] for k in split)].append(i)
    pairs={}
    for k,idx in sorted(groups.items()):
        p=[(i,j) for i,j in combinations(idx,2) if rows[i][distinct]!=rows[j][distinct] and
           (not cross_year or rows[i]['time']!=rows[j]['time']) and
           (not disjoint or rows[i]['mentions'].isdisjoint(rows[j]['mentions']))]
        if p:pairs[k]=p
    info=dict(records=len(rows),groups=len(pairs),pairs=sum(map(len,pairs.values())))
    if not pairs:return info
    y=np.unique([r['f'] for r in rows],return_inverse=True)[1]
    rng=np.random.default_rng(SEED)
    Z=np.tile(y.astype(np.int16),(B+1,1))
    movable=set();margins={};cell_id={}
    for c,v in cells.items():
        freq=Counter(y[v])
        for i in v:
            margins[i]={h:n/len(v) for h,n in freq.items()};cell_id[i]=c
        if len(freq)>1:
            Z[1:,v]=rng.permuted(Z[1:,v],axis=1)
            movable.update(v)
    used=set();dist=[];base=[];active=[];sites=[]
    for (loc,k),edges in pairs.items():
        sites.append(loc)
        e=np.asarray(edges)
        used.update(e.ravel().tolist())
        active.append(bool(movable.intersection(e.ravel())))
        s=np.zeros(B+1)
        for off in range(0,len(e),128):
            t=e[off:off+128]
            s+=(Z[:,t[:,0]]==Z[:,t[:,1]]).sum(axis=1)
        dist.append(s/len(e))
        # The two goods always differ. Their pools therefore differ too.
        assert all(cell_id[i]!=cell_id[j] for i,j in edges)
        base.append(np.mean([sum(p*margins[j].get(h,0) for h,p in margins[i].items()) for i,j in edges]))
    V=np.stack(dist,axis=1)
    def stats(mask):
        u=V[:,mask].mean(axis=1);g=V[0,mask]-np.asarray(base)[mask]
        bs=rng.choice(g,size=(10000,len(g))).mean(axis=1)
        return dict(groups=len(g),active=int(np.array(active)[mask].sum()),observed=u[0],expected=float(np.asarray(base)[mask].mean()),
           excess=float(g.mean()),ci=np.quantile(bs,[.025,.975]).tolist(),null_mean=float(u[1:].mean()),
           null_interval=np.quantile(u[1:],[.025,.975]).tolist(),p_upper=float((1+sum(u[1:]>=u[0]-1e-12))/(1+B)),
           above=int(sum(g>1e-12)),below=int(sum(g< -1e-12)))
    info.update(stats(np.arange(len(sites))))
    info.update(paired_documents=len(used),movable=len(movable),paired_movable=len(used&movable),
                per_site={k:stats(np.array(sites)==k) for k in sorted(set(sites))},
                pair_weighted=float(np.average(V[0],weights=list(map(len,pairs.values())))),
                partner_counts=dict(Counter(sites)))
    if contrast:
        # Fixed follow-up on the two sites selected in the first panel.
        x=np.array(sites)
        j=x=='Puzriš-Dagan';k=x=='Umma'
        assert j.any() and k.any()
        delta=V-np.array(base)
        gaps=delta[:,j].mean(1)-delta[:,k].mean(1)
        boot=rng.choice(delta[0,j],(10000,j.sum())).mean(1)-rng.choice(delta[0,k],(10000,k.sum())).mean(1)
        info['contrast']=dict(excess_difference=gaps[0],ci=np.quantile(boot,[.025,.975]).tolist(),
                   p_upper=float((1+sum(gaps[1:]>=gaps[0]-1e-12))/(B+1)))
    return info

def forecast(rows):
    # Test each later record against all strictly earlier records. Reference uses the
    # most common formula for that same item and site. Tied modes share credit.
    def credit(a,y):
        h=Counter(a);m=max(h.values())
        return 1/sum(t==m for t in h.values()) if h[y]==m else 0.
    docs=defaultdict(list);prior_eligible=0
    for r in rows:
        pool=[x for x in rows if x['site']==r['site'] and x['time']<r['time']]
        seen=[x['f'] for x in pool if x['s']==r['s'] and x['g']!=r['g']]
        base=[x['f'] for x in pool if x['g']==r['g'] and x['s']!=r['s']]
        if base:prior_eligible+=1
        if seen and base:
            docs[r['site'],r['s']].append((credit(seen,r['f']),credit(base,r['f'])))
    if not docs:return dict(groups=0)
    X=np.array([np.mean(v,axis=0) for v in docs.values()])
    delta=X[:,0]-X[:,1]
    bs=np.random.default_rng(SEED).choice(delta,(10000,len(X))).mean(axis=1)
    return dict(groups=len(X),documents=sum(map(len,docs.values())),with_local_baseline=prior_eligible,
       seal=float(X[:,0].mean()),local_item=float(X[:,1].mean()),ci_gain=np.quantile(bs,[.025,.975]).tolist(),
       by_document=np.mean([a for v in docs.values() for a in v],axis=0).tolist())

def run(path):
    rows,audit=dataset(path)
    noref=[dict(r,f='/'.join(w for w in r['f'].split('/') if w!='kiszib3')) for r in rows]
    no=[r for r in noref if r['f']]
    out=dict(audit=audit,sites=Counter(x['site'] for x in rows),goods=Counter(x['g'] for x in rows),
             role_markers=Counter(t for x in rows for t in x['f'].split('/')), roots=len(set(x['s'] for x in rows)))
    for key,data,kw in [
        ('primary',rows,{}),('no_seal_word',no,{}),('no_seal_word_keep_empty',noref,{}),
        ('single_head',[x for x in rows if x['single']],{}),('different_family',rows,dict(distinct='fam')),
        ('separate_years',rows,dict(cross_year=True)),('publication',rows,dict(split=('site','time','g','series'))),
        ('exact_id',rows,dict(sid='exact')),('physical_format',rows,dict(split=('site','time','g','shape')))]:
        v=compare(data,**kw);out[key]=v
        print(key,*(v.get(k) for k in ('records','groups','active','pairs','observed','expected','ci','p_upper')),flush=True)
    out['forecast']=forecast(rows);print('later years',out['forecast'])
    return out
if __name__=='__main__':Path(sys.argv[2]).write_text(json.dumps(run(sys.argv[1]),indent=2,ensure_ascii=False)+'\n')
