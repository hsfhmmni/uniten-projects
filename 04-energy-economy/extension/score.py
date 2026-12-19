"""Score frozen annual forecasts and the separate monthly extension. No refitting."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from fit import P, originals
sys.path.insert(0,str(P.parent))
from framework.significance import diebold_mariano, holm

out = Path('results')
out.mkdir()
annual, prior = originals()
frames = [pd.read_csv(f'run{h}.csv',float_precision='round_trip') for h in (1,3,6,12)]
pred = pd.concat(frames,ignore_index=True)
assert len(pred)==192 and not pred.duplicated(['date','h','delay']).any()


def save(name,frame,echo=True):
    f = out/(name+'.csv')
    frame.to_csv(f,index=False)
    if echo:
        print('BEGIN',name)
        print(f.read_text(),end='')
        print('END',name)


def metrics(actual,yhat,scale):
    miss = abs(np.asarray(actual)-np.asarray(yhat))
    assert np.all(scale>0) and np.all(abs(actual)>0) and np.isfinite(miss).all()
    return np.array([miss.mean(),np.sqrt(np.mean(miss**2)),
                     100*np.mean(miss/abs(actual)),np.mean(miss/scale)])


def yearly():
    # X is reported in whole ktoe. Check the recovered growth against all frozen targets.
    text = (P/'RESULTS.md').read_text(encoding='utf8').split('06G · National annual series</summary>')[1]
    lines = [s.split('|') for s in text.split('</details>')[0].splitlines() if s.startswith('| ')]
    x = pd.Series({int(v[1]):float(v[3]) for v in lines[2:]})
    assert x.index.tolist()==list(range(1980,2025))
    growth = 100*np.log(x/x.shift(1))
    np.testing.assert_allclose(growth.loc[2005:],annual.actual,atol=1e-10,rtol=0)
    scales = [growth.loc[1981:t-2].diff().abs().mean() for t in annual.year]
    rows = []
    for arm in ['zero','baseline','Q6A','Q6B']:
        for period,ix in [('full',slice(None)),('2005-14',slice(0,10)),('2015-24',slice(10,20))]:
            scores = metrics(annual.actual.to_numpy()[ix],annual[arm].to_numpy()[ix],np.array(scales)[ix])
            rows.append([arm,period,*scores])
    save('annual',pd.DataFrame(rows,columns=['arm','period','MAE','RMSE','MAPE','MASE']))
    save('annual_scale',annual.assign(scale=scales))


def run():
    yearly()
    rows, placebo, checks, stability = [],[],[],[]
    for (h,b),f in pred.groupby(['h','delay']):
        assert f.date.tolist()==pd.period_range('2023-01','2024-12',freq='M').astype(str).tolist()
        actual = f.actual.to_numpy()
        scale = f.scale.to_numpy()
        def key(model,arm):
            return arm if arm in ('growth','seasonal') else model+'_'+arm
        def score(column,ix=slice(None)):
            return metrics(actual[ix],f[column].to_numpy()[ix],scale[ix])
        ref = score('seasonal')[2]
        for model in ['ridge','forest']:
            full = {}
            for arm in ['seasonal','growth','A','B','C','D']+[f'E{i:02}' for i in range(1,21)]:
                k = key(model,arm)
                result = score(k)
                first = score(k,slice(0,12))
                second = score(k,slice(12,24))
                spread = 0.
                if model=='forest' and arm not in ('seasonal','growth'):
                    seeds = [f'seed{i}_'+arm for i in range(5)]
                    np.testing.assert_allclose(f[k],f[seeds].mean(axis=1),atol=1e-8,rtol=0)
                    spread = np.std([score(s)[2] for s in seeds])
                full[arm] = np.r_[result,first,second,abs(first[2]-second[2])/ref,spread/ref]
            temp = np.array([full[f'E{i:02}'] for i in range(1,21)])
            full['E'] = temp.mean(axis=0)
            for arm in ['seasonal','growth','A','B','C','D','E']:
                if model=='forest' and arm in ['seasonal','growth']:
                    continue
                rows.append([h,b,'rule' if arm in ['seasonal','growth'] else model,arm,*full[arm]])
            fake = temp[:,0]
            placebo.append([h,b,model,*np.quantile(fake,[0,.5,1]),int((fake<=full['C'][0]).sum()),
                            full['C'][0],full['A'][0],full['E'][0]])
            for idx,vals in enumerate(temp):
                stability.append([h,b,model,idx+1,*vals])
            if b==2 and h in [1,3,6]:
                for base,arm in [('A','C'),('growth','D')]+([('B','D')] if h==6 else []):
                    loss=lambda a: abs(actual-f[key(model,a)].to_numpy())
                    assert len(actual)>=max(20,3*h)
                    diff,stat,p = diebold_mariano(loss(base),loss(arm),horizon=int(h))
                    np.testing.assert_allclose(diff,full[base][0]-full[arm][0],atol=1e-9)
                    checks.append([h,model,base,arm,diff,stat,p])
    names = [v+suffix for suffix in ('','_23','_24') for v in ('MAE','RMSE','MAPE','MASE')]
    names += ['year_range_ratio','seed_sd_ratio']
    save('scores',pd.DataFrame(rows,columns=['h','delay','model','arm',*names]))
    save('placebo',pd.DataFrame(placebo,columns=['h','delay','model','min','median','max','as_good_as_C','C','A','mean_E']))
    save('individual_controls',pd.DataFrame(stability,columns=['h','delay','model','replicate',*names]),False)
    assert len(checks)==14
    dm = pd.DataFrame(checks,columns=['h','model','base','candidate','gain','stat','p'])
    dm['holm_p'] = np.where(dm.p.notna(),holm(dm.p.fillna(1).to_numpy()),np.nan)
    save('tests',dm)
    save('monthly',pred.iloc[:,:8].join(pred[[model+'_'+arm for model in ['ridge','forest'] for arm in 'ABCD']]))
    save('seed_predictions',pred,False)
    print('COMPLETE 192 forecasts, 20 placebo paths per pair, 14 Holm slots')


if __name__=='__main__':
    run()
