"""Exploratory independent-script sign-type test; no target fit.
Usage: python run.py --raw /path/to/raw --output results.json
Raw: graphs.parquet, signs.parquet, decipherments.parquet, Unikemet.txt
(or egyptian-functions.tsv, filtered to U+13000..U+1342F).
"""
import argparse, hashlib, io, json, re, unicodedata as ud
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
                             roc_auc_score, confusion_matrix, f1_score)
import pyarrow.parquet as pq

FONT_DIR=Path('/usr/share/fonts/truetype/noto')
FONT_NAMES={s:f'NotoSans{s}-Regular.ttf' for s in ('EgyptianHieroglyphs','LinearB','Cuneiform')}
# Conservative exact gloss matching; no pictorial descriptions or sign IDs as features.
# Vocabulary defined as common concrete noun classes, not optimized on target accuracy.
VOCAB={
 'animal': 'animal animals deer stag doe horse equid mare stallion foal donkey ass mule ox bull cow cattle calf sheep ram ewe lamb goat he-goat she-goat pig boar sow dog puppy wolf fox jackal lion leopard jaguar tiger panther cat elephant rhinoceros hippopotamus crocodile alligator turtle tortoise snake serpent cobra viper lizard frog toad bird eagle hawk falcon vulture owl duck goose chicken rooster dove pigeon quail swan fish shark crab lobster shellfish snail bee fly butterfly scorpion spider monkey ape rabbit hare gazelle antelope'.split(),
 'human': 'man woman child boy girl person human people male female youth adult elder chief lord ruler king queen prince princess priest priestess soldier warrior messenger brewer weaver nurse scribe servant slave captive prisoner farmer hunter fisherman musician'.split(),
 'plant_food': 'plant tree wood branch leaf flower fruit seed grain wheat barley maize corn rice millet sorghum bean pea fig figs olive grape date palm reed papyrus grass lotus waterlily cyperus spice garlic onion bread cake beer wine oil honey milk meat food'.split(),
 'artifact': 'jar pot vessel bowl cup plate bottle basket bag sack box chest container shield spear sword arrow bow knife axe adze hammer chisel tool weapon armor armour helmet sandal shoe garment cloth textile mat rope cord net wheel chariot cart boat ship canoe oar anchor staff stick throne chair stool bed table house temple building door gate wall ladder bridge mirror ring bracelet necklace crown diadem headband paper book tablet seal statue figurine drum flute trumpet harp loom spindle'.split()
}
LEX={w:k for k,ws in VOCAB.items() for w in ws}
NUMWORDS=set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million'.split())
def gloss_category(text):
    # Only exact gloss alternatives; multiword synonyms kept only if all map to same class.
    terms=[x.strip().lower() for x in re.split(r'\s*[|,;/]\s*',text.strip()) if x.strip()]
    vals=[LEX.get(x) for x in terms]
    return vals[0] if vals and None not in vals and len(set(vals))==1 else None
def number_gloss(text):
    x=text.strip().lower()
    return bool(re.fullmatch(r'\d+|(?:'+'|'.join(sorted(NUMWORDS))+r')(?: (?:'+ '|'.join(sorted(NUMWORDS))+r'))*',x)) or x=='one, sole'
