"""Check the embedded data, then build both self-contained pages from src/page."""
import base64, csv, io, json, re, sys
from pathlib import Path

p=Path(__file__).resolve().parents[1]
root=p.parent
def convert(v):
    try:
        return float(v) if any(i in v.lower() for i in '.e') else int(v)
    except ValueError:
        return v or None
def read(path):
    return path.read_text(encoding='utf8')
def prior(i):
    block=read(p/'RESULTS.md').split('<summary>')[i].split('</details>')[0]
    return [[convert(x.strip()) for x in r.split('|')[1:-1]] for r in block.splitlines() if r.startswith('| ')][2:]
def audit(name):
    block=read(p/'audit/TABLES.md').split('## '+name+'\n')[1].split('```csv\n')[1].split('```')[0]
    return [[convert(x) for x in row] for row in list(csv.reader(io.StringIO(block)))[1:]]
data=dict(a=[r[:6] for r in prior(11)],m=[[r[i] for i in [0,6,7,8,5]] for r in prior(7)[12:]],r=prior(19),
          w=audit('windows'),f=audit('forecast'),s=audit('monthly'),b=audit('blocks'),e=audit('energy'),g=audit('slopes'),t=audit('tests'),
          annual=[float(l.split(',')[5]) for l in read(p/'FORECASTS.md').split('```csv')[3].strip().splitlines()[1:5]])
path=p/'src/page/dashboard.html'   # the editable page; output/ holds the finished copies
page=read(path)
match=re.search(r'^const D=(.*);$',page,re.M)
assert match
if '--refresh' in sys.argv:
    page=page[:match.start(1)]+json.dumps(data,separators=(',',':'),allow_nan=False)+page[match.end(1):]
    path.write_text(page,encoding='utf8',newline='\n')
else:
    assert json.loads(match[1])==data,'Stale data. Review sources before using --refresh.'
print('PASS data', {k:len(v) for k,v in data.items()})
shared=root/'framework/page'
font=root/'02-electricity-forecast/assets/fonts/public-sans.woff2'
def embed(page):
    """Paste the shared font, style and texture into a page so it opens offline."""
    page=page.replace('../../02-electricity-forecast/assets/fonts/public-sans.woff2','data:font/woff2;base64,'+base64.b64encode(font.read_bytes()).decode())
    page=page.replace('<link rel="stylesheet" href="../../framework/page/texture.css">','<style>'+read(shared/'texture.css')+'</style>')
    page=page.replace('<script src="../../framework/page/texture.js"></script>','<script>'+read(shared/'texture.js').replace('</script>',r'<\/script>')+'</script>')
    assert '../../' not in page and 'data:font/woff2' in page
    notices = '\n\n'.join(read(f).strip() for f in [
        shared/'LICENSE-taste-skill.txt', font.parent/'OFL.txt'])
    assert '-->' not in notices and '</head>' in page
    return page.replace('</head>', f'<!--\n{notices}\n-->\n</head>')
output=Path('portable')
output.mkdir(exist_ok=True)
# The published pages, and both dashboards with its licences for sharing
page=embed(page)
(p/'output/dashboard.html').write_text(page,encoding='utf8',newline='\n')
(p/'output/asean.html').write_text(embed(read(p/'src/page/asean.html')),encoding='utf8',newline='\n')
for name in ['dashboard.html', 'asean.html']:
    (output/name).write_bytes((p/'output'/name).read_bytes())
for folder in [shared,font.parent,root]:
    for f in folder.iterdir():
        if f.is_file() and ('license' in f.name.lower() or 'ofl' in f.name.lower()):
            (output/f.name).write_bytes(f.read_bytes())
print('PASS embedded assets',len(page),list(output.iterdir()))
