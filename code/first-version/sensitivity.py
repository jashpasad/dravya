import re,json,numpy as np
src=open('simulate.py').read().split("t0=time.time()")[0]
out={}
for noise in(.04,.10,.20):
    ns={}; exec(src.replace("rng.normal(0,.04,T))+base",f"rng.normal(0,{noise},T))+base"),ns)
    f=[ns['firm']() for _ in range(700)]; g=[ns['firm']() for _ in range(400)]
    en=lambda L:np.array([ns['tests'](x)[2] for x in L]); th=np.quantile(en(f),.995)
    out[str(noise)]={d:float((en([ns['attack'](x,'forged_inputs',d) for x in g])>th).mean()) for d in(.2,.4,.8)}
print(json.dumps(out,indent=1)); json.dump(out,open('sensitivity.json','w'))
