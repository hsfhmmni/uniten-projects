"""Independent post-hoc checks. Run from repository root, see audit/PLAN.md."""
from pathlib import Path
import hashlib, io, json, sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from statsmodels.api import OLS, add_constant
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.stats.multitest import multipletests
from sklearn.ensemble import RandomForestRegressor

p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent))
from framework.significance import diebold_mariano, holm
sys.path.insert(0,str(p/'extension'))
from fit import originals, features
out=Path('audit-results')
out.mkdir()
def save(name,cols,rows):
    data=pd.DataFrame(rows,columns=cols.split())
    path=out/(name+'.csv')
    data.to_csv(path,index=False)
    print('BEGIN',name)
    print(path.read_text(),end='')
    print('END',name)
    print(hashlib.sha256(path.read_bytes()).hexdigest(),name)

def close(a,b,tol=5.1e-7):
    np.testing.assert_allclose(a,b,atol=tol,rtol=0)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((p/'validation/phase5-manifest.json').read_text())
assert digest(p/'settings.json')==manifest['settings_sha256']
root=next(Path('prepared').rglob('monthly.csv')).parent
for name,meta in manifest['tables'].items():
    assert digest(root/(name+'.csv'))==meta['sha256'],name
def read(k):
    return pd.read_csv(root/(k+'.csv'),index_col=0,float_precision='round_trip')
def prior(n):
    raw=(p/'RESULTS.md').read_text(encoding='utf8').split('<summary>')[n].split('</details>')[0]
    lines=[[x.strip() for x in l.split('|')[1:-1]] for l in raw.splitlines() if l.startswith('| ')]
    return pd.DataFrame(lines[2:],columns=lines[0])
print('PASS manifest',len(manifest['tables']))
m=read('monthly')
m.index=pd.PeriodIndex(m.index,freq='M')
assert m.index.equals(pd.period_range('2018-01','2024-12',freq='M'))
keys=['M','local_commercial','local_domestic']
levels=np.log(m[keys].values)
g=np.expm1(levels[12:]-levels[:-12])*100
close(g,read('monthly_changes')[keys].values,1e-10)
dates=m.index[12:]
def gap(v):
    z=v-v.mean(axis=0)
    z=z/np.linalg.norm(z,axis=0)
    c,d=z[:,0]@z[:,1:]
    return [c,d,c-d]
def residual(v,x):
    q=np.linalg.qr(add_constant(x))[0]
    return v-q@(q.T@v)
def trend(v):
    t=np.arange(len(v))
    return residual(v,np.column_stack([t,np.eye(12)[t%12,1:]]))
controls=m[['temperature','working_days','ramadan_share']].diff(12).dropna().values
checks={'primary':g,'pandemic_free':g[~dates.year.isin([2020,2021,2022])],
        'omit_2023':g[dates.year!=2023],'spearman':rankdata(g,axis=0),'adjusted':residual(g,controls)}
checks.update({f'drop_{y}':g[dates.year!=y] for y in range(2019,2025)})
checks.update(log_levels=levels,detrended_logs=trend(levels),detrended_growth=trend(g),
              joint_exclusions=g[dates.year.isin([2019,2024])],log_growth=levels[12:]-levels[:-12])
rows=[[k,len(v),*gap(v)] for k,v in checks.items()]
close(np.array([r[2:] for r in rows[:11]]),prior(5).iloc[:,2:5].values.astype(float))
save('monthly','sample n commercial domestic gap',rows)
windows=[[str(t),*gap(g[(dates<=t)&(dates>=t-35)])] for t in dates[35:]]
close(np.array([r[1:] for r in windows]),prior(9).iloc[:,3:].values.astype(float))
save('windows','end commercial domestic gap',windows)
save('deletions','omit commercial domestic gap',[[str(t),*gap(g[dates!=t])] for t in dates])
save('shifts','months commercial domestic gap',[[i,*gap(np.column_stack([np.roll(g[:,0],i),g[:,1:]]))] for i in range(72)])
blocks=[]
for L in [12,6,18]:
    starts=np.random.default_rng(4103).integers(73-L,size=(10000,int(np.ceil(72/L))))
    ix=(starts[:,:,None]+np.arange(L)).reshape(10000,-1)[:,:72]
    a=g[ix]
    a-=a.mean(axis=1,keepdims=True)
    a/=np.linalg.norm(a,axis=1,keepdims=True)
    dif=(a[:,:,0]*(a[:,:,1]-a[:,:,2])).sum(axis=1)
    assert np.isfinite(dif).all()
    blocks.append([L,len(dif),*np.quantile(dif,[.025,.975])])
