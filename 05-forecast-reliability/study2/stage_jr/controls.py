"""A5. All inputs restricted to a single issue. No labels or file access."""
from statistics import fmean
from math import isfinite,isclose,fsum
from calendar import monthrange
from models import details,_signal
from independent.reference import inspect
from pipeline import check
from custody import digest

def days(t):
    return monthrange(t//12,t%12+1)[1]

def history(db,key,o):
    arm,area,d,w,_=key
    e=o-d
    def get(t):
        if arm in ('monthend','preoutlook'):
            value,available=db.sales[t]
            check(available<=o-int(arm=='preoutlook'),'late supplemental electricity')
        else:
            value=db.fixed[arm,area][t][0]
        check(type(value) in (float,int) and isfinite(value) and value>0,'supplemental level')
        return value
    pairs=[(t,get(t)) for t in range(e-47,e+1)]
    return tuple(v for _,v in pairs),digest([key,o,pairs])

def smooth(y,k):
    check(k in (1,3,12) and len(y)==48,'moving window')
    return _signal([fmean(y[t-k+1:t+1]) for t in range(11,48)])

def hw(y,h):
    x=y[-36:]
    L=fmean(x[:12])
    B=0.
    season=[v-L for v in x[:12]]
    for i,v in enumerate(x[12:]):
        j=i%12
        expected=L+B
        new=.2*(v-season[j])+.8*expected
        B=.1*(new-L)+.9*B
        season[j]=.2*(v-expected)+.8*season[j]
        L=new
    return max(0.,L+h*B+season[h-1])

def reference(y,blocks,d):
    # Independent backwards indexing, rank via sign counts, HW via innovation form.
    x=inspect(blocks,d,False)
    out={}
    for k in (3,12):
        m=[fsum(y[-1-i-j] for j in range(k))/k for i in range(37)]
        z=[abs(m[i]/m[i+12]-1.) for i in range(25)]
        rank=sum((v>z[0])-(v<z[0]) for v in z[1:])/24
        f=x['forecast']
        out['CM'+str(k)]=max(0.,f['F0']+x['shift0']+rank*(f['G']-f['S'])/8)
    level=fsum(y[12:24])/12
    slope=0.
    offsets=[v-level for v in y[12:24]]
    for v in y[24:]:
        old=offsets.pop(0)
        err=v-(level+slope+old)
        level+=slope+.2*err
        slope+=.02*err
        offsets.append(old+.2*err)
    out['HW']=max(0.,level+(d+3)*slope+offsets[d+2])
    return out

def added(y,blocks,d):
    check(tuple(blocks[-1][0])==y[-37:],'inconsistent issue')
    x=details(blocks,d)
    S=x['forecast']['S']
    delta=x['forecast']['G']-S
    out={'CM'+str(k):max(0.,S+(x['p']+x['Zy']/8+smooth(y,k)/8)*delta+x['shift0']) for k in (3,12)}
    out['HW']=hw(y,d+3)
    ref=reference(y,blocks,d)
    check(all(isfinite(v) and isclose(v,ref[k],rel_tol=1e-12,abs_tol=1e-8)
              for k,v in out.items()),'A5 reference mismatch')
    return out

def augment(db,key,o,blocks,base,predict):
    a,c,d,w,_=key
    y,stamp=history(db,key,o)
    result=dict(base,**added(y,blocks,d),window_digest=stamp)
    if (a,d,w) in [('MY',2,12),('monthend',3,12)]:
        e=o-d
        def daily(series,end):
            return tuple(v/days(t) for t,v in enumerate(series,end-len(series)+1))
        origins=[*range(e-w-2,e-2),o]
        scaled=tuple((daily(v,k-d),i) for (v,i),k in zip(blocks,origins,strict=True))
        predictions=predict(scaled,d)
        predictions.update(added(daily(y,e),scaled,d))
        result['per_day']={k:v if type(v)==bool else v*days(o+3) for k,v in predictions.items()}
    return result
