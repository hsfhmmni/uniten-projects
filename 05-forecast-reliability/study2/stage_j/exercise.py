"""Deterministic system exercise. Does not load Stage I measurements."""
from pathlib import Path
import csv,hashlib,json,io,subprocess,sys,tempfile
import pipeline as p
from custody import month,number,digest,encode,rehearsal,schedule,pick,instant
import metrics

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',newline='',encoding='utf8') as fp:
        w=csv.DictWriter(fp,list(data[0]))
        w.writeheader();w.writerows(data)
def rejected(f):
    try:f()
    except (ValueError,KeyError):return
    raise AssertionError('missing guard')
def sample(root):
    # Only the date and exclusion structure. No empirical levels, truths or benchmarks.
    meta=p.HOME.parent/'stage_i'
    for file in ['inputs.csv','my/calendar.csv','us/calendar.csv','us/raw.csv']:
        assert p.sha(meta/file)==dict((f,h) for h,f in (ln.split('  ') for ln in (p.HOME/'stage_i.sha256').read_text().splitlines()))[file]
    raw=p.rows(meta/'us/raw.csv')
    write(root/'us/raw.csv',raw)
    for folder in ('my','us'):
        write(root/folder/'calendar.csv',p.rows(meta/folder/'calendar.csv'))
    def levels(first,n,a,c):
        off=sum(map(ord,c))
        for t in range(number(first),number(first)+n):
            row=dict(month=month(t),electricity_gwh=900+(t*t+off)%103,
                     manufacturing=72+(t*17+off*t)%37)
            if a!='MY':row.update(arm=a,area=c)
            yield row
    write(root/'my/levels.csv',list(levels('2018-01',102,'MY','MY')))
    areas='US CA DE FR ES IT NL PL SE FI'.split()
    write(root/'extended/levels.csv',list(levels('1973-01',645,'revised_us','US'))+
          [r for c in areas for r in levels('2008-01',225,'panel',c)])
    first=number('2012-10')
    write(root/'us/sales.csv',[dict(month=month(t),first_issue=month(t+2),stamp=month(t+2)+'-10',
          first_gwh=1000+t*t%67,latest_gwh=1001+t*t%67) for t in range(first,first+169)])
    write(root/'us/production.csv',[dict(issue=f,month=month(t),index=110+(t*13+number(f[:7]))%23)
          for f in sorted({x['production_issue'] for x in raw}) for t in range(first,number(f[:7]))])
    write(root/'us/outlook.csv',[dict(origin=month(t),target=month(t+3),release=month(t)+'-28',
          gwh=951+t%29) for t in range(number('2015-01'),number('2027-01'))])
    records=p.rows(meta/'inputs.csv')
    write(root/'inputs.csv',records)
    db,_=p.decode(root)
    for r in records:
        d=int(r['lag'])
        r['history_sha256']=p.window(number(r['origin']),d,int(r['window']),
             db.reader(r['arm'],r['area'],d))[1]
    write(root/'inputs.csv',records)
    return p.decode(root)

def synthetic():
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)
        db,records=sample(base)
        rejected(lambda:p.replay(db,[dict(records[0],history_sha256='corrupt')]))
        rejected(lambda:p.plans([records[0],records[0]]))
        matrix=p.replay(db,records)
        obs=p.labels(base)
        result=p.reports(matrix,*obs)
        assert result['panel']['n_dates']==166 and result['extended']['diagnostic']['p'] is None
        assert len(result['extended']['trailing60'])==527 and result['clocks']['overlap_n']==105
        assert result['MY']['development']['n']==27
        assert sum(map(len,matrix.values()))==3011+45+107
        # Post-deadline modifications at raw inputs. Recompute all eligible histories up to 2024.
        for table in db.fixed.values():
            for t in table:
                if t>=number('2025-01'):table[t]=(77.,33.)
        for f in db.industrial:
            if f[:7]>='2025-01':db.industrial[f]={}
        db.sales={t:v for t,v in db.sales.items() if t<number('2025-01')}
        early=p.replay(db,[r for r in records if r['origin']<'2025-01'])
        for k,part in early.items():
            assert all(matrix[k][t]==v for t,v in part.items())
        assert set(early)==set(matrix)
        return digest([[(list(k),part) for k,part in matrix.items()],result]),sum(map(len,early.values()))
def development():
    # Project 2's registered development extract ends in Dec 2024, including no post-development measurements.
    root=p.HOME.parents[2]
    spec=json.loads((p.HOME.parents[1]/'stage_b/sources.json').read_text())
    x=spec['files']['crosscheck']
    b=subprocess.check_output(['git','show',spec['source_tree']+':'+x['path']],cwd=root)
    assert hashlib.sha256(b).hexdigest()==x['sha256']
    db=p.Inputs()
    table=p.unique((number(r['date'][:7]),(float(r['total']),float(r['ipi_manufacturing']))) for r in csv.DictReader(io.StringIO(b.decode('utf8'))))
    assert sorted(table)==list(range(number('2018-01'),number('2025-01')))
    db.fixed['MY','MY']=table
    plan=[r for r in p.rows(p.HOME.parent/'stage_i/inputs.csv') if r['arm']=='MY' and
          r['partition']=='development' and r['lag']=='2' and r['window']=='12']
    assert len(plan)==27 and all(r['target']<='2024-12' for r in plan)
    values=p.replay(db,plan)
    assert len(values)==2 and all(len(v)==27 for v in values.values())
    return digest(list(values.values()))

def exercise():
    if not __debug__:raise RuntimeError('assertions required')
    sy,n=synthetic()
    assert len(schedule('2027-01'))==63
    slots,head=rehearsal()
    output=metrics.live(slots,'2027-01','2032-03')
    assert output['status']=='incomplete' and output['realised_direction'] is None
    return dict(artificial=sy,development=development(),earlier_predictions=n,chain=head)
if __name__=='__main__':
    print(json.dumps(exercise(),sort_keys=True))
