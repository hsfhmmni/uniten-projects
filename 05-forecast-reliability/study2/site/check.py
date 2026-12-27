"""Offline checks on the methods-only teaching page."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
page = root / 'output/dashboard.html'
before = page.read_bytes()
subprocess.run([sys.executable, str(root / 'site/build.py')], check=True)
if page.read_bytes() != before:
    raise ValueError('Generated page was stale')

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ranges = set()
        self.labels = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'src' in a or tag in {'iframe', 'object', 'form'}:
            raise ValueError('Unexpected external or embedded content')
        if tag == 'input':
            self.ranges.add(a['id'])
        if tag == 'label':
            self.labels.add(a['for'])

check = Check()
check.feed(before.decode('utf8'))
if check.ranges != check.labels or check.ranges != {'growth', 'rank', 'actual'}:
    raise ValueError('Unexpected or unlabelled inputs')
if b'@@' in before or b'no study results' not in before:
    raise ValueError('Template or scope check failed')
print('PASS deterministic build, offline elements, labelled inputs and scope')
