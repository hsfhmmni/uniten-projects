"""Inspect public publication metadata only."""
import urllib.request as req, json, re
from bs4 import BeautifulSoup
from urllib.parse import urlencode
for slug in ['monthly-statistical-bulletin-malaysia-feb2026','index-of-industrial-production-june-2024']:
    try:
        page=BeautifulSoup(req.urlopen('https://www.dosm.gov.my/portal-main/release-content/'+slug,timeout=20).read(),'html.parser')
        print('ARCHIVE',slug,page.title.get_text(strip=True))
        for a in page.select('a[href]'):
            if re.search('release archives|statistical bulletin malaysia,|industrial production,',a.get_text(' ',strip=True),re.I):
                print('PUBLICATION',a.get_text(' ',strip=True)[:90],a['href'][:150])
    except Exception as ex: print('Unavailable',slug,str(ex)[:120])
for q in ['Malaysia monthly electricity consumption forecasting manufacturing industrial production index','forecast combinations monthly electricity demand adaptive weights economic indicators Malaysia']:
    try:
        url='https://api.openalex.org/works?'+urlencode({'search':q,'per_page':50,'select':'display_name,doi,id'})
        data=json.load(req.urlopen(url,timeout=30))['results']
        print('OPENALEX',len(data))
        for x in data:
            if re.search('electric|energy demand|load forecast',x['display_name'],re.I):
                print('CANDIDATE',x['doi'] or x['id'], x['display_name'][:160])
    except Exception as ex: print('Unavailable OpenAlex',str(ex)[:100])
