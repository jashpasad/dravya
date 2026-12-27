"""DRAVYA feasibility engine.
Question answered: what is the largest value of the claimed sales that this plant could physically have made?
LP (all constraints '<=' with non-negative right-hand sides, so the origin is always feasible):
  max  sum price_p * s_pt
  s_pt <= claim_pt                                            (cannot support more than is claimed)
  sum_{k<=t} s_pk - sum_{k<=t} x_pk <= FG0_p                  (cannot ship what was not made or in stock)
  sum_{k<=t} sum_p a_ip x_pk <= RM0_i + sum_{k<=t} buy_ik     (cannot consume what was not bought or in stock)
  sum_p e_p x_pt <= kWh_t - base                              (optional, corroborative only)
The dual vector y is a certificate: y>=0, A'y>=c and b'y = optimum prove the ceiling without re-running a solver.
"""
import numpy as np
from scipy.optimize import linprog
MW=dict(pcm=151.163,pap=109.128,ac2o=102.089,asa=180.157,sa=138.121,ibu=206.285,ibb=134.222)
PRODUCTS=['Paracetamol','Aspirin','Ibuprofen']
INPUTS=['Para-aminophenol','Salicylic acid','Isobutylbenzene','Acetic anhydride']
# kg input per kg product at 100% yield (1:1 molar in every case)
STOICH=np.array([[MW['pap']/MW['pcm'],0,0],[0,MW['sa']/MW['asa'],0],[0,0,MW['ibb']/MW['ibu']],
                 [MW['ac2o']/MW['pcm'],MW['ac2o']/MW['asa'],MW['ac2o']/MW['ibu']]])
def build(claim,buy,fg0,rm0,price,a,kwh=None,e=None,base=0.):
    P,T=claim.shape; I=buy.shape[0]; n=2*P*T
    s=lambda p,t:p*T+t; x=lambda p,t:P*T+p*T+t
    A=[];b=[];tag=[]
    for p in range(P):
        for t in range(T):
            r=np.zeros(n); r[s(p,t)]=1; A.append(r); b.append(claim[p,t]); tag.append(('claim',p,t))
    for p in range(P):
        for t in range(T):
            r=np.zeros(n)
            for k in range(t+1): r[s(p,k)]=1; r[x(p,k)]=-1
            A.append(r); b.append(fg0[p]); tag.append(('stock',p,t))
    for i in range(I):
        for t in range(T):
            r=np.zeros(n)
            for k in range(t+1):
                for p in range(P): r[x(p,k)]=a[i,p]
            A.append(r); b.append(rm0[i]+buy[i,:t+1].sum()); tag.append(('input',i,t))
    if kwh is not None:
        for t in range(T):
            r=np.zeros(n)
            for p in range(P): r[x(p,t)]=e[p]
            A.append(r); b.append(max(kwh[t]-base,0)); tag.append(('energy',0,t))
    c=np.zeros(n)
    for p in range(P): c[p*T:(p+1)*T]=price[p]
    return np.array(A),np.array(b),c,tag
def solve(*args,**kw):
    A,b,c,tag=build(*args,**kw)
    r=linprog(-c,A_ub=A,b_ub=b,bounds=(0,None),method='highs')
    y=-r.ineqlin.marginals; P,T=args[0].shape
    sup=r.x[:P*T].reshape(P,T); val=-r.fun; claimed=(args[0].T*args[4]).sum()
    return dict(supported=sup,value=val,claimed=claimed,unsupported=1-val/claimed if claimed else 0,y=y,A=A,b=b,c=c,tag=tag)
def verify(res,tol=1e-6):
    "Independent check of the certificate, no solver."
    y=np.maximum(res['y'],0); return (res['A'].T@y>=res['c']-tol).all() and abs(res['b']@y-res['value'])<=1e-6*max(1,res['value'])
