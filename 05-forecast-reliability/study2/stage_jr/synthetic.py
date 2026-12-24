"""Synthetic sources from calendar metadata only. Never reads inputs.csv from Stage I."""
from analysis_a3 import p,number,month,ROOT,AREAS,replay,check
from runner import transact,isolated
import tempfile,json
from pathlib import Path
from exercise import write

def fixtures(root):
    meta=ROOT.parent/'stage_i'
    raw=p.rows(meta/'us/raw.csv')
    write(root/'us/raw.csv',raw)
    records=[]
    def include(a,c,d,w,o):
        records.append(dict(arm=a,area=c,lag=d,window=w,origin=month(o),target=month(o+3),
                     cutoff=month(o-d),history_start=month(o-2*d-w-38),
                     feedback_start=month(o-d-w+1),feedback_end=month(o-d)))
    for folder in ('my','us'):
        rows=p.rows(meta/folder/'calendar.csv')
        write(root/folder/'calendar.csv',rows)
        for r in rows:
            if r['eligible']=='1':
                include(r.get('arm','MY'),folder.upper(),int(r['lag']),int(r['window']),number(r['origin']))
    for a,c,start,n in [('revised_us','US','1977-09',586)]+[('panel',c,'2012-09',166) for c in AREAS]:
        for o in range(number(start),number(start)+n):
            include(a,c,3,12,o)
    def levels(first,n,a,c):
        off=sum(map(ord,c))
        for t in range(number(first),number(first)+n):
            yield dict(month=month(t),electricity_gwh=900+(t*t+off)%103,
                       manufacturing=72+(t*17+off*t)%37,area=c,arm=a)
    write(root/'my/levels.csv',list(levels('2018-01',102,'MY','MY')))
    write(root/'extended/levels.csv',list(levels('1973-01',645,'revised_us','US'))+
          [r for c in AREAS for r in levels('2008-01',225,'panel',c)])
    first=number('2012-10')
    write(root/'us/sales.csv',[dict(month=month(t),first_issue=month(t+2),stamp=month(t+2)+'-10',
          first_gwh=1000+t*t%67,latest_gwh=1001+t*t%67) for t in range(first,first+169)])
    write(root/'us/production.csv',[dict(issue=f,month=month(t),index=110+(t*13+number(f[:7]))%23)
          for f in sorted({x['production_issue'] for x in raw}) for t in range(first,number(f[:7]))])
    write(root/'us/outlook.csv',[dict(origin=month(t),target=month(t+3),release=month(t)+'-28',
          gwh=951+t%29) for t in range(number('2015-01'),number('2027-01'))])
    write(root/'inputs.csv',records)
    db,_=p.decode(root)
    for r in records:
        d=r['lag']
        r['history_sha256']=p.window(number(r['origin']),d,r['window'],db.reader(r['arm'],r['area'],d))[1]
    write(root/'inputs.csv',records)
    return p.decode(root)

def run():
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)
        db,records=fixtures(base)
        calls=[]
        def worker(payload):
            if not payload:
                calls.append('predict')
            else:
                calls.append('score')
            return isolated(base,payload)
        dest=base/'private'
        dest.mkdir()
        transact(worker,dest,'synthetic',lambda:None)
        assert calls==['predict','predict','score','score']
        from runner import classify
        assert classify(dest,'synthetic')=='installed-review-required'
        r=json.loads((dest/'MATCHED.json').read_bytes())['results']
        assert r['panel']['n_dates']==166 and r['clocks']['overlap_n']==105
        assert set(r['extended'])=={'mean_x','revised','dated','gain_difference','warning'}
        assert set(r['panel'])=={'areas','n_dates','average','positive','negative','ties'}
        assert len(r['matched_controls'])==22
        assert sum(v['n'] for v in r['matched_controls'].values())==3011
        assert [r['rank_overlap'][k]['n'] for k in ('through_2025_05','from_2025_06')]==[32,13]
        assert [r['daily'][k]['n'] for k in ('MY','monthend')]==[45,107]
        import csv
        with (dest/'monthly.csv').open(encoding='utf8',newline='') as fp:
            rows=list(csv.DictReader(fp))
        assert len(rows)==3163 and sum(bool(x['HW']) for x in rows)==3011
        assert sum(bool(x['daily_CM12']) for x in rows)==152
        assert sum(bool(x['official']) for x in rows)==105
        assert all(set(x['models'])=={'HW','C0','C1','CE','CM3','CM12'} for x in r['matched_controls'].values())
        assert not set(rows[0])&set('diagnostic V T se p interval X window_digest'.split())
        for filename in ['monthly.csv','MATCHED.json','COMPLETE.json']:
            file=dest/filename
            original=file.read_bytes()
            file.write_bytes(b'corrupt')
            assert classify(dest,'synthetic')=='quarantine'
            file.write_bytes(original)
        def scan(obj):
            if isinstance(obj,dict):
                assert not set(obj)&set('diagnostic T V se p interval series_sha256 monthly trailing60 private blocks edits paired_change'.split())
                for v in obj.values():scan(v)
            elif isinstance(obj,list):
                for v in obj:scan(v)
        scan(r)
        for arm in ('MY','monthend'):
            assert all(set(v)=={'block_count','minimum','maximum','positive_share'} for v in r[arm]['omission'].values())
        print('Matched 3163 synthetic forecasts twice, 22 controls, private fields excluded',flush=True)
        early=[x for x in records if x['origin']<'2025-01']
        before=replay(db,early)
        for table in db.fixed.values():
            for t in table:
                if t>=number('2025-01'):table[t]=(77.,33.)
        for f in db.industrial:
            if f[:7]>='2025-01':db.industrial[f]={}
        db.sales={t:v for t,v in db.sales.items() if t<number('2025-01')}
        assert before==replay(db,early)
        print('Future perturbation passed',sum(map(len,before.values())))

if __name__=='__main__':
    check(__debug__,'assertions required')
    run()
