"""Registered Phase 07. Run with the frozen Phase 05 build and a new output path."""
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


sys.path.insert(0, str(project.parent))
from framework.significance import diebold_mariano, holm
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def annual_prediction(data, year, gdp, vintage):
    k = np.arange(1983,year-1)
    assert k[-1]==year-2 and k[0]-2==1981
    x = np.column_stack([np.ones(len(k)),data.loc[k-2,'dX']])
    aug = np.column_stack([x,data.loc[k,'dY']])
    y = data.loc[k,'dX'].to_numpy()
    z = [1.,data.at[year-2,'dX']]
    assert np.linalg.matrix_rank(aug)==3
    beta = np.linalg.lstsq(aug,y,rcond=None)[0]
    return [z @ np.linalg.lstsq(x,y,rcond=None)[0],
            (z+[gdp]) @ beta, (z+[vintage]) @ beta]


def annual_run():
    d = read('annual_changes')
    calendar = read('annual_origins')
    rows = []
    assert calendar.index.tolist()==list(range(2005,2025))
    for t,c in calendar.iterrows():
        assert c.train_last==t-2 and c.column==f'F{t-1}ngdp_rpch'
        assert c.evidence.startswith('https://www.imf.org/') and pd.Period(c.edition,'M').year==t-1
        assert d.at[t-2,'dX']==c.lag_dX
        f = 100*np.log1p(c.forecast_pct/100)
        np.testing.assert_allclose(f,c.forecast_log,rtol=1e-13)
        actual_gdp = d.at[t,'dY']
        pred = annual_prediction(d,t,actual_gdp,f)
        altered = d.copy()
        altered.loc[t-1:,['dY','dX']] = -999.
        # Actual target GDP is the sole permitted look-ahead for Q6A.
        np.testing.assert_array_equal(pred,annual_prediction(altered,t,actual_gdp,f))
        assert annual_prediction(altered,t,-999.,f)[2]==pred[2]
        rows.append([t,c.train_last,t-1984,d.at[t,'dX'],0.,*pred])
    return pd.DataFrame(rows,columns=['year','through','n_train','actual','zero','baseline','Q6A','Q6B'])


def fit_pair(x, y):
    values = []
    for size in [7,9]:
        train, target = x[:-1,:size],x[-1:,:size]
        assert len(y)==len(train)>=18
        reg = make_pipeline(StandardScaler(),Ridge(alpha=1.,fit_intercept=True))
        values.append(reg.fit(train,y).predict(target)[0])
        forest = []
        for seed in range(5):
            model = RandomForestRegressor(n_estimators=100,max_depth=4,min_samples_leaf=3,
                    max_features=1.0,criterion='squared_error',bootstrap=True,random_state=seed,n_jobs=1)
            forest.append(model.fit(train,y).predict(target)[0])
        values.append(np.mean(forest))
    return np.array(values)


