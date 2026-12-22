"""Compare all three proposal formats and validate local documentation links."""
from pathlib import Path
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import pymupdf
root=Path(__file__).resolve().parents[1]
for path in root.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if not target.startswith(('https://','http://','#')):
            assert (path.parent/target.split('#')[0]).is_file(), (path,target)
src=(root/'PROPOSAL.md').read_text(encoding='utf8')
clean=re.sub(r'^#+ ','',src.replace('**',''),flags=re.M)
norm=lambda s: ''.join(s.split())
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(root/'Proposal.docx') as z:
    tree=ET.fromstring(z.read('word/document.xml'))
    assert not tree.findall('.//w:hyperlink',ns)
    assert norm(''.join(t.text or '' for t in tree.findall('.//w:t',ns)))==norm(clean)
    assert all(t.get('{'+ns['w']+'}ascii')=='Times New Roman' for t in tree.findall('.//w:rFonts',ns))
doc=pymupdf.open(root/'Proposal.pdf')
assert len(doc)==2 and not doc.is_repaired and not any(p.get_links() for p in doc)
assert norm(''.join(p.get_text() for p in doc))==norm(clean)
for page in doc:
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            for s in line['spans']:
                assert 'TimesNewRoman' in s['font'] and s['color']==0 and s['bbox'][2]<page.rect.width-35
body,refs=src.split('### References')
assert refs.count('https://')==10 and 'https://' not in body
for part in [body,refs]:
    assert sorted(map(int,re.findall(r'\[(\d+)\]',part)))==list(range(1,11))
print('PASS links, identical proposal text, 10 references, Word and PDF fonts, black PDF text and layout')
