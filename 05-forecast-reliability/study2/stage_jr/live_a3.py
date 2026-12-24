"""Offline event rebuild. Authentication and durable storage belong to the custodian."""
from analysis_a3 import predict, comparison, check, number, month, encode
from custody import instant, digest, on_time
from datetime import timedelta,datetime,date
import hashlib,math
from metrics import live

F=number('2027-01')
URL=('https://storage.data.gov.my/energy/electricity_consumption.parquet',
     'https://storage.dosm.gov.my/ipi/ipi_1d.parquet')

def parquet(blob,kind):
    import pyarrow as pa
    import pyarrow.parquet as pq
    data=pq.read_table(pa.BufferReader(blob)).to_pylist()
    key='index' if kind else 'consumption'
    for r in data:
        if (r['section']=='C' and r['series']=='abs') if kind else (r['sector']=='local'):
            d=r['date']
            if isinstance(d,str):
                d=date.fromisoformat(d)
            check(isinstance(d,date) and d.day==1,'monthly source')
            yield d.year*12+d.month-1,r[key]

def select(o,kind,attempts,parse):
    check(1<=len(attempts)<=2,'attempt count')
    log=[]
    for j,(start,end,blob,release) in enumerate(attempts):
        due=instant(o,17,j*30)
        check(type(blob)==bytes and isinstance(release,str) and release.strip(),'capture metadata')
        record=dict(url=URL[kind],release=release,sha256=hashlib.sha256(blob).hexdigest(),
                    sent=start.isoformat() if start else None,received=end.isoformat() if end else None)
        log.append(record)
        if start is None:
            check(end is None and not blob,'missed attempt')
            record['status']='missed'
            continue
        if not due<=start<due+timedelta(minutes=1):
            record['status']='outside-window'
            continue
        if end is None or end>start+timedelta(minutes=20):
            record['status']='timeout'
            continue
        check(start<=end<=instant(o,18),'response')
        try:
            values={}
            seen=set()
            for t,v in parse(blob,kind):
                check(type(t)==int and t not in seen,'month')
                seen.add(t)
                if o-54<=t<=o-2:
                    check(type(v) in (float,int) and math.isfinite(v) and v>0,'level')
                    values[t]=v
                elif kind==0 and t==o-1:
                    # Optional early outcome. It cannot invalidate a usable forecast window.
                    if type(v) in (float,int) and math.isfinite(v) and v>0:
                        values[t]=v
                    else:
                        record['early_outcome']='invalid'
            check(seen,'empty source')
        except ImportError:
            raise
        except Exception:
            # Includes decoder I/O, unsupported encoding and recoverable allocation errors.
            record['status']='invalid'
            continue
        check(j+1==len(attempts),'retry after success')
        record['status']='selected'
        return values,log
    check(len(log)==2,'missing retry record')
    return {},log

def build(j,previous,attempts,parse,pin):
    o=F+j
    check(0<=j<63 and len(attempts)==2,'calendar')
    (y,logy),(i,logi)=[select(o,k,a,parse) for k,a in enumerate(attempts)]
    record=dict(month=month(o),previous=previous,cut=instant(o,18).isoformat(),
                pin=pin,attempts=[logy,logi],captures={month(F+k):y[F+k+3] for k in range(48)
                       if 4<=j-k<=15 and F+k+3 in y})
    if j<48:
        ready=all(t in y for t in range(o-54,o-1))
        issued=ready and all(t in i for t in range(o-54,o-1))
        forecast=None
        if issued:
            blocks=tuple(tuple(tuple(a[t] for t in range(k-38,k-1)) for a in (y,i))
                         for k in [*range(o-16,o-4),o])
            forecast=predict(blocks,2)
        record['decision']=dict(origin=month(o),forecast=forecast,electricity_ready=ready,
                                state='issued' if issued else 'abstain',
                                reason='' if issued else ('factory' if ready else 'electricity'))
    return record

