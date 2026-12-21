"""Stricter item screening because one line can contain several amounts."""
from test_seals import *
from replication import secondary
from labels import Q, GOODS
import csv
def clean(row):
    body=json.loads(row['body'])
    items={q for line in body for q in line.split() if q in GOODS}
    if len(items)!=1:return False
    for l in body:
        w=l.split()
        j=0
        while j<len(w) and Q.fullmatch(w[j]):j+=1
        if not j: continue
        if j==len(w) or w[j] not in GOODS or any(Q.fullmatch(v) for v in w[j+1:]):return False
    return True
if __name__=='__main__':
    raw=sys.argv[1]
    with open(raw) as f:keep={r['doc'] for r in csv.DictReader(f,delimiter='\t') if clean(r)}
    result={}
    for k,data in [('first',dataset(raw)[0]),('second',secondary(raw)[0])]:
        rows=[r for r in data if r['id'] in keep]
        pref=[x for x in rows if x['site']=='Puzriš-Dagan']
        out={'records':len(rows),'Drehem':len(pref),'forward':forecast(pref)}
        for name,seq in [('all',rows),('Drehem_livestock',[x for x in pref if x['fam']=='livestock'])]:
            out[name]=compare(seq,split=('site','time','g','series'))
        result[k]=out
        print(k,out['Drehem'],out['forward'],flush=True)
        print(out['all']['per_site'].get('Puzriš-Dagan'),flush=True)
        print({a:out['Drehem_livestock'].get(a) for a in ('groups','observed','expected','active','p_upper')},flush=True)
        if k=='second':
            print([(x['id'],x['g'],x['time'],x['f'])for x in pref if x['s']=='S000518'][:25])
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
