"""Read published values as a reader would, then compare with regenerated files."""
from pathlib import Path
import csv
import io
import math
import sys

p = Path('04-energy-economy')

def same(left,right):
    a,b = left.strip().lower(),right.strip().lower()
    if a==b or (a in ['','—','nan'] and b in ['','—','nan']):
        return True
    try:
        return math.isclose(float(a),float(b),abs_tol=5.1e-7,rel_tol=1e-12)
    except ValueError:
        return False

def compare(rows,path):
    with path.open() as f:
        actual=list(csv.reader(f))
    assert len(rows)==len(actual) and rows[0]==actual[0],(path,rows[0],actual[0],len(rows),len(actual))
    for n,(x,y) in enumerate(zip(rows,actual)):
        assert len(x)==len(y)
        for j,(a,b) in enumerate(zip(x,y)):
            assert same(a,b),(path,n,j,a,b)
    print('MATCH',path,len(rows)-1)

def embedded(source,folder,names=None):
    blocks=(p/source).read_text().split('```csv')[1:]
    if names:
        assert len(blocks)==len(names)
    else:
        names=[s.split('\n')[1] for s in (p/source).read_text().split('## ')[1:]]
    for key,block in zip(names,blocks):
        compare(list(csv.reader(io.StringIO(block.split('```')[0].strip()))),Path(folder)/(key+'.csv'))

if __name__=='__main__':
    if 'audit' in sys.argv:
        blocks=(p/'audit/TABLES.md').read_text().split('\n## ')[1:]
        assert len(blocks)==14
        for block in blocks:
            key=block.splitlines()[0]
            compare(list(csv.reader(io.StringIO(block.split('```csv')[1].split('```')[0].strip()))),Path('audit-results')/(key+'.csv'))
        print('PASS 14 audit tables')
    else:
        keys='monthly_levels_stats monthly_stats annual_stats annual_growth_stats contrasts bootstrap monthly_series annual_means rolling stability intensity undisputed_changes endpoints classes elasticity slope_difference decomposition contributions regional_series countries peer_median'.split()
        blocks=(p/'RESULTS.md').read_text().split('<summary>')[1:]
        assert len(blocks)==len(keys)
        for name,s in zip(keys,blocks):
            rows=[[v.strip() for v in l.split('|')[1:-1]] for l in s.split('</details>')[0].splitlines() if l.startswith('| ')]
            compare(rows[:1]+rows[2:],Path('associations')/(name+'.csv'))
        embedded('FORECASTS.md','forecasts','annual_predictions monthly_predictions errors gains tests'.split())
        print('PASS all 21 association and five forecast tables')
