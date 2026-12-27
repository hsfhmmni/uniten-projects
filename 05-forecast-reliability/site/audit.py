"""Check existing outputs only. Never construct a new forecast."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]
page = (root/'output/dashboard.html').read_text(encoding='utf8')
data, _ = json.JSONDecoder().raw_decode(page.split('const data=',1)[1])
assert '@@' not in page and 'Every number here' in page
assert 'Assisted by AI coding agents.' in (root/'README.md').read_text(encoding='utf8')
for k, f in [('months','results_d/monthly.csv'),('scores','results_d/scores.csv'),
             ('grid','results_c/grid.csv'),('r1','results_c/R1.csv'),('dev','results_c/score.csv')]:
    with (root/f).open(encoding='utf-8-sig',newline='') as src:
        raw = list(csv.DictReader(src))
    if k == 'dev':
        raw = [r for r in raw if r['window']=='common']
    assert raw == data[k], k
delays = set('22 32 42 33 44'.split())
def pair(x):
    return x['b']+x['d']

def close(x,y):
    assert abs(float(x)-float(y)) < 0.00001, (x,y)

months = [f'2025-{j:02}' for j in range(1,13)]+[f'2026-{j:02}' for j in range(1,7)]
periods = dict(pilot=months[:12],later_origins=months[3:12],provisional=months[12:])
assert len(data['months'])==90
assert {(pair(r),r['target']) for r in data['months']}=={(d,t) for d in delays for t in months}
for r in data['months']:
    for k in 'SGAPEMN':
        close(abs(float(r[k])-float(r['actual'])),r['loss_'+k])
    close(r['EM'],float(r['loss_E'])-float(r['loss_M']))
    for key,lag in [('origin',0),('last_y',int(r['b'])),('last_m',int(r['d']))]:
        def number(s):
            return int(s[:4])*12+int(s[5:7])
        assert number(r['target'])-number(r[key])==3+lag
assert {(pair(r),r['pair'],r['period']) for r in data['scores']}=={
    (d,k,p) for d in delays for k in 'SG EM SM GM AM PM NM'.split() for p in periods}
for r in data['scores']:
    group=[x for x in data['months'] if pair(x)==pair(r) and x['target'] in periods[r['period']]]
    a,b=r['pair']
    x,y=[mean(float(t['loss_'+k]) for t in group) for k in (a,b)]
    close(x,r['control_mae'])
    close(y,r['candidate_mae'])
    close(x-y,r['saving'])
    close(100*(x-y)/x,r['percent'])
    assert len(group)==int(r['n'])
    assert sum(float(t['loss_'+a])>float(t['loss_'+b]) for t in group)==int(r['wins'])
    if r['pair']=='EM':
        assert (x>y)==(r['period']!='provisional')
assert {(pair(r),r['path']) for r in data['grid']}=={(d,k) for d in delays for k in 'archive both inputs_only target_only'.split()}
assert {(pair(r),r['window']) for r in data['r1']}=={(d,k) for d in delays for k in 'early common nested'.split()}
assert len(data['dev'])==7
assert sum(float(r['EM_common'])>0 for r in data['grid'])==19
assert not any(int(r['switches']) for r in data['r1'])
for r in data['scores']:
    if pair(r)=='22' and r['pair']=='EM':
        print(r['period'],round(float(r['percent']),2),r['wins'],r['n'])
print('PASS 630 errors, 105 paired summaries, 90 timing records, 20 edition cases, 15 R1 summaries')
print(hashlib.sha256(page.encode()).hexdigest())
