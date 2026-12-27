import numpy as np,json,time,sys
from engine2 import *
from sklearn.ensemble import IsolationForest
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 7);T=12;W=3;H=9
PRICE=np.array([4.2,4.6,11.]);KWH=np.array([1.6,1.3,3.2]);ENOISE=.15
def firm(plain=False):
    m=np.zeros(3,bool)
    while not m.any(): m=rng.random(3)<.6
    sc=np.exp(rng.normal(10,.6,3))*m
    sales=np.outer(sc,(1+.12*np.sin(2*np.pi*(np.arange(T)/12+rng.random())))*(1+rng.normal(.01,.01))**np.arange(T))*np.exp(rng.normal(0,.12,(3,T)))
    surge=rng.random()<.2
    if surge: sales[:,H:]*=1+rng.uniform(.3,1)
    pncb=(not plain) and m[0] and rng.random()<.25
    trade=(not plain) and rng.random()<.30
    bought=np.zeros((3,T))
    if trade:
        p=rng.choice(np.where(m)[0]);bought[p]=sales[p]*rng.uniform(.1,.4)*np.exp(rng.normal(0,.1,T))
    fg0=sc*rng.uniform(.1,.5,3);st=fg0.copy();made=np.zeros((3,T))
    for t in range(T): made[:,t]=np.maximum(sales[:,t]-bought[:,t]+sc*.3-st,0);st+=made[:,t]+bought[:,t]-sales[:,t];fgH=st.copy() if t==H-1 else (fgH if t>=H else None)
    x=np.zeros((4,T));x[[0,1,2]]=made
    if pncb: x[3]=made[0];x[0]=0
    y=np.clip(rng.uniform(.84,.96,4)[:,None]*np.exp(rng.normal(0,.012,(4,T))),0,.99)
    use=A0@(x/y);rm0=use.mean(1)*rng.uniform(.2,.8,5);rs=rm0.copy();buy=np.zeros((5,T))
    for t in range(T):
        need=np.maximum(use[:,t]+use.mean(1)*rng.uniform(.1,.7,5)-rs,0);buy[:,t]=need;rs+=need-use[:,t]
        if t==H-1: rmH=rs.copy()
    e=KWH*np.exp(rng.normal(0,.2,3));kwh=(e[:,None]*made).sum(0)*np.exp(rng.normal(0,ENOISE,T))+(e*sc).sum()*rng.uniform(.1,.3)
    v=rng.uniform(.8,1);ver=lambda q:q*np.clip(v+rng.normal(0,.03,q.shape),0,1)
    z=lambda q,s:q*np.exp(rng.normal(0,s,q.shape))
    return dict(claim=z(sales,.003),buy=z(buy,.003),bought=z(bought,.003),bver=ver(buy),gver=ver(bought),fg0=z(fg0,.05),rm0=z(rm0,.05),fgH=z(fgH,.05),rmH=z(rmH,.05),kwh=kwh,price=PRICE*np.exp(rng.normal(0,.08,3)),surge=surge,pncb=bool(pncb),trade=bool(trade))
def attack(f,kind,d,q=0.):
    f={k:(v.copy() if hasattr(v,'copy') else v) for k,v in f.items()};add=f['claim'][:,H:]*d;f['claim'][:,H:]+=add
    if kind=='forged':
        X=np.zeros((4,W));X[:3]=add
        if f['pncb']: X[3]=X[0];X[0]=0
        g=A0@X/.9;f['buy'][:,H:]+=g;f['bver'][:,H:]+=q*g
    if kind=='fakebuy': f['bought'][:,H:]+=add;f['gver'][:,H:]+=q*add
    return f
def v1hard(f): # v1: PAP route only, ignores bought-in goods
    a=A0.copy();a[:,3]=0;a[0,3]=1e6
    return unsupported(f['claim'],f['buy'],f['fg0']*1.1,f['rm0']*1.1,f['price'],a)
