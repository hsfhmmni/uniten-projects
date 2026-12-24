"""Synthetic sensitivity only. Shared paths per condition, fixed seed and no outcome data."""
import random,math
from statistics import median,fmean
def signal(x,e):
    z=[abs(x[t]/x[t-12]-1) for t in range(e-24,e+1)]
    return sum((v>z[-1])-(v<z[-1]) for v in z[:-1])/24

def case(rng,shock,n=107):
    y=[]
    g=0.
    for t in range(n+62):
        g=.9*g+rng.gauss(0,.006)
        s=rng.gauss(0,.05) if rng.random()<shock else 0
        y.append(10000*math.exp(.002*t+g+s+.06*math.sin(t*math.tau/12)+rng.gauss(0,.008)))
    smooth=[y[0]]
    for v in y[1:]:smooth.append(.5*v+.5*smooth[-1])
    proxies=dict(identity=y,MA3=[fmean(y[max(0,t-2):t+1]) for t in range(len(y))],
                 EWMA=smooth,lag1=[y[0]]+y[:-1],noise=[math.exp(rng.gauss(0,.05)) for _ in y])
    residual={}
    errors={k:[] for k in ['C0','CE',*proxies]}
    for o in range(42,len(y)-3):
        e=o-3
        S=y[o-9]
        delta=S*y[e]/y[e-12]-S
        ls=sum(abs(y[t]-y[t-12]) for t in range(e-11,e+1))
        lg=sum(abs(y[t]-y[t-12]*y[t-6]/y[t-18]) for t in range(e-11,e+1))
        p=.5+.25*(ls-lg)/(ls+lg)
        z=signal(y,e)
        f0=S+delta*(p+z/8)
        residual[o+3]=y[o+3]-f0
        if o<59:continue
        c=median(residual[t] for t in range(e-11,e+1))
        forecasts=dict(C0=f0,CE=S+delta*(p+z/4))
        forecasts.update({k:S+delta*(p+z/8+signal(x,e)/8) for k,x in proxies.items()})
        for k,v in forecasts.items():errors[k].append(abs(y[o+3]-max(0,v+c)))
    assert all(len(v)==n for v in errors.values())
    m={k:fmean(v) for k,v in errors.items()}
    assert abs(m['identity']-m['CE'])<1e-9
    return {k:m[k]<min(m['C0'],m['CE'])-1e-9 for k in proxies}
if __name__=='__main__':
    for shock in [0,.15]:
        rng=random.Random(1214)
        runs=[case(rng,shock) for _ in range(300)]
        print('shock',shock,'wins of 300, 107 targets each',{k:sum(r[k] for r in runs) for k in runs[0]})
