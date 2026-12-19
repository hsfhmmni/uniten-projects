"""Registered Phase 06. Run on a verified Phase 05 build. No forecast evaluation."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

project = Path(__file__).resolve().parents[1]
build = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=False)
reg = project / 'settings.json'
pin = json.loads((project/'validation/phase5-manifest.json').read_text())
cfg = json.loads(reg.read_text(encoding='utf8'))
assert hashlib.sha256(reg.read_bytes()).hexdigest() == pin['settings_sha256']
for name, meta in pin['tables'].items():
    path = build/'tables'/(name+'.csv')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == meta['sha256'], name
print('MATCHED registration and all 14 Phase 05 table hashes')


def read(name):
    return pd.read_csv(build/'tables'/(name+'.csv'), index_col=0, float_precision='round_trip')


def save(name, frame):
    frame.to_csv(out/(name+'.csv'),index=False)
    print('TABLE',name,json.dumps(frame.columns.tolist()))
    for row in frame.itertuples(index=False,name=None):
        print('ROW',name,json.dumps([None if pd.isna(v) else v for v in row],allow_nan=False))


def describe(frame):
    return frame.describe(percentiles=[.25,.5,.75]).T.assign(skew=frame.skew()).rename_axis('series').reset_index()


def contrast(z):
    r = np.corrcoef(z, rowvar=False)[0,1:]
    return [len(z),*r,r[0]-r[1]]


def bootstrap(z, length, rules):
    n = len(z)
    rng = np.random.default_rng(rules['seed'])
    starts = rng.integers(0,n-length+1,size=(rules['draws'],(n+length-1)//length))
    idx = (starts[...,None]+np.arange(length)).reshape(len(starts),-1)[:,:n]
    assert idx.min()>=0 and idx.max()<n
    sample = z[idx]
    sample -= sample.mean(axis=1,keepdims=True)
    norm = np.sqrt((sample**2).sum(axis=1))
    with np.errstate(invalid='ignore',divide='ignore'):
        r = (sample[:,:,:1]*sample[:,:,1:]).sum(axis=1)/(norm[:,:1]*norm[:,1:])
    delta = r[:,0]-r[:,1]
    np.testing.assert_allclose(delta[:20],[contrast(z[i])[-1] for i in idx[:20]],atol=1e-12)
    valid = delta[np.isfinite(delta)]
    ci = np.quantile(valid,rules['quantiles'],method='linear') if len(valid) else [np.nan]*2
    return [length,len(valid),len(delta)-len(valid),*ci]


m, g = read('monthly'), read('monthly_changes')
cols = ['M','local_commercial','local_domestic']
controls = ['temperature','working_days','ramadan_share']
a, d = read('annual'), read('annual_changes')
save('monthly_stats',describe(g[cols+['local']+controls]))
save('monthly_levels_stats',describe(m))
save('annual_stats',describe(a[['Y','P','E','S','X']]))
save('annual_growth_stats',describe(d[['dY','dX','dE','dS']]))
save('monthly_series',m[['local',*cols]].join(g[['local',*cols]],rsuffix='_growth').reset_index())
save('annual_means',g[['local',*cols]].groupby(g.index.str[:4]).mean().rename_axis('year').reset_index())
z = g[cols].to_numpy()
assert z.shape==(72,3) and (z.std(axis=0)>0).all()
header = ['n','commercial','domestic','D']
rules = cfg['Q3']['bootstrap']
save('bootstrap',pd.DataFrame([bootstrap(z,k,rules) for k in [rules['months'],*rules['sensitivity_months']]],
                              columns=['months','valid','undefined','low','high']))
design = np.column_stack([np.ones(len(z)),g[controls]])
coef,_,rank,_ = np.linalg.lstsq(design,z,rcond=None)
assert rank==4
resid = z-design@coef
np.testing.assert_allclose(design.T@resid,0,atol=1e-9)
checks = {'primary':z,'pandemic_free':z[g.pandemic_free],'omit_2023':z[g.no_2023_crossing],
          'spearman':g[cols].rank(method='average').to_numpy(),'adjusted':resid}
for year in range(2019,2025):
    checks['drop_'+str(year)] = z[g.index.str[:4]!=str(year)]
tests = pd.DataFrame([[k,*contrast(v)] for k,v in checks.items()],columns=['check',*header])
tests['change_from_primary'] = tests.D-tests.D.iloc[0]
save('contrasts',tests)
windows = read('windows')
rolling = pd.DataFrame([[s,e,*contrast(g.loc[s:e,cols].to_numpy())] for e,s in windows.start.items()],
                       columns=['start','end',*header])
assert len(rolling)==37 and rolling.n.eq(36).all()
save('rolling',rolling)
save('stability',pd.DataFrame([dict(minimum=rolling.D.min(),maximum=rolling.D.max(),
                                    positive=(rolling.D>0).sum(),negative=(rolling.D<0).sum(),
                                    zero=(rolling.D==0).sum(),
                                    reversed=bool((pd.concat([tests.D,rolling.D])*tests.D.iloc[0]<0).any()))]))


def fit(x,y):
    b,_,rank,_ = np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),y,rcond=None)
    assert rank==2
    r2 = 1-np.sum((y-b[0]-b[1]*x)**2)/np.sum((y-y.mean())**2)
    np.testing.assert_allclose(r2,np.corrcoef(x,y)[0,1]**2,atol=1e-11)
    return [len(x),b[0],b[1],r2]


fits = []
for label,sub in [('all',d),('exclude_2020_22',d[~d.exclude_pandemic])]:
    for first,last in [(1981,2024),(1981,2002),(2003,2024)]:
        p = sub.loc[first:last]
        fits.append([label,first,last,*fit(p.dY,p.dX)])
fitcols = ['n','intercept','slope','R2']
save('elasticity',pd.DataFrame(fits,columns=['sample','first','last',*fitcols]))
save('slope_difference',pd.DataFrame([[fits[i][0],fits[i+2][-2]-fits[i+1][-2]] for i in [0,3]],
                                      columns=['sample','later_minus_earlier']))


def pct(v):
    return 100*(v.iloc[-1]/v.iloc[0]-1)


def category(e,y):
    if y<=0:
        return 'flat GDP' if y==0 else 'falling GDP'
    if e<0:
        return 'absolute'
    if e==0:
        return 'flat energy'
    return 'relative' if e<y else 'none'


history = a[['Y','X','P','E','S','S_minus_E','disputed','fishery_change','rounding']].copy()
history['GDP_pct'] = 100*a.Y.pct_change()
history['omit_transition'] = d.touches_dispute
endpoints, totals, steps, groups = [], [], [], []
for key in ['E','S']:
    v = a[key]
    intensity = v/a.Y
    history[key+'_intensity'] = intensity
    history[key+'_pct'] = 100*v.pct_change()
    history[key+'_intensity_pct'] = 100*intensity.pct_change()
    classes = pd.Series([category(e,y) for e,y in zip(d['d'+key],d.dY)],index=d.index)
    history[key+'_class'] = classes
    for sample,c in [('full',classes),('omit_disputed',classes[~d.touches_dispute])]:
        groups.append([key,sample,len(c),*[int(c.eq(k).sum()) for k in
                       ['absolute','relative','none','flat energy','flat GDP','falling GDP']]])
    for start in (1980,1997):
        endpoints.append([key,start,2024,intensity.at[start],intensity.at[2024],
                          pct(v.loc[start:]),pct(a.Y.loc[start:]),pct(intensity.loc[start:])])
    factors = np.column_stack([a.P,a.Y/a.P,intensity])
    x = v.to_numpy()
    np.testing.assert_allclose(factors.prod(axis=1),x)
    log_ratio = np.log(x[1:]/x[:-1])
    weight = np.divide(np.diff(x),log_ratio,out=x[1:].astype(float),where=log_ratio!=0)
    parts = weight[:,None]*np.log(factors[1:]/factors[:-1])
    err = parts.sum(axis=1)-np.diff(x)
    assert np.all(abs(err)<=1e-9*np.maximum(1,np.maximum(x[1:],x[:-1])))
    total_err = parts.sum()-(x[-1]-x[0])
    assert abs(total_err)<=1e-9*max(1,x[0],x[-1])
    totals.append([key,x[-1]-x[0],*parts.sum(axis=0),total_err,abs(err).max()])
    for year,obs,row,r in zip(d.index,np.diff(x),parts,err):
        steps.append([key,year,obs,*row,r])
save('intensity',history.reset_index())
save('undisputed_changes',history.loc[d.index[~d.touches_dispute]].reset_index())
save('endpoints',pd.DataFrame(endpoints,columns=['source','first','last','start_ratio','end_ratio','energy_pct','GDP_pct','ratio_pct']))
save('classes',pd.DataFrame(groups,columns=['source','sample','n','absolute','relative','none','flat_energy','flat_GDP','falling_GDP']))
effects = ['observed','population','output_per_person','intensity','residual']
save('decomposition',pd.DataFrame(totals,columns=['source',*effects,'max_abs_step_error']))
save('contributions',pd.DataFrame(steps,columns=['source','year',*effects]))

regional = read('regional')
panel, peers = [], []
for code in cfg['Q8']['countries']:
    p = regional.loc[code].set_index('year').sort_index()
    assert list(p.index)==list(range(1990,2024)) and p.size==170 and (p>0).all().all()
    energy = 1000*p.primary_kg_per_person/p.ppp_per_person
    power = 1000*p.kwh_per_person/p.ppp_per_person
    for y in p.index:
        panel.append([code,y,energy[y],power[y]])
    peers.append([code,energy.iloc[0],energy.iloc[-1],pct(energy),power.iloc[0],power.iloc[-1],pct(power),
                  *fit(100*np.diff(np.log(p.real_usd)),100*np.diff(np.log(p.kwh_per_person*p.people)))])
save('regional_series',pd.DataFrame(panel,columns=['country','year','energy','electricity']))
peer = pd.DataFrame(peers,columns=['country','E1990','E2023','E_pct','X1990','X2023','X_pct',*fitcols])
save('countries',peer)
bench = peer.set_index('country')[['E_pct','X_pct']]
median = bench.drop('MYS').median()
save('peer_median',pd.DataFrame({'Malaysia':bench.loc['MYS'],'peer_median':median,
                                'gap_points':bench.loc['MYS']-median}).rename_axis('measure').reset_index())
print('COMPLETE',len(list(out.glob('*.csv'))),'tables')
