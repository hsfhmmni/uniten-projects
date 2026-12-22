"""Read-only verification. No project model imports or official run invocation."""
from pathlib import Path
import csv, io, hashlib, json, subprocess, statistics as st, math
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parents[1]
spec=json.loads((P/'stage_b/sources.json').read_text())
def source(k):
    rec=spec['files'][k]
    blob=subprocess.check_output(['git','show',spec['source_tree']+':'+rec['path']])
    assert hashlib.sha256(blob).hexdigest()==rec['sha256']
    return io.BytesIO(blob)
def read(k):
    with (P/k).open() as f: return list(csv.DictReader(f))
def check(a,b,tol=1e-7):
    assert abs(float(a)-b)<tol,(a,b)
def period(x): return pd.Period(x,'M')
def months(a,b):return list(pd.period_range(a,b,freq='M'))
data=pd.read_parquet(source('electricity')).pivot(index='date',columns='sector',values='consumption')
data.index=pd.to_datetime(data.index).to_period('M')
assert list(data.index)==months('2018-01','2026-06')
raw=data.local.to_dict()
clean=pd.read_csv(source('clean'))
clean=clean[clean.category=='local']
Y={period(k):v for k,v in zip(clean.date,clean.value) if period(k)<=period('2024-12')}
assert len(Y)==84 and max(abs(v-raw[k]) for k,v in Y.items())<1e-6
Y.update({k:v for k,v in raw.items() if k>period('2024-12')})
ii=pd.read_parquet(source('manufacturing'))
ii=ii[(ii.section=='C')&(ii.series=='abs')]
I=dict(zip(pd.to_datetime(ii.date).dt.to_period('M'),ii['index']))
def movement(x,k):return abs(x[k]/x[k-12]-1)
def z(x,k):
    u=movement(x,k)
    return sum(int(movement(x,k-j)>u)-int(movement(x,k-j)<u) for j in range(1,25))/24
def reconstruct(t,b,d):
    e=t-3-b
    i=t-3-d
    y={k:v for k,v in Y.items() if k<=e}
    m={k:v for k,v in I.items() if k<=i}
    def base(j):
        a=y[j-12]
        return a,a*y[j-3-b]/y[j-15-b]
    s,g=base(t)
    L,H=[sum(abs(y[e-j]-base(e-j)[h]) for j in range(12)) for h in (0,1)]
    p=(3*L+H)/(4*(L+H)) if L+H else .5
    a,c=z(y,e),z(m,i)
    w=dict(A=.5,P=p,E=p+a/4,M=p+(a+c)/8,N=p+a/8)
    f=dict(S=s,G=g,**{k:(1-v)*s+v*g for k,v in w.items()})
    info=dict(abs_m=movement(m,i),abs_y=movement(y,e),Zy=a,Zi=c,Ls=L,Lg=H,B=4*p-2,
              **{'weight_'+k:v for k,v in w.items()})
    return f,info
delays=[(2,2),(3,2),(4,2),(3,3),(4,4)]
obs={}
for r in read('results_d/monthly.csv'):
    t=period(r['target'])
    b,d=int(r['b']),int(r['d'])
    assert r['origin']==str((t-3).end_time.date())+'T23:59:59+08:00'
    assert r['last_y']==str(t-3-b) and r['last_m']==str(t-3-d)
    assert max(r['bulletin'],r['ipi'])<=r['origin'][:10]
    f,info=reconstruct(t,b,d)
    for k,v in (f|info|{'actual':Y[t]}).items(): check(r[k],v)
    for k,v in f.items(): check(r['loss_'+k],abs(v-Y[t]))
    assert (b,d,t) not in obs
    obs[b,d,t]={k:float(r[k])-Y[t] for k in f}
    for a,h in ['EM','SM','GM','AM','PM','NM','SG']:
        check(r[a+h],abs(obs[b,d,t][a])-abs(obs[b,d,t][h]))