close(np.array(blocks)[:,2:],prior(6).iloc[:,3:].values.astype(float))
save('blocks','length valid low high',blocks)
print('PASS monthly replications')

a=read('annual')
dy,dx=np.diff(np.log(a[['Y','X']].values),axis=0).T*100
years=a.index[1:]
ad=[]
for k,v,w,lag in [(k,levels[:,i],g[:,i],12) for i,k in enumerate(keys)]+[
        ('GDP',np.log(a.Y),dy,3),('electricity',np.log(a.X),dx,3)]:
    for label,u,reg in [('log_level',v,'ct'),('growth',w,'c')]:
        stat,pval,l,n=adfuller(u,maxlag=lag,regression=reg,autolag='AIC')[:4]
        ad.append([k,label,n,l,stat,pval])
def adjust(ps):
    pvals=np.asarray(ps)
    h=holm(pvals)
    close(h,multipletests(pvals,method='holm')[1],1e-12)
    return h
for r,h in zip(ad,adjust([r[-1] for r in ad])):
    r.append(h)
save('stationarity','series form n lag statistic p holm',ad)
diag=[]
def regression(k,x,y,L):
    model=OLS(y,add_constant(x)).fit()
    e=model.resid
    hac=model.get_robustcov_results(cov_type='HAC',maxlags=L,use_correction=True)
    diag.append([k,len(e),model.params[1],model.bse[1],hac.bse[1],L,
                 np.corrcoef(e[1:],e[:-1])[0,1],np.corrcoef(e[L:],e[:-L])[0,1],
                 acorr_ljungbox(e,lags=[L],return_df=True).iloc[0,1]])
z=(g-g.mean(axis=0))/g.std(axis=0)
for name,y in [('commercial',z[:,1]),('domestic',z[:,2]),('gap',z[:,1]-z[:,2])]:
    regression(name,z[:,0],y,12)
    regression(name+'_controls',np.column_stack([z[:,0],controls]),y,12)
for name,mask in [('national',years>1980),('early',years<=2002),('late',years>2002)]:
    regression(name,dy[mask],dx[mask],3)
save('residuals','model n slope ordinary_SE HAC_SE lag r1 r_lag Ljung_Box_p',diag)
flags=a.disputed.values
annual=[]
for label,sel in [('all',years>1980),('no_pandemic',~years.isin([2020,2021,2022])),
                  ('no_disputes',~(flags[1:]|flags[:-1]))]:
    for period,ix in [('full',years>1980),('early',years<=2002),('late',years>2002)]:
        take=sel&ix
        model=OLS(dx[take],add_constant(dy[take])).fit()
        annual.append([label,period,sum(take),*model.params,model.rsquared])
close(np.array([r[3:] for r in annual[:6]]),prior(15).iloc[:,4:].values.astype(float))
save('slopes','sample period n intercept slope R2',annual)
dec=[]
for k in ['E','S']:
    for start in [1980,1997]:
        f=a.loc[start:]
        e=f[k].values
        ratio=e/f.Y.values
        w=np.divide(np.diff(e),np.diff(np.log(e)),out=e[:-1].astype(float),where=np.diff(e)!=0)
        parts=np.diff(np.log(np.column_stack([f.P,f.Y/f.P,ratio])),axis=0)*w[:,None]
        close(parts.sum(axis=1),np.diff(e),1e-7)
        dec.append([k,start,100*(ratio[-1]/ratio[0]-1),e[-1]-e[0],*parts.sum(axis=0)])
close(np.array([r[3:] for r in dec[::2]]),prior(17).iloc[:,1:5].values.astype(float))
save('energy','source start intensity_pct change population output_pc intensity',dec)
panel=read('regional').reset_index()
region=[]
for c,f in panel.groupby('Country Code'):
    assert f.year.tolist()==list(range(1990,2024))
    for use,key in [('energy','primary_kg_per_person'),('electricity','kwh_per_person')]:
        u=f[key].values
        ratio=u/f.ppp_per_person.values*1000
        total=np.diff(np.log(u*f.people.values))
        growth=np.diff(np.log(f.real_usd.values))
        slope=np.polyfit(growth,total,1)[0]
        if use=='electricity':
            close(slope,float(prior(20).set_index('country').at[c,'slope']))
        region.append([c,use,ratio[0],ratio[-1],100*(ratio[-1]/ratio[0]-1),
                       np.mean(ratio[-3:]),100*(np.mean(ratio[-3:])/np.mean(ratio[:3])-1),
                       slope,sum((growth>0)&(total<0)),sum((growth>total)&(total>0))])
