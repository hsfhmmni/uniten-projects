"""A1 decision clock and custody rehearsal. No scheduler or automatic transmissions."""
import calendar, hashlib, json, math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from models import details

MYT=timezone(timedelta(hours=8))
def month(n):
    return f'{n//12:04}-{n%12+1:02}'
def number(m):
    y,k=map(int,m.split('-'))
    if not 1<=k<=12: raise ValueError(m)
    return y*12+k-1
def instant(n,h,m=0):
    y,k=divmod(n,12)
    return datetime(y,k+1,calendar.monthrange(y,k+1)[1],h,m,tzinfo=MYT)
def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def digest(obj):
    return hashlib.sha256(encode(obj)).hexdigest()
def schedule(first):
    f=number(first)
    return [dict(day=instant(o,0).date().isoformat(),issue=month(o) if o<f+48 else '',
                 target=month(o+3) if o<f+48 else '',freeze_origin=month(o-9) if f<=o-9<f+48 else '',
                 revision_origin=month(o-15) if o>=f+15 else '') for o in range(f,f+63)]

def pick(o,attempts):
    """Attempts are already parsed, validated source snapshots or None on failure.
    Preserve source bytes, URL and acquisition records outside this pure function."""
    if len(attempts)>2: raise ValueError('too many attempts')
    for k,(request,receipt,values) in enumerate(attempts):
        if request!=instant(o,17,30*k) or receipt<request: raise ValueError('request clock')
        if k and attempts[0][1]>request: raise ValueError('retry before failure')
        if receipt<=instant(o,18) and values and all(type(t)==int and type(v) in (int,float)
                and math.isfinite(v) and v>0 for t,v in values.items()):
            if k+1!=len(attempts):raise ValueError('retry after valid copy')
            return values
    return {}
def snapshot(o,y,i):
    """Live only. Current edition restricted to each nested cutoff."""
    months=range(o-54,o-1)
    ready=all(t in y for t in months)
    if not ready or not all(t in i for t in months):
        return ready,None
    blocks=[]
    for k in [*range(o-16,o-4),o]:
        blocks.append(tuple([series[t] for t in range(k-38,k-1)] for series in (y,i)))
    info=details(blocks,2)
    return ready,dict(info['forecast'],floor0=info['floor0'],floor1=info['floor1'])

def on_time(o,receipt):
    return receipt is not None and instant(o,18)<receipt<instant(o,23)

def check_chain(records,receipts,first,expected_head):
    if len(records)!=63 or len(receipts)!=63:raise ValueError('missing custody evidence')
    prev='0'*64
    for j,(rec,proof) in enumerate(zip(records,receipts)):
        o=number(first)+j
        if rec['previous']!=prev or rec['month']!=month(o):raise ValueError('sequence')
        prev=digest(rec)
        # Receipt triples must come from a verified timestamp/custodian, never a self-attestation.
        if proof[0]!=prev or not on_time(o,proof[1]) or proof[2] is not True:
            raise ValueError('integrity failure')
    if prev!=expected_head:raise ValueError('untrusted final head')
    return prev

def recover(records,receipts,first,expected_head):
    """Rebuild the reporting input exclusively from an authenticated record chain."""
    check_chain(records,receipts,first,expected_head)
    slots=[]; frozen={}; f=number(first)
    for j,r in enumerate(records):
        if r['cut']!=instant(f+j,18).isoformat():raise ValueError('freeze clock')
        active={s['origin']:s for s in slots if s['state']=='issued' and 4<=f+j-number(s['origin'])<=15}
        for k,val in r['revisions'].items():
            if k not in active:raise ValueError('out of window')
            active[k]['captures'][r['month']]=val
        if 9<=j<=56:
            s=slots[j-9];frozen[s['origin']]=digest(s['captures'])
        if r['endpoint']!=frozen:raise ValueError('frozen record changed')
        if j<48:
            decision=r['decision']
            if decision['origin']!=r['month']:raise ValueError('decision month')
            slots.append(dict(decision,captures={},proof=True))
        elif 'decision' in r:raise ValueError('extra decision')
    for slot in slots:
        if slot['state']=='issued':
            data=slot['captures']
            if not data:slot['reason']='no first capture'
            elif number(min(data))-number(slot['origin'])>9:slot['reason']='late'
    return slots

