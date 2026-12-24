"""No evaluation data. Artificial inputs only."""
import tempfile,unittest,random,json,math
from pathlib import Path
from fractions import Fraction as Q
from unittest.mock import patch
import runner as r
import controls as c
import analysis_a3 as a
import report_a5 as report
from models import details
from custody import number,encode

class NewMethods(unittest.TestCase):
    def test_identity_exact_scaling(self):
        rng=random.Random(6401)
        for d in (2,3,4):
            for w in (6,12,24):
                o=number('2030-01')
                levels={t:(rng.randint(2000,5000),rng.randint(40,250)) for t in range(o-80,o+1)}
                def make(scale):
                    blocks,_=a.p.window(o,d,w,lambda k:('demo',lambda t:(levels[t][0]*scale,levels[t][1])))
                    y=tuple(levels[t][0]*scale for t in range(o-d-47,o-d+1))
                    return y,blocks,c.added(y,blocks,d)
                y,b,v=make(1)
                doubled=make(2)[2]
                info=details(b,d)
                self.assertEqual(c.smooth(y,1),info['Zy'])
                for key in v:self.assertAlmostEqual(2*v[key],doubled[key],places=8)
                for k in (3,12):
                    m=[Q(sum(y[j-k+1:j+1]),k) for j in range(11,48)]
                    z=[abs(m[t]/m[t-12]-1) for t in range(12,37)]
                    self.assertEqual(len(set(z)),25)
                    rank=1-Q(sum(x<z[-1] for x in z[:-1]),12)
                    self.assertAlmostEqual(float(rank),c.smooth(y,k))
                    f=info['forecast']
                    expected=max(0.,f['F0']+info['shift0']+float(rank)*(f['G']-f['S'])/8)
                    self.assertAlmostEqual(expected,v['CM'+str(k)],places=8)
    def test_dates(self):
        start=number('2022-10')
        seen=[]
        for t in range(start,start+45):
            e=t-5
            if any(number('2020-03')<=m<=number('2021-12') for k in range(e-24,e+1) for m in (k,k-12)):
                seen.append(t)
        self.assertEqual(seen,list(range(start,start+32)))
        o=number('2023-11')
        db=a.p.Inputs()
        db.fixed['MY','MY']={t:(100*c.days(t),50) for t in range(o-70,o)}
        blocks,_=a.p.window(o,2,12,db.reader('MY','MY',2))
        result=c.augment(db,('MY','MY',2,12,False),o,blocks,a.predict(blocks,2),a.predict)
        self.assertEqual(result['S'],2800)
        for k in report.NAMES5:self.assertAlmostEqual(result['per_day'][k],2900.)
        for h in (5,6,7):
            self.assertAlmostEqual(c.hw(tuple(range(100,112))*4,h),99+h)
    def test_oldest(self):
        o=number('2022-07')
        db=a.p.Inputs()
        db.fixed['MY','MY']={t:(100.,20.) for t in range(o-48,o)}
        a.p.window(o,2,6,db.reader('MY','MY',2))
        with self.assertRaises(KeyError):c.history(db,('MY','MY',2,6,False),o)
        db.fixed['MY','MY'][o-49]=(101.,20.)
        y,h=c.history(db,('MY','MY',2,6,False),o)
        self.assertEqual(y[0],101.)
        db.fixed['MY','MY'][o-49]=(103.,20.)
        self.assertNotEqual(h,c.history(db,('MY','MY',2,6,False),o)[1])
        db.sales={t:(1.,o-1) for t in range(o-51,o)}
        db.sales[o-51]=(2.,o)
        with self.assertRaises(ValueError):c.history(db,('preoutlook','US',4,12,False),o)
    def test_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)/'stage_jr'
            home.mkdir()
            r.clean(home)
            (home/'__pycache__').mkdir()
            with self.assertRaises(ValueError):r.clean(home)
    def test_postcommit(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)
            obj={'release':{},'table':'h\n'+'row\n'*3163}
            actual=Path.rename
            def fail(file,to):
                if to.name=='monthly.csv':
                    self.assertTrue((dest/'MATCHED.json').exists())
                    raise OSError
                return actual(file,to)
            with patch.object(Path,'rename',fail):
                with self.assertRaises(RuntimeError):
                    r.transact(lambda p:encode(obj) if p else b'x',dest,'test',lambda:None)
            self.assertEqual(r.classify(dest,'test'),'quarantine')
            self.assertFalse((dest/'HOLD.json').exists())
    def test_interpretation(self):
        from metrics.test_metrics import row
        for c1,cm,expected in [(100,105,'no primary'),(101,101,'smoothing'),(103,101,'ahead')]:
            x=dict(row('2001-01'),C1=c1,CM3=cm,CM12=cm,HW=105.,CE=100.)
            self.assertTrue(report.compare([x])['reading'].startswith(expected))
