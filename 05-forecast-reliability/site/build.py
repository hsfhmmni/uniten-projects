"""Build a standalone dashboard from published tables. No model imports or network."""
import base64
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
shared = root.parent / 'framework/page'
fonts = root.parent / '01-energy-dashboard/assets/fonts'


def read(p):
    return p.read_text(encoding='utf-8')


def rows(path, count):
    with (root/path).open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    if len(data) != count:
        raise ValueError(path)
    return data


for entry in read(root/'results_d/SHA256SUMS').splitlines():
    digest, name = entry.split()
    if hashlib.sha256((root/'results_d'/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != digest:
        raise ValueError(name)

records = rows('results_d/monthly.csv', 90)
scores = rows('results_d/scores.csv', 105)
development = [x for x in rows('results_c/score.csv', 24)
               if x['window'] == 'common']
payload = dict(months=records, scores=scores, dev=development,
               grid=rows('results_c/grid.csv', 20), r1=rows('results_c/R1.csv', 15))
page = read(root/'site/template.html')
for key, value in {
    'DATA': json.dumps(payload, separators=(',', ':')).replace('<', r'\u003c'),
    'FONT': base64.b64encode((fonts/'public-sans.woff2').read_bytes()).decode(),
    'LICENSE': read(fonts/'OFL.txt')+'\n'+read(shared/'LICENSE-taste-skill.txt'),
    'STYLE': read(shared/'texture.css'),
    'TEXTURE': read(shared/'texture.js').replace('</script', r'<\/script'),
    'APP': read(root/'site/app.js')
}.items():
    page = page.replace('@@'+key+'@@', value)
(root/'output').mkdir(exist_ok=True)
(root/'output/dashboard.html').write_bytes(page.encode())
print('Dashboard built from 90 saved rows and 105 reserved comparisons.')
