"""Test new documents from the omitted seal roots. Do not pool with primary."""
import csv, json,sys,tempfile
from pathlib import Path
from labels import dataset
from test_seals import compare
def secondary(path):
    with open(path) as f:source=list(csv.DictReader(f,delimiter='\t'))
    def body(r):return ' '.join(' '.join(json.loads(r['body'])).split())
    prior={body(r) for r in source if r['prior_doc']=='1' or r['eligible']=='1'}
    other=[r.copy() for r in source if r['exclusions']=='study195_root' and body(r) not in prior]
    assert set(x['seal_root'] for x in other).isdisjoint({r['seal_root'] for r in source if r['eligible']=='1'})
    assert all(x['prior_doc']=='0' and x['prior_root']=='1' for x in other)
    # The generic eligibility checks expect zero flags. Only this private
    # in-memory copy is recoded after validating the secondary cohort.
    for x in other:x.update(eligible='1',prior_root='0')
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)/'secondary.tsv'
        with t.open('w') as f:
            w=csv.DictWriter(f,fieldnames=source[0].keys(),delimiter='\t')
            w.writeheader();w.writerows(other)
        return dataset(t)
if __name__=='__main__':
    rows,trace=secondary(sys.argv[1])
    r=dict(filters=trace,primary=compare(rows,split=('site','time','g','series'),contrast=True),
           coarse=compare(rows,contrast=True))
    for z in ['primary','coarse']:
        print(z,r[z]['contrast'])
        for site,s in r[z]['per_site'].items():print(site,s)
    Path(sys.argv[2]).write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
