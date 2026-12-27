import json,math
R=[json.load(open(f'sim2_{i}.json')) for i in range(1,6)]
def w(p,n,z=1.96):
    c=(p+z*z/2/n)/(1+z*z/n);h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return round(max(0,c-h),4),round(min(1,c+h),4)
O={}
for k,v in R[0].items():
    if isinstance(v,dict):
        ns=[r['n_surge'] if k=='surge' else 1500 if k=='honest' else 500 for r in R];n=sum(ns)
        O[k]={m:(round(sum(r[k][m]*x for r,x in zip(R,ns))/n,4),)+w(sum(r[k][m]*x for r,x in zip(R,ns))/n,n) for m in v};O[k]['n']=n
O['hard_false']=[sum(r['hard_false_total'] for r in R),15000]
nc=sum(r['n_complex'] for r in R);O['v1_complex']=[sum(r['v1_false_impossible_complex']*r['n_complex'] for r in R)/nc,nc];O['v1_all']=sum(r['v1_false_impossible_all'] for r in R)/5
fp=O['honest']['v2'][0]
O['precision']={f'{p}':{a:round(p*O[a]['v2'][0]/(p*O[a]['v2'][0]+(1-p)*max(fp,1e-9)),3) for a in('phantom_20','phantom_40','forged_q0_20')} for p in(.002,.005,.01,.03)}
json.dump(O,open('results2.json','w'),indent=1)
for k,v in O.items(): print(k,{a:b for a,b in v.items()} if isinstance(v,dict) else v)
