import numpy as np, json, time
from engine import *
from sklearn.ensemble import IsolationForest, GradientBoostingClassifier
rng=np.random.default_rng(20261226); T=12; W=3; H=T-W
PRICE=np.array([4.2,4.6,11.]); KWH=np.array([1.6,1.3,3.2])  # illustrative, synthetic
def firm(surge_p=.2):
    P=3; mask=np.zeros(3,bool)
    while not mask.any(): mask=rng.random(3)<.6
    scale=np.exp(rng.normal(10,.6,3))*mask
    g=1+rng.normal(.01,.01); seas=1+.12*np.sin(2*np.pi*(np.arange(T)/12+rng.random()))
    sales=np.outer(scale,seas*g**np.arange(T))*np.exp(rng.normal(0,.12,(3,T)))
    surge=rng.random()<surge_p
    if surge: sales[:,H:]*=1+rng.uniform(.3,1.0)       # genuine big order
    fg0=scale*rng.uniform(.1,.5,3); made=np.zeros((3,T)); st=fg0.copy()
    for t in range(T):
        target=scale*.3; made[:,t]=np.maximum(sales[:,t]+target-st,0); st+=made[:,t]-sales[:,t]
    yld=rng.uniform(.84,.96,3); ym=np.clip(yld[:,None]*np.exp(rng.normal(0,.012,(3,T))),0,.99)
    use=STOICH@(made/ym)
    rm0=use.mean(1)*rng.uniform(.2,.8,4); buy=np.zeros((4,T)); rs=rm0.copy(); rmH=None; 
    for t in range(T):
        need=np.maximum(use[:,t]+use.mean(1)*rng.uniform(.1,.7,4)-rs,0); buy[:,t]=need; rs+=need-use[:,t]
        if t==H-1: rmH=rs.copy()
    fgH=fg0+made[:,:H].sum(1)-sales[:,:H].sum(1)
    e=KWH*np.exp(rng.normal(0,.2,3)); base=(e*scale).sum()*rng.uniform(.1,.3)
    kwh=(e[:,None]*made).sum(0)*np.exp(rng.normal(0,.04,T))+base
    m=lambda v,s:v*np.exp(rng.normal(0,s,np.shape(v)))   # declared stock is noisy, weighments slightly noisy
    return dict(claim=m(sales,.003),buy=m(buy,.003),fg0=m(fg0,.05),rm0=m(rm0,.05),fgH=m(fgH,.05),rmH=m(rmH,.05),kwh=kwh,surge=surge,price=PRICE*np.exp(rng.normal(0,.08,3)),mask=mask)
def attack(f,kind,d):
    f={k:(v.copy() if hasattr(v,'copy') else v) for k,v in f.items()}
    if kind in('phantom','forged_inputs'):
        add=f['claim'][:,H:]*d; f['claim'][:,H:]+=add
        if kind=='forged_inputs': f['buy'][:,H:]+=STOICH@(add/.90)
    if kind=='price': f['price']=f['price']*(1+d)
    return f
def tests(f):
    a=STOICH; c=f['claim']
    hard=solve(c,f['buy'],f['fg0']*1.10,f['rm0']*1.10,f['price'],a)['unsupported']
    prod=f['claim'][:,:H].sum(1)+f['fgH']-f['fg0']; cons=f['buy'][:,:H].sum(1)+f['rm0']-f['rmH']
    eta=np.clip((a@prod)/np.maximum(cons,1e-9),.6,1.0); eta=np.where(cons>1,eta,1)
    ah=a/np.minimum(eta*1.02,1.0)[:,None]
    own=solve(c[:,H:],f['buy'][:,H:],f['fgH'],f['rmH'],f['price'],ah)['unsupported']
    # energy: shipments-based intensity vs own history (corroborative)
    w=KWH; q=(w[:,None]*c).sum(0); X=np.c_[np.ones(H),q[:H]]; 
    r=f['kwh'][H:].sum()/q[H:].sum(); r0=f['kwh'][:H].sum()/q[:H].sum(); en=1-r/r0
    return hard,own,en
def feats(f):
    c=f['claim']; v=(c.T*f['price']).sum(1); g=v[H:].mean()/v[:H].mean(); b=f['buy'].sum(0)
    return [g,v[H:].std()/v[H:].mean(),b[H:].sum()/c[:,H:].sum(),b[:H].sum()/c[:,:H].sum(),(b[H:].sum()/c[:,H:].sum())/(b[:H].sum()/c[:,:H].sum()),
            f['kwh'][H:].sum()/c[:,H:].sum()/(f['kwh'][:H].sum()/c[:,:H].sum()),np.log(v.mean()),f['price'].mean()]
t0=time.time(); N=1500
cal=[firm() for _ in range(N)]; te=[firm() for _ in range(N)]
Sc=np.array([tests(f) for f in cal]); Fc=np.array([feats(f) for f in cal])
print('hard-test max unsupported, honest calibration:',Sc[:,0].max())
HARD=.005
tau=[HARD,np.quantile(Sc[:,1],.995),np.quantile(Sc[:,2],.995)]
gq=np.quantile(Fc[:,0],.99)
iso=IsolationForest(n_estimators=300,random_state=0).fit(Fc); iq=np.quantile(iso.score_samples(Fc),.01)
# supervised benchmark: given labels no lender has, trained on phantom invoices only
tr=[attack(firm(),'phantom',rng.uniform(.05,.8)) for _ in range(N)]; Ft=np.array([feats(f) for f in tr])
gb=GradientBoostingClassifier(random_state=0).fit(np.r_[Fc,Ft],np.r_[np.zeros(N),np.ones(N)])
cal2=[firm() for _ in range(N)]; bq=np.quantile(gb.predict_proba(np.array([feats(f) for f in cal2]))[:,1],.99)
def dec(fs):
    S=np.array([tests(f) for f in fs]); F=np.array([feats(f) for f in fs])
    h=S[:,0]>tau[0]; o=S[:,1]>tau[1]; e=S[:,2]>tau[2]
    return dict(hard=h,mass=h|o,dravya=h|o|e,growth=F[:,0]>gq,isoforest=iso.score_samples(F)<iq,supervised=gb.predict_proba(F)[:,1]>bq)
out={}
d=dec(te); sg=np.array([f['surge'] for f in te])
out['honest_all']={k:float(v.mean()) for k,v in d.items()}; out['honest_surging']={k:float(v[sg].mean()) for k,v in d.items()}; out['n_surging']=int(sg.sum())
M=600
for kind in('phantom','forged_inputs','price'):
    for dl in((.05,.1,.2,.4,.8) if kind!='price' else (.4,)):
        out[f'{kind}_{int(dl*100)}']={k:float(v.mean()) for k,v in dec([attack(f,kind,dl) for f in te[:M]]).items()}
r=solve(te[0]['claim']*1.4,te[0]['buy'],te[0]['fg0'],te[0]['rm0'],te[0]['price'],STOICH); out['certificate_ok']=bool(verify(r))
out['tau']=[float(x) for x in tau]; out['N']=N;out['M']=M
json.dump(out,open('results.json','w'),indent=1)
for k,v in out.items(): print(k,v)
print(time.time()-t0)
