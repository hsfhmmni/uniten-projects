"""Build the example offline using only shared public design assets."""
import base64
from pathlib import Path

here = Path(__file__).resolve().parent
repo = here.parents[2]
shared = repo / 'framework/page'
fonts = repo / '01-energy-dashboard/assets/fonts'

def read(p):
    return p.read_text(encoding='utf8')

page = read(here / 'template.html')
for name, value in {
    'FONT': base64.b64encode((fonts/'public-sans.woff2').read_bytes()).decode(),
    'STYLE': read(shared/'texture.css'),
    'TEXTURE': read(shared/'texture.js').replace('</script', r'<\/script'),
    'LICENSE': read(fonts/'OFL.txt') + '\n' + read(shared/'LICENSE-taste-skill.txt')
}.items():
    page = page.replace('@@' + name + '@@', value)
if '@@' in page:
    raise ValueError('Unfilled template field')
out = here.parent/'output'
out.mkdir(exist_ok=True)
(out/'dashboard.html').write_bytes(page.encode())
