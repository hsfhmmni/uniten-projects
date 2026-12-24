"""Stage J. Calendar-checked translation from Stage I into immutable issue windows."""
from collections import defaultdict
from pathlib import Path
import csv,hashlib,json,math
from custody import month,number,digest
from models import details
from independent.reference import assert_matches

HOME=Path(__file__).resolve().parent
def rows(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def check(ok,message):
    if not ok:raise ValueError(message)
def sha(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def unique(items):
    out={}
    for k,v in items:
        check(k not in out,'duplicate input')
        out[k]=v
    return out

def window(o,d,w,reader):
    check(d in (2,3,4) and w in (6,12,24),'grid')
    blocks=[];keys=[]
    for k in [*range(o-d-w-2,o-d-2),o]:
        e=k-d
        issue,get=reader(k)
        values=[(t,*get(t)) for t in range(e-36,e+1)]
        check(all(len(r)==3 for r in values),'input width')
        keys.append(digest([k,issue,values]))
        blocks.append(tuple(tuple(r[j] for r in values) for j in (1,2)))
    return tuple(blocks),digest(keys)

def flat(blocks,d,separate=False,audit=False):
    x=details(blocks,d,separate)
    if audit:assert_matches(blocks,d,separate,x['forecast'])
    return dict(x['forecast'],floor0=x['floor0'],floor1=x['floor1'])

class Inputs:
    def __init__(self):
        self.fixed=defaultdict(dict)
        self.sales={};self.industrial=defaultdict(dict);self.editions={};self.release={}
        self.seen={}
    def reader(self,a,c,d):
        if a not in ('monthend','preoutlook'):
            table=self.fixed[a,c]
            return lambda k:('revised',table.__getitem__)
        def select(k):
            pre=a=='preoutlook'
            vintage=self.editions[a,d,k]
            check(vintage<self.release[k] if pre else number(vintage[:7])<=k,'factory disclosure')
            def access(t):
                v,available=self.sales[t]
                check(t<=k-d and available<=k-int(pre),'sales disclosure')
                return v,self.industrial[vintage][t]
            # Component histories are subject to their original release deadlines.
            for j in range(k-d-11,k-d+1):
                for t in (j-12,j-3-d,j-15-d):
                    check(self.sales[t][1]<=j-3-int(pre),'component disclosure')
            return vintage,access
        return select

def plans(records):
    groups=defaultdict(list)
    for r in records:
        d,w=int(r['lag']),int(r['window']);o=number(r['origin'])
        check(r['target']==month(o+3) and r['cutoff']==month(o-d),'clock')
        check(r['feedback_start']==month(o-d-w+1) and r['feedback_end']==month(o-d),'feedback')
        check(r['history_start']==month(o-2*d-w-38),'history')
        groups[r['arm'],r['area'],d,w].append((o,r['history_sha256']))
    for plan in groups.values():
        check([o for o,_ in plan]==sorted(set(o for o,_ in plan)),'ordered unique calendar')
    return groups

def replay(db,records):
    """No targets, benchmark values or later editions supplied to the kernel."""
    groups=plans(records);out={}
    for (a,c,d,w),ordered in sorted(groups.items()):
        chosen={0,(len(ordered)-1)//2,len(ordered)-1}
        main=(a,d,w) in [('MY',2,12),('monthend',3,12)]
        for sep in ([False,True] if main else [False]):
            table={}
            for i,(o,stamp) in enumerate(ordered):
                blocks,h=window(o,d,w,db.reader(a,c,d))
                check(h==stamp,'history mismatch')
                table[month(o+3)]=flat(blocks,d,sep,i in chosen)
            out[a,c,d,w,sep]=table
    return out

def stored(source):
    """Stage K loader. No automatic execution. Must pass the source lock first."""
    source=Path(source)
    lock=HOME/'stage_i.sha256'
    check(sha(source/'SHA256SUMS')==sha(lock),'unknown Stage I release')
    for ln in lock.read_text().splitlines():
        h,name=ln.split('  ')
        check(sha(source/name)==h,'changed '+name)
    return decode(source)

def decode(source):
    db=Inputs()
    for folder in ['my','extended']:
        for r in rows(source/folder/'levels.csv'):
            table=db.fixed[r.get('arm','MY'),r.get('area','MY')]
            t=number(r['month'])
            check(t not in table,'duplicate level')
            table[t]=(float(r['electricity_gwh']),float(r['manufacturing']))
    us=source/'us'
    db.sales=unique((number(r['month']),(float(r['first_gwh']),max(number(r['first_issue']),number(r['stamp'][:7])))) for r in rows(us/'sales.csv'))
    for r in rows(us/'production.csv'):
        table=db.industrial[r['issue']]
        t=number(r['month'])
        check(t not in table,'duplicate production')
        table[t]=float(r['index'])
    db.editions=unique(((r['arm'],int(r['lag']),number(r['origin'])),r['production_issue']) for r in rows(us/'raw.csv') if r['eligible']=='1')
    db.release=unique((number(r['origin']),r['release']) for r in rows(us/'outlook.csv'))
    return db,rows(source/'inputs.csv')

def labels(source):
    """Separate truth vectors. Read after generating the complete forecast matrix."""
    ys={}
    for folder in ['my','extended']:
        for r in rows(source/folder/'levels.csv'):
            ys[r.get('arm','MY'),r.get('area','MY'),r['month']]=float(r['electricity_gwh'])
    revisions={}
    for r in rows(source/'us/sales.csv'):
        t=r['month']
        for a in ['preoutlook','monthend']:ys[a,'US',t]=float(r['first_gwh'])
        revisions[t]=float(r['latest_gwh'])
    official=unique((r['target'],float(r['gwh'])) for r in rows(source/'us/outlook.csv'))
    omitted=defaultdict(dict)
    for folder in ('my','us'):
        for r in rows(source/folder/'calendar.csv'):
            if r['eligible']=='0':omitted[r.get('arm','MY'),r['lag']+'/'+r['window']][r['target']]=r['reason']
    return ys,revisions,official,omitted

def reports(matrix,ys,revisions,official,omitted):
    import metrics
    paired={}
    for key,table in matrix.items():
        a,c,d,w,sep=key
        paired[key]=[dict(target=t,Y=ys[a,c,t],**pred,**({'official':official[t]} if a=='preoutlook' else {}))
                     for t,pred in table.items()]
    results={}
    for arm,c,d in [('MY','MY',2),('monthend','US',3)]:
        main=paired[arm,c,d,12,False]
        variants={f'{l}/{w}':data for (a,_,l,w,sep),data in paired.items() if a==arm and not sep and (l,w)!=(d,12)}
        rev={} if arm=='MY' else {r['target']:revisions[r['target']] for r in main if r['target'] in revisions}
        results[arm]=metrics.historical(main,arm,variants,paired[arm,c,d,12,True],rev,
                                        {k:omitted.get((arm,k),{}) for k in variants})
    hist=paired['monthend','US',3,12,False]
    rev=paired['revised_us','US',3,12,False]
    results['clocks']=metrics.clocks(hist,paired['preoutlook','US',4,12,False])
    results['extended']=metrics.extended(rev,hist,review=None)
    results['panel']=metrics.panel({c:v for (a,c,d,w,sep),v in paired.items() if a=='panel'},rev)
    return results
