"""Phase 12 audit and single locked historical pilot. No tuning or live tests."""
import csv, hashlib, io, json, math, statistics, subprocess, sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'stage_b'),str(P/'stage_c')]
import prepare as src
from timeline import month, label, inputs, END
from methods import forecast, paired, replay
import pandas as pd

if not __debug__: raise RuntimeError('Assertions required')
def git(*args):
    return subprocess.check_output(['git',*args],cwd=P.parent).decode().strip()
def read(file): return json.loads((P/file).read_text())
plan=read('stage_d/plan.json')
rules=src.rules
cal=rules['calendar']
delays=[cal['primary']]+cal['sensitivity']
assert delays==plan['delays'] and cal['horizon']==3
assert read('settings_v1_1.json')['pilot_tests'] is False
assert read('settings_v1_1.json')['decision']=='descriptive_only'
assert rules['secondary']==list('SGAP') and rules['primary']['control']=='E' and rules['primary']['candidate']=='M'
assert plan['periods']=={k:cal['periods'][k] for k in plan['periods']}
assert src.spec['source_tree']==plan['source_tree']
for directory in ('stage_b','stage_c','supplement','settings.json','settings_v1_1.json','PREREGISTRATION.md','METHOD_V1_1.md'):
    assert not git('diff','--name-only',plan['base'],'HEAD','--',P.name+'/'+directory)
dates={(r['publication'],r['month']):r['published'] for r in csv.DictReader(io.StringIO(src.verified('dates').read().decode()),delimiter='\t')}
start,end=month('2025-01'),month('2026-06')
def convert(series):
    return {month(str(k)):float(v) for k,v in series.items()}

def development():
    df,early,_=src.integrate()
    for name,frame in [('development',df),('early_manufacturing',early)]:
        raw=frame.to_csv(index_label='month',lineterminator='\n').encode()
        assert hashlib.sha256(raw).hexdigest()==read('stage_b/output_hashes.json')['development'][name+'.csv']
    return convert(df.local),convert(df.manufacturing_2015_100)

def validate(x,last):
    if set(x)!=set(range(month('2018-01'),last+1)) or any(not math.isfinite(v) or v<=0 for v in x.values()):
        raise ValueError('Invalid observation or calendar')

def view(t,b,d,y,m):
    assert month('2022-01')<=t<=end and [b,d] in delays
    e,i=t-3-b,t-3-d
    # 25 annual ratios require the continuous 37-month history.
    past=[(j,j-3,j-12,j-3-b,j-15-b) for j in range(e-11,e+1)]
    return ({k:y[k] for k in range(e-36,e+1)},{k:m[k] for k in range(i-36,i+1)},past)

def predict(t,b,d,y,m):
    v=view(t,b,d,y,m)
    f,info=forecast(t,b,d,v)
    for poison in [False,True]:
        def masked(x,k): return {j:a if j<=k else -1 for j,a in x.items() if j<=k or poison}
        u=view(t,b,d,masked(y,t-3-b),masked(m,t-3-d))
        assert v==u and forecast(t,b,d,u)==(f,info)
    assert all(math.isfinite(x) and x>0 for x in f.values())
    assert all(k<=t-3-b for k in v[0]) and all(k<=t-3-d for k in v[1])
    bulletin=dates.get(('MSB',info['last_y']),'')
    ipi=dates['IPI',info['last_m']]
    if t>=start: assert bulletin and ipi
    assert max(bulletin,ipi)<=info['origin'][:10]
    return dict(b=b,d=d,**info,**f,bulletin=bulletin,ipi=ipi)

def score(r,actual):
    x=dict(r,actual=actual)
    for k in 'SGAPEMN': x['loss_'+k]=abs(x[k]-actual)
    for a,b in plan['pairs']: x[a+b]=x['loss_'+a]-x['loss_'+b]
    return x

def summaries(rows):
    result=[]
    for name,(lo,hi) in plan['periods'].items():
        rr=[r for r in rows if lo<=r['target']<=hi]
        assert [r['target'] for r in rr]==[label(k) for k in range(month(lo),month(hi)+1)]
        for pair in plan['pairs']:
            stats=paired(rr,pair)
            assert math.isclose(stats['control_mae']-stats['candidate_mae'],stats['saving'],abs_tol=1e-9)
            assert stats['wins']+stats['ties']+stats['losses']==len(rr)
            result.append(dict(period=name,b=rr[0]['b'],d=rr[0]['d'],pair=pair,**stats))
    return result

