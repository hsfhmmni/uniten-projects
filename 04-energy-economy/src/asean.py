"""Phase 08. Reproduce Q8 and add explicitly exploratory regional comparisons.

Run python 04-energy-economy/src/asean.py NEW_BUILD_DIRECTORY
The preparation module uses the first argument for its output workspace.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

import prepare as inputs

reg = inputs.REG
project = inputs.PROJECT
pinned = json.loads((project/'validation/phase5-manifest.json').read_text())
assert inputs.digest(project/'settings.json') == pinned['settings_sha256']
wdi = next(pair for pair in reg['data']['external_sha256'].items() if pair[0].endswith('WDI_CSV.zip'))
inputs.acquire(wdi)
inputs.regional()
assert inputs.inventory['regional'] == pinned['tables']['regional']
print('MATCHED WDI archive, registration and Phase 05 regional table')
out = inputs.OUT/'results'
out.mkdir()
panel = pd.read_csv(inputs.CLEAN/'regional.csv',float_precision='round_trip')
panel = panel.rename(columns={'Country Code':'country'}).sort_values(['country','year'])
assert len(panel)==204 and not panel.duplicated(['country','year']).any()


def export(name, frame):
    frame.to_csv(out/(name+'.csv'),index=False)
    print('TABLE',name,json.dumps(frame.columns.tolist()))
    for row in frame.itertuples(index=False,name=None):
        print('ROW',name,json.dumps([None if pd.isna(x) else x for x in row],allow_nan=False))


def elasticity(x,y):
    coef,_,rank,_ = np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),y,rcond=None)
    assert rank==2 and len(x)==33
    r = np.corrcoef(x,y)[0,1]
    np.testing.assert_allclose(coef[1],r*y.std()/x.std(),rtol=1e-10)
    return [coef[0],coef[1],r*r]


def classify(a,b):
    return np.select([a<0,a==0,b<0,b==0,b<a],
                     ['contraction','flat GDP','absolute','flat use','relative'],default='none')


p = panel.copy()
p['E'] = 1000*p.primary_kg_per_person/p.ppp_per_person
p['X'] = 1000*p.kwh_per_person/p.ppp_per_person
p['gdp_bn'] = p.real_usd/1e9
p['energy_mtoe'] = p.primary_kg_per_person*p.people/1e9
p['electricity_twh'] = p.kwh_per_person*p.people/1e9
for key in ['E','X']:
    p[key+'_rank'] = p.groupby('year')[key].rank(method='min').astype(int)
annual, slopes, endpoints, counts = [], [], [], []
for code in reg['Q8']['countries']:
    c = p[p.country==code].set_index('year')
    assert c.index.tolist()==list(range(1990,2024))
    # Use the registered constant-dollar series and national totals for growth.
    x = 100*np.diff(np.log(c.real_usd))
    y = 100*np.diff(np.log(c.kwh_per_person*c.people))
    z = 100*np.diff(np.log(c.primary_kg_per_person*c.people))
    slopes.append([code,33,*elasticity(x,y),*elasticity(x,z)])
    dec = pd.DataFrame(dict(country=code,year=c.index[1:],gdp=x,energy=z,electricity=y,
                            energy_class=classify(x,z),electricity_class=classify(x,y)))
    annual.append(dec)
    for fuel in ['energy','electricity']:
        v = dec[fuel+'_class'].value_counts()
        categories = ['absolute','relative','none','flat use','contraction','flat GDP']
        row = [int(v.get(k,0)) for k in categories]
        assert sum(row)==33
        counts.append([code,fuel,*row])
    for k in ['gdp_bn','primary_kg_per_person','kwh_per_person','ppp_per_person',
              'energy_mtoe','electricity_twh','E','X']:
        start,end = c.at[1990,k],c.at[2023,k]
        endpoints.append([code,k,start,end,100*(end/start-1),100*((end/start)**(1/33)-1)])

annual = pd.concat(annual,ignore_index=True)
assert len(annual)==198
# Exploratory feasibility only. Check rank and remaining variation after two sets of effects.
x = annual.gdp
effects = pd.get_dummies(annual[['country','year']].astype(str),drop_first=True,dtype=float)
design = np.column_stack([np.ones(len(x)),effects,x])
within = x-x.groupby(annual.country).transform('mean')-x.groupby(annual.year).transform('mean')+x.mean()
rank = np.linalg.matrix_rank(design)
assert rank==design.shape[1]==39
print('PANEL',len(x),rank,len(x)-rank,within.std(),x.std())
end = pd.DataFrame(endpoints,columns=['country','metric','start','end','change_pct','annualised_pct'])
bench = end.pivot(index='country',columns='metric',values='change_pct')
median = bench.drop('MYS').median()
comparison = pd.DataFrame({'Malaysia':bench.loc['MYS'],'median':median,'gap_pp':bench.loc['MYS']-median})
export('levels',p[['country','year','gdp_bn','primary_kg_per_person','kwh_per_person','ppp_per_person',
                   'energy_mtoe','electricity_twh','E','X','E_rank','X_rank']])
export('growth',annual)
export('endpoints',end)
export('comparison',comparison.reset_index())
export('slopes',pd.DataFrame(slopes,columns=['country','n','X_intercept','X_slope','X_R2',
                                              'E_intercept','E_slope','E_R2']))
export('decoupling',pd.DataFrame(counts,columns=['country','measure','absolute','relative','none',
                                                 'flat_use','contraction','flat_GDP']))
print('COMPLETE')
