import copy,json,time,base64,random,numpy as np,jwt
import make_pack as mp;from intake import *
random.seed(1);P=mp.pack();_p=mp.pack
def _q(**k):
    x=_p(**k);x['list_confirmed']=True;return x
mp.pack=_q;P=mp.pack();key=mp.PUB;R={}
def show(n,p):
    r=check(p,key);R[n]=dict(verdict=r['verdict'],new_supplier=r['new_supplier'],refused=sorted({x[1] for x in r['refused']}),invoiced=round(r['invoiced']),unsupported=round(r['unsupported']),confirmed=round(r['confirmed_share'],3));print(n,R[n])
show('honest surge',P)
def alt(tok,f):
    h,b,s=tok.split('.');d=json.loads(base64.urlsafe_b64decode(b+'=='));v=json.loads(d['data']);f(v);d['data']=json.dumps(v);return '.'.join([h,base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('='),s])
low=dict(buyscale=(1,)*6)
q=mp.pack(**low);show('phantom sales, bills genuine',q)
q=mp.pack(**low)
for i in range(18):
    if i%6>=3: q['received'][i]=alt(q['received'][i],lambda v:v['ItemList'][0].update(Qty=v['ItemList'][0]['Qty']*1.5))
show('purchase bills altered after signing',q)
q=copy.deepcopy(P);q['received'][4]=alt(q['received'][4],lambda v:v['ItemList'][0].update(Qty=1));show('honest exporter, one damaged file',q)
q=mp.pack(**low);q['received']+=q['received'];show('every bill submitted twice',q)
q=mp.pack(**low);q['unsigned']=[dict(input=i,month=mp.MON[t],kg=20000) for i in(0,1,3) for t in(3,4,5)];show('gap filled with unsigned paper bills',q)
q=copy.deepcopy(P);q['received'].append(mp.inv('00SUPPLIER00000','00ANOTHERFIRM00','X1',mp.MON[4],mp.IN[0],9000,320));show("another company's bill slipped in",q)
q=copy.deepcopy(P);q['received'].append(mp.inv('00SUPPLIER00090',mp.ME,'X2',mp.MON[4],('Activated Carbon','38021000','KGS',1),500,90));show('an item with no recipe',q)
q=mp.pack(**low);q['received']+= [mp.inv('00SHELLTRADER00',mp.ME,f'Z{i}{t}',mp.MON[t],mp.IN[i],20000,300) for i in(0,1,3) for t in(3,4,5)];show('colluding supplier issues real signed bills',q)
# tampering: 5,000 random one-field edits, plus wrong key and alg none
F=[lambda v:v['ItemList'][0].update(Qty=v['ItemList'][0]['Qty']+random.choice([.001,1,500])),lambda v:v['BuyerDtls'].update(Gstin='0'*15),lambda v:v['DocDtls'].update(Dt='16/08/2026'),lambda v:v['ItemList'][0].update(PrdDesc='Para Aminophenol '),lambda v:v['ItemList'][0].update(Unit='TON')]
ok=0;N=5000
for _ in range(N):
    t=alt(random.choice(P['received']),random.choice(F))
    try: jwt.decode(t,key,algorithms=['RS256'],options=dict(verify_iat=False));ok+=1
    except Exception: pass
R['tampered']=dict(tried=N,accepted=ok)
n0=jwt.encode(jwt.decode(P['received'][0],options=dict(verify_signature=False)),None,algorithm='none');K2=mp.rsa.generate_private_key(public_exponent=65537,key_size=2048);n1=jwt.encode(jwt.decode(P['received'][0],options=dict(verify_signature=False)),K2,algorithm='RS256')
R['unsigned_or_other_key_refused']=[len(read([x],key,mp.ME,mp.MON,'buy')[2])==1 for x in(n0,n1)]
t0=time.time();[jwt.decode(t,key,algorithms=['RS256'],options=dict(verify_iat=False)) for _ in range(200) for t in P['received']];R['bills_per_second']=round(3600/(time.time()-t0))
t0=time.time();check(P,key);R['pack_seconds']=round(time.time()-t0,3)
R['yearly']=[yearly_screen(150e3,{0:120e3,3:115e3}),yearly_screen(180e3,{0:120e3,3:125e3})]
print(R['yearly'])
print({k:R[k] for k in('tampered','unsigned_or_other_key_refused','bills_per_second','pack_seconds')});json.dump(R,open('intake_results.json','w'),indent=1)
def slim(p): return {k:p[k] for k in('gstin','months','received','issued','fg0','rm0','price','yield')}
json.dump(dict(pub=key,honest=slim(P),low=slim(mp.pack(**low)),shell=slim(q)),open('packs.json','w'))
