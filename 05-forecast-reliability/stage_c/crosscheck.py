"""Second calculation, independent of forecast() and inputs()."""
import csv,json,math
from pathlib import Path
from timeline import month,paths,checked,END
from methods import signal,forecast
from timeline import inputs
root=Path('development')
routes,m=paths(root,checked(root))
y=routes['archived'][0]
old={k:{month(t):v for t,v in row.items()} for k,row in json.loads(Path('older.json').read_text()).items()}
old['2026-01']={k:v for k,v in list(routes.values())[1][0].items() if k>=month('2023-01')}
constant=dict.fromkeys(y,10.)
t=END
f,info=forecast(t,2,2,inputs(t,2,2,constant,constant))
assert set(f.values())=={10.} and info['B']==info['Zy']==info['Zi']==0
def check(a,b): assert math.isclose(float(a),b,rel_tol=1e-11,abs_tol=1e-8),(a,b)
def rank(z,k):
    current=abs(z[k]/z[k-12]-1)
    q=[abs(z[j]/z[j-12]-1) for j in range(k-24,k)]
    return (sum(u>current for u in q)-sum(u<current for u in q))/24
for name,count in [('monthly',1200),('r1_monthly',8400)]:
    with open('results/'+name+'.csv') as src:
        rows=list(csv.DictReader(src))
    assert len(rows)==count
    for r in rows:
        t=month(r['target'])
        assert month('2020-01')<=t<=END
        b=int(r['b'])
        e=t-3-b
        i=t-3-int(r['d'])
        alt=y|old[r['issue']]
        x=alt if r['path'] in ('inputs_only','both') else y
        actual=(alt if r['path'] in ('target_only','both') else y)[t]
        check(r['actual'],actual)
        s=x[t-12]
        g=s*x[e]/x[e-12]
        vals={'S':s,'G':g}
        if t>=month('2022-01'):
            L=sum(abs(x[j]-x[j-12]) for j in range(e-11,e+1))
            H=sum(abs(x[j]-x[j-12]*x[j-3-b]/x[j-15-b]) for j in range(e-11,e+1))
            p=(3*L+H)/(4*(L+H)) if L+H else .5
            z=rank(x,e)/4
            for k,w in zip('APEMN',[.5,p,p+z,p+z/2+rank(m,i)/8,p+z/2]):
                vals[k]=(1-w)*s+w*g
        for k,v in vals.items():
            check(r[k],v)
            check(r['loss_'+k],abs(actual-v))
        for pair in ['SG','EM','NM','SM','GM','AM','PM']:
            if pair[1] in vals: check(r[pair],abs(actual-vals[pair[0]])-abs(actual-vals[pair[1]]))
    print('PASS second implementation',name,count)
