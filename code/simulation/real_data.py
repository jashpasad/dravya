"""Checks on Granules India's published, audited quantities (annual reports FY2006-07, 2007-08, 2009-10, 2010-11)."""
import json
from engine2 import M
K=dict(PAP=M['pcm']/M['pap'],Ac2O=M['pcm']/M['ac2o'],guai=M['meth']/M['guai'],dcda=M['metf']/M['dcda'])
D={'2005-06':dict(api=5111.06,PAP=3060.00,Ac2O=3211.35,guai=391.60,dcda=None,pcm_bought=728.54,kwh=6310483+345232.7,cap=13755.10),
'2006-07':dict(api=5965.67,PAP=3423.23,Ac2O=3855.76,guai=447.04,dcda=None,pcm_bought=419.65,kwh=9677163+589626,cap=13351),
'2007-08':dict(api=7116.44,PAP=3825.45,Ac2O=4184.80,guai=440.04,dcda=393.27,pcm_bought=999.56,kwh=10722128+515886,cap=9751),
'2008-09 (9 months)':dict(api=6486.29,PAP=4039.80,Ac2O=4237.14,guai=370.00,dcda=230.51,pcm_bought=993.44,kwh=10376693+772903,cap=9751*.75),
'2009-10':dict(api=10307.58,PAP=6824.35,Ac2O=6883.10,guai=433.60,dcda=488.26,pcm_bought=1612.08,kwh=11060322+1806195,cap=9751),
'2010-11':dict(api=9934.58,PAP=6659.60,Ac2O=6525.69,guai=394.80,dcda=661.38,pcm_bought=399.40,kwh=12624084+1674843,cap=10400)}
import numpy as np
out={}
for y,d in D.items():
    pcm=min(d['PAP']*K['PAP'],d['Ac2O']*K['Ac2O']); ceil=pcm+d['guai']*K['guai']+(d['dcda'] or 0)*K['dcda']
    norm=pcm*0.9025+d['guai']*K['guai']*.9+(d['dcda'] or 0)*K['dcda']*.9
    out[y]=dict(production=d['api'],ceiling=round(ceil,1),ratio=round(d['api']/ceil,4),with_bought=round(d['api']/(ceil+d['pcm_bought']),4),headroom=round(ceil/d['api']-1,4),
      norm_ratio=round(d['api']/norm,4),ac2o_excess=round(d['Ac2O']/(d['PAP']*M['ac2o']/M['pap']),3),kwh_t=round(d['kwh']/d['api']),util=round(d['api']/d['cap'],3),dcda=d['dcda'] is not None)
    print(y,out[y])
k=np.array([o['kwh_t'] for o in out.values()]); out['kwh_cv']=float(k.std(ddof=1)/k.mean()); lr=np.diff(np.log(k)); out['kwh_steps']=[float(x) for x in lr]
print('kWh/t',k,'CV',out['kwh_cv'],lr); json.dump(out,open('real.json','w'),indent=1)
