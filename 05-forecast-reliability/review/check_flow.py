"""Reconcile the public review flow using identifiers only."""
import csv
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t'))
rows=read('public_ledger.tsv')
assert [int(r['id']) for r in rows]==list(range(1,897))
assert len({r['url'].lower() for r in rows})==896
tags=Counter(t for r in rows for t in r['sources'].split('|'))
assert sum(tags.values())==927 and tags['prior']==77 and tags['version']==2
for c,counts in [('Q',[100,100,100,68]),('B',[40,30,56,25,11,51]),('F',[19,15,79,1,7,146])]:
    assert [tags[c+str(i)] for i in range(len(counts))]==counts
assert Counter(r['decision'] for r in rows)==dict(screen_out=831,unverified=40,full_exclude=9,include=16)
assert sum(r['prior']=='A' for r in rows)==36
for orig,r in zip(read('second_screen.tsv'),rows):
    assert r['url'].lower()==orig['record_url'].lower()
    assert (r['decision']!='screen_out')==(orig['retained_priority']=='A')
doc=(root/'CLOSEOUT.md').read_text(encoding='utf8')
for r in rows:
    if r['decision'] in ('full_exclude','include'):
        assert '| ['+r['id']+'](' in doc
print('PASS 927 occurrences, 896 IDs, 65 sought, 25 assessed, 16 retained')
