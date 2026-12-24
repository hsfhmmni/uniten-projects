"""Negative controls for the live and archive boundaries. Synthetic only."""
import unittest
from custody import (snapshot,month,number,pick,instant,on_time,schedule,rehearsal)
from pipeline import Inputs,window
from lock import controlled_run
import metrics

class Boundary(unittest.TestCase):
    def test_original_capture_and_stale(self):
        o=number('2028-02'); t=instant(o,17)
        old={o-3:3.};fresh={o-2:1.}
        self.assertEqual(t.day,29)
        self.assertIs(pick(o,[(t,instant(o,18),old)]),old)
        self.assertEqual(pick(o,[(t,instant(o,18,1),old)]),{})
        with self.assertRaises(ValueError):
            pick(o,[(t,t,old),(instant(o,17,30),instant(o,17,31),fresh)])
        self.assertEqual(pick(o,[(t,t,{o:float('nan')}),(instant(o,17,30),instant(o,17,31),fresh)]),fresh)
        for k in (instant(o,18),instant(o,23),None):self.assertFalse(on_time(o,k))
        self.assertTrue(on_time(o,instant(o,22,59)))

    def test_no_future(self):
        o=number('2028-02')
        y={t:7.+t%12 for t in range(o-54,o-1)}
        x={t:12.+t%5 for t in y}
        a=snapshot(o,y,x)
        self.assertTrue(a[0] and a[1])
        y[o-1]=y[o+3]=1.e8;x[o-1]=1.e11
        self.assertEqual(a,snapshot(o,y,x))
        del x[o-54]
        self.assertEqual(snapshot(o,y,x),(True,None))
        del y[o-2]
        self.assertEqual(snapshot(o,y,x),(False,None))

    def test_proof_failure(self):
        first='2027-01'
        s,h=rehearsal(first)
        self.assertEqual(h,rehearsal(first)[1])
        with self.assertRaises(ValueError):metrics.live(s,first,'2031-09')
        s[0]['proof']=False
        self.assertEqual(metrics.live(s,first,'2032-03')['status'],'integrity_failure')

    def test_us_embargo(self):
        o=number('2025-03')
        db=Inputs();read=db.reader('preoutlook','US',4)
        db.release[o]='2025-03-10'
        db.editions['preoutlook',4,o]='2025-03-10'
        with self.assertRaises(ValueError):read(o)
        db.editions['preoutlook',4,o]='2025-03-09'
        db.sales={t:(10.,t+2) for t in range(o-60,o)}
        db.industrial['2025-03-09'][o-4]=3.
        self.assertEqual(read(o)[1](o-4),(10.,3.))
        db.sales[o-4]=(10.,o)
        with self.assertRaises(ValueError):read(o)[1](o-4)
        db.sales[o-11]=(10.,o-7)
        with self.assertRaises(ValueError):read(o)

    def test_gate(self):
        with self.assertRaises(ValueError):controlled_run(None,None,None,'HOLD')
        self.assertEqual(len(schedule('2027-01')),63)
        self.assertEqual(schedule('2027-01')[47]['target'],'2031-03')
