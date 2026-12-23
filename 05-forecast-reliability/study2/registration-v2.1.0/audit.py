"""Registration audit. Uses sealed design files and synthetic examples only."""
import cmath,csv,hashlib,json,math,re,sys
from pathlib import Path
p=Path(__file__).resolve().parent
old=p.parent/'registration'
def digest(f):
 return hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def month(t):
 y,m=map(int,t.split('-'))
 assert 1<=m<=12
 return y*12+m-1
if not __debug__:raise RuntimeError("Assertions required")
for line in (old/'SHA256SUMS').read_text().splitlines():
 h,f=line.split()
 assert digest(old/f)==h
s=json.loads((p/'settings.json').read_text())
b=json.loads((old/'settings.json').read_text())
assert s['base']=='0c136addfc080514653311b32146bd479a349d9d'
assert s['version']=='2.1.0' and s['amendments']==['A1','A2']
for key in b.keys()-{'base','version','live'}:assert s[key]==b[key]
v=s['live']
for key in b['live'].keys()-{'alpha','lambda_per_GWh','minimum_issued'}:assert v[key]==b['live'][key]
assert not {'alpha','lambda_per_GWh','minimum_issued'} & v.keys()
assert not v['inference'] and not v['composite']
assert v['unproven']=='integrity_failure' and v['seal_exclusive']
assert v['attempts']==['17:00','17:30'] and v['attempts'][-1]<v['cut']<v['seal']
N=v['n']
assert (v['first_capture_offset'],N-1+v['K'],N-1+v['close_offset'])==(4,56,62)
def example(slots):
 assert len(slots)==N
 a=b=c=0
 for state,g,d in slots:
  if state=='lost':return None
  if state=='abstain':assert g==d==0
  elif state=='pending':a-=g;b+=g
  else:
   assert state=='complete' and abs(d)<=g
   a+=d;b+=d;c+=1
 return a/N,b/N,c>=v['minimum_complete']
miss=('abstain',0,0)
def mix(sign,g):return example([('complete',1,sign)]*44+[('pending',g,None)]*3+[miss])
assert mix(1,20)==(-16/48,104/48,True)
assert mix(1,1)[0]==41/48 and mix(-1,1)[1]==-41/48
assert example([miss]*48)==(0,0,False)
assert not example([miss]*5+[('complete',1,1)]*43)[2]
assert example([miss]*47+[('lost',0,0)]) is None
print('A1: inherited methods, deadlines, coverage, sign, tie, missing and integrity fixtures passed')
r=s['revised_us'];a=s['panel']
for name,x in [('extended',r),('panel',a)]:
 start,end,raw,first,last=[month(x[k]) for k in ['start','last_target','first_base','first_issue','last_issue']]
 d=x['lag'];h=s['horizon']
 assert d==h==3 and raw==start+s['minimum_levels']-1+d
 assert first==raw+d+h+s['correction']-1
 assert last+h==end and last-first+1==x['expected']
 print(name,end-start+1,'levels',x['expected'],'targets')
assert (r['expected'],a['expected'])==(586,166)
assert month(r['last_issue'])-month(s['us']['first_issue'])+1==106
assert a['weight']*len(set(a['areas']))==1 and not a['inference'] and a['complete_only']
rows=list(csv.DictReader((p/'sources.tsv').open(),delimiter='\t'))
names=['us.csv','usfred.csv','ca.zip','ca_gdp.zip']+[g+k+'.json' for g in a['areas'][2:] for k in ('energy','industry')]
assert [x['file'] for x in rows]==names and len(names)==20
for x in rows:
 assert int(x['bytes'])>0 and re.fullmatch('[a-f0-9]{64}',x['sha256']) and x['url'].startswith('https://')
d=s['diagnostic'];n=r['expected']
assert sum(r['split'])==n and d['arm']=='revised_us' and d['measure']==a['measure']=='100*D/S'
assert d['df']==2*d['m']==4 and d['critical']==2.776445105
assert d['acf']==[1,3,6,12,24] and d['acf_flag']==d['mean_flag']==.5 and d['sd_ratio_flag']==2
def fixture(scale,j):
 x=[scale*(1+math.cos(math.tau*i*j/n)) for i in range(n)]
 mu=sum(x)/n
 V=sum(abs(sum((y-mu)*cmath.exp(-1j*math.tau*i*k/n) for i,y in enumerate(x)))**2 for k in (1,2))/(2*n)
 if V<=d['variance_floor']*sum(y*y for y in x)/n:return None
 return mu*math.sqrt(n/V)
for scale in (1,-1,7):assert math.isclose(fixture(scale,1),math.copysign(math.sqrt(8),scale))
assert fixture(1,0)==fixture(1,3)==fixture(0,1)==None
print('A2: 20 metadata records, frequency scaling, sign and degeneracy fixtures passed')
files=['PROTOCOL.md','A1.md','A2.md','settings.json','sources.tsv','audit.py','REVIEW.md']
seal=''.join(digest(p/f)+'  '+f+'\n' for f in files)
path=p/'SHA256SUMS'
if sys.argv[1:]==['--seal']:
 with path.open('x',encoding='ascii',newline='') as f:f.write(seal)
assert path.read_text()==seal
print('Old and new file seals verified')
