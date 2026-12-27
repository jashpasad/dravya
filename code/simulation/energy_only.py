"""Cost of widening the electricity trigger so it would not have fired on the real 2009-10 accounts."""
import sys,json,numpy as np
src=open('sim2.py').read().split('t0=time.time()')[0]
exec(src)
def en(f):
    c=f['claim'];q=(KWH[:,None]*np.maximum(c-f['bought'],0)).sum(0);return 1-(f['kwh'][H:].sum()/max(q[H:].sum(),1))/(f['kwh'][:H].sum()/max(q[:H].sum(),1))
F=[firm() for _ in range(8000)];o={}
for tau in(.25,.30):
    o[tau]=dict(honest=float(np.mean([en(f)>tau for f in F])),**{str(d):float(np.mean([en(attack(f,'forged',d,1.))>tau for f in F[:4000]])) for d in(.2,.4,.6,.8)})
print(o);json.dump(o,open('energy_trigger.json','w'))