def monthly_run():
    m = read('monthly')
    m.index = pd.PeriodIndex(m.index,freq='M')
    calendar = read('monthly_origins').reset_index()
    rows = []
    for (h,b),group in calendar.groupby(['horizon','delay']):
        print('Forecast and leakage replay',h,b,flush=True)
        features = read(f'features_h{h}_b{b}')
        features.index = pd.PeriodIndex(features.index,freq='M')
        cols = ['local_0','local_1','local_2','local_11','temperature','sin','cos','M_0','M_2']
        assert group.target.tolist()==pd.period_range('2023-01','2024-12',freq='M').astype(str).tolist()
        for row in group.itertuples():
            t = pd.Period(row.target,'M')
            origin, end = t-h,t-h-b
            dates = pd.period_range(row.train_start,row.train_end,freq='M')
            assert dates.equals(features.index[features.index<=end]) and dates[-1]==end
            assert len(dates)==row.n_train>=18 and str(end)==features.at[t,'cutoff']
            chosen = dates.append(pd.PeriodIndex([t]))
            x = features.loc[chosen,cols].to_numpy()
            y = m.loc[dates,'local'].to_numpy()
            pred = fit_pair(x,y)
            # Rebuild every model input independently after replacing unavailable values.
            changed = m.copy()
            changed.loc[changed.index>end,['local','M']] = -12345.
            changed.loc[changed.index>origin-1,'temperature'] = -54321.
            at = chosen-h-b
            angle = 2*np.pi*chosen.month.to_numpy()/12
            rebuilt = np.column_stack([*[changed.loc[at-i,'local'] for i in (0,1,2,11)],
                         changed.loc[chosen-h-1,'temperature'],np.sin(angle),np.cos(angle),
                         changed.loc[at,'M'],changed.loc[at-2,'M']])
            np.testing.assert_allclose(x,rebuilt,atol=1e-12,rtol=0)
            replay = fit_pair(rebuilt,changed.loc[dates,'local'].to_numpy())
            np.testing.assert_allclose(pred,replay,atol=1e-9,rtol=0)
            seasonal = max(s for s in m.index if s<=end and s.month==t.month)
            assert str(seasonal)==row.season_date
            assert m.at[seasonal,'local']==changed.at[seasonal,'local']
            rows.append([str(t),t.year,h,b,str(end),len(y),m.at[t,'local'],m.at[seasonal,'local'],*pred])
    return pd.DataFrame(rows,columns=['date','year','h','delay','through','n_train','actual',
            'seasonal','ridge','forest','ridge_M','forest_M'])


scores, pairs, family = [], [], []


def evaluate(frame,h,b,benchmark,models):
    arms = list(dict.fromkeys([benchmark]+[arm for pair in models for arm in pair]))
    for key,part in [('full',frame),*[(str(k),v) for k,v in frame.groupby('year')]]:
        losses = {}
        for arm in arms:
            e = (part.actual-part[arm]).to_numpy()
            assert np.isfinite(e).all()
            losses[arm] = np.abs(e)
            scores.append([h,b,key,arm,len(e),abs(e).mean(),np.sqrt(np.mean(e**2))])
        for base,aug in models:
            gap = losses[base]-losses[aug]
            pairs.append([h,b,key,base,aug,len(gap),gap.mean(),(losses[benchmark]-losses[aug]).mean()])
            if key=='full':
                frame['gain_'+aug] = gap
                if b in [0,2]:
                    stat = p = np.nan
                    if len(gap)>=max(20,3*h):
                        avg,stat,p = diebold_mariano(losses[base],losses[aug],horizon=h)
                        np.testing.assert_allclose(avg,gap.mean())
                    family.append([aug,h,b,len(gap),stat,p])


annual = annual_run()
evaluate(annual,1,0,'zero',[('baseline','Q6A'),('baseline','Q6B')])
save('annual_predictions',annual)
monthly = monthly_run()
parts = []
for (h,b),frame in monthly.groupby(['h','delay']):
    frame = frame.copy()
    evaluate(frame,h,b,'seasonal',[('ridge','ridge_M'),('forest','forest_M')])
    parts.append(frame)
assert len(family)==8
tests = pd.DataFrame(family,columns=['arm','h','delay','n','statistic','p'])
valid = tests.p.notna()
tests['holm_p'] = np.where(valid,holm(tests.p.fillna(1).to_numpy()),np.nan)
tests['decision'] = np.where(~valid,'unavailable',np.where(tests.holm_p<.05,'reject','retain'))
save('monthly_predictions',pd.concat(parts,ignore_index=True))
save('errors',pd.DataFrame(scores,columns=['h','delay','period','arm','n','MAE','RMSE']))
save('gains',pd.DataFrame(pairs,columns=['h','delay','period','base','augmented','n','gain','vs_benchmark']))
save('tests',tests)
print('COMPLETE 20 annual and 144 monthly replays, eight Holm slots')
