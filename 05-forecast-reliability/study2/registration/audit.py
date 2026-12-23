"""Registration checks only. Never reads forecast or outcome cells."""
from pathlib import Path
import json,csv,hashlib,math,re,sys
root=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def month(s):
 y,m=map(int,s.split('-'))
 assert 1<=m<=12
 return 12*y+m-1
assert __debug__
s=json.loads((root/'settings.json').read_text())
assert (s['horizon'],s['season'],s['rank'],s['loss'],s['correction'],s['minimum_levels'])==(3,12,24,12,12,37)
assert s['pair']==['C0','C1'] and sum(s['weights'].values())==0.5
my=s['malaysia']
assert month(my['start'])+36+my['lag']==month(my['first_base'])
assert month(my['last_target'])-3==month(my['last_issue'])
for label,arm in [('MY',my),('US',s['us']),('US-early',dict(s['us'],**s['us']['pre']))]:
 d=arm['lag']
 a=month(arm['first_base'])
 first=month(arm['first_issue'])
 end=month(arm['last_issue'])
 assert first==a+d+3+11
 assert end-first+1==arm['expected']
 for o in range(first,end+1):
  e=o-d
  prior=[j-3 for j in range(e-11,e+1)]
  assert min(prior)>=a and max(prior)+3==e
  assert e-11-3-d-12>=e-36
  assert o+3-12<=e
 print(label,'calendar capacity',end-first+1)
r=s['live']
assert (r['n'],r['K'],r['lag'],r['minimum_issued'])==(48,9,2,44)
assert r['cut']<r['seal'] and r['K']>3
print('Radius fixed term',round(r['K']*math.log(2/r['alpha'])/(r['n']*r['lambda_per_GWh']),2))
rows=list(csv.DictReader((root/'sources.tsv').open(),delimiter='\t'))
assert len(set(x['file'] for x in rows))==len(rows)==441
for name,count in [('sales',169),('outlook',144),('production',128)]:
 a=[x for x in rows if x['type']==name]
 assert len(a)==count
 for x in a:
  assert re.fullmatch('[0-9a-f]{64}',x['sha256']) and x['url'].startswith('https://')
print('Archive references',len(rows))
text=(root/'PROTOCOL.md').read_text(encoding='utf8')
assert re.findall(r'^## H(\d+)\.',text,re.M)==list(map(str,range(1,15)))
files=['PROTOCOL.md','settings.json','sources.tsv','audit.py','CHECKS.md']
seal=''.join(digest(root/f)+'  '+f+'\n' for f in files)
path=root/'SHA256SUMS'
if sys.argv[1:]==['--seal']:
 with path.open('x',encoding='ascii',newline='') as f:f.write(seal)
assert path.read_text()==seal
print('H1-H14 and five LF-normalised digests verified')
