"""The only exploratory A2 diagnostic. No alternate arm, window or tail."""
from math import cos,sin,tau,hypot,fsum,sqrt,isfinite
from statistics import fmean,pstdev
import hashlib,json

from .core import NAMES, checked, compact, dates, gain, require, summary

AREAS=('US','CA','DE','FR','ES','IT','NL','PL','SE','FI')
FULL=dates('1977-12',586)
PANEL=dates('2012-12',166)


def _scaled(r):
    return 100*gain(r)/r['S']


def _t4(t):
    # Two-tail probability: (1-u)^2(2+u)/2, u=|T|/sqrt(4+T²).
    h=hypot(2,t)
    return .5*(4/h/(h+abs(t)))**2*(2+abs(t)/h)


def _diagnostic(x,review):
    out=dict(n=len(x),flags=[],T=None,p=None,interval=None,calibrated=False,
             scope='exploratory fixed smoothing only')
    flags=out['flags']
    if len(x)!=586 or not all(isfinite(v) for v in x):
        flags.append('incomplete or nonfinite X')
        return out
    fingerprint=hashlib.sha256(json.dumps(list(zip(FULL,x)),allow_nan=False,
                                separators=(',',':')).encode()).hexdigest()
    out['series_sha256']=fingerprint
    if not isinstance(review,dict) or not (
        review.get('series_sha256')==fingerprint and
        all(type(review.get(k)) is str and review[k].strip()
            for k in ('reviewer','evidence','assessment')) and
        all(review.get(k) is True for k in ('independent','continuity','weak_dependence')) and
        review.get('instability') is False):
        flags.append('no matching independent written support')
    else:
        out['review']=review
    if isinstance(review,dict) and review.get('instability') is True:
        flags.append('documented instability')
    n=len(x)
    mu=fmean(x)
    z=[a-mu for a in x]
    s=pstdev(x)
    ms=fmean(a*a for a in x)
    ss=fsum(a*a for a in z)
    means=[fmean(v) for v in (x[:293],x[293:])]
    sds=[pstdev(v) for v in (x[:293],x[293:])]
    out.update(mean=mu,sd=s,half_means=means,half_sds=sds,mean_square=ms,acf={})
    if min(sds)==0:
        flags.append('zero half SD')
    elif max(sds)>2*min(sds):
        flags.append('half SD ratio above two')
    if ss==0 or ms==0 or s==0:
        flags.append('no variation')
        return out
    if abs(means[0]-means[1])>=.5*s:
        flags.append('half mean shift')
    for k in (1,3,6,12,24):
        corr=fsum(z[t]*z[t-k] for t in range(k,n))/ss
        out['acf'][str(k)]=corr
        if abs(corr)>=.5:
            flags.append('correlation at lag '+str(k))
    power=0.
    for j in (1,2):
        re=fsum(cos(tau*j*t/n)*a for t,a in enumerate(z))
        im=fsum(-sin(tau*j*t/n)*a for t,a in enumerate(z))
        power+=re**2+im**2
    v=power/(2*n)
    out['V']=v
    if not isfinite(v) or v<=1e-12*ms:
        flags.append('degenerate spectrum')
        return out
    se=sqrt(v/n)
    t=mu/se
    out.update(T=t,se=se)
    if not flags:
        d=2.776445105*se
        out.update(calibrated=True,p=_t4(t),interval=[mu-d,mu+d])
    return out


def _period(rows):
    return dict(start=rows[0]['target'],end=rows[-1]['target'],
                mean_x=fmean(map(_scaled,rows)),**compact(rows))


def extended(revised,monthend,review=None):
    a=checked(revised,FULL)
    b=checked(monthend,dates('2017-12',107))
    matched=sorted(set(a)&set(b))
    require(matched==dates('2017-12',106),'joint calendar')
    common_a=_period([a[k] for k in matched])
    common_b=_period([b[k] for k in matched])
    years={};epochs={}
    for r in revised:
        year=int(r['target'][:4])
        years.setdefault(str(year),[]).append(r)
        epochs.setdefault(str(max(1977,year//10*10)),[]).append(r)
    x=list(map(_scaled,revised))
    require(all(isfinite(v) for v in x),'nonfinite scale')
    return dict(summary=summary(revised),mean_x=fmean(x),
                monthly=[dict(target=r['target'],D=gain(r),X=v) for r,v in zip(revised,x)],
                annual={k:dict(**_period(rows),partial=len(rows)!=12) for k,rows in years.items()},
                epochs={k:_period(rows) for k,rows in epochs.items()},
                trailing60={FULL[i]:fmean(x[i-59:i+1]) for i in range(59,len(x))},
                joint_editions=dict(targets=matched,revised_both_inputs_and_truth=common_a,
                                    dated_asof_and_first_truth=common_b,
                                    gain_difference=common_a['mean_gain']-common_b['mean_gain']),
                diagnostic=_diagnostic(x,review))


def panel(areas,revised):
    require(set(areas)==set(AREAS),'panel withheld: incomplete or unexpected membership')
    us=checked(revised,FULL)
    for area in AREAS:
        checked(areas[area],PANEL)
    require(all(all(r[k]==us[r['target']][k] for k in (*NAMES,'Y')) for r in areas['US']),
            'panel withheld: US equivalence failed')
    results={}
    for area in AREAS:
        rows=areas[area]
        avg=fmean(map(_scaled,rows))
        require(isfinite(avg),'invalid scale')
        results[area]={'n':166,'mean_x':avg,
                       'paired_mae':{k:fmean(abs(r['Y']-r[k]) for r in rows) for k in ('C0','C1')}}
    monthly={t:fmean(_scaled(areas[k][i]) for k in AREAS) for i,t in enumerate(PANEL)}
    years={}
    for t,x in monthly.items():
        years.setdefault(t[:4],[]).append(x)
    means=[r['mean_x'] for r in results.values()]
    return dict(areas=results,n_dates=len(monthly),average=fmean(monthly.values()),monthly=monthly,
                annual={k:dict(n=len(v),mean=fmean(v),partial=len(v)!=12) for k,v in years.items()},
                positive=sum(x>0 for x in means),negative=sum(x<0 for x in means),
                ties=means.count(0))
