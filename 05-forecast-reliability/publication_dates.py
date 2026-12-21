"""Collect dated DOSM publication links only. No statistical values or modelling."""
from datetime import datetime
from urllib.parse import urljoin
import re, time, urllib.request
from bs4 import BeautifulSoup

base = 'https://www.dosm.gov.my/portal-main/release-content/'
for code,slug,pattern in [
    ('IPI','index-of-industrial-production-june-2024',r'Index of Industrial Production'),
    ('MSB','monthly-statistical-bulletin-malaysia-feb2026',r'Monthly Statistical Bulletin Malaysia')
]:
    url = base+slug
    seen,dates=set(),{}
    for step in range(19):
        if url in seen or not url.startswith(base): break
        seen.add(url)
        time.sleep(1)
        try:
            with urllib.request.urlopen(url,timeout=20) as res:
                page=BeautifulSoup(res.read(),'html.parser')
        except OSError as err:
            print('FETCH ISSUE',url,str(err)[:100])
            break
        prior=[]
        for a in page.select('a[href]'):
            link=urljoin(url,a['href'])
            if not link.startswith(base): continue
            title=' '.join(a.get_text(' ',strip=True).split())
            match=re.search(r'(\d{1,2} [A-Za-z]+ 20\d\d)\s*'+pattern+r'[, ]+(?:Malaysia[, ]+)?([A-Za-z]+ 20\d\d)',title,re.I)
            if not match: continue
            date=datetime.strptime(match[1],'%d %B %Y').date()
            month=datetime.strptime(match[2],'%B %Y').strftime('%Y-%m')
            prior.append((month,link))
            if '2015-01'<=month<='2026-06':
                dates[month]=(date,link)
        if not prior or min(prior)[0]<'2015-01': break
        url=min(prior)[1]
    print('FOUND',code,len(dates))
    for month,(date,link) in sorted(dates.items()):
        print('DATE',code,month,date,link)
