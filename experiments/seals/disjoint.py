"""No shared item tokens anywhere in the two bodies. Conservative about preserved tokens only."""
import csv,sys,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from labels import dataset,GOODS
from test_seals import compare,SEED
from replication import secondary
from forecast_checks import credit,report
def check(data):
    t=defaultdict(list)
    for r in data:
        prev=[x for x in data if x['time']<r['time'] and x['site']==r['site']]
        a=[x for x in prev if x['s']==r['s'] and x['mentions'].isdisjoint(r['mentions'])]
        b=[x for x in prev if x['s']!=r['s'] and x['g']==r['g']]
        if not (a and b):continue
        nearest=max(x['time'] for x in b)
        t[r['s']].append([credit(u,r['f']) for u in (a,b,[x for x in b if x['time']==nearest])])
    return report(t)
if __name__=='__main__':
    path=sys.argv[1]
    with open(path) as f:
        goods={r['doc']:set(' '.join(json.loads(r['body'])).split())&set(GOODS) for r in csv.DictReader(f,delimiter='\t')}
    a={}
    for k,rows in [('first',dataset(path)[0]),('second',secondary(path)[0])]:
        a[k]={}
        for site in ('Puzriš-Dagan','Umma'):
            subset=[dict(x,mentions=goods[x['id']]) for x in rows if x['site']==site]
            assert all(x['g'] in x['mentions'] for x in subset)
            result=compare(subset,split=('site','time','g','series'),disjoint=True)
            result.pop('per_site',None)
            result['forecast_seal_item_recent']=check(subset)
            a[k][site]=result
            print(k,site,result['groups'],result['active'],result['observed'],result['expected'],result['ci'],result['p_upper'],result['forecast_seal_item_recent']['scores'],flush=True)
    Path(sys.argv[2]).write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
