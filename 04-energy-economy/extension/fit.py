"""Phase 09 exploratory extension. See PLAN.md. No changes to the registered code."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import io
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

P = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'src'))
FROZEN = {
    "annual_predictions": "9a36463b456cd2f3c79d14fdd2d5eaaff4ce6aa4366a062b052c1e97ccd484c8",
    "errors": "2d44b79a503e0181221f19d5c081a827f1447fe4f3ed8bd9297a2850d91d0c5e",
    "gains": "9faec88c702cf021d26430923a8f52992e74cd64657ce2bd5b12dc5a29b564bb",
    "monthly_predictions": "de5e19cabd1f586443065d5066a77e39d99c534903b3729c43ef142b945bf869",
    "tests": "6f8369fda92e03eb68db0198f62dbfb11c7a3205a17bb20034eb6759c9bf2f2d"
}


def originals():
    text = (P/'FORECASTS.md').read_text(encoding='utf8')
    blocks = [s.split('```')[0].lstrip() for s in text.split('```csv')[1:]]
    names = ['annual_predictions','monthly_predictions','errors','gains','tests']
    assert len(blocks)==len(names)
    for key,data in zip(names,blocks):
        assert hashlib.sha256(data.encode()).hexdigest()==FROZEN[key],key
    return [pd.read_csv(io.StringIO(data),float_precision='round_trip') for data in blocks[:2]]


def inputs():
    import prepare as prep
    manifest = json.loads((P/'validation/phase5-manifest.json').read_text())
    assert prep.digest(P/'settings.json')==manifest['settings_sha256']
    m = prep.monthly()
    for key in ('monthly','monthly_changes','windows'):
        assert manifest['tables'][key]==prep.inventory[key]
    return m


def features(y,temp,real,fake,dates,h,b):
    i = dates-h-b
    assert min(i)>=11
    a = np.column_stack([y[i-j] for j in (0,1,2,11)])
    angle = 2*np.pi*(dates%12+1)/12
    base = np.column_stack([a,temp[dates-h-1],np.sin(angle),np.cos(angle)])
    econ = np.column_stack([real[i],real[i-2]])
    return {'A':a,'B':base,'C':np.column_stack([a,econ]),'D':np.column_stack([base,econ]),
            **{f'E{j+1:02}':np.column_stack([a,v[i],v[i-2]]) for j,v in enumerate(fake)}}


def fit(args):
    h,b,t,y,temp,real,fake = args
    end = t-h-b
    train = np.arange(h+b+11,end+1)
    assert len(train)>=18 and train[-1]==end
    dates = np.append(train,t)
    x = features(y,temp,real,fake,dates,h,b)
    def mask(v,cut):
        a = v.copy()
        a[...,cut+1:] = np.nan
        return a
    replay = features(mask(y,end),mask(temp,t-h-1),mask(real,end),mask(fake,end),dates,h,b)
    label = y[train]
    np.testing.assert_array_equal(label,mask(y,end)[train])
    season = max(i for i in range(end+1) if i%12==t%12)
    scale = np.mean(abs(y[12:end+1]-y[:end-11]))
    assert scale>0 and end>=12 and y[end-12]>0
    row = dict(date=str(pd.Period('2018-01',freq='M')+int(t)),h=h,delay=b,n=len(train),
               actual=y[t],scale=scale,seasonal=y[season],growth=y[season]*y[end]/y[end-12])
    for arm,values in x.items():
        np.testing.assert_array_equal(values,replay[arm])
        assert np.isfinite(values).all()
        X,test = values[:-1],values[-1:]
        ridge = make_pipeline(StandardScaler(),Ridge(alpha=1.,fit_intercept=True))
        row['ridge_'+arm] = ridge.fit(X,label).predict(test)[0]
        forest = []
        for seed in range(5):
            model = RandomForestRegressor(n_estimators=100,max_depth=4,min_samples_leaf=3,
                    max_features=1.0,criterion='squared_error',bootstrap=True,random_state=seed,n_jobs=1)
            value = model.fit(X,label).predict(test)[0]
            forest.append(value)
            row[f'seed{seed}_'+arm] = value
        row['forest_'+arm] = np.mean(forest)
    return row


def main():
    h = int(sys.argv[2])
    assert h in [1,3,6,12]
    _,old = originals()
    m = inputs()
    y,temp,index = [m[k].to_numpy() for k in ['local','temperature','M']]
    fake = np.random.default_rng(99).standard_normal((20,84)).cumsum(axis=1)
    tasks = [(h,b,t,y,temp,index,fake) for b in [2,3] for t in range(60,84)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        frame = pd.DataFrame(list(pool.map(fit,tasks)))
    assert len(frame)==48 and not frame.isna().any().any()
    if h!=6:
        prior = old[old.h==h].reset_index(drop=True)
        assert frame[['date','delay']].equals(prior[['date','delay']])
        for k,j in [('seasonal','seasonal'),('actual','actual'),('n','n_train'),
                    ('ridge_B','ridge'),('forest_B','forest'),('ridge_D','ridge_M'),('forest_D','forest_M')]:
            np.testing.assert_allclose(frame[k],prior[j],atol=1e-6,rtol=0)
        print('PASS all paired Phase 07 predictions',h)
    frame.to_csv(f'run{h}.csv',index=False)
    print('PASS masked data and complete paired inputs',h,len(frame))


if __name__=='__main__':
    main()
