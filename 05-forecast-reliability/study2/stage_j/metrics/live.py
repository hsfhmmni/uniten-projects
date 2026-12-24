"""Release-only A1 arithmetic. The custodian authenticates proofs before this stage."""
from collections import Counter
from .core import (NAMES, checked, dates, level, month, prediction, require, revisions_on,
                   stamp, summary)
from math import fsum


def _screens(report):
    if report['n']<44:
        return {'interpretable':False}
    mae=report['models']['C1']['mae']
    rel=report['relative_gain']
    tail=report['tail_ratio']
    return dict(interpretable=True,relative=None if rel is None else rel>=.02,
                tail=None if tail is None else tail<=1.05,
                seasonal=mae<=report['models']['S']['mae'],
                original=mae<=report['models']['E']['mae'])


def live(slots,first,close):
    require(close==stamp(month(first)+62),'final close only')
    require([s['origin'] for s in slots]==dates(first,48),'slot calendar')
    failures=[s['origin'] for s in slots if s.get('proof') is not True or
              s.get('state') not in ('issued','abstain')]
    if failures:
        return dict(status='integrity_failure',withdrawn=failures)
    endpoints=[]; complete=[]; paired=[]; latest={}
    counts=Counter({k:0 for k in ('issued','resolved9','resolved15','benchmarks','ready',
                                   'abstained','late','missing15','missing_revision')})
    for s in slots:
        o=month(s['origin'])
        t=stamp(o+3)
        require(type(s['electricity_ready']) is bool,'electricity readiness')
        counts['ready']+=int(s['electricity_ready'])
        obs={month(k)-o:level(v,True) for k,v in s['captures'].items()}
        require(all(4<=a<=15 for a in obs),'unregistered capture')
        reason=s.get('reason','')
        x=s.get('forecast')
        entry=dict(origin=s['origin'],target=t,state=s['state'],reason=reason)
        if s['state']=='abstain':
            require(x is None and reason,'abstention with forecast or without cause')
            counts['abstained']+=1
            endpoints.append(dict(**entry,L=0.,U=0.))
            continue
        require(s['electricity_ready'],'issued without available electricity')
        counts['issued']+=1
        require(x is not None,'missing sealed pair')
        prediction(x,('C0','C1'))
        bench=all(k in x for k in NAMES)
        if bench:
            prediction(x)
            counts['benchmarks']+=1
        gap=abs(x['C0']-x['C1'])
        lo,hi=-gap,gap
        offset=min(obs,default=None)
        if offset is not None:
            counts['resolved15']+=1
            if bench:
                row={**x,'target':t,'Y':obs[offset]}
                paired.append(row)
                if 15 in obs:
                    latest[t]=obs[15]
                else:
                    counts['missing_revision']+=1
            if offset<=9:
                counts['resolved9']+=1
                lo=hi=abs(obs[offset]-x['C0'])-abs(obs[offset]-x['C1'])
                if bench:
                    complete.append(row)
            else:
                counts['late']+=1
        else:
            counts['missing15']+=1
        if not bench or offset is None or offset>9:
            require(reason,'missing cause')
        endpoints.append(dict(**entry,L=lo,U=hi,gap=gap,first_offset=offset,benchmarks=bench))
    a=fsum(r['L'] for r in endpoints)/48
    b=fsum(r['U'] for r in endpoints)/48
    complete_arm=not counts['missing15']
    direction=('C1' if a>0 else 'C0' if b<0 else 'tie' if a==b==0 else 'unresolved')
    report=summary(complete)
    counts['complete9']=len(complete)
    return dict(status='complete' if complete_arm else 'incomplete',counts=dict(counts),
                benchmark_audit_issue=counts['benchmarks']<counts['issued'],
                lower=a,upper=b,width=b-a,realised_direction=direction if complete_arm else None,
                ledger=endpoints,complete_pairs=report,screens=_screens(report),
                revisions=revisions_on(paired,latest))
