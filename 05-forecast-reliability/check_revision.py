"""Stage A only. Public revision check for 2023 and 2024. No forecasts."""
from pathlib import Path
import csv
import hashlib
import re
import subprocess

import pymupdf

url = 'https://www.dosm.gov.my/uploads/release-content/file_20260429172420.pdf'
pdf = subprocess.check_output(['curl','-fsSL','--max-time','90','--retry','2',url])
print('REVISION PDF',hashlib.sha256(pdf).hexdigest())
assert hashlib.sha256(pdf).hexdigest()=='4df092ce55e4cd1ef911decdbd2bf27ffd2c8faf020aff8cb0279239c533a6c4'
doc = pymupdf.open(stream=pdf, filetype='pdf')
root = Path(__file__).resolve().parents[1]/'01-energy-dashboard'/'data'/'clean'
months = ['Jan.', 'Feb.', 'Mac', 'Apr.', 'Mei', 'Jun', 'Jul.', 'Ogos', 'Sep.', 'Okt.', 'Nov.', 'Dis.']
for page,table,keys in [
    (106,'supply',['total','local','local_public','local_private','imports','distribution']),
    (107,'consumption',['local','local_commercial','local_domestic','exports','losses'])
]:
    with (root/f'electricity_{table}.csv').open(encoding='utf-8-sig') as f:
        reference = {(r['date'][:7],r['category']):float(r['value']) for r in csv.DictReader(f)
                     if r['date'][:4] in ('2023','2024') and r['unit']=='MKWh'}
    rows=[]
    for line in doc[page-1].get_text('text',sort=True).splitlines():
        vals=re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))
        if len(vals)!=len(keys) or not any(name in line for name in months):
            continue
        j=len(rows)
        assert months[j%12] in line, (table,j)
        if j%12==0:
            assert str(2023+j//12) in line
        date=f'{2023+j//12}-{j%12+1:02}'
        rows.append([abs(reference[date,k]-float(v)) for k,v in zip(keys,vals)])
        if len(rows)==24:
            break
    assert len(rows)==24,(table,len(rows))
    for k,deltas in zip(keys,zip(*rows)):
        print('MATCH',table,k,sum(x<=0.050001 for x in deltas),'of 24',max(deltas))
        assert max(deltas)<=0.050001
print('PASS 264 checks against the February 2026 bulletin')
