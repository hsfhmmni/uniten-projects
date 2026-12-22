"""Stage C. Historical inputs only. N is the neutral diagnostic."""
from timeline import inputs, label, month, close
import math, statistics as st
import numpy as np

start=month('2020-01')
common=month('2022-01')
late=month('2023-01')

def growth(x,k):
    return abs(x[k]/x[k-12]-1)

def signal(x,k):
    u=growth(x,k)
    previous=[growth(x,h) for h in range(k-24,k)]
    return 1-2*sum((a<u)+.5*(a==u) for a in previous)/24

def forecast(t,b,d,view):
    y,m,past=view
    e,i=t-3-b,t-3-d
    assert max(y)==e and max(m)==i
    s=y[t-12]
    g=s*y[e]/y[e-12]
    f=dict(S=s,G=g)
    info=dict(target=label(t),origin=close(t-3),last_y=label(e),last_m=label(i),
              abs_y=growth(y,e),abs_m=growth(m,i))
    if t>=common:
        assert [p[0] for p in past]==list(range(e-11,e+1))
        ls=lg=0.
        for j,o,a,k,h in past:
            assert (o,a,k,h)==(j-3,j-12,j-3-b,j-15-b)
            ls+=abs(y[j]-y[a])
            lg+=abs(y[j]-y[a]*y[k]/y[h])
        B=(ls-lg)/(ls+lg) if ls+lg else 0.
        zy,zi=signal(y,e),signal(m,i)
        p=.5+.25*B
        weights=dict(A=.5,P=p,E=p+.25*zy,M=p+.125*(zy+zi),N=p+.125*zy)
        assert all(0<=w<=1 for w in weights.values())
        info.update(Ls=ls,Lg=lg,B=B,Zy=zy,Zi=zi)
        for name,w in weights.items():
            info['weight_'+name]=w
            f[name]=s+w*(g-s)
    return f,info

def replay(t,b,d,y,m,target):
    v=inputs(t,b,d,y,m)
    f,info=forecast(t,b,d,v)
    masked=inputs(t,b,d,{k:x for k,x in y.items() if k<=t-3-b},
                         {k:x for k,x in m.items() if k<=t-3-d})
    assert v==masked and forecast(t,b,d,masked)==(f,info)
    assert all(math.isfinite(x) and x>0 for x in f.values())
    actual=target[t]
    losses={'loss_'+k:abs(x-actual) for k,x in f.items()}
    r=dict(info,actual=actual,**f,**losses)
    for pair in ['SG']+(['EM','SM','GM','AM','PM','NM'] if 'M' in f else []):
        r[pair]=losses['loss_'+pair[0]]-losses['loss_'+pair[1]]
    return r,v

mean=st.mean
def scores(rows,k):
    errors=[r[k]-r['actual'] for r in rows]
    a=sorted(map(abs,errors))
    return dict(mae=mean(a),rmse=math.sqrt(mean(x*x for x in a)),median=st.median(a),
                bias=mean(errors),maximum=max(a),tail=mean(a[-math.ceil(len(a)/4):]))

def paired(rows,pair):
    a,b=pair
    x=[r[pair] for r in rows]
    s=mean(x)
    left,right=scores(rows,a),scores(rows,b)
    omit=[mean(x[:j]+x[j+1:]) for j in range(len(x))] if len(x)>1 else [None]
    return dict(n=len(rows),saving=s,percent=100*s/left['mae'] if left['mae'] else None,
                wins=sum(z>0 for z in x),ties=x.count(0),losses=sum(z<0 for z in x),
                omit_min=min(omit),omit_max=max(omit),tail_higher=right['tail']>left['tail'],
                **{'control_'+k:v for k,v in left.items()},**{'candidate_'+k:v for k,v in right.items()})

def correlations(rows):
    def rank(v):
        return [sum(z<a for z in v)+(1+sum(z==a for z in v))/2 for a in v]
    def corr(a,b):
        if len(a)<2 or min(a)==max(a) or min(b)==max(b): return None
        return float(np.corrcoef(a,b)[0,1])
    x,y,z=([r[k] for r in rows] for k in ['abs_m','SG','abs_y'])
    X=np.column_stack((np.ones(len(z)),z))
    V=np.column_stack((x,y))
    beta,_,rankX,_=np.linalg.lstsq(X,V,rcond=None)
    R=V-X@beta
    partial=corr(*R.T) if rankX==2 and np.linalg.matrix_rank(np.column_stack((X,x)))==3 and np.linalg.matrix_rank(np.column_stack((X,y)))==3 else None
    return dict(n=len(x),pearson=corr(x,y),spearman=corr(rank(x),rank(y)),partial=partial)

def ranges(rows):
    x=np.array([r['EM'] for r in rows])
    assert len(x)==36
    for L in (6,12):
        for circular in (False,True):
            rng=np.random.Generator(np.random.PCG64(4317))
            starts=rng.integers(0,36 if circular else 37-L,size=(10000,36//L))
            idx=(starts[:,:,None]+np.arange(L))%36
            lo,hi=np.quantile(x[idx].mean(axis=(1,2)),[.025,.975],method='linear')
            yield dict(length=L,circular=circular,low=float(lo),high=float(hi))