def feature(im):
    # RGB/alpha flatten, threshold and normalize tightly cropped dark ink.
    mask=Image.new('RGBA', im.size,'white'); mask.alpha_composite(im.convert('RGBA'))
    a=np.asarray(mask.convert('L'))
    ink=a<160
    yy,xx=np.where(ink)
    if not len(xx) or ink.mean()>.93:return None
    crop=ink[yy.min():yy.max()+1,xx.min():xx.max()+1]
    h,w=crop.shape
    scale=56/max(h,w); sz=(max(1,round(w*scale)),max(1,round(h*scale)))
    v=Image.fromarray((crop*255).astype('uint8')).resize(sz,Image.Resampling.LANCZOS)
    canvas=np.zeros((64,64),dtype=bool)
    x=(64-sz[0])//2;y=(64-sz[1])//2
    canvas[y:y+sz[1],x:x+sz[0]]=np.asarray(v)>110
    z=canvas.astype(float)
    lab,n=ndi.label(canvas,structure=np.ones((3,3)))
    sizes=np.bincount(lab.ravel())[1:]
    sizes=sizes[sizes>=3]
    holes=ndi.binary_fill_holes(canvas)&~canvas
    _,nh=ndi.label(holes)
    dt=ndi.distance_transform_edt(canvas)
    edge=canvas&~ndi.binary_erosion(canvas)
    complexity=[np.log(w/h),z.mean(),crop.mean(),np.log1p(len(sizes)),np.log1p(nh),
                edge.sum()/max(canvas.sum(),1),dt[canvas].mean()/64,
                (sizes.max() if len(sizes) else 0)/max(canvas.sum(),1)]
    # Distinct shape channel: symmetry, projections, repeated component size,
    # low-resolution spatial occupancy and gradient directions.
    syms=[np.mean(z==z[:,::-1]),np.mean(z==z[::-1,:]),np.mean(z==z[::-1,::-1])]
    proj=np.r_[z.reshape(8,8,64).mean(axis=(1,2)),z.reshape(64,8,8).mean(axis=(0,2))]
    grid=z.reshape(4,16,4,16).mean(axis=(1,3)).ravel()
    gy,gx=np.gradient(ndi.gaussian_filter(z,.8))
    mag=np.hypot(gx,gy);ang=np.arctan2(gy,gx)%np.pi
    hist=np.histogram(ang,bins=8,range=(0,np.pi),weights=mag)[0]/max(mag.sum(),1)
    return np.r_[complexity,syms,proj,grid,hist]
def render(cp,font):
    im=Image.new('L',(512,512),255); d=ImageDraw.Draw(im)
    box=d.textbbox((0,0),chr(cp),font=font)
    d.text((32-box[0],32-box[1]),chr(cp),font=font,fill=0)
    return im
def font_for(s):return ImageFont.truetype(str(FONT_DIR/FONT_NAMES[s]),size=280)
def row(script,id,f,**labels):
    return dict(script=script,id=str(id),f=f,**labels)
def egypt(raw):
    p=raw/'Unikemet.txt'
    if not p.exists():p=raw/'egyptian-functions.tsv'
    props=defaultdict(dict)
    for line in p.read_text().splitlines():
        if line.startswith('U+'):
            cp,k,val=line.split('\t',2);cp=int(cp[2:],16)
            if 0x13000<=cp<=0x1342f:props[cp][k]=val
    font=font_for('EgyptianHieroglyphs'); rows=[]
    for cp,p in props.items():
        func=p.get('kEH_Func',''); typ=func.lower()
        # Explicit single-type labels; multi-function and undocumented excluded.
        is_log=bool(re.fullmatch(r'logogram\s*\([^()]+\)',typ))
        is_phon=bool(re.fullmatch(r'phonemogram(?:\s*\([^()]+\))?',typ))
        gloss=typ[typ.find('(')+1:-1] if is_log else ''
        cat=gloss_category(gloss) if is_log else None
        num=1 if is_log and number_gloss(gloss) else (0 if cat or is_phon else None)
        role=1 if is_log else (0 if is_phon else None)
        f=feature(render(cp,font))
        if f is None:continue
        family=re.sub(r'[A-Za-z]+$','',p.get('kEH_HG',hex(cp)).split(' ')[0])
        rows.append(row('Egyptian',hex(cp),f,numeric=num,role=role,category=cat,group=family))
    return rows
def linear():
    font=font_for('LinearB');rows=[]
    for cp in list(range(0x10000,0x10100))+list(range(0x10107,0x10134)):
        name=ud.name(chr(cp),'')
        num= name.startswith('AEGEAN NUMBER ')
        syll=name.startswith('LINEAR B SYLLABLE ')
        match=re.match(r'LINEAR B IDEOGRAM B(\d+)[A-Z]*(?: (.+))?$',name)
        if not (num or syll or match):continue
        gloss=match.group(2).lower() if match and match.group(2) else ''
        cat=gloss_category(gloss)
        # Unidentified ideograms are not semantic-referent labels; their role is known.
        f=feature(render(cp,font))
        if f is None:continue
        rows.append(row('LinearB',hex(cp),f,numeric=int(num),role=1 if match else 0 if syll else None,
                        category=cat,group=match.group(1) if match else hex(cp)))
    return rows
