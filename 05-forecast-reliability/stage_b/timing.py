"""Schedule evidence only. Never impute posting dates into the registered calendar."""
import csv
from pathlib import Path
from datetime import date
from collections import Counter

# https://www.dosm.gov.my/uploads/publications/20221005144617.pdf DOSM advance calendar, page 5. Malay Disember 2021 resolves the English year typo.
planned = dict(zip(range(22,34), [date(2022,m,d) for m,d in enumerate(
    (28,28,31,29,31,30,29,30,30,31,30,30),1)],strict=True))
def month(k):
    return f'{2020+k//12}-{k%12+1:02d}'
with Path('audit/calendar.csv').open() as f:
    rows=list(csv.DictReader(f))
status=Counter()
distinct=set()
for row in rows:
    e=row['electricity_cutoff']
    k=(int(e[:4])-2020)*12+int(e[-2:])-1
    assert month(k)==e
    if row['msb_publication']:
        assert k>=34
        tag='posted'
    elif k in planned:
        assert planned[k].isoformat()<=row['issue_time'][:10]
        tag='scheduled'
    else:
        assert -7<=k<22
        tag='unknown'
    distinct.add((tag,e))
    status[tag]+=1
counts=Counter(tag for tag,e in distinct)
print('Timing',status,counts)
assert status==dict(posted=99,scheduled=60,unknown=141)
assert counts==dict(posted=21,scheduled=12,unknown=29)
