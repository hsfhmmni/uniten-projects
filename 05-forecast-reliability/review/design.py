"""Only simulated paired losses. Run from any directory with NumPy and SciPy."""
import sys
from pathlib import Path
from itertools import product
import numpy as np
import scipy
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from framework.significance import diebold_mariano

print('VERSIONS',np.__version__,scipy.__version__)
# Rational grid of rank extremes, ties and 12-month error balance.
grid=np.arange(-24,25)/24
B,Y,I=np.meshgrid(grid,grid,grid)
P=.5+.25*B
E=P+.25*Y
M=P+.125*(Y+I)
N=P+.125*Y
assert E.min()>=0 and M.min()>=0 and E.max()<=1 and M.max()<=1
assert np.allclose(M-E,(I-Y)/8)
assert np.allclose(M-N,I/8)
assert np.max(np.abs(M-E))<=.25+1e-12
assert np.allclose(M[I==Y],E[I==Y])
for s,g,y in product([90,100,110],repeat=3):
    def loss(w):
        return np.abs(y-(s+w*(g-s)))
    assert np.max(np.abs(loss(E)-loss(M)))<=abs(g-s)/4+1e-12
    assert np.allclose(loss(E)-loss(M),(loss(E)-loss(N))+(loss(N)-loss(M)))
print('BOUNDS',M.size,'weight cases;',27*M.size,'loss cases')

def variance_factor(n,r):
    return (n+2*sum((n-k)*r**k for k in range(1,n)))/n**2

for n in [12,48]:
    for r in [0,.3,.6,.8]:
        v=variance_factor(n,r)
        print('PRECISION',n,r,round(1/v,2),round((norm.ppf(.975)+norm.ppf(.8))*np.sqrt(v),3))

rng=np.random.Generator(np.random.PCG64(50401))
for rho in [0,.3,.6,.8]:
    z=rng.standard_normal((10000,48))
    for t in range(1,48):
        z[:,t]=rho*z[:,t-1]+np.sqrt(1-rho**2)*z[:,t]
    for mu in [0,.25,.5]:
        # Both absolute losses are nonnegative. Only their difference enters the test.
        rows=[diebold_mariano(np.maximum(d,0),np.maximum(-d,0),horizon=3) for d in z+mu]
        p=np.array([r.p_value for r in rows])
        diff=np.array([r.difference for r in rows])
        hit=p<.05
        print('SIM',rho,mu,len(p),int(hit.sum()),int((hit&(diff>0)).sum()),
              int((hit&(diff<0)).sum()),int((~np.isfinite(p)).sum()))
