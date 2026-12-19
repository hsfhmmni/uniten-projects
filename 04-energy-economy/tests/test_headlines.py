"""Fast unit checks on published research. No fitted models or source downloads."""
import json
import math
import statistics
import re
import unittest
from pathlib import Path

P=Path(__file__).resolve().parents[1]
data=json.loads(re.search(r'^const D=(.*);$',(P/'output/dashboard.html').read_text(),re.M)[1])

class Headlines(unittest.TestCase):
    def test_monthly(self):
        for subset,expected in [(data['m'],data['s'][0]),([r for r in data['m'] if int(r[0][:4]) not in (2020,2021,2022)],data['s'][1])]:
            self.assertEqual(len(subset),expected[1])
            _,m,c,d,total=zip(*subset)
            a=statistics.correlation(m,c)
            b=statistics.correlation(m,d)
            for u,v in zip([a,b,a-b],expected[2:]):
                self.assertAlmostEqual(u,v,places=6)
        self.assertEqual(len(data['w']),37)
        for i,row in enumerate(data['w']):
            dates,m,c,d,_=zip(*data['m'][i:i+36])
            self.assertEqual(dates[-1],row[0])
            self.assertAlmostEqual(statistics.correlation(m,c)-statistics.correlation(m,d),row[3],places=6)

    def test_growth(self):
        rows=data['a']
        for sample,period,n,_,slope,r2 in data['g'][:6]:
            pairs=[(math.log(r[1]/l[1]),math.log(r[2]/l[2])) for l,r in zip(rows,rows[1:])
                   if (sample=='all' or r[0] not in (2020,2021,2022)) and
                   (period=='full' or (period=='early')==(r[0]<=2002))]
            self.assertEqual(len(pairs),n)
            x,y=zip(*pairs)
            self.assertAlmostEqual(statistics.linear_regression(x,y).slope,slope,places=7)
            self.assertAlmostEqual(statistics.correlation(x,y)**2,r2,places=7)

    def test_intensity(self):
        for source,start,change,delta,*parts in data['e']:
            k=4 if source=='E' else 5
            a,b=data['a'][start-1980],data['a'][-1]
            self.assertAlmostEqual(100*(b[k]/b[1]*a[1]/a[k]-1),change,places=6)
            self.assertAlmostEqual(sum(parts),delta,places=6)
            self.assertEqual(b[k]-a[k],delta)
        for j in [2,3]:
            values={k:[r[j] for r in data['r'] if r[0]==k] for k in set(r[0] for r in data['r'])}
            self.assertEqual(len(values),6)
            for n in [1,3]:
                order=sorted(values,key=lambda k:sum(values[k][-n:]),reverse=True)
                self.assertEqual(order.index('MYS'),j-2)
            changes={k:100*(v[-1]/v[0]-1) for k,v in values.items()}
            self.assertAlmostEqual(changes.pop('MYS'),[-5.384715,66.033061][j-2],places=4)
            self.assertAlmostEqual(statistics.median(changes.values()),[-26.881552,65.749783][j-2],places=4)

    def test_forecasts(self):
        _,base,known,issued=data['annual']
        self.assertEqual([round(100*(1-x/base),2) for x in [known,issued]],[18.67,0.56])
        for family,n in [('original',8),('extension',14)]:
            rows=sorted([r for r in data['t'] if r[0]==family],key=lambda r:1 if r[4] is None else r[4])
            self.assertEqual(len(rows),n)
            adj=0
            for i,r in enumerate(rows):
                if r[4] is None:
                    self.assertEqual(r[2],12)
                    self.assertIsNone(r[5])
                    continue
                adj=max(adj,min(1,r[4]*(n-i)))
                self.assertAlmostEqual(r[5],adj,places=10)
            self.assertEqual(sum(r[5] is not None and r[5]<0.05 for r in rows),1)
        f=next(r for r in data['f'] if r[:3]==[3,2,'forest'])
        self.assertEqual(round(100*f[3]/(f[3]+f[8]),2),9.71)
        self.assertLess(f[7],f[8])

if __name__=='__main__':
    unittest.main()
