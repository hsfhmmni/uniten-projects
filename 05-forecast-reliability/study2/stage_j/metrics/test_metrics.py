"""Synthetic design verification only. From stage_j use python -B -m metrics.test_metrics."""
import math
import random
import unittest
import json
from . import summary, live, clocks, historical, extended, panel
from .core import dates, NAMES, stamp, month
from .extended import AREAS,FULL,PANEL,_diagnostic,_t4


def row(target, y=103.):
    return dict({k:100. for k in NAMES},target=target,Y=y,C1=102.,floor0=False,floor1=False)


def slot(o):
    return dict(origin=o,state='issued',proof=True,electricity_ready=True,
                reason='',forecast={k:102. if k=='C1' else 100. for k in NAMES},
                captures={stamp(month(o)+9):103.,stamp(month(o)+15):104.})


def followup(slots):
    return live(slots,'2100-01','2105-03')


def review_for(x):
    return dict(reviewer='synthetic reviewer',assessment='synthetic only',evidence='mock',
                independent=True,continuity=True,weak_dependence=True,instability=False,
                series_sha256=_diagnostic(x,None)['series_sha256'])


class Synthetic(unittest.TestCase):
    def test_descriptive(self):
        rows=[row(t) for t in dates('2000-01',10)]
        for i,r in enumerate(rows):
            r['Y']=100+i
        s=summary(rows)
        m=s['models']['C0']
        self.assertEqual((m['mae'],m['p90'],m['worst_four'],m['mean_signed']),(4.5,8,7.5,4.5))
        self.assertEqual(m['largest_under'],9)
        self.assertEqual(m['penalty']['4'],18)
        self.assertEqual(s['comparisons']['C0']['ties'],1)
        self.assertEqual(s['comparisons']['C0']['wins'],8)
        self.assertIsNone(summary(rows[:3])['models']['C0']['worst_four'])
        self.assertIsNone(summary(rows[:1])['relative_gain'])
        self.assertIsNone(summary(rows[:1])['tail_ratio'])
        with self.assertRaises(ValueError):
            summary(rows+rows)
        with self.assertRaises(ValueError):
            summary([row('2002-01',float('nan'))])

    def test_economics(self):
        r=row('2100-01',101.)
        self.assertEqual(summary([r])['economics']['break_even'],1.)
        self.assertEqual(summary([r])['economics']['above'],'C1')
        self.assertEqual(summary([r])['economics']['below'],'C0')
        r.update(C1=100.)
        self.assertTrue(summary([r])['economics']['equal_all'])

    def test_live(self):
        slots=[slot(t) for t in dates('2100-01',48)]
        self.assertEqual(followup(slots)['realised_direction'],'C1')
        for r in slots[:4]:
            r['reason']='delayed'
            r['captures']={stamp(month(r['origin'])+10):103.}
        out=followup(slots)
        self.assertEqual(out['lower'],80/48)
        self.assertEqual(out['upper'],2)
        self.assertTrue(out['screens']['interpretable'])
        self.assertEqual(out['counts']['missing_revision'],4)
        slots[0]['captures']={}
        out=followup(slots)
        self.assertEqual(out['status'],'incomplete')
        self.assertIsNone(out['realised_direction'])
        self.assertEqual(out['lower'],80/48)
        slots[4].update(state='abstain',reason='outage',forecast=None)
        self.assertFalse(followup(slots)['screens']['interpretable'])
        slots[4].update(proof=False)
        self.assertEqual(followup(slots)['status'],'integrity_failure')
        with self.assertRaises(ValueError):
            live(slots,'2100-01','2105-02')

    def test_live_ties(self):
        slots=[slot(t) for t in dates('2100-01',48)]
        for r in slots:
            r.update(state='abstain',reason='outage',forecast=None)
        result=followup(slots)
        self.assertEqual(result['realised_direction'],'tie')
        self.assertFalse(result['screens']['interpretable'])
        for r in slots:
            r.update(slot(r['origin']))
            r['captures']={stamp(month(r['origin'])+4):100.}
        self.assertEqual(followup(slots)['realised_direction'],'C0')
        del slots[0]['forecast']['S']
        with self.assertRaises(ValueError):
            followup(slots)
        slots[0]['reason']='benchmark unavailable'
        self.assertTrue(followup(slots)['benchmark_audit_issue'])

    def test_historical(self):
        for arm,t,n,expected in [('MY','2022-10',45,{'3/12':43,'4/12':41,'2/6':45,'2/24':33}),
                                 ('monthend','2017-12',107,{'2/12':38,'4/12':106,'3/6':107,'3/24':95})]:
            r=[row(ti) for ti in dates(t,n)]
            v={k:r[-i:] for k,i in expected.items()}
            e={k:{a['target']:'fixture' for a in r[:-i]} for k,i in expected.items()}
            rev={a['target']:101. for a in r} if arm!='MY' else {}
            result=historical(r,arm,v,r,rev,e)
            self.assertEqual(len(result['omission']['6']['blocks']),n-5)
            self.assertEqual(result['omission']['12']['positive_share'],1)
            if arm=='MY':
                self.assertEqual(result['development']['n'],27)
            else:
                self.assertEqual(result['outcome_revision']['changed'],107)
        p=[dict(a,official=101.) for a in r[2:]]
        self.assertTrue(clocks(r,p)['concordant'])
        self.assertIsNone(clocks(r,p[:-1])['concordant'])

    def test_spectral(self):
        def wave(j,k):
            return [k*(1+math.cos(math.tau*j*i/586)) for i in range(586)]
        for k in (1,-1,7):
            q=_diagnostic(wave(1,k),None)
            self.assertAlmostEqual(q['T'],math.copysign(math.sqrt(8),k))
            self.assertIsNone(q['p'])
        for j in (0,3):
            self.assertIsNone(_diagnostic(wave(j,1),None)['T'])
        self.assertIsNone(_diagnostic([1.]*585,None)['T'])
        self.assertAlmostEqual(_t4(2.776445105),.05,places=9)
        self.assertEqual(_t4(0),1.)
        rng=random.Random(5)
        x=[rng.uniform(-1,1) for _ in range(586)]
        self.assertIsNone(_diagnostic(x,None)['p'])
        rev=review_for(x)
        self.assertTrue(_diagnostic(x,rev)['calibrated'])
        rev.update(instability=True)
        self.assertIsNone(_diagnostic(x,rev)['interval'])
        for values in [wave(1,1),x[:293]+[v*5 for v in x[293:]],x[:293]+[v+5 for v in x[293:]]]:
            self.assertIsNone(_diagnostic(values,review_for(values))['p'])

    def test_extended(self):
        r=[row(t) for t in FULL]
        m=[row(t) for t in dates('2017-12',107)]
        a=extended(r,m)
        self.assertEqual(a['joint_editions']['revised_both_inputs_and_truth']['n'],106)
        self.assertEqual(len(a['trailing60']),527)
        self.assertEqual(len(a['epochs']),6)
        self.assertEqual(len(a['annual']),50)
        areas={c:[row(t) for t in PANEL] for c in AREAS}
        s=panel(areas,r)
        self.assertEqual((s['n_dates'],s['average'],s['positive']),(166,2.,10))
        json.dumps([a,s],allow_nan=False)
        areas['US'][0]['A']=99.
        with self.assertRaises(ValueError):
            panel(areas,r)
        del areas['US']
        with self.assertRaises(ValueError):
            panel(areas,r)


if __name__=='__main__':
    unittest.main()
