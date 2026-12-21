"""Conditional tests on target context. Source models remain frozen."""
from analysis import Study,features,fit,score,tail,SEED,equal_frequency
from pathlib import Path
import ctypes as ct,sys,json
import numpy as np
def run(root,tgt,draws,passes):
    a=Study(root);ids,cols,M,F,g=a.graphs[tgt]
    swap=ct.CDLL(str((root/'inputs_root'/'swaps.so').resolve())).mix
    swap.argtypes=[np.ctypeslib.ndpointer(np.uint8,2,flags='C_CONTIGUOUS'),ct.c_int,ct.c_int,
        np.ctypeslib.ndpointer(np.int32,1,flags='C_CONTIGUOUS'),ct.c_int,ct.c_int,ct.c_uint64]
    swap.restype=ct.c_int
    srcs=['Egypt'] if tgt!='Egypt' else ['Maya']
    jobs=[]
    for key in (['role','verb','numeric'] if tgt in ('Maya','Egypt') else ['role']):
        model=fit([a.view(k,key)[:2] for k in srcs])
        x,y,_,f,ix=a.view(tgt,key)
        jobs.append((key,ix,y,model,f))
    size=M.sum(0)
    places=[a.obj[k]['type'] if tgt=='Maya' else k.split()[0] if tgt=='LinearB' else '' for k in cols]
    variants={'fixed_margins':['all']*len(cols),'exact_size':size}
    if tgt in ['Maya','LinearB']:variants['exact_size_and_type_or_site']=[p+' '+str(n) for p,n in zip(places,size)]
    output={}
    for kind,gr in variants.items():
        _,groups=np.unique(gr,return_inverse=True);groups=groups.astype(np.int32)
        obs={k:score(y,model(F[ix])) for k,ix,y,model,f in jobs}
        sims={k:[] for k in obs};prop=[];trades=[]
        for b in range(draws):
            R=M.copy()
            n=swap(R,*M.shape,groups,int(groups.max()+1),passes,SEED+b)
            assert np.array_equal(R.sum(0),size) and np.array_equal(R.sum(1),M.sum(1))
            if kind!='fixed_margins':
                assert np.array_equal(R@size,M@size) and np.array_equal(R@(size**2),M@(size**2))
            prop.append(np.count_nonzero(R!=M)/(2*int(M.sum())));trades.append(n)
            X=features(R)
            assert np.array_equal(F[:,0],X[:,0])
            for k,ix,y,model,f in jobs:sims[k].append(score(y,model(X[ix])))
        output[kind]=dict(passes=passes,draws=draws,fraction_edges_replaced=float(np.mean(prop)),
                    accepted_swaps=float(np.mean(trades)),tasks={k:dict(observed=obs[k],**tail(sims[k],obs[k])) for k in sims})
        print(tgt,kind,output[kind],flush=True)
    return output
if __name__=='__main__':
    root=Path(sys.argv[1]);tgt=sys.argv[2]
    r=run(root,tgt,int(sys.argv[3]),int(sys.argv[4]))
    Path(sys.argv[5]).write_text(json.dumps(r,indent=2)+'\n')