save('regional','country use first last change_pct mean_end mean_change_pct slope absolute relative',region)
print('PASS annual and regional')

rank=[]
for key in ['primary_kg_per_person','kwh_per_person']:
    ratios=panel.pivot(index='year',columns='Country Code',values=key)/panel.pivot(index='year',columns='Country Code',values='ppp_per_person')
    for yr,v in ratios.iterrows():
        rank.append([key,yr,*v.rank().astype(int)])
save('ranks','series year '+' '.join(ratios.columns),rank)

annual_pred,old=originals()
cal=read('annual_origins')
def annual_fit(X,Y,t,known,issued):
    k=np.arange(1983,t-1)-1981
    base=add_constant(X[k-2])
    full=np.column_stack([base,Y[k]])
    b=np.linalg.pinv(base)@X[k]
    c=np.linalg.pinv(full)@X[k]
    v=[1,X[t-2-1981]]
    return [v@b,(v+[known])@c,(v+[issued])@c]
for row in annual_pred.itertuples():
    t=row.year
    assert row.through==t-2 and cal.at[t,'column']==f'F{t-1}ngdp_rpch'
    issued=100*np.log1p(cal.at[t,'forecast_pct']/100)
    known=dy[t-1981]
    pred=annual_fit(dx,dy,t,known,issued)
    close(pred,[row.baseline,row.Q6A,row.Q6B],1e-9)
    close(pred,annual_fit(np.where(years>=t-1,999,dx),np.where(years>=t-1,-999,dy),t,known,issued),0)
    close(pred[2],annual_fit(dx,dy,t,-777,issued)[2],0)
def ext(k):
    return pd.read_csv('extension-data/'+k+'.csv',float_precision='round_trip')
f=ext('monthly')
seeds=ext('seed_predictions')
assert f.equals(seeds[f.columns]) and len(f)==192
tests=[]
def checktest(group,label,h,left,right,pval,hp):
    gain=np.mean(left-right)
    pvalue=np.nan
    if len(left)>=max(20,3*h):
        diff,stat,pvalue=diebold_mariano(np.asarray(left),np.asarray(right),horizon=h)
        close(diff,gain)
    close(pvalue,pval,1e-10)
    tests.append([group,label,h,gain,pvalue,hp])
raw=(p/'FORECASTS.md').read_text(encoding='utf8').split('```csv')[-1].split('```')[0]
for r in pd.read_csv(io.StringIO(raw)).itertuples():
    t=annual_pred if r.delay==0 else old.query('h==@r.h and delay==2')
    base='baseline' if r.delay==0 else r.arm.split('_')[0]
    checktest('original',r.arm,r.h,abs(t.actual-t[base]),abs(t.actual-t[r.arm]),r.p,r.holm_p)
for r in ext('tests').itertuples():
    t=f.query('h==@r.h and delay==2')
    def loss(k):
        return abs(t.actual-t[k if k=='growth' else r.model+'_'+k])
    checktest('extension',r.model+'_'+r.base+'_'+r.candidate,r.h,loss(r.base),loss(r.candidate),r.p,r.holm_p)
for group in [tests[:8],tests[8:]]:
    adj=adjust([1 if pd.isna(r[4]) else r[4] for r in group])
    for v,r in zip(adj,group):
        if pd.notna(r[4]):
            close(v,r[5],1e-10)
        else:
            assert pd.isna(r[5])
save('tests','family comparison horizon gain p holm',tests)
vifs=[]
def vif(name,x,cols):
    z=(x-x.mean(0))/x.std(0)
    assert np.linalg.matrix_rank(z)==len(cols)
    vals=np.diag(np.linalg.inv(z.T@z/len(z)))
    vifs.extend([[name,k,v] for k,v in zip(cols,vals)])
