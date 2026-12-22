"""Only the seven R1 public bulletins. No reserved observations."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, subprocess, re, json, math
import pymupdf
from timeline import month,label

cfg=json.loads(Path('r1.json').read_text())
def read(r):
    raw=subprocess.check_output(['curl','-fsSL','--retry','4','--connect-timeout','15','--max-time','100',r['url']])
    assert hashlib.sha256(raw).hexdigest()==r['sha256']
    names='Jan Feb Mac Apr Mei Jun Jul Ogos Sep Okt Nov Dis'.split()
    with pymupdf.open(stream=raw,filetype='pdf') as doc:
        p=doc[r['page']-1]
        heading=' '.join((doc[r['page']-2].get_text()+p.get_text()).split())
        assert '5.5' in heading and 'Local consumption' in heading and re.search('juta|million',heading,re.I),r['issue']
        rows={}
        for line in p.get_text(sort=True).splitlines():
            x=[float(n) for n in re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))]
            if len(x)!=5 or not any(v in line for v in names): continue
            k=month(r['first'])+len(rows)
            assert names[k%12] in line and (k%12 or label(k)[:4] in line)
            assert all(math.isfinite(a) and a>0 for a in x[:3])
            assert abs(x[0]-x[1]-x[2])<=cfg['component_tolerance']
            rows[label(k)]=x[0]
    assert len(rows)==r['rows'] and max(rows)==r['issue']
    print('Verified',r['issue'],len(rows),r['sha256'])
    return r['issue'],rows

with ThreadPoolExecutor(max_workers=2) as pool:
    issues=dict(pool.map(read,cfg['issues']))
assert len(set().union(*issues.values()))==31 and sum(map(len,issues.values()))==176
Path('older.json').write_text(json.dumps(issues,sort_keys=True))
