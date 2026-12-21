"""Independent recomputation from separate document and group counts."""
from pathlib import Path
import json,sys,sqlite3,csv
from labels import dataset,label
from replication import secondary
import numpy as np
from collections import Counter
def sql(rows,series):
    db=sqlite3.connect(':memory:')
    db.execute('create table docs(site,seal,yr,series,g,f)')
    db.executemany('insert into docs values(?,?,?,?,?,?)',[(r['site'],r['s'],r['time'],r['series'] if series else '',r['g'],r['f']) for r in rows])
    db.execute('create index grp on docs(site,seal,g)')
    query="""with count1 as (select site,yr,series,g,f,count(*) n from docs group by site,yr,series,g,f),
    p as (select *,1.0*n / sum(n) over(partition by site,yr,series,g) pr from count1),
    controls as (select a.site,a.yr,a.series,a.g,b.yr t,b.series pub,b.g good,sum(a.pr*b.pr) dot
      from p a join p b on a.site=b.site and a.g<b.g and a.f=b.f
      group by a.site,a.yr,a.series,a.g,b.yr,b.series,b.g),
    scored as (select a.site,a.seal,count(*) n,avg(a.f=b.f) act,avg(coalesce(c.dot,0)) ex from docs a
    join docs b on a.site=b.site and a.seal=b.seal and a.g<b.g
    left join controls c on a.site=c.site and a.g=c.g and a.yr=c.yr and a.series=c.series
       and b.yr=c.t and b.series=c.pub and b.g=c.good group by a.site,a.seal)
    select site,count(*),sum(n),avg(act),avg(ex) from scored group by site"""
    return db.execute(query).fetchall()

def audit(path,d):
    primary=dataset(path)[0]
    rep=secondary(path)[0]
    assert {r['id'] for r in primary}.isdisjoint({r['id'] for r in rep})
    assert {r['s'] for r in primary}.isdisjoint({r['s'] for r in rep})
    for rows,source,keys in [(primary,'results',['primary','publication']),(rep,'replication',['coarse','primary'])]:
        stats=json.loads((d/(source+'.json')).read_text())
        for use_series,key in enumerate(keys):
            r=stats[key]
            q=sql(rows,use_series)
            assert sum(t[1] for t in q)==r['groups'] and sum(t[2] for t in q)==r['pairs']
            for k,n,m,a,e in q:
                t=r['per_site'][k]
                assert n==t['groups']
                np.testing.assert_allclose([a,e],[t['observed'],t['expected']],atol=1e-10)
            assert abs(r['expected']-r['null_mean'])<.003
            print('SQL agreement verified',source,key,r['groups'],r['pairs'])
    assert label(['1(disz) udu','giri3 x','szu ba-ti'])==(('udu',),('giri3','szu ba-ti'))
    assert label(['x 1(disz) gu4','1(disz) udu#','szu','ba-ti'])==((),())
    a=json.loads((d/'archive_checks.json').read_text());b=json.loads((d/'forecast_checks.json').read_text())
    for panel in ('first','second'):
        for site in ('Umma','Puzriš-Dagan'):
            u=a[panel][site]['later_year']
            np.testing.assert_allclose([u['seal'],u['local_item']],b[panel][site]['all']['scores'][:2])
    print('Disjoint IDs, temporal and parser checks passed')
if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]))