def cuneiform():
    font=font_for('Cuneiform'); rows=[]
    for cp in list(range(0x12000,0x12400))+list(range(0x12400,0x12480)):
        name=ud.name(chr(cp),'')
        if name.startswith('CUNEIFORM NUMERIC SIGN '):num=1
        elif name.startswith('CUNEIFORM SIGN '):
            # Exclude likely numeric-looking name tokens from Unicode general-sign block.
            if re.search(r'\b(ASH|DISH|U|GESH2|SHAR2|NINDA2|NUMBER|NUMERIC)\b',name):continue
            num=0
        else:continue
        f=feature(render(cp,font))
        if f is not None:rows.append(row('Cuneiform',hex(cp),f,numeric=num,role=None,category=None,group=hex(cp)))
    return rows
def maya(raw):
    gs=pq.read_table(raw/'graphs.parquet').to_pylist()
    ss={r['sign_no']:r for r in pq.read_table(raw/'signs.parquet').to_pylist()}
    ds=defaultdict(list)
    for r in pq.read_table(raw/'decipherments.parquet').to_pylist():
        if r['sign_reference_resolved']:ds[r['sign_no']].append(r)
    feats=defaultdict(list); seen=set(); shared=defaultdict(set)
    for r in gs:
        if r['image'] and r['image']['bytes']:
            shared[r['image_sha256']].add(r['sign_no'])
    for r in gs:
        im=r['image'];h=r['image_sha256']; i=r['sign_no']
        if not im or not im['bytes'] or len(shared[h])!=1 or (i,h) in seen:continue
        seen.add((i,h))
        f=feature(Image.open(io.BytesIO(im['bytes'])))
        if f is not None:feats[i].append(f)
    rows=[]
    for i,fs in feats.items():
        annotations=ds[i]; types={r['type'] for r in annotations}
        numeric=1 if types=={'numeric'} else (0 if types and types<= {'logogram','phonogram'} else None)
        role=1 if types=={'logogram'} else (0 if types=={'phonogram'} else None)
        gloss=ss.get(i,{}).get('translation') or ''
        cat=gloss_category(gloss) if types=={'logogram'} else None
        group='num:'+','.join(sorted({r['value'] for r in annotations})) if numeric==1 else str(i)
        rows.append(row('Maya',i,np.mean(fs,axis=0),numeric=numeric,role=role,category=cat,group=group,variants=len(fs)))
    return rows
def model(X,y,scripts):
    # Equal total weight per source script/class, so large sign lists don't swamp smaller ones.
    counts=Counter(zip(scripts,y)); w=np.array([1/counts[(s,l)] for s,l in zip(scripts,y)])
    w*=len(w)/sum(w)
    m=make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=2000,random_state=2026))
    m.fit(X,y,logisticregression__sample_weight=w)
    return m
def metrics(y,pr,classes):
    pred=classes[np.argmax(pr,axis=1)]
    ap=[average_precision_score(y==c,pr[:,j]) for j,c in enumerate(classes)]
    out=dict(macro_ap=float(np.mean(ap)),balanced_accuracy=float(balanced_accuracy_score(y,pred)),
             macro_f1=float(f1_score(y,pred,labels=classes,average='macro',zero_division=0)),
             confusion=confusion_matrix(y,pred,labels=classes).tolist(),
             class_ap={str(c):float(v) for c,v in zip(classes,ap)})
    if len(classes)==2:out['auroc']=float(roc_auc_score(y==classes[1],pr[:,1]))
    return out
