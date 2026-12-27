"""Draft recipe library. Every reaction is checked for atom balance by code; kg needed per kg come from molar masses.
Balance proves arithmetic, not plant practice: an engineer must still approve each recipe before use."""
import re
from rapidfuzz import fuzz,process
W=dict(C=12.011,H=1.008,N=14.007,O=15.999,S=32.06,Cl=35.45,F=18.998,Na=22.990)
def atoms(f):
    d={}
    for e,n in re.findall(r'(Cl|Na|[CHNOSF])(\d*)',f): d[e]=d.get(e,0)+int(n or 1)
    return d
mw=lambda f:sum(W[e]*n for e,n in atoms(f).items())
N={'paracetamol':'C8H9NO2','para-aminophenol':'C6H7NO','acetic anhydride':'C4H6O3','aspirin':'C9H8O4','salicylic acid':'C7H6O3','ibuprofen':'C13H18O2','isobutylbenzene':'C10H14','para-nitrochlorobenzene':'C6H4ClNO2',
'metformin hydrochloride':'C4H12ClN5','dicyandiamide':'C2H4N4','dimethylamine hydrochloride':'C2H8ClN','guaifenesin':'C10H14O4','guaiacol':'C7H8O2','epichlorohydrin':'C3H5ClO','methocarbamol':'C11H15NO5','urea':'CH4N2O','benzocaine':'C9H11NO2','para-aminobenzoic acid':'C7H7NO2','ethanol':'C2H6O','methyl salicylate':'C8H8O3','methanol':'CH4O','isoniazid':'C6H7N3O','isonicotinic acid':'C6H5NO2','hydrazine hydrate':'N2H6O','phenytoin':'C15H12N2O2','benzil':'C14H10O2',
'sulfamethoxazole':'C10H11N3O3S','acetylsulfanilyl chloride':'C8H8ClNO3S','3-amino-5-methylisoxazole':'C4H6N2O','lidocaine':'C14H22N2O','2,6-xylidine':'C8H11N','chloroacetyl chloride':'C2H2Cl2O','diethylamine':'C4H11N','nicotinamide':'C6H6N2O','3-cyanopyridine':'C6H4N2','sodium benzoate':'C7H5NaO2','benzoic acid':'C7H6O2','caustic soda':'NaOH','diclofenac sodium':'C14H10Cl2NNaO2','dichlorophenyl indolinone':'C14H9Cl2NO','acetanilide':'C8H9NO','aniline':'C6H7N','acetic acid':'C2H4O2','caffeine':'C8H10N4O2','theophylline':'C7H8N4O2','dimethyl sulfate':'C2H6O4S','atenolol':'C14H22N2O3','para-hydroxyphenylacetamide':'C8H9NO2','isopropylamine':'C3H9N','propranolol':'C16H21NO2','1-naphthol':'C10H8O','metronidazole':'C6H9N3O3','2-methyl-5-nitroimidazole':'C4H5N3O2','ethylene oxide':'C2H4O','ciprofloxacin':'C17H18FN3O3','ciprofloxacin q-acid':'C13H9ClFNO3','piperazine':'C4H10N2','norfloxacin':'C16H18FN3O3','norfloxacin q-acid':'C12H9ClFNO3'}
X={'water':'H2O','hcl':'HCl','hydrogen':'H2','co':'CO','ammonia':'NH3','sms':'CH3NaO4S'}
R=[('paracetamol',{'para-aminophenol':1,'acetic anhydride':1},{'acetic acid':1}),('paracetamol',{'para-nitrochlorobenzene':1,'acetic anhydride':1,'water':1,'hydrogen':3},{'acetic acid':1,'hcl':1,'water':2}),('aspirin',{'salicylic acid':1,'acetic anhydride':1},{'acetic acid':1}),
('ibuprofen',{'isobutylbenzene':1,'acetic anhydride':1,'hydrogen':1,'co':1},{'acetic acid':1}),('metformin hydrochloride',{'dicyandiamide':1,'dimethylamine hydrochloride':1},{}),('guaifenesin',{'guaiacol':1,'epichlorohydrin':1,'water':1},{'hcl':1}),('methocarbamol',{'guaifenesin':1,'urea':1},{'ammonia':1}),
('benzocaine',{'para-aminobenzoic acid':1,'ethanol':1},{'water':1}),('methyl salicylate',{'salicylic acid':1,'methanol':1},{'water':1}),('isoniazid',{'isonicotinic acid':1,'hydrazine hydrate':1},{'water':2}),('phenytoin',{'benzil':1,'urea':1},{'water':1}),
('sulfamethoxazole',{'acetylsulfanilyl chloride':1,'3-amino-5-methylisoxazole':1,'water':1},{'acetic acid':1,'hcl':1}),('lidocaine',{'2,6-xylidine':1,'chloroacetyl chloride':1,'diethylamine':1},{'hcl':2}),('nicotinamide',{'3-cyanopyridine':1,'water':1},{}),('sodium benzoate',{'benzoic acid':1,'caustic soda':1},{'water':1}),
('diclofenac sodium',{'dichlorophenyl indolinone':1,'caustic soda':1},{}),('acetanilide',{'aniline':1,'acetic acid':1},{'water':1}),('caffeine',{'theophylline':1,'dimethyl sulfate':1,'caustic soda':1},{'sms':1,'water':1}),('atenolol',{'para-hydroxyphenylacetamide':1,'epichlorohydrin':1,'isopropylamine':1},{'hcl':1}),
('propranolol',{'1-naphthol':1,'epichlorohydrin':1,'isopropylamine':1},{'hcl':1}),('metronidazole',{'2-methyl-5-nitroimidazole':1,'ethylene oxide':1},{}),('ciprofloxacin',{'ciprofloxacin q-acid':1,'piperazine':1},{'hcl':1}),('norfloxacin',{'norfloxacin q-acid':1,'piperazine':1},{'hcl':1})]
F={**N,**X}
def balanced(p,i,o):
    d={}
    for k,n in i.items():
        for e,c in atoms(F[k]).items(): d[e]=d.get(e,0)+n*c
    for k,n in {p:1,**o}.items():
        for e,c in atoms(F[k]).items(): d[e]=d.get(e,0)-n*c
    return not any(d.values())
