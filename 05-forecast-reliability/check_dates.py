"""Check the evidence register offline, without reading any observations."""
import csv
from datetime import timedelta
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

base = Path(__file__).parent
rows = list(csv.DictReader((base/'release_dates.tsv').open(encoding='utf8'),delimiter='\t'))
seen=set()
for r in rows:
    key = (r['publication'],r['month'])
    assert key not in seen
    seen.add(key)
    start=date.fromisoformat(r['month']+'-01')
    stamp=date.fromisoformat(r['published'])
    assert stamp>start
    assert urlparse(r['source']).hostname=='www.dosm.gov.my'
    assert (stamp.year-start.year)*12+stamp.month-start.month==int(r['lag_months'])
    assert r['publication'] in ['IPI','MSB']
    assert r['source'].startswith('https://')
for series in ['IPI','MSB']:
    available=sorted(m for s,m in seen if s==series)
    print('DATES',series,len(available),available[0],available[-1])
    assert len(available)=={'IPI':106,'MSB':44}[series]
    assert all(12*int(b[:4])+int(b[-2:])-12*int(a[:4])-int(a[-2:])==1 for a,b in zip(available,available[1:]))
    days=[]
    for r in rows:
        if r['publication']==series:
            start=date.fromisoformat(r['month']+'-01')
            end=(start+timedelta(days=32)).replace(day=1)-timedelta(days=1)
            days.append((date.fromisoformat(r['published'])-end).days)
    assert (min(days),max(days))=={'IPI':(36,44),'MSB':(55,62)}[series]
    for year in [2024,2025]:
        assert all((series,f'{year}-{i:02}') in seen for i in range(1,13))
assert len(set((base/'openalex.txt').read_text().splitlines()))==49
print('PASS unique dates, both publication series for 2024 and 2025, 49 literature links')
