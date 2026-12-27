"""Genuine e-invoices signed by India's NIC test system, found in public open-source projects. Two bills give the signer's
public key (gcd of s^e - m); every other bill by that signer is then an independent check. Real use must take the key from the portal."""
import sys,re,os,json,base64,hashlib,gmpy2
from collections import defaultdict
def b(x): return base64.urlsafe_b64decode(x+'='*(-len(x)%4))
root=sys.argv[1];T=defaultdict(dict)
for d,_,fs in os.walk(root):
    if '/.git' in d: continue
    for f in fs:
        p=os.path.join(d,f)
        if os.path.getsize(p)>5e6: continue
        for t in re.findall(r'eyJ[\w-]{15,}\.eyJ[\w-]{100,}\.[\w-]{300,}',open(p,errors='ignore').read()):
            h=json.loads(b(t.split('.')[0]))
            if h['alg']=='RS256' and str(json.loads(b(t.split('.')[1])).get('iss','')).startswith('NIC'): T[h['kid']][t]=p.split(os.sep)[len(root.rstrip('/').split('/'))]
PFX=bytes.fromhex('3031300d060960864801650304020105000420')
def em(t,k): h=hashlib.sha256(t.rsplit('.',1)[0].encode()).digest();return gmpy2.mpz(int.from_bytes(b'\0\1'+b'\xff'*(k-3-len(PFX)-32)+b'\0'+PFX+h,'big'))
out=[];E=65537
for kid,ts in T.items():
    L=sorted(ts,key=len);sig=[gmpy2.mpz(int.from_bytes(b(t.split('.')[2]),'big')) for t in L];k=len(b(L[0].split('.')[2]))
    r=dict(kid=kid[:12],bills=len(L),projects=sorted(set(ts.values())),bits=None,used=2,independent_ok=0,tampered_ok=0)
    if len(L)>=2:
        n=gmpy2.gcd(sig[0]**E-em(L[0],k),sig[1]**E-em(L[1],k))
        for q in gmpy2.next_prime(1),*[p for p in range(3,20000,2) if gmpy2.is_prime(p)]:
            while n%q==0 and n.bit_length()>k*8: n//=q
        r['bits']=n.bit_length();ok=lambda t,s:gmpy2.powmod(s,E,n)==em(t,k)
        r['first_two']=[bool(ok(t,s)) for t,s in zip(L[:2],sig)];r['independent']=len(L)-2;r['independent_ok']=sum(bool(ok(t,s)) for t,s in zip(L[2:],sig[2:]))
        r['tampered_ok']=sum(bool(ok(t[:60]+('A' if t[60]!='A' else 'B')+t[61:],s)) for t,s in zip(L,sig))
        if r['bits']==2048:
            from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers;from cryptography.hazmat.primitives import serialization as S
            pem=RSAPublicNumbers(E,int(n)).public_key().public_bytes(S.Encoding.PEM,S.PublicFormat.SubjectPublicKeyInfo).decode();open(f'nic_test_{kid[:8]}.pem','w').write(pem)
    full=[json.loads(json.loads(b(t.split('.')[1]))['data']) for t in L if 'ItemList' in json.loads(json.loads(b(t.split('.')[1]))['data'])]
    r['items']=[(v['DocDtls']['Typ'],v['DocDtls']['Dt'],i.get('PrdDesc','')[:25],i['HsnCd'],i.get('Qty'),i.get('Unit')) for v in full for i in v['ItemList']]
    out.append(r);print(r)
json.dump(out,open('genuine.json','w'),indent=1)
