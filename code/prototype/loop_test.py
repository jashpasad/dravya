"""Closed loop: an honest exporter forgets some bills. Does the letter name the right material and month, and does sending them settle the case?"""
import numpy as np,json,random
import make_pack as mp
from intake import check,read,KG
from ask import missing,letter
from engine2 import A0
rng=random.Random(5);nr=np.random.default_rng(5);N=300;R=dict(n=0,flagged=0,first_reply_impossible=0,would_be_without_rule=0,right_material=0,no_extra=0,month_hit=0,settled=0);ex=None
def rows(P):
    raw,b,_,_=read(P['received'],mp.PUB,P['gstin'],P['months'],'buy');_,s,_,_=read(P['issued'],mp.PUB,P['gstin'],P['months'],'sell');return raw,b,s
for k in range(N):
    g=1+nr.uniform(-.1,.6);h=1+nr.uniform(-.1,.6);S=((20,)*3+tuple(20*g*nr.uniform(.95,1.05,3)),(12,)*3+tuple(12*h*nr.uniform(.95,1.05,3)))
    P=mp.pack(sales=S,buyscale=(1,1,1,1.65,1.65,1.65));full=list(P['received']);mats=[0,1,3];c=rng.sample(range(3),rng.choice([1,1,2]));mo={m:rng.sample(range(1,6),rng.choice([1,2])) for m in c}
    P['received']=[t for j,t in enumerate(full) if not(j//6 in mo and j%6 in mo[j//6])];r=check(P,mp.PUB);R['n']+=1
    if r['verdict']=='Physically supported': continue
    R['flagged']+=1;R['first_reply_impossible']+=r['verdict']=='Physically impossible';R['would_be_without_rule']+=r['impossible_if_list_complete']
    raw,b,s=rows(P);y=A0/.918;m=missing(s,raw,np.array(P['fg0']),np.array(P['rm0']),y,b);got={x['i'] for x in m};want={mats[q] for q in c}
    R['right_material']+=bool(got) and got<=want;R['no_extra']+=not(got-want);R['month_hit']+=bool(m) and all(set(x['months'][:3])&set(mo[mats.index(x['i'])]) for x in m if x['i'] in want)
    P2=dict(P,received=[t for j,t in enumerate(full) if not(j//6 in mo and j%6 in mo[j//6]) or mats[j//6] in got]);R['settled']+=check(P2,mp.PUB)['verdict']=='Physically supported'
    if ex is None and len(m)==1: ex=letter(m,P['months'])
print(R);print(ex);json.dump(dict(R,example=ex),open('loop.json','w'),indent=1,default=int)