FREE={'water','hydrogen','co'}   # never used to limit output: not reliably billed by weight
def needs(p,i): return {k:n*mw(F[k])/mw(F[p]) for k,n in i.items() if k not in FREE}
PUBLISHED=[(0,'para-aminophenol',.80,'DGFT A-3488'),(0,'acetic anhydride',.75,'DGFT A-3488'),(1,'para-nitrochlorobenzene',1.15,'Clearance filing, Madurai'),(1,'acetic anhydride',.76,'Clearance filing, Madurai'),(4,'dicyandiamide',.60,'Clearance filing, Madurai'),(4,'dimethylamine hydrochloride',.65,'Clearance filing, Madurai')]
AL={'acetaminophen':'paracetamol','apap':'paracetamol','pap':'para-aminophenol','p-aminophenol':'para-aminophenol','4-aminophenol':'para-aminophenol','4 amino phenol':'para-aminophenol','acetylsalicylic acid':'aspirin','asa':'aspirin','ac2o':'acetic anhydride','pncb':'para-nitrochlorobenzene','4-nitrochlorobenzene':'para-nitrochlorobenzene','1-chloro-4-nitrobenzene':'para-nitrochlorobenzene','ibb':'isobutylbenzene','iso butyl benzene':'isobutylbenzene','dcda':'dicyandiamide','cyanoguanidine':'dicyandiamide','dma hcl':'dimethylamine hydrochloride','metformin hcl':'metformin hydrochloride','ech':'epichlorohydrin','niacinamide':'nicotinamide','paba':'para-aminobenzoic acid','2-hydroxybenzoic acid':'salicylic acid','sodium hydroxide':'caustic soda','hydrazine monohydrate':'hydrazine hydrate','glyceryl guaiacolate':'guaifenesin','ethyl aminobenzoate':'benzocaine','lignocaine':'lidocaine','2,6-dimethylaniline':'2,6-xylidine','alpha naphthol':'1-naphthol','diphenylhydantoin':'phenytoin'}
KEY={**{k:k for k in N},**AL}
SQ={re.sub(r'[\s\-]','',k):k for k in KEY}
NOISE=re.compile(r'\b(ip|bp|usp|ep|pure|grade|tech(nical)?|lr|ar|commercial|powder|crystals?|flakes|granular|in|bags?|drums?|of|kgs?|hdpe|imported|batch|no|dc|fine|min|purity|solution)\b|\d+(\.\d+)?\s*%|\(.*?\)')
def clean(s): return re.sub(r'\s+',' ',re.sub(r'\bpara\s+','para-',re.sub(r'\bp[ -](?=amino|nitro|hydroxy)','para-',NOISE.sub(' ',s.lower().replace('.',' '))))).strip(' -,=:~')
DOSE=re.compile(r'\b(tablets?|tabs?|capsules?|syrup|injection|ointment|cream|gel|suspension|\d+\s?mg)\b',re.I)
def match(s):
    """Returns (name, sure). Finished medicines are refused. Close but not certain names go to a person."""
    if DOSE.search(s): return None,True
    c=clean(s)
    if c in KEY: return KEY[c],True
    q=re.sub(r'[\s\-]','',c)
    if q in SQ: return KEY[SQ[q]],True   # same letters, spaces lost in reading
    h=process.extractOne(c,KEY.keys(),scorer=fuzz.ratio)
    return (KEY[h[0]],False) if h and h[1]>=88 else (None,False)
def routes(product,bought): return [k for k,(p,i,_) in enumerate(R) if p==product and set(needs(p,i))<=set(bought)]
if __name__=='__main__':
    print('recipes',len(R),'products',len({r[0] for r in R}),'balanced',sum(balanced(*r) for r in R),[r[0] for r in R if not balanced(*r)])
    for k,m,v,s in PUBLISHED: t=needs(*R[k][:2])[m];print(R[k][0],m,round(t,4),v,s,'share of perfect yield',round(t/v,3))
