"""Re-run public literature screening. Rankings can change. No project data sent."""
import json,re,subprocess,time
from urllib.parse import urlencode
queries=[
    'Malaysia monthly electricity demand forecast economic indicators',
    'industrial production index forecasting electricity consumption monthly',
    'electricity load forecast combination adaptive weights performance',
    'conditional forecast selection economic indicators combination predictive ability',
    'Malaysia electricity consumption forecasting model selection industrial commercial',
    'monthly electricity demand seasonal naive growth prediction forecast error'
]
records={}
for j,q in enumerate(queries,1):
    url='https://api.openalex.org/works?'+urlencode({'search':q,'per_page':100,
        'select':'id,doi,display_name,publication_year,abstract_inverted_index'})
    response=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','45',url])
    items=json.loads(response)['results']
    print('QUERY',j,len(items))
    for x in items:
        records[x['id']]=x
    time.sleep(1)
print('RETRIEVAL',len(records),sum(bool(v['abstract_inverted_index']) for v in records.values()))
for key,x in sorted(records.items()):
    tokens=x['abstract_inverted_index'] or {}
    abstract=' '.join(word for pos,word in sorted((pos,word) for word,positions in tokens.items() for pos in positions))
    title=x['display_name'] or ''
    def flags(s):
        return ''.join(k for k,p in [
            ('L',r'malays|peninsular|sarawak|sabah'),
            ('E',r'electric|load forecast|power demand'),
            ('M',r'manufactur|industrial production|industrial output|\bipi\b'),
            ('T',r'monthly|month.ahead'),
            ('W',r'combin|weight|model selection|forecast selection|forecast performance|relative accuracy|ensemble|adaptiv'),
            ('D',r'release lag|publication delay|reporting lag|real.time data|data vintage|information available|forecast origin'),
            ('F',r'forecast|predict')
        ] if re.search(p,s,re.I))
    f=flags(title+' '+abstract)
    if 'E' in f and 'F' in f and ('L' in f or 'M' in f or ('W' in f and ('T' in f or 'D' in f))):
        print('SCREEN',key.split('/')[-1],x['doi'] or '-',x['publication_year'],int(bool(tokens)),f,' '.join(title.split())[:220])