def tests(f):
    c=f['claim'];hard=unsupported(c,f['buy'],f['fg0']*1.1,f['rm0']*1.1,f['price'],A0,f['bought'])
    prod=np.maximum(c[:,:H].sum(1)+f['fgH']-f['fg0']-f['bought'][:,:H].sum(1),0);X=np.zeros(4);X[:3]=prod
    if f['pncb']: X[3]=X[0];X[0]=0
    cons=f['buy'][:,:H].sum(1)+f['rm0']-f['rmH'];eta=np.where(cons>1,np.clip(A0@X/np.maximum(cons,1e-9),.6,1),1);ah=A0/eta[:,None]
    own=unsupported(c[:,H:],f['buy'][:,H:],f['fgH'],f['rmH'],f['price'],ah,f['bought'][:,H:])
    tot=f['buy'][:,:H].sum()+f['bought'][:,:H].sum();vh=(f['bver'][:,:H].sum()+f['gver'][:,:H].sum())/tot
    prov=unsupported(c[:,H:],f['bver'][:,H:]/vh,f['fgH'],f['rmH'],f['price'],ah,f['gver'][:,H:]/vh)
    q=(KWH[:,None]*np.maximum(c-f['bought'],0)).sum(0);en=1-(f['kwh'][H:].sum()/max(q[H:].sum(),1))/(f['kwh'][:H].sum()/max(q[:H].sum(),1))
    return hard,own,prov,en
def feats(f):
    c=f['claim'];v=(c.T*f['price']).sum(1);s=f['buy'].sum(0)+f['bought'].sum(0);r=lambda a,b:a[H:].sum()/b[H:].sum()/(a[:H].sum()/b[:H].sum())
    return [v[H:].mean()/v[:H].mean(),v[H:].std()/v[H:].mean(),s[H:].sum()/c[:,H:].sum(),r(s,c.sum(0)),r(f['kwh'],c.sum(0)),r(f['bver'].sum(0)+f['gver'].sum(0),s),np.log(v.mean()),f['price'].mean()]
t0=time.time();N=1500;MM=500
fit=[firm() for _ in range(N)];cal=[firm() for _ in range(N)];te=[firm() for _ in range(N)]
S=np.array([tests(f) for f in cal]);F=np.array([feats(f) for f in cal])
tau=[.005]+[max(np.quantile(S[:,i],1-.005),1e-4) for i in(1,2)]+[np.quantile(S[:,3],1-.003)]
Ff=np.array([feats(f) for f in fit]);iso=IsolationForest(n_estimators=300,random_state=0).fit(Ff);iq=np.quantile(iso.score_samples(F),.01)
from sklearn.ensemble import HistGradientBoostingClassifier
atk=[attack(f,k,d,0.) for f in fit for k,d in [(('phantom','forged')[rng.integers(2)],rng.uniform(.1,.5))]]
sup=HistGradientBoostingClassifier(random_state=0).fit(np.vstack([Ff,[feats(f) for f in atk]]),[0]*N+[1]*N);sq=np.quantile(sup.predict_proba(F)[:,1],.99)
def dec(L):
    s=np.array([tests(f) for f in L]);z=s>np.array(tau);return dict(hard=z[:,0],own=z[:,1],prov=z[:,2],energy=z[:,3],v2=z.any(1),iso=iso.score_samples(G:=np.array([feats(f) for f in L]))<iq,sup=sup.predict_proba(G)[:,1]>sq)
out={'tau':[float(x) for x in tau]};d=dec(te);A=lambda k:np.array([f[k] for f in te])
out['honest']={k:float(v.mean()) for k,v in d.items()};sg=A('surge');out['surge']={k:float(v[sg].mean()) for k,v in d.items()};out['n_surge']=int(sg.sum())
h1=np.array([v1hard(f)>.005 for f in te]);cx=A('pncb')|A('trade')
out['v1_false_impossible_all']=float(h1.mean());out['v1_false_impossible_complex']=float(h1[cx].mean());out['v1_simple']=float(h1[~cx].mean());out['n_complex']=int(cx.sum())
out['hard_false_total']=int((S[:,0]>.005).sum()+d['hard'].sum())
for nm,kd,q in [('phantom','phantom',0),('forged_q0','forged',0),('forged_q50','forged',.5),('forged_q100','forged',1),('fakebuy_q0','fakebuy',0),('fakebuy_q50','fakebuy',.5),('fakebuy_q100','fakebuy',1)]:
    for dl in(.1,.2,.4): out[f'{nm}_{int(dl*100)}']={k:float(v.mean()) for k,v in dec([attack(f,kd,dl,q) for f in te[:MM]]).items()}
out['secs']=time.time()-t0;json.dump(out,open(f'sim2_{sys.argv[1] if len(sys.argv)>1 else 7}.json','w'),indent=1)
for k,v in out.items(): print(k,{a:round(b,3) for a,b in v.items()} if isinstance(v,dict) else v)