def freeze(k,records):
    origin=month(F+k)
    captures={month(F+j):records[j]['captures'][origin] for j in range(k+4,k+10)
              if origin in records[j]['captures']}
    d=records[k]['decision']
    if d['state']=='abstain':
        lo=hi=0.
    else:
        pred=d['forecast']
        gap=abs(pred['C0']-pred['C1'])
        lo,hi=-gap,gap
        if captures:
            y=captures[min(captures)]
            lo=hi=abs(y-pred['C0'])-abs(y-pred['C1'])
    return dict(origin=origin,captures=captures,L=lo,U=hi)

def predecessor(j,records):
    if j==0:
        return '0'*64
    if j-1 not in records:
        return {'missing':month(F+j-1)}
    return digest(records[j-1])

def endpoint(k,records):
    missing=sorted({k,*range(k+4,k+10)}-records.keys())
    if missing:
        return dict(origin=month(F+k),unavailable=[month(F+j) for j in missing])
    return freeze(k,records)

def seal_record(j,records,attempts,parse,pin):
    check(j not in records and all(k<j for k in records),'no replacement or backfill')
    item=build(j,predecessor(j,records),attempts,parse,pin)
    if 9<=j<=56:
        item['freeze']=endpoint(j-9,{**records,j:item})
    return item

def rebuild(records,raw,proofs,verify,pin,close,parse=parquet):
    """Verifier must authenticate provider, token and digest, returning trusted time."""
    check(close=='2032-03' and pin,'final close and external pin')
    calendar=set(range(63))
    check(all(set(x)<=calendar for x in (records,raw,proofs)),'outside schedule')
    replayed={}
    failures={}
    broken=[]
    routes={}
    for j in range(63):
        try:
            r=records[j]
            h=digest(r)
            rebuilt=build(j,r['previous'],raw[j],parse,pin)
            check(encode(rebuilt)==encode({k:v for k,v in r.items() if k!='freeze'}),'byte replay')
            replayed[j]=rebuilt
            check(('freeze' in r)==(9<=j<=56),'freeze schedule')
            if (j and j-1 not in records) or r['previous']!=predecessor(j,records):
                broken.append(j)
            evidence=proofs[j]
            check(set(evidence)=={'primary','backup'},'log both routes')
            statuses={}
            for route,token in evidence.items():
                if token is None:
                    statuses[route]='missing'
                    continue
                try:
                    statuses[route]='valid' if on_time(F+j,verify(route,token,h)) else 'invalid'
                except Exception:
                    statuses[route]='verifier-error'
            routes[j]=statuses
            check('valid' in statuses.values(),'no timely proof')
        except (KeyError,ValueError,TypeError,IndexError,ArithmeticError,OSError) as e:
            failures[j]=type(e).__name__
    # Recompute independently of receipt availability so one bad receipt cannot
    # conceal a second corrupt freeze. Only verified inputs later support slots.
    for k in range(48):
        j=k+9
        if j not in replayed:
            continue
        expected=endpoint(k,replayed)
        if encode(records[j].get('freeze'))!=encode(expected):
            failures[j]='freeze discrepancy'
        elif 'unavailable' in expected:
            failures[j]='freeze unavailable'
    good={j:v for j,v in replayed.items() if j not in failures}
    slots=[]
    rows=[]
    unsupported=[]
    abstained=0
    for k in range(48):
        origin=month(F+k)
        if not {k,*range(k+4,k+10)}<=good.keys():
            unsupported.append(origin)
            continue
        fixed=freeze(k,good)
        d=good[k]['decision']
        captures={}
        if d['state']=='issued':
            captures={month(F+j):good[j]['captures'][origin] for j in range(k+4,k+16)
                      if j in good and origin in good[j]['captures']}
            if fixed['captures']:
                data=fixed['captures']
                rows.append(dict(target=month(F+k+3),Y=data[min(data)],**d['forecast']))
            else:
                d=dict(d,reason='late' if captures else 'no first capture')
        else:
            abstained+=1
        slots.append(dict(d,proof=True,captures=captures))
    if failures or broken:
        return dict(status='withdrawn',routes=routes,failures=failures,broken_links=broken,
                    unsupported=unsupported,verified_slots=len(slots),abstained=abstained,
                    issued=len(slots)-abstained,descriptive_only=comparison(rows))
    result=live(slots,month(F),close)
    result['routes']=routes
    result['matched_controls']=comparison(rows)
    return result
