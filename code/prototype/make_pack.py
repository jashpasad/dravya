"""Synthetic packs signed with a throwaway test key. All companies and tax numbers are invented."""
import json,hashlib,jwt,copy,numpy as np
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization as s
K=rsa.generate_private_key(public_exponent=65537,key_size=2048);PUB=K.public_key().public_bytes(s.Encoding.PEM,s.PublicFormat.SubjectPublicKeyInfo).decode()
PEM=K.private_bytes(s.Encoding.PEM,s.PrivateFormat.PKCS8,s.NoEncryption())
ME='00TESTEXPORTER0';MON=[f'2026-{m:02d}' for m in range(7,13)]
IN={0:('Para Aminophenol','29222900','KGS',1),1:('Salicylic Acid','29182100','QTL',100),3:('Acetic Anhydride','29152400','MTS',1000)}
OUT={0:('Paracetamol BP','29242900','KGS',1),1:('Acetylsalicylic Acid BP','29182200','KGS',1)}
def inv(seller,buyer,no,mon,it,kg,rate):
    d,h,u,f=it;q=round(kg/f,3)
    b=dict(Version='1.1',Irn=hashlib.sha256((seller+no+mon).encode()).hexdigest(),DocDtls=dict(Typ='INV',No=no,Dt=f'15/{mon[5:]}/{mon[:4]}'),SellerDtls=dict(Gstin=seller),BuyerDtls=dict(Gstin=buyer),
      ItemList=[dict(SlNo='1',PrdDesc=d,HsnCd=h,Qty=q,Unit=u,UnitPrice=rate*f,TotAmt=round(q*rate*f,2))])
    return jwt.encode(dict(iss='DRAVYA TEST KEY',data=json.dumps(b)),PEM,algorithm='RS256')
def pack(sales=((20,)*3+(30,)*3,(12,)*3+(18,)*3),buyscale=(1,1,1,1.5,1.5,1.5)):
    from engine2 import A0
    use=A0[:,[0,1]]/.9@np.array([20,12])
    r=[inv(f'00SUPPLIER000{i}0',ME,f'S{i}-{t}',MON[t],IN[i],use[i]*1000*buyscale[t],{0:320,1:110,3:75}[i]) for i in IN for t in range(6)]
    o=[inv(ME,'OVERSEASBUYER',f'E{p}-{t}',MON[t],OUT[p],sales[p][t]*1000,{0:360,1:395}[p]) for p in OUT for t in range(6)]
    return dict(gstin=ME,months=MON,received=r,issued=o,fg0=[4000,2400,0],rm0=list(use*250),price=[4.2,4.6,11.0],complete=True,**{'yield':.9})
