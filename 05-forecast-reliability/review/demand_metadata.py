"""One-off public source check. Report metadata only. Do not persist files."""
import csv, hashlib, io, zipfile, subprocess, re
from datetime import date
def get(url):
    return subprocess.check_output(['curl','--fail','--silent','--show-error','--location','--max-time','50','--retry','1','--max-filesize','25000000',url])
for url in ['https://www.singlebuyer.com.my/market/market-data/demand','https://www.gso.org.my/','https://www.iea.org/data-and-statistics/data-tools/real-time-electricity-tracker']:
    try:
        s=get(url).decode('utf-8','replace')
        print('PAGE',url,len(s),re.findall('<title[^>]*>(.*?)</title>',s,re.S)[:1][0][:80])
        for h in re.findall(r'href=["\']([^"\']+)',s):
            if re.search(r'\.csv|\.xlsx?|\.zip|demand|forecast|contact-us',h,re.I):
                print('LINK',h.split('?')[0][:140])
    except Exception as exc:
        print('Unavailable',url,type(exc).__name__)
for url in ['https://zenodo.org/records/17175212/files/data.zip?download=1','https://zenodo.org/api/records/17175212/files/data.zip/content']:
    try:
        b=get(url)
        if hashlib.md5(b).hexdigest()=='22921011c0fdabea0df5f926f3372a9e':
            break
    except subprocess.CalledProcessError:
        pass
else:
    raise RuntimeError('Archive unavailable or differs from published checksum')
z=zipfile.ZipFile(io.BytesIO(b))
print('ARCHIVE',len(b),len(z.namelist()),z.namelist()[:8])
from datetime import timedelta
import math, json
def read(name):
    rows=list(csv.reader(io.TextIOWrapper(z.open('data/'+name),encoding='utf-8-sig')))
    print('FILE',name,rows[0],len(rows)-1)
    out={date.fromisoformat(d[:10]):v for d,v in rows[1:]}
    assert len(out)==len(rows)-1
    return out
raw=read('raw/raw_MYS_demand.csv')
daily=read('daily_aggregates/daily_agg_MYS_demand.csv')
assert daily.keys()==raw.keys()
expected={min(raw)+timedelta(days=i) for i in range((max(raw)-min(raw)).days+1)}
print('DATES',min(raw),max(raw),sorted(map(str,expected-set(raw))))
for year in range(2018,2025):
    ds=[d for d in raw if d.year==year]
    print('YEAR',year,len(ds),sum(math.isfinite(float(daily[d])) and float(daily[d])>0 for d in ds),sum(math.isclose(float(daily[d]),24000*float(raw[d]),rel_tol=1e-6) for d in ds))
try:
    meta=json.loads(get('https://zenodo.org/api/records/17175212'))['metadata']
    print('META',meta.get('license'),meta.get('rights'))
except Exception: print('META unavailable')
try:
    tree=json.loads(get('https://api.github.com/repos/C4ntasaur/sasea-demand/git/trees/main?recursive=1'))
    from urllib.parse import quote
    for f in tree['tree']:
        name=f['path']
        if name.endswith('.py') and re.search('iea|mys|malay',name,re.I):
            print('STRUCT',name)
            for line in get('https://raw.githubusercontent.com/C4ntasaur/sasea-demand/'+tree['sha']+'/'+quote(name)).decode().splitlines():
                if re.search('MYS|Malaysia|24000|24 \\*|peninsular',line,re.I):
                    print('DATA',line[:155])
except Exception: print('STRUCT unavailable')
