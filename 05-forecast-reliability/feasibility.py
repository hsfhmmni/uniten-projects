"""Phases 01–03. Check versions and calendar coverage, score no post-2024 targets."""
from pathlib import Path
import hashlib, subprocess, re
import pandas as pd
import numpy as np
import pymupdf

root = Path(__file__).resolve().parents[1]
one = root/'01-energy-dashboard/data'
two = root/'02-electricity-forecast/data'
def audit(frame, first, last):
    x = frame.copy()
    x.index = pd.to_datetime(x.index)
    x = x.sort_index()
    assert x.index.equals(pd.date_range(first,last,freq='MS'))
    assert np.isfinite(x).all().all() and (x>0).all().all()
    return x.to_period('M')

def check_file(path, digest, url):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    buf = subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',url])
    print('Version',path.name,digest,'current file identical:',hashlib.sha256(buf).hexdigest()==digest)
    return pd.read_parquet(path)

e = check_file(one/'raw/electricity_consumption.parquet',
    '911a8b623253bc71d6d8ab1fe6d39b1d0f9f74a6301936a1635ea7f226339fa9',
    'https://storage.data.gov.my/energy/electricity_consumption.parquet')
i = check_file(two/'raw/ipi_1d.parquet',
    '0d072017f2227c9b0a07061443dee74c757d7a532048be9a22b69146850d2195',
    'https://storage.dosm.gov.my/ipi/ipi_1d.parquet')
cols = ['local','local_commercial','local_domestic']
e = audit(e.pivot(index='date',columns='sector',values='consumption')[cols],'2018-01','2026-06')
i = audit(i[(i.section=='C')&(i.series=='abs')].set_index('date')[['index']],'2015-01','2026-10')
assert (abs(e.local-e.local_commercial-e.local_domestic)<1e-6).all()
print('Coverage electricity, manufacturing, later overlap',len(e),len(i),len(e.loc['2025':].index.intersection(i.index)))
# Restrict calculations to previously studied dates.
e,i = e.loc[:'2024'],i.loc[:'2024']
def clean(name,keys):
    a = pd.read_csv(one/'clean'/name)
    assert set(a.unit)=={'MKWh'}
    return audit(a.pivot(index='date',columns='category',values='value')[keys].loc[:'2024-12-31'],'2018-01','2024-12')
y = clean('electricity_consumption.csv',cols)
supply = clean('electricity_supply.csv',['local_public','local_private'])
m = audit(pd.read_csv(two/'clean/monthly.csv', index_col='date').loc[:'2024-12-31',['total','commercial','domestic','ipi_manufacturing']],'2018-01','2024-12')
assert np.allclose(y,e,rtol=0,atol=1e-6)
assert np.allclose(m.iloc[:,:3],y,rtol=0,atol=1e-6)
assert np.allclose(m.ipi_manufacturing,i.loc[y.index,'index'],rtol=0,atol=1e-6)
print('PASS 84 months consistent')
pdf = subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','90',
    'https://www.dosm.gov.my/uploads/release-content/file_20260329212420.pdf'])
print('BULLETIN',hashlib.sha256(pdf).hexdigest())
assert hashlib.sha256(pdf).hexdigest()=='d8c42aa1186a083fc739ca59fa45fdb82f7087a1481f3e340d44b1ff64e5e639', 'New bulletin version requires review'
doc = pymupdf.open(stream=pdf,filetype='pdf')
def monthly(page,n):
    data=[]
    for line in doc[page-1].get_text('text',sort=True).splitlines():
        nums = re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))
        if len(nums)==n and re.search(r'Jan\.|Feb\.|Mac|Apr\.|Mei|Jun|Jul\.|Ogos|Sep\.|Okt\.|Nov\.|Dis\.',line):
            if not data: assert '2023' in line and 'Jan.' in line
            data.append(list(map(float,nums)))
            if len(data)==24: break
    print('ROWS',page,len(data))
    assert len(data)==24
    return np.array(data)
gen = monthly(106,6)
cons = monthly(107,5)
assert np.max(abs(cons[:,0]-cons[:,1]-cons[:,2]))<0.11
assert abs(cons[:,0].reshape(2,12).sum(axis=1)-[163081.8,171746.6]).max()<0.5
d = y.loc['2023':].to_numpy()-cons[:,:3]
q = supply.loc['2023':].to_numpy()-gen[:,2:4]
print('GAP local commercial domestic min/max',d.min(axis=0),d.max(axis=0))
print('GAP public/private',q.min(axis=0),q.max(axis=0),'maximum private vs local difference',max(abs(q[:,1]-d[:,0])))
print('Annual differences',d[:,0].reshape(2,12).sum(axis=1))
print('Bulletin generation component mismatch months',sum(abs(gen[:,1]-gen[:,2]-gen[:,3])>0.2))
for label,history in [('archive',y.copy()),('substitution',y.copy())]:
    if label=='substitution':
        history.loc['2023':,cols]=cons[:,:3]
    a = history.local
    g = a.pct_change(12,fill_method=None)
    ip = m.ipi_manufacturing.pct_change(12,fill_method=None)
    c = history.local_commercial.pct_change(12,fill_method=None)
    print(label,'correlation all / exclude 2020-22',c.corr(ip),c[~c.index.year.isin([2020,2021,2022])].corr(ip))
    for b in [2,3,4]:
        s = a.shift(12)
        es = abs(a-s)
        eg = abs(a-s*(1+g.shift(3+b)))
        delta = (es-eg).loc['2020':]
        common = delta[delta.index-3-b-12 >= pd.Period('2023-01','M')]
        print(label,b,'all electricity dates within 2023-24',len(common),round(common.mean(),2))
        assert len(delta)==60 and delta.notna().all()
        print(label,b,'early savings, late seasonal, growth, savings, full and late r',np.round([
            delta[:'2022'].mean(),es['2023':].mean(),eg['2023':].mean(),delta['2023':].mean(),
            delta.corr(ip.shift(3+b).abs()),delta['2023':].corr(ip.shift(3+b).abs())],3))
print('PASS historical checks only')
