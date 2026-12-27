"""Reads an exporter's file pack: signed e-invoices in, kilograms and a verdict out. No AI is used.
Follows the public e-invoice layout (ItemList: PrdDesc, HsnCd, Qty, Unit) and RS256 signing.
Signature check tested on genuine bills from the government's test system (genuine.py). A live bill from a real
business has not been tried. 'key' may be one key or a dict of keys by kid, because portals differ and keys expire.
No one is told 'impossible' until they have been asked once and confirmed the list is complete (list_confirmed)."""
import json,jwt,numpy as np
from engine2 import A0,unsupported
KG=dict(KGS=1,MTS=1000,QTL=100,GMS=.001,TON=1000)
# (6-digit tariff heading, words that must all appear in the description) -> (kind, index)
ITEMS=[('292229',('aminophenol',),('in',0)),('291821',('salicylic',),('in',1)),('291524',('acetic','anhydride'),('in',3)),
       ('290490',('nitrochlorobenzene',),('in',4)),('292429',('paracetamol',),('out',0)),('291822',('acetylsalicylic',),('out',1))]
def match(it):
    d=it['PrdDesc'].lower()
    for h,w,k in ITEMS:
        if str(it['HsnCd']).startswith(h) and all(x in d for x in w): return k
def read(tokens,key,me,months,side,cancelled=()):
    """side 'buy': I must be the buyer. side 'sell': I must be the seller. Returns kg arrays and a log of what was refused."""
    T=len(months);raw=np.zeros((5,T));new=np.zeros((5,T));first={};fin=np.zeros((3,T));log=[];lines=[];seen=set();used=0
    for n,t in enumerate(tokens):
        try: inv=json.loads(jwt.decode(t,key[jwt.get_unverified_header(t).get('kid')] if isinstance(key,dict) else key,algorithms=['RS256'],options=dict(verify_iat=False,verify_exp=False))['data'])
        except Exception as e: log.append((n,'signature does not match'));continue
        if inv['Irn'] in seen: log.append((n,'same bill counted twice'));continue
        seen.add(inv['Irn'])
        if inv['Irn'] in cancelled: log.append((n,'bill was cancelled'));continue
        if inv['BuyerDtls' if side=='buy' else 'SellerDtls']['Gstin']!=me: log.append((n,'bill belongs to another company'));continue
        d,m,y=inv['DocDtls']['Dt'].split('/')
        if f'{y}-{m}' not in months: log.append((n,'outside the period'));continue
        q=months.index(f'{y}-{m}');sup=inv['SellerDtls']['Gstin'];first[sup]=min(q,first.get(sup,q));lines.append((inv,q,sup)) if side=='buy' else None;sg=-1 if inv['DocDtls']['Typ']=='CRN' else 1
        for it in inv['ItemList']:
            k=match(it)
            if k is None or it['Unit'].upper() not in KG: log.append((n,'item or unit not recognised: '+it['PrdDesc']));continue
            (raw if k[0]=='in' else fin)[k[1],q]+=sg*it['Qty']*KG[it['Unit'].upper()];used+=1
    for inv,q,sup in lines:                       # supplies from firms never seen in the first half of the period
        for it in inv['ItemList']:
            k=match(it)
            if first[sup]>=T//2 and k and k[0]=='in' and it['Unit'].upper() in KG: new[k[1],q]+=(-1 if inv['DocDtls']['Typ']=='CRN' else 1)*it['Qty']*KG[it['Unit'].upper()]
    return raw,fin,log,new
def check(pack,key):
    m=pack['months'];raw,bought,l1,new=read(pack['received'],key,pack['gstin'],m,'buy',pack.get('cancelled',()))
    _,sold,l2,_=read(pack['issued'],key,pack['gstin'],m,'sell',pack.get('cancelled',()))
    un=np.zeros((5,len(m)))
    for u in pack.get('unsigned',[]): un[u['input'],m.index(u['month'])]+=u['kg']   # typed in from paper: never counted as confirmed
    fg,rm,pr=(np.array(pack[k],float) for k in('fg0','rm0','price'))
    y=A0/min(pack['yield']*1.02,1)
    hard=unsupported(sold,raw+un,fg*1.1,rm*1.1,pr,A0,bought);allp=unsupported(sold,raw+un,fg,rm,pr,y,bought);conf=unsupported(sold,raw,fg,rm,pr,y,bought);old=unsupported(sold,raw-new,fg,rm,pr,y,bought)
    refused=[x for x in l1+l2 if 'recognised' not in x[1]];unread=[x for x in l1+l2 if 'recognised' in x[1]]
    broken=any('signature' in x[1] for x in refused)   # a damaged file must never condemn anyone
    v='Physically impossible' if hard>.005 and not unread and pack.get('list_confirmed') and not broken else 'Ask before financing' if max(allp,conf,old)>.005 or bought.sum()>0 or unread or refused else 'Physically supported'
    return dict(verdict=v,impossible_if_list_complete=bool(hard>.005 and not unread and not broken),new_supplier=bool(old>.005 and conf<=.005),refused=refused,unread=unread,invoiced=float((sold.T*pr).sum()),unsupported=float(max(hard if v.startswith('Physically i') else max(allp,conf),0)*(sold.T*pr).sum()),confirmed_share=float(raw.sum()/max((raw+un).sum(),1)),raw=raw,sold=sold)
def yearly_screen(made_kg,consumed_kg,route=0):
    """First look from the tax audit's quantity page, one product: reported output against the ceiling from material consumed."""
    c=min(kg/A0[i,route] for i,kg in consumed_kg.items());return dict(ceiling_kg=c,yield_=made_kg/c,verdict='Physically impossible' if made_kg>1.005*c else 'Possible')
