"""Paired summaries. Inputs supplied in memory by the controlled runner."""
from math import isfinite, fsum, sqrt
from statistics import fmean

NAMES = ('S','G','A','P','E','F0','F1','C0','C1')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def month(s):
    require(isinstance(s,str) and len(s)==7 and s[4]=='-' and
            s[:4].isdigit() and s[5:].isdigit() and 1<=int(s[5:])<=12, 'invalid month')
    return int(s[:4])*12+int(s[5:])-1


def stamp(i):
    return f'{i//12:04}-{i%12+1:02}'


def dates(first, n):
    return [stamp(month(first)+i) for i in range(n)]


def level(x, positive=False):
    require(type(x) in (float,int) and isfinite(x) and (x>0 if positive else x>=0),
            'non-finite, negative or unavailable level')
    return x


def prediction(r, names=NAMES):
    for k in names:
        level(r[k], k not in ('C0','C1'))
    for k in (0,1):
        flag = r.get('floor'+str(k))
        if flag is not None:
            require(type(flag) is bool and (not flag or r['C'+str(k)]==0), 'floor flag')


def checked(rows, required=None, names=NAMES):
    keys = []
    for r in rows:
        month(r['target'])
        keys.append(r['target'])
        level(r['Y'], True)
        prediction(r, names)
    require(keys == sorted(set(keys)), 'duplicate or unordered target')
    if required is not None:
        require(keys == required, 'target calendar mismatch')
    return dict(zip(keys, rows))


def loss(r,k):
    return abs(r['Y']-r[k])


def gain(r,left='C0',right='C1'):
    return loss(r,left)-loss(r,right)


def ratio(a,b):
    return a/b if b>0 else None


def direction(x):
    return 'C1' if x>0 else 'C0' if x<0 else 'tie'


def pair(rows,left='C0',right='C1'):
    d = [gain(r,left,right) for r in rows]
    return dict(control=left, candidate=right, gain=fmean(d), wins=sum(v>0 for v in d),
                ties=d.count(0), losses=sum(v<0 for v in d))


def model(rows,k):
    signed = [r['Y']-r[k] for r in rows]
    errors = sorted(map(abs,signed))
    n = len(errors)
    under = fmean(max(e,0) for e in signed)
    over = fmean(max(-e,0) for e in signed)
    floors = [r.get('floor'+k[1]) for r in rows] if k in ('C0','C1') else []
    return dict(mae=fmean(errors),rmse=sqrt(fmean(e*e for e in errors)),
                mean_signed=fmean(signed),p90=errors[(9*n+9)//10-1],maximum=errors[-1],
                worst_four=fmean(errors[-4:]) if n>=4 else None,
                largest_under=max(0,max(signed)),under=under,over=over,
                penalty={str(a):a*under+over for a in (1,2,4)},
                floor_count=sum(floors) if floors and None not in floors else None)


def economics(control,candidate):
    du = control['under']-candidate['under']
    do = control['over']-candidate['over']
    root = -do/du if du else None
    crossing = root if root is not None and isfinite(root) and root>0 else None
    return dict(delta_under=du,delta_over=do,break_even=crossing,
                below=direction(-du) if crossing else None,
                above=direction(du) if crossing else None,
                equal_all=du==do==0,
                gain_by_ratio={str(a):a*du+do for a in (1,2,4)},
                favoured={str(a):direction(a*du+do) for a in (1,2,4)})


def summary(rows, *, official=False):
    names = NAMES + (('official',) if official else ())
    idx = checked(rows, names=names)
    base = dict(n=len(rows),targets=list(idx))
    if not rows:
        return {**base, 'available':False}
    models = {k:model(rows,k) for k in names}
    m0,m1 = models['C0'],models['C1']
    gains = {k:pair(rows,k,'C1') for k in names if k!='C1'}
    gains['C0_from_F0'] = pair(rows,'F0','C0')
    gains['raw'] = pair(rows,'F0','F1')
    denom = m0['mae']
    ceiling = ratio(fsum(abs(r['C0']-r['C1']) for r in rows),
                    fsum(loss(r,'C0') for r in rows))
    return dict(**base, available=True, models=models, comparisons=gains,
                mean_gain=gains['C0']['gain'],
                relative_gain=1-m1['mae']/denom if denom>0 else None,
                tail_ratio=ratio(m1['p90'],m0['p90']),relative_gain_ceiling=ceiling,
                ceiling_allows_two_percent=ceiling>=.02 if ceiling is not None else None,
                economics=economics(m0,m1))


def compact(rows):
    return dict(n=len(rows),mean_gain=fmean(map(gain,rows)) if rows else None)


def annually(rows):
    result = {}
    for r in rows:
        result.setdefault(r['target'][:4],[]).append(r)
    return {year:{**compact(part),'partial':len(part)!=12} for year,part in result.items()}


def revisions_on(rows, versions):
    idx = checked(rows)
    require(set(versions)<=set(idx),'revision outside calendar')
    first,latest,edits = [],[],[]
    for t,r in idx.items():
        if t in versions:
            v = level(versions[t],True)
            changed = dict(r,Y=v)
            first.append(r)
            latest.append(changed)
            delta = v-r['Y']
            movement = gain(changed)-gain(r)
            require(abs(movement)<=2*abs(delta)+1e-12*max(1,v,r['Y']),'revision bound')
            edits.append(dict(target=t,delta=delta,paired_change=movement,bound=2*abs(delta)))
    return dict(first=summary(first),later=summary(latest),edits=edits,
                changed=sum(e['delta']!=0 for e in edits),
                missing=sorted(set(idx)-set(versions)),missing_count=len(idx)-len(first))
