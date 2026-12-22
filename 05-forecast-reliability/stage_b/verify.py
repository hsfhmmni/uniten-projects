"""Isolated tests using development files and synthetic calendar traps."""
from pathlib import Path
import csv
import json
import tempfile
import shutil
from timeline import END, START, checked, close, hashes, inputs, label, month, paths, values

root=Path('development')
out=Path('audit')
if not __debug__:
    raise RuntimeError('Validation requires assertions')
locked=json.loads(Path(__file__).with_name('output_hashes.json').read_text())
assert hashes(root)==locked['development']
rules=checked(root)
routes,m=paths(root,rules)
assert len(m)==120 and max(m)==END
assert close(month('2024-02'))=='2024-02-29T23:59:59+08:00'
assert close(month('2021-02'))=='2021-02-28T23:59:59+08:00'
assert month('2025-01')-3-2==month('2024-08')

def rejects(action):
    try:
        action()
    except (ValueError,KeyError):
        return
    raise AssertionError('Bad input accepted')

with tempfile.TemporaryDirectory() as tmp:
    mock=Path(tmp)/'copy'
    shutil.copytree(root,mock)
    tampered=mock/'development.csv'
    original=tampered.read_bytes()
    tampered.write_bytes(original+b'\n')
    assert hashes(mock)!=locked['development']
    tampered.write_bytes(original)
    bad=mock/'pilot.csv'
    bad.write_text('month,local\n2025-01,1\n')
    rejects(lambda:checked(mock))
    bad.unlink()
    file=mock/'development.csv'
    base=file.read_text()
    file.write_text(base+'2025-01,1,1,1,1\n')
    rejects(lambda:checked(mock))
    for tail in ['','2018-02,1\n2018-02,2\n','2018-03,1\n','2018-02,0\n','2018-02,-1\n','2018-02,nan\n','2018-02,inf\n','2018-02-02,4\n']:
        file.write_text('month,local\n2018-01,1\n'+tail)
        rejects(lambda:values(mock,file.name,'local',START,START+1))

y=routes['archived'][0]
for t in (month('2019-12'),END+1,END+18):
    rejects(lambda:inputs(t,2,2,y,m))
rejects(lambda:inputs(END,1,1,y,m))
rejects(lambda:inputs(END,2,2,{k:v for k,v in y.items() if k!=END-12},m))
jan=values(root,'january.csv','local',month('2023-01'),END)
for index,name in enumerate(routes):
    a,z=routes[name]
    for k in y:
        assert a[k]==(jan.get(k,y[k]) if index in (1,2) else y[k])
        assert z[k]==(jan.get(k,y[k]) if index in (1,3) else y[k])

def read(name):
    with (out/name).open() as f:
        return list(csv.DictReader(f))

windows=read('calendar.csv')
assert len(windows)==300 and sum(r['scope']=='all' for r in windows)==180
assert sum(int(r['omit_score_diagnostic']) for r in windows)==10
prior=read('history.csv')
assert len(prior)==2160 and len({tuple(r.values()) for r in prior})==2160
for r in prior:
    t,j,b=month(r['target']),month(r['prior_target']),int(r['b'])
    assert t-3-b-11<=j<=t-3-b
    assert month(r['prior_origin'])==j-3 and month(r['prior_anchor'])==j-12
    assert month(r['prior_e'])==j-3-b and month(r['prior_base'])==j-3-b-12
assert sum(bool(r['msb_publication']) for r in windows)==99
assert all(r['ipi_publication'] for r in windows)
index=read('input_index.csv')
assert len(index)==1200
assert len({(r['target'],r['b'],r['d'],r['route']) for r in index})==1200
assert len({(r['target'],r['electricity_delay'],r['manufacturing_delay']) for r in windows})==300
changed=0
for r in windows:
    t=month(r['target'])
    b,d=int(r['electricity_delay']),int(r['manufacturing_delay'])
    e,i=t-3-b,t-3-d
    assert r['issue_time']==close(t-3)
    assert (r['electricity_cutoff'],r['manufacturing_cutoff'])==(label(e),label(i))
    views=[]
    for a,_ in routes.values():
        view=inputs(t,b,d,a,m)
        yy,mm,past=view
        assert t not in yy and max(yy)==e and max(mm)==i
        assert {t-12,e,e-12}<=yy.keys() and {i,i-12}<=mm.keys()
        if t>=month('2022-01'):
            assert set(yy)==set(range(e-36,e+1))
            assert set(mm)==set(range(i-36,i+1))
            assert [j for j,*_ in past]==list(range(e-11,e+1))
            for j,o,anchor,k,base in past:
                assert j<=e and o==j-3 and anchor==j-12 and k==o-b and base==k-12
                assert {anchor,k,base,j}<=yy.keys()
        else:
            assert past==[] and len(yy)==3 and len(mm)==2
        # Both truncation and arbitrary replacement must preserve exactly the same input.
        for poison in (False,True):
            def mask(series,cut):
                return {k:v if k<=cut else -123456 for k,v in series.items() if poison or k<=cut}
            assert inputs(t,b,d,mask(a,e),mask(m,i))==view
        views.append(view)
    assert views[0]==views[3] and views[1]==views[2]
    assert (views[0]!=views[1])==(e>=month('2023-01'))
    changed+=views[0]!=views[1]
print('PASS 1200 views, 2400 future masks, 2160 prior origins, distinct substituted inputs',changed)
print('EVIDENCE',sum(bool(r['msb_publication']) for r in windows),sum(bool(r['ipi_publication']) for r in windows))
print('AUDIT',json.dumps(hashes(out),sort_keys=True))
assert hashes(out)==locked['audit']
print('PASS all 11 frozen file digests and publication evidence counts')
