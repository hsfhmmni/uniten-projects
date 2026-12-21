"""Pre-project diagnostics only. Report no measurements after 2024."""
import hashlib, io, subprocess
import pandas as pd
import numpy as np

def source(url):
    from pathlib import Path
    archive = Path('01-energy-dashboard/data/raw/electricity_consumption.parquet' if 'electricity_consumption' in url else '02-electricity-forecast/data/raw/ipi_1d.parquet')
    buf = subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','50','-D','headers',url])
    print('SOURCE', url, hashlib.sha256(buf).hexdigest())
    print([s for s in open('headers') if s.lower().startswith(('date:', 'last-modified:'))])
    assert buf == archive.read_bytes(), 'Live source changed since audit. Recheck metadata before any new comparison.'
    return pd.read_parquet(io.BytesIO(buf))

def inspect(x, name):
    x.index = pd.to_datetime(x.index).to_period('M')
    x.sort_index(inplace=True)
    assert x.index.is_unique
    dates = pd.period_range(x.index.min(),x.index.max(),freq='M')
    print('COVERAGE', name, dates[0], dates[-1], len(x), 'gaps',len(dates.difference(x.index)), 'invalid', (~np.isfinite(x) | (x<=0)).sum().to_dict())
    assert len(x)==len(dates) and np.isfinite(x).all().all() and (x>0).all().all()

cols=['local','local_commercial','local_domestic']
p=pd.read_csv('01-energy-dashboard/data/clean/electricity_consumption.csv')
assert set(p.unit)=={'MKWh'}
p=p.pivot(index='date',columns='category',values='value')[cols].loc[:'2024-12-31']
inspect(p,'archived')
m=pd.read_csv('02-electricity-forecast/data/clean/monthly.csv',index_col='date').loc[:'2024-12-31'].iloc[:,:4]
inspect(m,'model')
np.testing.assert_allclose(p,m.iloc[:,:3],rtol=0,atol=1e-6)
print('BALANCE max deviation',abs(p.local-p.local_commercial-p.local_domestic).max())
assert len(m)==84
y=m.total
g=m.pct_change(12,fill_method=None)
rng=np.random.default_rng(4317)
def interval(v,k):
    starts=rng.integers(len(v)-k+1,size=(10000,len(v)//k))
    means=v[starts[:,:,None]+np.arange(k)].mean(axis=(1,2))
    return np.round(np.quantile(means,[.025,.975]),1)
for b in [2,3,4]:
    s=y.shift(12)
    delta=abs(y-s)-abs(y-s*(1+g.total.shift(3+b)))
    for a,z in [('2020','2022'),('2023','2024')]:
        v=delta.loc[a:z]
        leave=[v[v.index.year!=i].mean() for i in v.index.year.unique()]
        trimmed=v.drop(v.abs().idxmax()).mean()
        print('AUDIT',b,a,len(v),'mean',round(v.mean(),2),'omit year',np.round(leave,1),'omit largest',round(trimmed,1),'block6',interval(v.to_numpy(),6),'block12',interval(v.to_numpy(),12))
    for lag in sorted({2,b}):
        x=g.ipi_manufacturing.shift(3+lag).abs()
        v=delta.loc['2020':]
        print('INDICATOR delays',b,lag,'correlations',*[round(x.corr(t),3) for t in (v,v[:'2022'],v['2023':])])
e=source('https://storage.data.gov.my/energy/electricity_consumption.parquet')
e=e.pivot(index='date',columns='sector',values='consumption')[cols]
inspect(e,'electricity')
print('REVISIONS electricity count', (abs(e.loc[p.index]-p)>1e-6).sum().to_dict())
print('BALANCE outside tolerance count', (abs(e.local-e.local_commercial-e.local_domestic)>1e-6).sum())
i=source('https://storage.dosm.gov.my/ipi/ipi_1d.parquet')
print('SCHEMA',list(i.columns))
if 'series' in i: i=i[i.series=='abs']
i=i[i.section=='C'].set_index('date')[['index']]
inspect(i,'manufacturing')
print('REVISIONS manufacturing count',(abs(i.loc[m.index,'index']-m.ipi_manufacturing)>1e-6).sum())
print('OVERLAP after 2024',len(e.loc['2025':].index.intersection(i.loc['2025':].index)))
from pathlib import Path
for path in sorted(Path('.').glob('0[12]-*/data/raw/*.parquet')):
    if path.stem in ['electricity_consumption','ipi_1d']:
        print('ARCHIVE',path,hashlib.sha256(path.read_bytes()).hexdigest(),pd.to_datetime(pd.read_parquet(path,columns=['date']).date).max())
print('STABILITY historical only')
for b in [2,3,4]:
    delta=abs(y-s)-abs(y-s*(1+g.total.shift(3+b)))
    for a,z in [('2020','2022'),('2023','2024')]:
        v=delta.loc[a:z].to_numpy()
        for k in [6,12]:
            start=rng.integers(len(v),size=(10000,len(v)//k))
            ix=(start[:,:,None]+np.arange(k))%len(v)
            print('CIRCULAR',b,a,k,np.round(np.quantile(v[ix].mean(axis=(1,2)),[.025,.975]),1))
    print('EXCLUDE 2023 Jan and 2024 Jan',b,round(delta['2023':].drop(['2023-01','2024-01']).mean(),1))
    x=g.ipi_manufacturing.shift(3+b).abs().loc['2020':]
    w=g.total.shift(3+b).abs().loc['2020':]
    v=delta.loc['2020':]
    print('PARTIAL',b,round((x.corr(v)-x.corr(w)*w.corr(v))/np.sqrt((1-x.corr(w)**2)*(1-w.corr(v)**2)),3))
    assert x.max() < 1 and (x>=0.20).sum()==4
    print('NO EXTREMES',b,round(x[x<0.20].corr(v),3),'leave year', [round(x[x.index.year!=j].corr(v),3) for j in range(2020,2025)])
print('SHA expected', hashlib.sha256(Path('readiness/check.py').read_bytes()).hexdigest())

# Test every possible calendar split with at least one year per side.
v=(abs(y-s)-abs(y-s*(1+g.total.shift(5)))).loc['2020':]
for yr in range(2020,2024):
    print('SPLIT',yr,round(v[:str(yr)].mean(),1),round(v[str(yr+1):].mean(),1))
print('CONCENTRATION: three largest absolute differences removed')
for a,z in [('2020','2022'),('2023','2024')]:
    w=v.loc[a:z]
    print('TRIM',a,round(w.drop(w.abs().nlargest(3).index).mean(),1))