def task(rows,task_name,sources,target,rng):
    # Common classes only, explicit labels; never treat unknown as negative.
    key='category' if task_name in ('category','animate') else task_name
    src=[r for r in rows if r['script'] in sources and r[key] is not None]
    test=[r for r in rows if r['script']==target and r[key] is not None]
    def label(r):
        return ('animate' if r[key] in ('animal','human') else 'inanimate') if task_name=='animate' else r[key]
    classes=np.array(sorted(set(map(label,src))))
    # Eligibility from source classes; report any target out-of-scope categories.
    test=[r for r in test if label(r) in classes]
    X=np.stack([r['f'] for r in src]);y=np.array(list(map(label,src)));s=np.array([r['script'] for r in src])
    Z=np.stack([r['f'] for r in test]);t=np.array(list(map(label,test)))
    if set(t)!=set(classes):return dict(error='not all source classes present',source_counts=dict(Counter(map(str,y))),target_counts=dict(Counter(map(str,t))))
    full=model(X,y,s);small=model(X[:,:8],y,s)
    pr=full.predict_proba(Z);cr=small.predict_proba(Z[:,:8])
    # Constant prior has macro AP exactly 1/K for fully observed classes.
    obs=metrics(t,pr,classes); comp=metrics(t,cr,classes)
    perm=[]
    for _ in range(199):
        yp=y.copy()
        for script in sources:
            inds=np.flatnonzero(s==script);yp[inds]=rng.permutation(yp[inds])
        pp=model(X,yp,s).predict_proba(Z)
        perm.append(metrics(t,pp,classes)['macro_ap'])
    groups=defaultdict(list)
    for i,r in enumerate(test):groups[r['group']].append(i)
    groupids=list(groups)
    boots=[];gains=[]
    for _ in range(1000):
        ii=np.concatenate([groups[groupids[k]] for k in rng.integers(len(groups),size=len(groups))])
        if len(set(t[ii]))!=len(classes):continue
        a=metrics(t[ii],pr[ii],classes)['macro_ap'];b=metrics(t[ii],cr[ii],classes)['macro_ap']
        boots.append(a);gains.append(a-b)
    return dict(task=task_name,sources=sources,target=target,classes=list(map(str,classes)),
                source_counts={k:dict(Counter(map(str,y[s==k]))) for k in sources},
                target_counts=dict(Counter(map(str,t))),target_groups=len(groups),
                prior_macro_ap=1/len(classes),geometry=obs,complexity=comp,
                geometry_macro_ap_ci=np.quantile(boots,[.025,.975]).tolist(),
                geometry_minus_complexity_ci=np.quantile(gains,[.025,.975]).tolist(),
                shuffle_p=float((1+sum(a>=obs['macro_ap'] for a in perm))/(1+len(perm))),
                shuffled_macro_ap_mean=float(np.mean(perm)),shuffled_macro_ap_95=float(np.quantile(perm,.95)),
                bootstrap_draws=len(boots))
def main():
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    rows=egypt(a.raw)+linear()+cuneiform()+maya(a.raw)
    print('Sign counts',Counter(r['script'] for r in rows),flush=True)
    print('Eligible counts',[(s,k,Counter(str(r[k]) for r in rows if r['script']==s and r[k] is not None)) for s in ['Egyptian','LinearB','Cuneiform','Maya'] for k in ['numeric','role','category']],flush=True)
    rng=np.random.default_rng(2026)
    specs=[('numeric',['LinearB','Cuneiform'],'Maya'),('numeric',['LinearB','Cuneiform'],'Egyptian'),
           ('role',['LinearB','Egyptian'],'Maya'),('role',['LinearB','Maya'],'Egyptian'),
           ('animate',['LinearB','Egyptian'],'Maya'),('category',['LinearB','Egyptian'],'Maya'),
           ('animate',['LinearB','Maya'],'Egyptian'),('category',['LinearB','Maya'],'Egyptian')]
    results=[]
    for name,src,tgt in specs:
        out=task(rows,name,src,tgt,rng);results.append(out)
        print(name,tgt, out.get('target_counts'),out.get('geometry',{}).get('macro_ap'),out.get('complexity',{}).get('macro_ap'),out.get('shuffle_p'),flush=True)
    hashes={q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in a.raw.iterdir() if q.is_file()}
    hashes.update({v:hashlib.sha256((FONT_DIR/v).read_bytes()).hexdigest() for v in FONT_NAMES.values()})
    a.output.write_text(json.dumps(dict(exploratory=True,seed=2026,hashes=hashes,results=results),indent=2)+'\n')
if __name__=='__main__':main()
