"""Post hoc diagnostics. No refitting or revision of the planned contrasts."""
from test_seals import *
from replication import secondary
from controls import stricter
def inspect(r):
    stats=dict(records=len(r),items=Counter(t['g'] for t in r),formula=Counter(t['f'] for t in r))
    root,n=Counter(t['s'] for t in r).most_common(1)[0]
    stats['largest']=[root,n]
    verbs=[dict(t,f='/'.join(u for u in t['f'].split('/') if u not in {'giri3','ugula','kiszib3'})) for t in r]
    animal=[x for x in r if x['fam']=='livestock']
    for name,rows,kw in [
           ('all',r,{}),('without_largest',[x for x in r if x['s']!=root],{}),
           ('animals_only',animal,{}),('animals_single_head',[x for x in animal if x['single']],{}),
           ('animals_verbs',[t for t in verbs if t['f'] and t['fam']=='livestock'],{}),
           ('animals_across_years',animal,dict(cross_year=True)),
           ('same_legend',[t for t in r if t['legend'] and 'x' not in t['legend'] and '[' not in t['legend']],dict(sid='legend')),
           ('specific_id',r,dict(sid='exact')),('same_format',r,dict(split=('site','time','g','series','shape')))]:
        kw.setdefault('split',('site','time','g','series'))
        v=compare(rows,**kw)
        v.pop('per_site',None)
        stats[name]=v
        print(name,v.get('groups'),v.get('active'),*[round(v.get(k,0),4) for k in ('observed','expected','excess','p_upper')],flush=True)
    stats['later_year']=forecast(r)
    print('forecast',stats['later_year'],flush=True)
    return stats
if __name__=='__main__':
    path=sys.argv[1];out={}
    for panel,rows in [('first',dataset(path)[0]),('second',secondary(path)[0])]:
        out[panel]={}
        for site in ['Puzriš-Dagan','Umma']:
            print(panel,site,flush=True)
            out[panel][site]=inspect([t for t in rows if t['site']==site])
    Path(sys.argv[2]).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
