"""Exploratory temporal tests, equal weighting per site and seal group."""
from collections import Counter,defaultdict
import sys,json
from pathlib import Path
import numpy as np
from labels import dataset
from replication import secondary
from test_seals import SEED

def credit(pool,y):
    h=Counter(x['f'] for x in pool)
    m=max(h.values());return (1/sum(v==m for v in h.values())) if h[y]==m else 0.
def report(tab):
    if not tab:return {}
    x=np.array([np.mean(v,axis=0) for v in tab.values()])
    b=np.random.default_rng(SEED).integers(len(x),size=(10000,len(x)))
    gain=x[:,0,None]-x[:,1:]
    return dict(n=sum(map(len,tab.values())),groups=len(x),scores=x.mean(0).tolist(),
          ci=np.quantile(gain[b].mean(1),[.025,.975],axis=0).tolist(),
          gains=gain.mean(0).tolist(),wins=(gain>1e-10).sum(0).tolist(),losses=(gain< -1e-10).sum(0).tolist())
def evaluate(sub,mode):
    t=defaultdict(list)
    for r in sub:
        a=[x for x in sub if x['time']<r['time'] and
           (mode!='different_series' or r['series']!=x['series'])]
        same=[x for x in a if x['s']==r['s']]
        alternatives=[x for x in same if x['g']!=r['g']]
        if not alternatives:continue
        if mode=='never_same_item' and len(same)!=len(alternatives):continue
        b=[x for x in a if x['s']!=r['s']]
        items=[x for x in b if x['g']==r['g']]
        if not items:continue
        last=max(x['time'] for x in items)
        recent=[x for x in items if x['time']==last]
        past=[x for x in a if x['g']==r['g']]
        if mode=='cross_reign':
            alternatives=[x for x in alternatives if x['time']//100!=r['time']//100]
            if not alternatives:continue
        t[r['s']].append([credit(q,r['f']) for q in (alternatives,items,b,recent,past)])
    return report(t)
if __name__=='__main__':
    a={'order':['same seal different item','other seals same item','other seals all items',
         'other seals same item latest prior year','all seals same item']}
    path=sys.argv[1]
    for k,rows in [('first',dataset(path)[0]),('second',secondary(path)[0])]:
        a[k]={}
        for site in ['Puzriš-Dagan','Umma']:
            sub=[x for x in rows if x['site']==site]
            a[k][site]={}
            for m in ['all','different_series','never_same_item','cross_reign','single','livestock','no_seal_marker']:
                data=sub
                if m=='single':data=[x for x in sub if x['single']]
                if m=='livestock':data=[x for x in sub if x['fam']=='livestock']
                if m=='no_seal_marker':
                    data=[dict(r,f='/'.join(v for v in r['f'].split('/') if v!='kiszib3'))
                          for r in sub if r['f']!='kiszib3']
                d=evaluate(data,m);a[k][site][m]=d
                if d: print(k,site,m,d['n'],d['groups'],np.round(d['scores'],3),flush=True)
    Path(sys.argv[2]).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
