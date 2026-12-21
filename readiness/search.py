"""Public metadata search. No project data is sent."""
import urllib.parse as up, subprocess as sp, json, re, time
queries=[
'Malaysia monthly electricity consumption forecasting manufacturing industrial production',
'Malaysia electricity demand adaptive forecasting forecast combination selection concept drift',
'electricity demand forecasting conditional forecast combination economic indicators industrial production monthly load',
'Malaysia electricity demand forecasting seasonal naive forecast error economic variables model selection']
papers={}
for q in queries:
    url='https://api.crossref.org/works?'+up.urlencode({'query.bibliographic':q,'rows':100,'select':'title,DOI,published','filter':'until-pub-date:2026-12-21'})
    res=sp.run(['curl','-fsSL','--max-time','40','--retry','1',url],capture_output=True)
    if res.returncode:
        print('QUERY FAILED',q,res.stderr[:100])
        continue
    items=json.loads(res.stdout)['message']['items']
    print('QUERY',len(items),q)
    for w in items:
        papers[w['DOI']]=' '.join(' '.join(w.get('title',[])).split())
    time.sleep(2)
print('UNIQUE',len(papers))
for doi,t in sorted(papers.items()):
    if re.search('malays|peninsular|sarawak|sabah',t,re.I) and re.search('electric|load|power|energy',t,re.I) and re.search('forecast|predict|manufactur|industri|econom|drift',t,re.I):
        print('LOCAL',doi,t[:200])
    elif re.search('electric|load',t,re.I) and re.search('combin|economic indicator|manufactur|adaptive weight|industrial production|model selection',t,re.I):
        print('RELATED',doi,t[:200])
