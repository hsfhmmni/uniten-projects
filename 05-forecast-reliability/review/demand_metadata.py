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
for f in z.infolist():
    if f.file_size>50000000 or not f.filename.endswith('.csv'): continue
    stream=io.TextIOWrapper(z.open(f),encoding='utf-8-sig',errors='replace')
    reader=csv.reader(stream)
    head=next(reader,[])
    match=re.search('mys|malaysia',f.filename,re.I)
    if not match and not any(re.search('mys|malaysia',h,re.I) for h in head): continue
    print('FILE',f.filename,head[:18])
    dates=[]
    for row in reader:
        if not row: continue
        for field in row[:2]:
            if re.match(r'^\d{4}-\d\d-\d\d',field):
                dates.append(date.fromisoformat(field[:10]))
                break
    if dates: print('DATES',len(dates),min(dates),max(dates),len(set(dates)),(max(dates)-min(dates)).days+1-len(set(dates)))
