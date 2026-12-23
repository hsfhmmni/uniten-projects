"""Post-diagnostic sensitivity exercise only. Does not change the registration.
Calibrate a conservative |studentised mean| cutoff on four synthetic nulls.
Hold the cutoff fixed for fresh trials, including deliberately misspecified noise.
"""
import numpy as np

n=48
def generate(rng, phi, reps, noise='normal'):
    z=rng.standard_normal((reps,n))
    if noise=='seasonal':
        # Independent month-of-year shocks repeated across four years.
        z=(z+rng.standard_normal((reps,12))[:,np.arange(n)%12])/np.sqrt(2)
    elif noise=='overlap':
        x=rng.standard_normal((reps,n+2))
        z=(x[:,:n]+x[:,1:n+1]+x[:,2:])/np.sqrt(3)
    elif noise=='heavy':
        z=rng.standard_t(4,(reps,n))/np.sqrt(2)
    for k in range(1,n):
        z[:,k]=phi*z[:,k-1]+np.sqrt(1-phi**2)*z[:,k]
    return z

def score(x):
    return np.sqrt(n)*x.mean(axis=1)/x.std(axis=1,ddof=1)

grid=[0,.3,.6,.8]
cal=np.random.default_rng(50402)
critical=[]
for r in grid:
    c=np.quantile(np.abs(score(generate(cal,r,50000))),.95,method='higher')
    critical.append(c)
    print('CALIBRATE',r,round(c,4))
limit=max(critical)
validation=np.random.default_rng(50403)
for r,noise in [(r,'normal') for r in grid]+[(.45,'normal'),(.9,'normal'),(0,'seasonal'),(.6,'heavy'),(0,'overlap')]:
    sample=generate(validation,r,20000,noise)
    results=[int((abs(score(sample+mu))>limit).sum()) for mu in [0,.25,.5]]
    print('FRESH',r,noise,20000,*results)