assert len(obs)==90
print('PASS 90 masked inputs and 630 predictions, absolute and paired differences')
windows={'pilot':months('2025-01','2025-12'),'later_origins':months('2025-04','2025-12'),'provisional':months('2026-01','2026-06')}
seen=set()
for r in read('results_d/scores.csv'):
    b,d=int(r['b']),int(r['d'])
    a,h=r['pair']
    assert (b,d) in delays and a+h in ('EM','SM','GM','AM','PM','NM','SG')
    seen.add((b,d,a,h,r['period']))
    ts=windows[r['period']]
    n=len(ts)
    A,B=([obs[b,d,t][k] for t in ts] for k in (a,h))
    for pre,v in [('control_',A),('candidate_',B)]:
        x=sorted(map(abs,v))
        for k,val in dict(mae=sum(x)/n,rmse=math.sqrt(sum(u*u for u in x)/n),bias=sum(v)/n,median=st.median(x),maximum=x[-1],tail=st.mean(x[-((n+3)//4):])).items():check(r[pre+k],val)
    diff=[abs(x)-abs(y) for x,y in zip(A,B)]
    omit=[(sum(diff)-x)/(n-1) for x in diff]
    assert r['tail_higher']==str(float(r['candidate_tail'])>float(r['control_tail']))
    for k,val in dict(n=n,saving=sum(diff)/n,percent=100*sum(diff)/sum(map(abs,A)),wins=sum(x>0 for x in diff),ties=diff.count(0),losses=sum(x<0 for x in diff),omit_min=min(omit),omit_max=max(omit)).items():check(r[k],val)
assert len(seen)==105
print('PASS 105 summaries')
for r in read('results_c/grid.csv'):
    if r['path']!='archive': continue
    b,d=int(r['b']),int(r['d'])
    vals=[]
    for t in months('2022-01','2024-12'):
        f,_=reconstruct(t,b,d)
        vals.append(abs(f['E']-Y[t])-abs(f['M']-Y[t]))
    check(r['EM_common'],st.mean(vals),1e-6)
    check(r['EM_late'],st.mean(vals[12:]),1e-6)
    for field,ts in [('SG_early',months('2020-01','2022-12')),('SG_late',months('2023-01','2024-12'))]:
        gains=[abs(Y[t]-Y[t-12])-abs(Y[t]-Y[t-12]*Y[t-3-b]/Y[t-15-b]) for t in ts]
        check(r[field],st.mean(gains),1e-6)
print('PASS 180 historical comparisons and 300 growth comparisons')
for start,stop in [('2025-01','2025-03'),('2025-04','2025-12'),('2026-01','2026-06')]:
    ts=months(start,stop)
    x=data.loc[ts].sum()
    prev=data.loc[[t-12 for t in ts]].sum()
    print('ECON',start,[(k,round(x[k]-prev[k],4),round(100*(x[k]/prev[k]-1),4)) for k in ['local','local_commercial','local_domestic']], 'manufacturing', round(100*(sum(I[t] for t in ts)/sum(I[t-12] for t in ts)-1),4))

# Verify published historical diagnostics independently of the production scripts.
import re, pymupdf
def bulletin(r,first,count):
    buf=subprocess.check_output(['curl','-fsSL','--max-time','80','--retry','3',r['url']])
    assert hashlib.sha256(buf).hexdigest()==r['sha256']
    with pymupdf.open(stream=buf,filetype='pdf') as pdf:
        lines=pdf[r['page']-1].get_text(sort=True).splitlines()
        vals=[]
        for line in lines:
            floats=re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))
            if len(floats)==5 and re.search(r'Jan|Feb|Mac|Apr|Mei|Jun|Jul|Ogos|Sep|Okt|Nov|Dis',line):
                assert abs(float(floats[0])-float(floats[1])-float(floats[2]))<.11
                vals.append(float(floats[0]))
                if len(vals)==count:break
        assert len(vals)==count
        return {period(first)+j:v for j,v in enumerate(vals)}
base=Y.copy()
early=months('2020-01','2022-12')
common=months('2022-01','2024-12')
def contrasts(b,d,patch):
    global Y
    for path in ['archive','both','inputs_only','target_only']:
        Y=base|patch if path in ('both','inputs_only') else base
        actual=base|patch if path in ('both','target_only') else base
        sg={}
        em={}
        nm={}
        for t in months('2020-01','2024-12'):
            s=Y[t-12]
            g=s*Y[t-3-b]/Y[t-15-b]
            sg[t]=abs(actual[t]-s)-abs(actual[t]-g)
            if t>=common[0]:
                f,_=reconstruct(t,b,d)
                em[t]=abs(actual[t]-f['E'])-abs(actual[t]-f['M'])
                nm[t]=abs(actual[t]-f['N'])-abs(actual[t]-f['M'])
        yield path,pd.Series(sg),pd.Series(em),pd.Series(nm)
    Y=base
for r in read('results_c/score.csv'):
    if r['window']!='common':continue
    for pre,k in zip(('control_','candidate_'),r['pair']):
        losses=[abs(reconstruct(t,2,2)[0][k]-Y[t]) for t in common]
        check(r[pre+'mae'],st.mean(losses),1e-6)
print('PASS development MAE table')
jan=bulletin(dict(spec['files']['january'],page=107),'2023-01',24)
for b,d in delays:
    for path,sg,em,nm in contrasts(b,d,jan):
        r=next(r for r in read('results_c/grid.csv') if (int(r['b']),int(r['d']),r['path'])==(b,d,path))
        for k,v in dict(SG_full=sg.mean(),SG_early=sg.iloc[:36].mean(),SG_late=sg.iloc[36:].mean(),EM_common=em.mean(),EM_late=em.iloc[12:].mean(),NM_common=nm.mean(),EM_common_omitJan=em.drop([period('2023-01'),period('2024-01')]).mean(),SG_inside=sg.iloc[-(9-b):].mean()).items():
            check(r[k],v,1e-6)
        if (b,d,path)==(2,2,'archive'):
            for r in read('results_c/corr.csv'):
                ts={'early':early,'late':common[12:],'common':common,'full':list(sg.index)}[r['window']]
                x=pd.DataFrame([[movement(I,t-5),sg[t],movement(Y,t-5)] for t in ts])
                if r['remove_extremes']=='True':x=x[x[0]<.2]
                c=x.corr()
                check(r['pearson'],c[0][1],1e-6)
                check(r['spearman'],x.rank().corr()[0][1],1e-6)
                check(r['partial'],(c[0][1]-c[0][2]*c[1][2])/math.sqrt((1-c[0][2]**2)*(1-c[1][2]**2)),1e-6)
            for r in read('results_c/block.csv'):
                L=int(r['length'])
                idx=np.random.default_rng(4317).integers(36 if r['circular']=='True' else 37-L,size=(10000,36//L))
                means=sum(em.values[(idx+j)%36].sum(1) for j in range(L))/36
                for k,q in [('low',.025),('high',.975)]:check(r[k],np.percentile(means,q*100),1e-6)
print('PASS historical grid, correlations, block ranges')
patches=[bulletin(r,r['first'],r['rows']) for r in json.loads((P/'supplement/r1.json').read_text())['issues']]
for b,d in delays:
    vv=[(sg.iloc[:36].mean(),em.mean(),em.iloc[:12].mean()) for patch in patches for _,sg,em,_ in contrasts(b,d,patch)]
    for j,w in enumerate(['early','common','nested']):
        v=[x[j] for x in vv]
        r=next(r for r in read('results_c/R1.csv') if (int(r['b']),int(r['d']),r['window'])==(b,d,w))
        for k,val in dict(min=min(v),max=max(v),switches=sum(np.sign(a)!=np.sign(v[0]) for a in v),max_abs_saving_change=max(abs(a-v[0]) for a in v)).items(): check(r[k],val,1e-6)
print('PASS R1 ranges, signs and maximum shifts')
