"""Writes the request for the missing paper, from the solver's result. Plain rules, no language model."""
import numpy as np
from engine2 import A0,INPUTS,PRODUCTS,PMAP
MON='January February March April May June July August September October November December'.split()
NAME={'PAP':'para-aminophenol','IBB':'isobutylbenzene','PNCB':'para-nitrochlorobenzene'}
def lab(m): return f'{MON[int(m[5:])-1]} {m[:4]}'
def missing(sold,avail,fg,rm,a,bought):
    """For each input: the largest cumulative shortage, the month it appears, and the month purchases first look low. Uses the route each product has inputs for."""
    T=sold.shape[1];need=np.zeros((a.shape[0],T))
    for p in range(sold.shape[0]):
        net=np.maximum(np.cumsum(sold[p]-bought[p])-fg[p],0);net=np.maximum.accumulate(net)
        js=[j for j in np.where(PMAP==p)[0]];j=max(js,key=lambda j:sum(avail[i].sum()+rm[i]>0 for i in np.where(a[:,j]>0)[0])-.01*j);need+=np.outer(a[:,j],net)
    out=[]
    for i in range(a.shape[0]):
        g=need[i]-np.cumsum(avail[i])-rm[i]
        if g.max()>max(50,.002*need[i].max()):
            t=int(np.argmax(g));med=np.median(avail[i][avail[i]>0]) if (avail[i]>0).any() else 0;low=[k for k in range(t+1) if avail[i][k]<.4*med] or [int(np.argmax(g>max(50,.002*need[i].max())))]
            out.append(dict(input=INPUTS[i],i=i,kg=float(g.max()),by=t,months=low))
    return out
def letter(m,months,firm='[exporter]'):
    if not m: return ''
    L=[f'Subject: Documents needed to complete your finance request','',f'Dear {firm},','','We are checking your invoices against your raw material records. The records we have do not yet cover all the goods invoiced. This often means a bill was left out.','','Please send:']
    for x in m: L.append(f"- {NAME.get(x['input'],x['input']).capitalize()}: purchase bills for about {np.ceil(x['kg']/100)/10:,.1f} tonnes received by the end of {lab(months[x['by']])}. Please check {' and '.join(lab(months[k]) for k in x['months'][:3])} first.")
    L+=['','For each bill, please send the signed e-invoice file, or the bill of entry if it was imported. If you bought finished goods or had them made elsewhere, send those bills instead.','','We will run the check again when we receive them. This is not a refusal.'];return '\n'.join(L)
