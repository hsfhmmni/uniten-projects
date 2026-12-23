"""Version and reporting checks. No observations or forecast files read."""
from fractions import Fraction
from pathlib import Path
import json
import subprocess
import random
import math

project = Path(__file__).resolve().parents[1]
amendment = 'aff41f168959d7868dfc17ba80ad898bd38e0280'
for name in ['METHOD_V1_1.md', 'settings_v1_1.json']:
    original = subprocess.check_output(['git','show',f'{amendment}:{project.name}/{name}'],cwd=project.parent)
    assert (project/name).read_text(encoding='utf8') == original.decode()
policy = json.loads((project/'settings_v1_1.json').read_text())
base = json.loads((project/'settings.json').read_text())['prospective']
assert policy['live_pairs'] == base['planned_origins'] == 48
assert policy['decision']=='descriptive_only' and policy['confirmatory_alpha'] is None
assert not policy['pilot_tests'] and not policy['allow_incomplete_diagnostics']
assert policy['omit_consecutive_months']==base['block_months']==[6,12] and not policy['wrap']
assert policy['diagnostics_only']==[base['test'],base['secondary_adjustment']]
print('PASS immutable amendment, diagnostic scope and calendar')
 
def summary(first, rows):
    # Integer calendar months indexed by 12 * year + month - 1.
    if [t for t,d in rows]!=list(range(first,first+48)):
        return None
    if any(d is None or not math.isfinite(d) for t,d in rows):
        return None
    sums=[Fraction()]
    for t,d in rows:
        sums.append(sums[-1]+Fraction(d))
    full=sums[-1]/48
    result={}
    for b in policy['omit_consecutive_months']:
        means=[(sums[-1]-sums[i+b]+sums[i])/(48-b) for i in range(49-b)]
        lo,hi=min(means),max(means)
        result[b]=(lo,first+means.index(lo),hi,first+means.index(hi),
                   0 in means,any(x*full<0 for x in means))
    return full,result

start=12*2000+10
dates=list(range(start,start+48))
def paired(x):
    return list(zip(dates,x))

zero=paired([0]*48)
for bad in [zero[:6],zero[:9],zero[:12],zero[:-1],zero+[zero[-1]],
            zero[:4]+zero[5:]+[(start+48,0)],zero[::-1],zero[:47]+[zero[0]],
            [(start+1+i,0) for i in range(48)]] + [paired([v]+[0]*47) for v in (None,math.inf,math.nan)]:
    assert summary(start,bad) is None
assert summary(start,zero)[1][6]==(0,start,0,start,True,False)
assert summary(start,paired([1]*47+[-100]))[1][12][-1]
assert summary(start,paired([1]*47+[-100]))[1][12][3]==start+36
assert summary(start,paired([2,-1]+[0]*46))[1][6][-2]
print('PASS incomplete, invalid, shifted and short records, tie, reversal and boundary checks')

rng=random.Random(50404)
for trial in range(500):
    rows=paired([rng.randint(-30,30) for _ in dates])
    full,results=summary(start,rows)
    assert full==Fraction(sum(d for _,d in rows),48)
    for b in (6,12):
        direct={t:Fraction(sum(d for month,d in rows if not t<=month<t+b),48-b)
                for t in dates if t+b<=start+48}
        low=min(direct,key=direct.get)
        high=max(direct,key=direct.get)
        assert results[b]==(direct[low],low,direct[high],high,0 in direct.values(),
                             min(direct.values())*full<0 or max(direct.values())*full<0)
print('PASS exact agreement with direct calendar exclusion across 500 synthetic paths and 40000 omissions')
