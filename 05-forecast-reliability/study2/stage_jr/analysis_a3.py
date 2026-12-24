"""Prospective A3 overlay. Never call the legacy extended diagnostic."""
from pathlib import Path
import sys, math
from statistics import fmean
ROOT = Path(__file__).resolve().parent
J = ROOT.parent/'stage_j'
sys.path.insert(0,str(J))
import pipeline as p
from models import details
from independent.reference import inspect
from metrics import historical, clocks, panel
from metrics.core import checked, model, level, gain, dates
from metrics.extended import FULL, AREAS, _period, _scaled
from custody import month, number, encode
from pipeline import check

EDITION_WARNING=('US 2025 edition break. The revised file holds January to December 2025 sales that the '
                 'October 2026 monthly issue later replaced, by up to 3,529.273 GWh. They are outcomes for '
                 '2025 targets, seasonal anchors for January to September 2026 targets and inputs to later '
                 'forecasts. The dated arm uses first prints instead.')

def predict(blocks,d,sep=False):
    x=details(blocks,d,sep)
    ref=inspect(blocks,d,sep)
    def fitted(info):
        out=dict(info['forecast'])
        if not sep:
            total=out['E']+info['shift0']
            check(math.isfinite(total),'CE overflow')
            out['CE']=max(0.,total)
        return out
    result,expected=fitted(x),fitted(ref)
    check(result.keys()==expected.keys() and all(math.isclose(v,expected[k],rel_tol=1e-12,
          abs_tol=1e-8) for k,v in result.items()),'reference disagreement')
    return dict(result,floor0=x['floor0'],floor1=x['floor1'])

def replay(db,records):
    out={}
    for (a,c,d,w),plan in sorted(p.plans(records).items()):
        extra=(a,d,w) in [('MY',2,12),('monthend',3,12)]
        for sep in ([False,True] if extra else [False]):
            table={}
            for o,stamp in plan:
                blocks,h=p.window(o,d,w,db.reader(a,c,d))
                check(h==stamp,'history mismatch')
                table[month(o+3)]=predict(blocks,d,sep)
            out[a,c,d,w,sep]=table
    return out

def comparison(rows):
    if not rows:
        return {'n':0}
    checked(rows)
    for r in rows:
        level(r['CE'])
    fields=('mae','maximum','worst_four')
    models={}
    for k in ('C0','CE','C1'):
        stats=model(rows,k)
        models[k]={f:stats[f] for f in fields}
    return dict(n=len(rows),models=models,
                gain={k:fmean(gain(r,k) for r in rows) for k in ('C0','CE')})

def revised(rows,hist):
    a=checked(rows,FULL)
    b=checked(hist,dates('2017-12',107))
    common=sorted(set(a)&set(b))
    check(common==dates('2017-12',106),'joint dates')
    u,v=(_period([data[t] for t in common]) for data in (a,b))
    x=[_scaled(r) for r in rows]
    check(all(map(math.isfinite,x)),'scale')
    private=dict(monthly=[(r['target'],gain(r),z) for r,z in zip(rows,x,strict=True)],
                 trailing60=[fmean(x[i-59:i+1]) for i in range(59,len(x))])
    for key,group in [('annual',lambda y:y),('epoch',lambda y:max(1977,y//10*10))]:
        bins={}
        for r in rows:
            bins.setdefault(group(int(r['target'][:4])),[]).append(r)
        private[key]={str(y):dict(**_period(g),partial=key=='annual' and len(g)!=12)
                      for y,g in bins.items()}
    public=dict(mean_x=fmean(x),revised=u,dated=v,gain_difference=u['mean_gain']-v['mean_gain'],
                warning=EDITION_WARNING)
    return public,private

def restricted(full):
    """H12 summaries only. Block means and per-month revision rows would expose monthly gains."""
    out=dict(full)
    out['omission']={w:dict(block_count=len(v['blocks']),**{k:v[k] for k in ('minimum','maximum','positive_share')})
                     for w,v in full['omission'].items()}
    if 'outcome_revision' in full:
        out['outcome_revision']={k:full['outcome_revision'][k]
                                 for k in ('first','later','changed','missing','missing_count')}
    return out

def reports(matrix,ys,revisions,official,omitted):
    cells={}
    controls={}
    for key,table in matrix.items():
        a,c,d,w,sep=key
        rows=[dict(target=t,Y=ys[a,c,t],**pred,**({'official':official[t]} if a=='preoutlook' else {}))
              for t,pred in table.items()]
        cells[key]=rows
        if not sep:
            controls[f'{a}/{c}/{d}/{w}']=comparison(rows)
    result={'matched_controls':controls,
            'interpretation':('C1 versus C0 and CE compares fixed rules only. Electricity smoothing alone '
             'beat both in 199 of 300 artificial no-shock histories using three-month means. '
             'A win cannot establish unique manufacturing information. Malaysian CE pools '
             '27 development, 12 exposed and 6 provisional months.')}
    detail={}
    for arm,c,d in [('MY','MY',2),('monthend','US',3)]:
        main=cells[arm,c,d,12,False]
        variants={f'{l}/{w}':v for (a,_,l,w,s),v in cells.items()
                  if a==arm and not s and (l,w)!=(d,12)}
        rev={} if arm=='MY' else {r['target']:revisions[r['target']] for r in main if r['target'] in revisions}
        detail[arm]=historical(main,arm,variants,cells[arm,c,d,12,True],rev,
                               {k:omitted.get((arm,k),{}) for k in variants})
        result[arm]=restricted(detail[arm])
    hist=cells['monthend','US',3,12,False]
    pre=cells['preoutlook','US',4,12,False]
    checked(pre,dates('2018-02',105))
    result['clocks']=clocks(hist,pre)
    result['clocks']['note']='EIA 2023 retail sales model includes industrial production. https://www.eia.gov/analysis/handbook/pdf/STEO_Electricity_Consumption.pdf'
    rev=cells['revised_us','US',3,12,False]
    result['extended'],private=revised(rev,hist)
    areas={c:v for (a,c,d,w,s),v in cells.items() if a=='panel'}
    check(all(x['CE']==y['CE'] for x,y in zip(areas['US'],rev[-166:],strict=True)),'panel CE')
    full=panel(areas,rev)
    result['panel']={k:full[k] for k in ('areas','n_dates','average','positive','negative','ties')}
    private['panel']=full
    private['historical']=detail
    return dict(release=result,private=private)