def audit(y,m):
    validate(y,END)
    validate(m,END)
    grid=list(csv.DictReader((P/'results_c/grid.csv').open()))
    for b,d in delays:
        rows=[]
        for t in range(month('2022-01'),END+1):
            assert view(t,b,d,y,m)==inputs(t,b,d,y,m)
            r=score(predict(t,b,d,y,m),y[t])
            old,_=replay(t,b,d,y,m,y)
            assert all(r[k]==v for k,v in old.items())
            rows.append(r)
        ref=next(r for r in grid if r['path']=='archive' and (int(r['b']),int(r['d']))==(b,d))
        assert abs(paired(rows,'EM')['saving']-float(ref['EM_common']))<.000001
    print('PASS 180 historical replays and all five archive controls')
    for bad in [0,-1,float('inf'),float('nan'),None]:
        x=y.copy()
        if bad is None: del x[END]
        else: x[END]=bad
        try: validate(x,END)
        except ValueError: continue
        raise AssertionError('Invalid input accepted')
    for k in range(start,end+1):
        y[k]=12000.+k%97
        m[k]=110.+k%11
    for b,d in delays:
        rows=[score(predict(t,b,d,y,m),y[t]) for t in range(start,end+1)]
        assert len(summaries(rows))==21
        assert rows[0]['origin'].startswith('2024-10-31') and rows[3]['origin'].startswith('2025-01-31')
        assert rows[-1]['origin'].startswith('2026-03-31')
        if b==d==2:
            assert rows[0]['last_y']==rows[0]['last_m']=='2024-08'
            assert rows[-1]['last_y']==rows[-1]['last_m']=='2026-01'
    const=dict.fromkeys(y,10.)
    for t in range(start,end+1):
        r=predict(t,2,2,const,const)
        assert r['B']==r['Zy']==r['Zi']==0 and all(r[k]==10 for k in 'SGAPEMN')
    assert all(r['percent'] is None and r['ties']==r['n'] for r in summaries([score(predict(t,2,2,const,const),10) for t in range(start,end+1)]))
    print('PASS synthetic 90 origins, masks, nested periods, tie handling, invalid inputs and output schema')
def publish(name,rows):
    file=Path('results')/(name+'.csv')
    with file.open('x',newline='') as dst:
        writer=csv.DictWriter(dst,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('DIGEST',name,hashlib.sha256(file.read_bytes()).hexdigest())
    for line in file.read_text().splitlines(): print('FILE_'+name,line)

def evaluate(y,m):
    marker=P/'stage_d/OPEN'
    lock=marker.read_text().strip()
    assert git('rev-parse','HEAD^')==lock
    assert git('diff','--name-only',lock,'HEAD')==P.name+'/stage_d/OPEN'
    assert git('log','--format=%H','--',P.name+'/stage_d/OPEN')==git('rev-parse','HEAD')
    print('LOCK',lock)
    raw=pd.read_parquet(src.verified('electricity'))
    e=src.indexed(raw.pivot(index='date',columns='sector',values='consumption')[['local']].reset_index(),'2018-01','2026-06')
    raw=pd.read_parquet(src.verified('manufacturing'))
    i=src.indexed(raw.loc[(raw.section=='C') & (raw.series=='abs'),['date','index']],'2015-01','2026-10')
    y.update({k:v for k,v in convert(e.local).items() if start<=k<=end})
    m.update({k:v for k,v in convert(i['index']).items() if start<=k<=end-5})
    validate(y,end)
    validate(m,end-5)
    # Generate and retain all predictions before computing any evaluation loss.
    pred=[predict(t,b,d,y,m) for b,d in delays for t in range(start,end+1)]
    assert len({(r['b'],r['d'],r['target']) for r in pred})==len(pred)==90
    Path('results').mkdir()
    rows=[score(r,y[month(r['target'])]) for r in pred]
    publish('monthly',rows)
    tables=[]
    for b,d in delays:
        tables.extend(summaries([r for r in rows if (r['b'],r['d'])==(b,d)]))
    assert len(tables)==105
    publish('scores',tables)
    print('PASS 90 unique forecasts, 180 future masks, 105 comparisons, nested months reused')

if __name__=='__main__':
    if sys.argv[1:]==['audit']: audit(*development())
    elif sys.argv[1:]==['score']: evaluate(*development())
    else: raise ValueError('Unknown operation')
