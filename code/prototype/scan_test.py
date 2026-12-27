import sys,json,random,numpy as np,cv2,glob,time
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
FT=[f for f in glob.glob('/usr/share/fonts/truetype/**/*.ttf',recursive=True) if any(f.endswith(x) for x in('DejaVuSans.ttf','LiberationSans-Regular.ttf','LiberationSerif-Regular.ttf','DejaVuSerif.ttf','LiberationMono-Regular.ttf','Carlito-Regular.ttf'))]
MAT=[('Para Aminophenol','para-aminophenol'),('P-Aminophenol Tech Grade','para-aminophenol'),('Salicylic Acid','salicylic acid'),('Acetic Anhydride','acetic anhydride'),('Iso Butyl Benzene','isobutylbenzene'),('Dicyandiamide','dicyandiamide'),('Epichlorohydrin','epichlorohydrin'),('Guaiacol','guaiacol')]
def indian(v,dp=2):
    s=f'{v:.{dp}f}';a,_,b=s.partition('.')
    if len(a)>3:
        h,t=a[:-3],a[-3:];p=[]
        while h: p.insert(0,h[-2:]);h=h[:-2]
        a=','.join(p+[t])
    return a+('.'+b if b else '')
def make(seed,hard):
    r=random.Random(seed);n=np.random.default_rng(seed);f=r.choice(FT);F=lambda s:ImageFont.truetype(f,s);lay=r.randrange(4);W,H=1240,1000;im=Image.new('L',(W,H),255);d=ImageDraw.Draw(im)
    desc,name=r.choice(MAT);u=r.choice(['KGS','KGS','MTS','QTL']);kg=r.randrange(500,25000,25);q=kg/dict(KGS=1,MTS=1000,QTL=100)[u];rate=round(r.uniform(60,400)*dict(KGS=1,MTS=1000,QTL=100)[u],2);dp=3 if u=='MTS' else 2;q=round(q,dp);amt=round(q*rate,2);m=r.randrange(1,13);y=2026
    d.text((60,40),f'TEST SUPPLIER {r.randrange(1,99)} CHEMICALS',font=F(34),fill=0);d.text((60,90),'Tax Invoice (synthetic sample)',font=F(22),fill=0);sep=r.choice('/-.')
    d.text((60 if lay%2 else 800,140),f'Invoice No: TS/{r.randrange(100,9999)}',font=F(22),fill=0);d.text((60 if lay%2 else 800,175),f'Date: {r.randrange(1,29):02d}{sep}{m:02d}{sep}{y}',font=F(22),fill=0)
    x=[60,110,520,660,840,960,1180] if lay<2 else [50,100,500,640,800,930,1190];y0=300;fs=r.choice([20,22,24])
    for c,t in zip(x,['#','Description','HSN','Qty','Unit','Rate','']): d.text((c+6,y0+8),t,font=F(fs),fill=0)
    d.text((x[5]+118,y0+8),'Amount',font=F(fs),fill=0)
    row=y0+60;cells=['1',desc,'2922'+str(r.randrange(1000,9999)),indian(q,dp),u,'','']
    for c,t in zip(x,cells): d.text((c+6,row+10),t,font=F(fs),fill=0)
    # rate and amount on the same row, right aligned
    a=indian(amt);rt=indian(rate);wA=d.textlength(a,font=F(fs));wR=d.textlength(rt,font=F(fs));xa=W-40-wA;d.text((xa,row+10),a,font=F(fs),fill=0);d.text((xa-wR-26,row+10),rt,font=F(fs),fill=0)
    for yy in(y0,y0+50,row+55,row+260): d.line((40,yy,W-30,yy),fill=0,width=2)
    d.text((700,row+290),f'Total Rs {a}',font=F(24),fill=0)
    g=np.array(im)
    if hard:
        ang=r.uniform(-2.5,2.5);g=cv2.warpAffine(g,cv2.getRotationMatrix2D((W/2,H/2),ang,1),(W,H),borderValue=255);s=r.uniform(.6,1);g=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        g=cv2.GaussianBlur(g,(0,0),r.uniform(.3,1.0));sh=np.linspace(1,r.uniform(.6,.95),g.shape[1])[None,:];g=np.clip(g*sh+n.normal(0,r.uniform(2,12),g.shape),0,255).astype(np.uint8);g=cv2.imdecode(cv2.imencode('.jpg',g,[1,r.randrange(35,85)])[1],0)
    return g,dict(material=name,kg=round(q*dict(KGS=1,MTS=1000,QTL=100)[u],3),month=f'{y}-{m:02d}')
def one(a):
    from scan import read
    g,t=make(*a);r=read(g);good=r['status']=='read' and r['material']==t['material'] and abs(r['kg']-t['kg'])<.01 and r['month']==t['month'];return r['status']=='read',good,r['why'],t,(r.get('kg'),r.get('material'),r.get('month'))
if __name__=='__main__':
    lo,n=int(sys.argv[1]),int(sys.argv[2]);out={}
    import os;os.environ['OMP_THREAD_LIMIT']='1'
    for lab,h in(('clean',0),('phone photo',1)):
        t0=time.time()
        with ProcessPoolExecutor(2) as ex: R=list(ex.map(one,[(s,h) for s in range(lo,lo+n)]))
        acc=[x for x in R if x[0]];out[lab]=dict(n=n,accepted=len(acc),accepted_right=sum(x[1] for x in acc),sent_to_person=n-len(acc),sec_each=round((time.time()-t0)/n*2,2));print(lab,out[lab])
        from collections import Counter;print(Counter(x[2] for x in R if not x[0]));print([x[3:] for x in acc if not x[1]][:6])
    json.dump(out,open(f'scan_{lo}.json','w'))