vif('monthly',np.column_stack([g[:,0],controls]),['M','temperature','days','ramadan'])
vif('annual',np.column_stack([dx[:-2],dy[2:]]),['lag','GDP'])
y,temp,M=[m[k].values for k in ['local','temperature','M']]
fake=np.random.default_rng(99).standard_normal((20,84)).cumsum(axis=1)
score=ext('scores')
gains=[]
for (h,b),group in f.groupby(['h','delay']):
    assert group.date.tolist()==m.index[60:].astype(str).tolist()
    if h!=6:
        registered=old.query('h==@h and delay==@b')
        assert registered.date.tolist()==group.date.tolist()
        close(registered[['ridge','forest','ridge_M','forest_M']].values,group[['ridge_B','forest_B','ridge_D','forest_D']].values,1e-6)
    seed=seeds.loc[group.index]
    def mae(col):
        return abs(seed.actual-seed[col]).mean()
    for model in ['ridge','forest']:
        for arm in 'ABCD':
            col=model+'_'+arm
            if model=='forest':
                close(seed[col],seed[[f'seed{i}_'+arm for i in range(5)]].mean(axis=1),1e-8)
            err=abs(seed.actual-seed[col])
            result=score.query('h==@h and delay==@b and model==@model and arm==@arm').iloc[0]
            close([err.mean(),np.linalg.norm(err)/np.sqrt(24),100*(err/seed.actual).mean(),(err/seed.scale).mean()],result[['MAE','RMSE','MAPE','MASE']].values.astype(float),1e-8)
        delta=abs(seed.actual-seed[model+'_B'])-abs(seed.actual-seed[model+'_D'])
        count=sum(mae(f'{model}_E{i:02}')<=mae(model+'_C') for i in range(1,21))
        gains.append([h,b,model,delta.mean(),delta.iloc[:12].mean(),delta.iloc[12:].mean(),count,mae('growth'),mae(model+'_D')])
    for r in group.itertuples():
        t=m.index.get_loc(r.date)
        end=t-h-b
        train=np.arange(h+b+11,end+1)
        assert len(train)==r.n and train[-1]==end
        pos=np.r_[train,t]
        def corrupt(x,cut):
            return np.where(np.arange(84)>cut,-987654.,x)
        X=features(y,temp,M,fake,pos,h,b)
        alt=features(corrupt(y,end),corrupt(temp,t-h-1),corrupt(M,end),corrupt(fake,end),pos,h,b)
        for k in X:
            close(X[k],alt[k],0)
        close(y[train],corrupt(y,end)[train],0)
        j=pos-h-b
        rad=m.index[pos].month.to_numpy()*np.pi/6
        # Keep the registered floating point operation order for tree ties.
        rad=2*np.pi*m.index[pos].month.to_numpy()/12
        design=np.column_stack([y[j],y[j-1],y[j-2],y[j-11],temp[pos-h-1],np.sin(rad),np.cos(rad),M[j],M[j-2]])
        close(design,X['D'],1e-12)
        if t in [60,83]:
            vif(f'h{h}_b{b}_{t}',design[:-1],['y0','y1','y2','y11','temp','sin','cos','M0','M2'])
        seasonal=y[t-(12 if h+b<=12 else 24)]
        close([y[t],seasonal,seasonal*y[end]/y[end-12],np.mean(abs(y[12:end+1]-y[:end-11]))],[r.actual,r.seasonal,r.growth,r.scale])
        for arm in 'ABCD':
            x=X[arm]
            u=x[:-1]
            z=(x-u.mean(0))/u.std(0)
            target=y[train]
            beta=np.linalg.solve(z[:-1].T@z[:-1]+np.eye(z.shape[1]),z[:-1].T@(target-target.mean()))
            close(z[-1]@beta+target.mean(),getattr(r,'ridge_'+arm),1e-6)
            if t in [60,83]:
                preds=[RandomForestRegressor(n_estimators=100,max_depth=4,min_samples_leaf=3,random_state=i,n_jobs=1).fit(u,target).predict(x[-1:])[0] for i in range(5)]
                close(np.mean(preds),getattr(r,'forest_'+arm),1e-6)
    print('PASS horizon delay',h,b)
save('vif','design predictor VIF',vifs)
save('forecast','months delay model gain year23 year24 fake_as_good growth_error D_error',gains)
print('PASS annual 20 monthly 192 ridge 768 forest 64 boundary refits and 768 seed means')
