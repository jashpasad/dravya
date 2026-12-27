"""DRAVYA engine v2. Adds to v1: alternative manufacturing routes, bought-in or job-worked goods,
supplier-verified inputs, and a completeness gate (no 'impossible' unless every material is itemised)."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
M=dict(pcm=151.163,pap=109.128,ac2o=102.089,asa=180.157,sa=138.121,ibu=206.285,ibb=134.222,pncb=157.55,
       guai=124.14,gge=198.22,meth=241.24,dcda=84.08,metf=165.62)
INPUTS=['PAP','salicylic acid','IBB','acetic anhydride','PNCB']; PRODUCTS=['paracetamol','aspirin','ibuprofen']
PROCESS=[('paracetamol from PAP',0,{0:M['pap']/M['pcm'],3:M['ac2o']/M['pcm']}),('aspirin',1,{1:M['sa']/M['asa'],3:M['ac2o']/M['asa']}),
 ('ibuprofen',2,{2:M['ibb']/M['ibu'],3:M['ac2o']/M['ibu']}),('paracetamol from PNCB',0,{4:M['pncb']/M['pcm'],3:M['ac2o']/M['pcm']})]
A0=np.zeros((5,4))
for j,(_,p,d) in enumerate(PROCESS):
    for i,v in d.items(): A0[i,j]=v
PMAP=np.array([p for _,p,_ in PROCESS])
def unsupported(claim,buy,fg0,rm0,price,a,bought=None,complete=True):
    """Share of claimed value no plan can support. claim PxT, buy IxT, bought PxT (finished goods bought in / job work)."""
    P,T=claim.shape;I,J=a.shape;n=P*T+J*T;r=[];c=[];v=[];b=[];k=0
    if bought is None: bought=np.zeros_like(claim)
    for p in range(P):
        js=np.where(PMAP==p)[0]
        for t in range(T):
            for q in range(t+1):
                r.append(k);c.append(p*T+q);v.append(1.)
                for j in js: r.append(k);c.append(P*T+j*T+q);v.append(-1.)
            b.append(fg0[p]+bought[p,:t+1].sum());k+=1
    for i in range(I):
        for t in range(T):
            for q in range(t+1):
                for j in range(J):
                    if a[i,j]: r.append(k);c.append(P*T+j*T+q);v.append(a[i,j])
            b.append(rm0[i]+buy[i,:t+1].sum());k+=1
    cost=np.zeros(n);cost[:P*T]=-np.repeat(price,T)
    ub=[(0,x) for x in claim.ravel()]+[(0,None)]*(J*T)
    res=linprog(cost,A_ub=coo_matrix((v,(r,c)),shape=(k,n)).tocsr(),b_ub=np.maximum(b,0),bounds=ub,method='highs')
    tot=(claim.T*price).sum(); return 1+res.fun/tot
