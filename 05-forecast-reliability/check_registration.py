"""Verify the Phase 04 record using calendars and mathematical bounds only."""
from pathlib import Path
from itertools import product
import csv
import json
import re
import subprocess

project = Path(__file__).resolve().parent
root = project.parent
registered = '40c32cba9f4376d8bd70c5ec4a38bee1c32ee526'
for name in ['PREREGISTRATION.md', 'settings.json']:
    original = subprocess.check_output(['git', 'show', f'{registered}:{project.name}/{name}'], cwd=root)
    assert (project/name).read_text(encoding='utf-8') == original.decode(), name

def unique(items):
    assert len(dict(items)) == len(items)
    return dict(items)

s = json.loads((project/'settings.json').read_text(encoding='utf-8'), object_pairs_hook=unique)
assert s['version']=='1.0' and s['phase']==4
assert registered in (project/'DETAILS.md').read_text(encoding='utf-8')
assert s['primary']['candidate']=='M' and s['primary']['control']=='E'
assert s['primary']['alpha_pilot'] is None
assert s['secondary']==['S','G','A','P']
print('PASS original Git registration and comparison family')

def month(label):
    y,m = map(int,label.split('-'))
    assert 1<=m<=12
    return 12*y+m-1

cal=s['calendar']
windows={key:range(month(lo),month(hi)+1) for key,(lo,hi) in cal['periods'].items()}
assert {k:len(v) for k,v in windows.items()} == dict(historical_pair_only=60, exploration=36, pilot=12, later_origins=9, provisional=6)
h=cal['horizon']
assert h==3 and cal['primary']==[2,2]
assert windows['exploration'].stop==windows['pilot'].start
assert windows['pilot'].stop==windows['provisional'].start
assert [t for t in windows['pilot'] if t-h>month('2024-12')]==list(windows['later_origins'])
assert month('2025-01')-h-2==month('2024-08')
inputs=s['input_contract']
delays=[cal['primary']]+cal['sensitivity']
assert len(set(map(tuple,delays)))==5 and len(s['sensitivity']['sources'])==4
ey,mi=[month(inputs[k]['first']) for k in ('electricity','manufacturing')]
a=cal['annual_lag']
for b,d in delays:
    for t in windows['historical_pair_only']:
        assert t-h-b-a>=ey and t-h-d-a>=mi
    for t in range(windows['exploration'].start, windows['provisional'].stop):
        o=t-h
        e,m=o-b,o-d
        assert t-a<=e<o and m<o
        assert e-cal['rank_months']-a>=ey
        assert m-cal['rank_months']-a>=mi
        for j in range(e-cal['loss_months']+1,e+1):
            assert ey<=j-h-b-a and j-a<=j-h-b<j<=e
    overlap=[t for t in windows['exploration'] if t-h-b-a>=month(inputs['bulletin']['first'])]
    assert len(overlap)=={2:7,3:6,4:5}[b]
print('PASS calendar and warm-up coverage for five delays, including every prior error cutoff')

w=s['methods']
assert w['fixed_growth_weight']==dict(S=0,G=1,A=0.5)
for balance,y,i in product([-1,0,1],repeat=3):
    values=[]
    for method in ['E','M']:
        share=w['manufacturing_share'][method]
        values.append(w['centre']+w['error_coefficient']*balance+w['rank_coefficient']*((1-share)*y+share*i))
    assert all(0<=x<=1 for x in values)
    assert abs(values[1]-values[0])<=0.25
    if y==i:
        assert values[1]==values[0]
for n in [len(windows['exploration']),s['prospective']['planned_origins']]:
    assert all(n%k==0 for k in s['sensitivity']['bootstrap']['blocks'])
print('PASS blend bounds, neutral and extreme cases, resampling lengths')

with (project/'screening.tsv').open(encoding='utf-8') as stream:
    items=list(csv.DictReader(stream,delimiter='\t'))
assert len(items)==len({x['doi'] for x in items})==40
assert [sum(x['screen']==v for x in items) for v in ['compare','background','exclude']]==[9,13,18]
for path in project.glob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
        if not link.startswith(('https://','http://','#')):
            assert (project/link.split('#')[0]).is_file(), (path.name,link)
assert 'I built this project with help from AI coding tools. Every number here' in (project/'README.md').read_text(encoding='utf-8')
print('PASS screening register, local documentation links and disclosure. No observations loaded.')
