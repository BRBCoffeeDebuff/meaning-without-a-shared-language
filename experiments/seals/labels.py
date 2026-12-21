"""Ur III body-only labels and date/site filters. Keep seal and outcome channels separate."""
import csv,json,re,sys
from collections import Counter
from pathlib import Path

GOODS={'sze':'cereal','ziz2':'cereal','udu':'livestock','sila4':'livestock','masz2':'livestock','gu4':'livestock','ab2':'livestock','szah2':'livestock','tug2':'textile','kasz':'drink','zu2-lum':'fruit','ku6':'fish','i3':'oil'}
MARKERS=('ba-an-ti','ba-zi','giri3','i3-dab5','kiszib3','mu-kux(DU)','szu ba-ti','ugula','zi-ga')
DATES={'Ur-Namma':0,'Šulgi':1,'Amar-Suen':2,'Šū-Suen':3,'Ibbi-Suen':4}
Q=re.compile(r"(?:[0-9]+(?:/[0-9]+)?|n)\([^()\s]+\)")
def label(body):
    hits=set()
    goods=[]
    for line in body:
        w=line.split()
        # Keep intact whole tokens only, with no cross-line phrase matches.
        txt=' '+' '.join(w)+' '
        hits.update(m for m in MARKERS if ' '+m+' ' in txt)
        # Strip consecutive leading numeric groups. Accept a good only at
        # the immediate head. Do not scan names or later descriptive text.
        j=0
        while j<len(w) and Q.fullmatch(w[j]):j+=1
        if j and j<len(w) and w[j] in GOODS:goods.append(w[j])
    return tuple(goods),tuple(sorted(hits))

def dataset(path):
    with open(path,encoding='utf8') as f:
        raw=sorted(csv.DictReader(f,delimiter='\t'),key=lambda r:r['doc'])
    rows=[];seen=set();audit=Counter()
    for r in raw:
        audit['raw']+=1
        if r['eligible']!='1':continue
        assert r['prior_doc']==r['prior_root']==r['multi']=='0'
        audit['after_source_exclusions']+=1
        site=r['site']
        if not site or any(x in site.lower() for x in ['uncertain','unknown','unprovenienced','?',' or ']):continue
        audit['known_site']+=1
        if r['reign'] not in DATES or not r['year'] or not int(r['year']):continue
        audit['dated']+=1
        body=json.loads(r['body'])
        canon=' '.join(' '.join(body).split())
        if canon in seen:continue
        seen.add(canon);audit['deduplicated']+=1
        goods,formula=label(body)
        if not goods:continue
        audit['recognized_head']+=1
        if not formula:continue
        audit['recognized_both']+=1
        g=goods[0]
        rows.append(dict(id=r['doc'],s=r['seal_root'],site=site.split(' (')[0],time=100*DATES[r['reign']]+int(r['year']),
              g=g,f='/'.join(formula),fam=GOODS[g],single=len(set(goods))==1,series=r['series'] or r['prefix'],
              month=r['month'],exact=r['seal_id'],shape=r['object_type'],legend=' '.join(' '.join(json.loads(r['legend'])).split()),
              all_goods=sorted(set(goods)),n_lines=len(body)))
    return rows,dict(audit)

if __name__=='__main__':
    r,a=dataset(sys.argv[1])
    print(a,Counter(t['site'] for t in r),Counter(t['g'] for t in r),len(set(t['s'] for t in r)))
