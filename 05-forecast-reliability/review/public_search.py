"""Public metadata only. Rankings and citations change."""
import csv,json,time,subprocess
from urllib.parse import urlencode
from pathlib import Path
base='https://api.openalex.org/works'
def fetch(url):
    time.sleep(.28)
    try:
        return json.loads(subprocess.check_output(['curl','-fsSL','--max-time','18','--retry','1',url]))
    except Exception as e:
        print('FAILED',str(e)[:170])
        return {}
def key(x):
    return x['id'].split('/')[-1]
def show(tag,x):
    pdf=(x.get('best_oa_location') or {}).get('pdf_url') or '-'
    print('ITEM',tag,key(x),x.get('doi') or '-',pdf,' '.join((x.get('display_name') or '').split())[:220])
old=list(csv.DictReader((Path(__file__).parent/'second_screen.tsv').open(),delimiter='\t'))
links=[r['record_url'].split('doi.org/')[-1] for r in old if r['retained_priority']=='A' and 'doi.org' in r['record_url']]
for i in range(0,len(links),12):
    for x in fetch(base+'?'+urlencode({'filter':'doi:'+'|'.join(links[i:i+12]),'per_page':50})).get('results',[]): show('old',x)
seeds=['10.3390/su10093282','10.3390/su11051272','10.3390/math10081329','10.11591/ijece.v15i6.pp5854-5862','10.11113/matematika.v39.n3.1512','10.1016/j.egyr.2024.08.078']
for i,doi in enumerate(seeds):
    x=fetch(base+'/https://doi.org/'+doi)
    if 'id' not in x: continue
    print('SEED',i,key(x),len(x['referenced_works']),x['cited_by_count'])
    for direction in ['cites','cited_by']:
        for page in range(1,6):
            data=fetch(base+'?'+urlencode({'filter':direction+':'+key(x),'per_page':100,'page':page}))
            for y in data.get('results',[]): show(('F' if direction=='cites' else 'B')+str(i),y)
            if len(data.get('results',[]))<100: break
queries=['Malaysia electricity consumption forecast manufacturing industrial production index',
'forecast combination conditional weights electricity demand economic variables',
'electricity load forecast relative accuracy real time publication lag vintage',
'ramalan permintaan elektrik Malaysia industri']
for i,q in enumerate(queries):
    for x in fetch(base+'?'+urlencode({'search':q,'per_page':100})).get('results',[]): show('Q'+str(i),x)
