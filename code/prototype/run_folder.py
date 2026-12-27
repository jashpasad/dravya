"""One command: a folder of signed bills (.jwt) and bill photos (.png) in, a verdict and a letter out.
Usage: python run_folder.py make DEMO   |   python run_folder.py DEMO"""
import sys,os,glob,json,time,numpy as np,cv2
import make_pack as mp
from intake import check,read;from scan import read as scan;from ask import missing,letter;from engine2 import A0,INPUTS
SCAN={'para-aminophenol':0,'salicylic acid':1,'isobutylbenzene':2,'acetic anhydride':3,'para-nitrochlorobenzene':4}
def make(d):
    import scan_test as st;from PIL import Image,ImageDraw,ImageFont
    os.makedirs(d,exist_ok=True);P=mp.pack()
    for n,t in enumerate(P['received']):
        if n in(4,17): continue                       # one bill only on paper, one forgotten
        open(f'{d}/buy_{n:02d}.jwt','w').write(t)
    for n,t in enumerate(P['issued']): open(f'{d}/sell_{n:02d}.jwt','w').write(t)
    kg=round(float((A0[:,[0,1]]/.9@np.array([20,12]))[0]*1500),2);rate=320;amt=round(kg*rate,2);im=Image.new('L',(1240,700),255);D=ImageDraw.Draw(im);F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
    for xy,t,s in[((60,40),'TEST SUPPLIER CHEMICALS',34),((60,95),'Tax Invoice (synthetic sample)',22),((60,150),'Invoice No: TS/104     Date: 15/11/2026',22),((60,300),'#  Description                  HSN           Qty          Unit       Rate          Amount',22),((60,360),f'1  Para Aminophenol     29222933     {st.indian(kg)}     KGS     {rate:.2f}     {st.indian(amt)}',22)]: D.text(xy,t,font=F(s),fill=0)
    g=np.array(im);g=cv2.warpAffine(g,cv2.getRotationMatrix2D((620,350),1.2,1),(1240,700),borderValue=255);g=np.clip(cv2.GaussianBlur(g,(0,0),.6)*.9+np.random.default_rng(1).normal(0,6,g.shape),0,255).astype(np.uint8);cv2.imwrite(f'{d}/photo_1.png',g)
    json.dump({k:P[k] for k in('gstin','months','fg0','rm0','price','yield')}|dict(key=mp.PUB),open(f'{d}/exporter.json','w'))
def run(d):
    t0=time.time();E=json.load(open(f'{d}/exporter.json'));rd=lambda p:[open(f).read() for f in sorted(glob.glob(f'{d}/{p}'))];P=dict(E,received=rd('buy_*.jwt'),issued=rd('sell_*.jwt'),complete=True,unsigned=[]);person=[]
    for f in sorted(glob.glob(f'{d}/*.png')):
        r=scan(cv2.imread(f))
        if r['status']=='read' and r['material'] in SCAN and r['month'] in E['months']: P['unsigned'].append(dict(input=SCAN[r['material']],month=r['month'],kg=r['kg']))
        else: person.append(os.path.basename(f))
    r=check(P,E['key']);raw,b,_,_=read(P['received'],E['key'],E['gstin'],E['months'],'buy');_,s,_,_=read(P['issued'],E['key'],E['gstin'],E['months'],'sell');av=raw.copy()
    for u in P['unsigned']: av[u['input'],E['months'].index(u['month'])]+=u['kg']
    m=missing(s,av,np.array(E['fg0']),np.array(E['rm0']),A0/min(E['yield']*1.02,1),b)
    out=dict(files=len(os.listdir(d))-1,verdict=r['verdict'],signed_share=round(r['confirmed_share'],3),photos_read=[(INPUTS[u['input']],u['month'],u['kg']) for u in P['unsigned']],needs_person=person,unsupported=round(r['unsupported']),seconds=round(time.time()-t0,2));return out,letter(m,E['months'])
if __name__=='__main__':
    if sys.argv[1]=='make': make(sys.argv[2])
    else: o,l=run(sys.argv[1]);print(json.dumps(o,indent=1));print(l)