def rehearsal(first='2027-01'):
    """Synthetic decisions only, simulated receipt triples. The head is separately timestamped."""
    f=number(first); slots=[]; chain=[]; receipts=[]; head='0'*64; frozen={}
    for j in range(63):
        o=f+j
        def copies(factory):
            data={k:(90+k%5 if factory else 1000+k%7) for k in range(f-60,o-1)}
            if factory and j==2:del data[o-2]  # valid but stale
            if not factory:
                # Targets of slots 5 and 6 first appear at +10 and never, respectively.
                for ix,until in [(5,10),(6,16)]:
                    if j<ix+until:data.pop(f+ix+3,None)
                if j==22:data.pop(f+10,None) # slot 7 has no +15 revision
            if factory and j in (9,12):return []
            if j==3:return [(instant(o,17),instant(o,17,1),None),
                            (instant(o,17,30),instant(o,17,35),data)]
            if j==4 and not factory:return [(instant(o,17),instant(o,18,1),data)]
            return [(instant(o,17),instant(o,17,3),data)]
        attempts=[copies(False),copies(True)]
        y,i=[pick(o,x) for x in attempts]
        # At 18:00 record earlier truth even on factory outage, before new issue.
        for ix,slot in enumerate(slots):
            age=j-ix;target=f+ix+3
            if 4<=age<=15 and target in y and slot['state']=='issued':
                slot['captures'][month(o)]=y[target]
            if age==9:frozen[slot['origin']]=digest(slot['captures'])
        record=dict(month=month(o),previous=head,cut=instant(o,18).isoformat(),
                    attempts=[[(a.isoformat(),b.isoformat(),digest(v)) for a,b,v in seq] for seq in attempts],
                    endpoint=dict(frozen),revisions={k['origin']:k['captures'][month(o)] for k in slots if month(o) in k['captures']})
        if j<48:
            ready,pred=snapshot(o,y,i)
            reason='' if pred else ('factory' if ready else 'electricity')
            slot=dict(origin=month(o),electricity_ready=ready,state='issued' if pred else 'abstain',
                      reason=reason,captures={},forecast=pred,proof=True)
            record['decision']={k:v for k,v in slot.items() if k not in ('proof','captures')}
            slots.append(slot)
        head=digest(record)
        # Simulated external receipts. Physical receipt failure is tested separately.
        receipts.append((head,instant(o,20),True));chain.append(record)
    assert len(frozen)==48 and check_chain(chain,receipts,first,head)==head
    assert slots[2]['state']=='abstain' and slots[3]['state']=='issued' and slots[4]['state']=='abstain'
    assert slots[9]['state']=='abstain' and month(f+9) in slots[1]['captures']
    assert min(slots[5]['captures'])==month(f+15) and frozen[slots[5]['origin']]==digest({})
    assert not slots[6]['captures'] and slots[7]['captures'] and month(f+22) not in slots[7]['captures']

    for bad in (None,instant(f,18),instant(f,23),instant(f,23,1)):
        assert not on_time(f,bad)
    # Simulated failure of primary storage and independent reconstruction from second copy.
    backup=json.loads(encode(chain))
    for broken,proof in [(chain[:-1],receipts),(chain,receipts[:-1]),([dict(chain[0],cut='lost')]+chain[1:],receipts),
                         (chain,[(receipts[0][0],instant(f,23),True)]+receipts[1:])]:
        try:check_chain(broken,proof,first,head)
        except ValueError:pass
        else:raise AssertionError('custody gate failed')
    assert check_chain(backup,receipts,first,head)==head
    recovered=recover(backup,receipts,first,head)
    for a,b in zip(slots,recovered):
        assert {k:v for k,v in a.items() if k!='reason'}=={k:v for k,v in b.items() if k!='reason'}
    assert recovered[5]['reason']=='late' and recovered[6]['reason']=='no first capture'
    return recovered,head

if __name__=='__main__':
    print(rehearsal()[1])
