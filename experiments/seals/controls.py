"""Post hoc checks for sparse controls, publication overlap and group concentration."""
from test_seals import *
import csv
def checks(rows):
    # For any two strata A, B with distinct commodities, the expected exact
    # agreement under independent draws is the dot product of their histograms.
    r=rows
    y=np.unique([x['f'] for x in r],return_inverse=True)[1]
    k=int(y.max())+1
    def by(which):
        d=defaultdict(list)
        for i,x in enumerate(r):d[tuple(x[key] for key in which)].append(i)
        return list(d.values())
    ss=by(['site','s']);cells=by(['site','time','g']);fine=by(['site','time','g','series'])
    fam=by(['site','time','g','shape'])
    def probabilities(clusters):
        a=np.zeros((len(r),k));u=a.copy()
        for members in clusters:
            h=np.bincount(y[members],minlength=k)
            a[members]=h/len(members)
            sub=defaultdict(list)
            for i in members:sub[r[i]['s']].append(i)
            for v in sub.values():
                if len(v)!=len(members):
                    u[v]=(h-np.bincount(y[v],minlength=k))/(len(members)-len(v))
        return a,u
    a,u=probabilities(cells);b,v=probabilities(fine)
    def info(S=ss,test=lambda x,z:True,require=False):
        rng=np.random.default_rng(SEED);groups=[];pairs=0;counts=[];used=set()
        for idx in S:
            p=[(i,j) for i,j in combinations(idx,2) if r[i]['g']!=r[j]['g'] and test(r[i],r[j])]
            if not p:continue
            i,j=np.asarray(p).T
            if require:
                ok=(v[i].sum(1)>0)&(v[j].sum(1)>0)
                i,j=i[ok],j[ok]
            if not len(i):continue
            used.update(i);used.update(j);pairs+=len(i);counts.append(len(i))
            def dot(q):return np.mean(np.einsum('ij,ij->i',q[i],q[j]))
            groups.append([np.mean(y[i]==y[j]),dot(a),dot(b),dot(u),dot(v)])
        if not groups:return None
        h=np.array(groups);z=h[:,0]-h[:,4 if require else 2]
        bs=rng.choice(z,(10000,len(z))).mean(axis=1)
        result=dict(groups=len(h),pairs=pairs,docs=len(used),largest=max(counts),actual=h[:,0].mean(),coarse=h[:,1].mean(),
              fine=h[:,2].mean(),gain_ci=np.quantile(bs,[.025,.975]).tolist())
        if require:result.update(other_seal_coarse=h[:,3].mean(),other_seal_fine=h[:,4].mean())
        if len(z)>1:result['drop_one_range']=[(sum(z)-max(z))/(len(z)-1),(sum(z)-min(z))/(len(z)-1)]
        return result
    # Expected fine-cell baseline if series were assigned randomly in each
    # coarse cell. For record i in a cell of n, the expected probability of
    # drawing i itself is (# subcells)/n, vs 1/n without subdividing.
    blind=a.copy()
    for ind in cells:
        n=len(ind);m=len(set(r[i]['series'] for i in ind))
        if n>1:
            w=(m-1)/(n-1)
            blind[ind]=(1-w)*a[ind]+w*np.eye(k)[y[ind]]
    def summary(S):
        results=info(S)
        if not results:return None
        expected=[]
        for idx in S:
            p=[(i,j) for i,j in combinations(idx,2) if r[i]['g']!=r[j]['g']]
            if not p:continue
            i,j=np.asarray(p).T
            expected.append(np.mean(np.einsum('ij,ij->i',blind[i],blind[j])))
        results['random_series_expectation']=np.mean(expected)
        return results
    out=dict(all=summary(ss),separate_publications=info(test=lambda x,z:x['series']!=z['series']),
        separate_publications_and_years=info(test=lambda x,z:x['series']!=z['series'] and x['time']!=z['time']),
        other_seal_required=info(require=True),matched_site={})
    for site in ['Umma','Puzriš-Dagan','Girsu']:
        sel=[x for x in ss if r[x[0]]['site']==site]
        out[site]=summary(sel);out['matched_site'][site]=info(sel,require=True)
    return out
def stricter(path,rows):
    prev=set();oldtext=set()
    with open(path) as f:
        raw=list(csv.DictReader(f,delimiter='\t'))
    def norm(x):return ' '.join(' '.join(json.loads(x)).split())
    for x in raw:
        if x['prior_root']=='1':
            prev.add(norm(x['legend']));oldtext.add(norm(x['body']))
    bad={x['seal_root'] for x in raw if x['eligible']=='1' and
         (norm(x['legend']) in prev or norm(x['body']) in oldtext)}
    return [r for r in rows if r['s'] not in bad]
if __name__=='__main__':
    path=sys.argv[1];rows=dataset(path)[0];out=checks(rows)
    print(json.dumps(out,indent=2),flush=True)
    clean=stricter(path,rows)
    out['overlap_removed']=compare(clean)
    out['strict_publication']=compare(clean,split=('site','time','g','series'))
    out['same_reign_series']=compare([dict(x,reign=x['time']//100) for x in rows],split=('site','reign','g','series'))
    Path(sys.argv[2]).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
