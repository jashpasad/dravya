"""Reads a photographed or scanned purchase bill. OCR plus rules, no language model. A number is accepted only when
quantity x rate equals the printed amount, both show their decimals, and the bill is at most 100 tonnes; everything else goes to a person."""
import re,cv2,numpy as np,pytesseract
from recipes import match,KEY
UN=dict(KGS=1,KG=1,MTS=1000,MT=1000,QTL=100)
def prep(im):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY) if im.ndim==3 else im
    if g.shape[1]<1700: g=cv2.resize(g,None,fx=1700/g.shape[1],fy=1700/g.shape[1],interpolation=cv2.INTER_CUBIC)
    bg=cv2.medianBlur(cv2.dilate(g,np.ones((25,25),np.uint8)),51);g=cv2.normalize(255-cv2.absdiff(g,bg),None,0,255,cv2.NORM_MINMAX)
    e=cv2.Canny(g,60,180);l=cv2.HoughLinesP(e,1,np.pi/1800,200,minLineLength=g.shape[1]//3,maxLineGap=20)
    if l is not None:
        a=[np.degrees(np.arctan2(y2-y1,x2-x1)) for x1,y1,x2,y2 in l.reshape(-1,4)];a=[x for x in a if abs(x)<8]
        if a and abs(np.median(a))>.15: h,w=g.shape;g=cv2.warpAffine(g,cv2.getRotationMatrix2D((w/2,h/2),float(np.median(a)),1),(w,h),borderValue=255)
    return cv2.GaussianBlur(g,(3,3),0)
num=lambda s:float(s.replace(',',''))
def read(im):
    g=prep(im);best=None
    for psm in (6,4,11):
        t=pytesseract.image_to_string(g,config=f'--psm {psm} -c preserve_interword_spaces=1');out=dict(status='needs a person',why='quantity row not found',text=t)
        d=re.search(r'(?<!\d)([0-3]?\d)[/\-.]([01]?\d)[/\-.](20\d\d)',t);out['month']=f'{d[3]}-{int(d[2]):02d}' if d and 1<=int(d[2])<=12 else None
        for ln in t.splitlines():
            u=re.search(r'([\d,]+(?:\.\d+)?)\s*[|\]\[]?\s*(KGS?|MTS?|QTL)\b\.?(.*)$',ln,re.I)
            if not u: continue
            nums=[num(x) for x in re.findall(r'\d[\d,]*(?:\.\d+)?',u[3]) if re.search(r'\d',x)];desc=re.sub(r'^\W*\d{0,2}[\s|.\])]+','',ln[:u.start()]);h=re.search(r'\b(\d{8}|\d{6}|\d{4})\b\s*\W*$',desc);desc=desc[:h.start()] if h else desc
            nm,sure=match(re.sub(r'[|\[\]_]',' ',desc));q=num(u[1])
            dec=bool(re.search(r'\.\d\d\b(?!.*\d\.\d)',u[3])) and '.' in u[1];ok=dec and q*UN[u[2].upper()]<=100000 and len(nums)>=2 and nums[-1]>0 and abs(q*nums[-2]-nums[-1])<=max(1,nums[-1]*1e-4)
            r=dict(out,material=nm,kg=q*UN[u[2].upper()],desc=desc.strip())
            if ok and nm and sure and r['month']: return dict(r,status='read',why='')
            r['why']='quantity x rate does not equal amount' if not ok else 'material name not certain' if not (nm and sure) else 'date not read';best=best or r
        best=best or None
    return best or out
