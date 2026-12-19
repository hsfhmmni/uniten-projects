"""Independent round-trip checks. Run with the preparation output directory."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd

root = Path(sys.argv[1])
manifest = json.loads((root/'manifest.json').read_text())
tables = {}
for name, spec in manifest['tables'].items():
    path = root/'tables'/(name+'.csv')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == spec['sha256']
    d = tables[name] = pd.read_csv(path)
    assert len(d)==spec['rows'] and not d.isna().any().any()
assert len(tables)==14
close = np.testing.assert_allclose
annual = tables['annual'].set_index('year')
assert annual.index.tolist()==list(range(1980,2025))
a = tables['annual_changes'].set_index('year')
for k in ['X','Y','E','S']:
    close(a['d'+k],100*np.diff(np.log(annual[k])),atol=1e-10)
assert annual.disputed.sum()==9 and annual.fishery_change.sum()==1
assert (annual.S-annual.E).ne(0).sum()==28
assert a.touches_dispute.sum()==12
for row in tables['annual_origins'].itertuples():
    assert row.column==f'F{row.target-1}ngdp_rpch'
    assert int(row.edition[:4])==row.target-1 and row.evidence.startswith('https://www.imf.org/')
    assert row.train_first==1983 and row.train_last==row.lag_X_year==row.target-2
    close(row.lag_dX,a.at[row.target-2,'dX'])
    close(row.forecast_log,100*np.log(1+row.forecast_pct/100))
print('PASS annual clocks, changes and release links')
m = tables['monthly'].set_index('date')
assert m.index.tolist()==pd.period_range('2018-01','2024-12',freq='M').astype(str).tolist()
g = tables['monthly_changes'].set_index('date')
assert g.index.equals(m.index[12:])
for k in m:
    d = m[k].diff(12) if k in ['temperature','working_days','ramadan_share'] else m[k].pct_change(12)*100
    close(g[k],d.iloc[12:],atol=1e-10)
assert set(g.index[g.pandemic_free].str[:4])=={'2019','2023','2024'}
assert set(g.index[~g.no_2023_crossing].str[:4])=={'2023'}
for w in tables['windows'].itertuples():
    assert len(g.loc[w.start:w.end])==36
print('PASS monthly calendar, changes, exclusion masks and windows')
plan = tables['monthly_origins']
assert not plan.duplicated(['target','delay','horizon']).any()
for (h,b),part in plan.groupby(['horizon','delay']):
    assert part.target.tolist()==m.index[-24:].tolist()
    x = tables[f'features_h{h}_b{b}'].set_index('date')
    assert x.index.equals(m.index[11+h+b:])
    assert x.columns.tolist()==['origin','cutoff','temp_date','local_0','local_1','local_2','local_11','temperature','sin','cos','M_0','M_2']
    for name,source,lag in [('temperature','temperature',1),('M_0','M',b),('M_2','M',b+2)]+[
            (f'local_{j}','local',b+j) for j in [0,1,2,11]]:
        close(x[name],m[source].shift(h+lag).loc[x.index])
    for row in part.itertuples():
        t = m.index.get_loc(row.target)
        i = t-h-b
        assert x.at[row.target,'origin']==m.index[t-h]
        assert x.at[row.target,'cutoff']==row.train_end==m.index[i]
        assert x.at[row.target,'temp_date']==m.index[t-h-1]
        assert row.train_start==x.index[0] and len(x.loc[:row.train_end])==row.n_train>=18
        assert row.season_date==max(k for k in m.index[:i+1] if k[-2:]==row.target[-2:])
print('PASS all feature lags, shared training intervals and seasonal dates')
p = tables['regional']
assert len(p)==204 and not p.duplicated(['Country Code','year']).any()
assert p.groupby('Country Code').size().eq(34).all()
assert set(p.year)==set(range(1990,2024))
assert (p.iloc[:,2:]>0).all().all()
print('PASS 204 regional keys and 1020 measurements')
