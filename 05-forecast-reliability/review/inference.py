"""Run the separate Stage A simulation plan. No file inputs."""
import math
import numpy as np
from scipy.stats import t

n, reps = 48, 20000
rng = np.random.Generator(np.random.PCG64(52101))

def ar(r, heavy=False):
    x = (rng.standard_t(4, (reps,n))/np.sqrt(2) if heavy
         else rng.standard_normal((reps,n)))
    for j in range(1,n):
        x[:,j] = r*x[:,j-1]+np.sqrt(1-r*r)*x[:,j]
    return x

def scenarios():
    for r in [0,.3,.6,.8,.9]:
        yield 'AR'+str(r), ar(r)
    for k in [3,5]:
        x = rng.standard_normal((reps,n+k-1))
        yield 'MA'+str(k), np.lib.stride_tricks.sliding_window_view(x,k,axis=1).sum(2)/np.sqrt(k)
    yield 'season', (ar(0)+np.tile(rng.standard_normal((reps,12)),(1,4)))/np.sqrt(2)
    yield 'heavy', ar(.6,True)
    yield 'signAR', np.sign(ar(.8))
    yield 'sign5', np.repeat(rng.choice([-1.,1.],(reps,10)),5,axis=1)[:,:n]

def wilson(count):
    z=1.95996398454
    p=count/reps
    d=1+z*z/reps
    a=(p+z*z/(2*reps))/d
    b=z*np.sqrt(p*(1-p)/reps+z*z/(4*reps**2))/d
    return round(100*(a-b),3),round(100*(a+b),3)

for label,x in scenarios():
    mean=x.mean(axis=1)
    power=abs(np.fft.rfft(x-mean[:,None],axis=1)[:,1:7])**2/n
    se=[np.sqrt(power[:,:m].mean(1)/n) for m in (1,3,6)]
    se.append(x.reshape(reps,4,12).mean(2).std(1,ddof=1)/2)
    for name,s,df in zip(['F1','F3','F6','G4'],se,[2,6,12,3]):
        ok=np.isfinite(s)&(s>1e-12)
        counts=[int(np.count_nonzero(ok & (abs(mean+u)>t.ppf(.975,df)*s)))
                for u in (0,.25,.5)]
        print('CELL',label,name,*counts,int((~ok).sum()),*wilson(counts[0]))

def radius(k,ratio):
    # Actual gap = 1. ratio is tuning scale divided by actual gap.
    lam=math.sqrt(2*k*math.log(40)/n)/ratio
    return k*math.log(40)/(n*lam)+lam/2

def exact(k,mu):
    q,r=divmod(n,k)
    p=(1+mu)/2
    reject=miss=total=0
    for a in range(q+1):
        for b in range(2 if r else 1):
            mass=math.comb(q,a)*p**a*(1-p)**(q-a)
            if r:
                mass*=p if b else 1-p
            d=(k*(2*a-q)+r*(2*b-1))/n
            total+=mass
            reject+=mass*(abs(d)>radius(k,1))
            miss+=mass*(abs(d-mu)>radius(k,1))
    assert abs(total-1)<1e-10 and miss<=.05+1e-10
    return round(100*reject,6),round(100*miss,6)

for k in (1,5,6):
    print('WIDTH',k,*(round(radius(k,r),6) for r in (.5,1,2)))
    for mu in (0,.25,.5,.75,1):
        print('EXACT',k,mu,*exact(k,mu))
