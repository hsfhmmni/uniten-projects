"""Adversarial and positive controls. Artificial examples only."""
import unittest,tempfile,random,json
from unittest.mock import patch
from pathlib import Path
from contextlib import nullcontext
import analysis_a3 as a
import live_a3 as l
from runner import transact,controlled_run,PARENT,BRANCH
from datetime import timedelta,date

def parser(blob,kind):
    return json.loads(blob)

def capture(j,kind,missing=False):
    o=l.F+j
    data=[[t,(100 if kind else 900)+t%11] for t in range(o-54,o)]
    if missing:data.pop(-2)
    start=l.instant(o,17)+timedelta(seconds=1)
    return [(start,start+timedelta(seconds=1),l.encode(data),'mock')]

def proof(j,r):
    return dict(primary=None,backup=(l.digest(r),l.instant(l.F+j,20)))

def verify(provider,token,h):
    return token[1] if token[0]==h else None

class Replay(unittest.TestCase):
    def test_equal_information(self):
        rng=random.Random(7)
        for d in (2,3,4):
            for w in (6,12,24):
                for _ in range(5):
                    y=[rng.uniform(500,800) for t in range(100)]
                    blocks=tuple((tuple(y[k:k+37]),)*2 for k in [*range(w),w+d+2])
                    f=a.predict(blocks,d)
                    self.assertAlmostEqual(f['C1'],f['CE'],places=9)
                    if w==12:
                        self.assertNotIn('CE',a.predict(blocks,d,True))

    def test_holds(self):
        for sequence,expected in [([b'a',b'b'],[False,False]),([b'a',b'a',b'b',b'c'],[False,False,True,True])]:
            with tempfile.TemporaryDirectory() as d:
                calls=[]
                def fake(payload):
                    calls.append(bool(payload))
                    return sequence.pop(0)
                with self.assertRaises(RuntimeError):
                    transact(fake,Path(d),'dummy',lambda:None)
                self.assertEqual(calls,expected)
                self.assertEqual([p.name for p in Path(d).iterdir()],['HOLD.json'])
        with self.assertRaises(ValueError):
            controlled_run(None,None,'x','STAGE K AUTHORISED')

    def test_failed_publication(self):
        # The final rename can fail, or be interrupted, after scores reach the temporary file.
        good=json.dumps({'release':{'score':1}}).encode()
        for error,raised in [(OSError,RuntimeError),(KeyboardInterrupt,KeyboardInterrupt)]:
            for locked in (False,True):
                with tempfile.TemporaryDirectory() as d:
                    sequence=[b'a',b'a',good,good]
                    with patch.object(Path,'rename',side_effect=error('stop')):
                        with patch.object(Path,'unlink',side_effect=OSError) if locked else nullcontext():
                            with self.assertRaises(raised):
                                transact(lambda _:sequence.pop(0),Path(d),'dummy',lambda:None)
                    self.assertFalse(any(b'score"' in p.read_bytes() for p in Path(d).iterdir()))
                    self.assertTrue(json.loads((Path(d)/'HOLD.json').read_bytes())['cleared'])

    def test_restricted_release(self):
        from metrics import historical
        from metrics.test_metrics import row
        rows=[row(t) for t in a.dates('2017-12',107)]
        sizes={'2/12':38,'4/12':106,'3/6':107,'3/24':95}
        full=historical(rows,'monthend',{k:rows[-n:] for k,n in sizes.items()},rows,{r['target']:101. for r in rows},
                        {k:{r['target']:'fixture' for r in rows[:-n]} for k,n in sizes.items()})
        out=a.restricted(full)
        self.assertEqual(out['omission']['6'],dict(block_count=102,minimum=2.,maximum=2.,positive_share=1.))
        self.assertEqual(set(out['outcome_revision']),{'first','later','changed','missing','missing_count'})
        self.assertIn('blocks',full['omission']['6'])
        self.assertEqual({k:v for k,v in out.items() if k not in ('omission','outcome_revision')},
                         {k:v for k,v in full.items() if k not in ('omission','outcome_revision')})
        for text in ('2025','3,529.273','2026'):self.assertIn(text,a.EDITION_WARNING)

    def test_replacement_lineage(self):
        self.assertEqual((PARENT[:7],BRANCH),('76f815a','project-5-study-2-a3-r2'))

    def test_checks_all(self):
        fake=[dict(arm='MY',area='MY',lag=2,window=12,origin=l.month(o),
             target=l.month(o+3),cutoff=l.month(o-2),history_start=l.month(o-54),
             feedback_start=l.month(o-13),feedback_end=l.month(o-2),history_sha256='x')
             for o in range(l.F,l.F+7)]
        db=a.p.Inputs()
        db.fixed['MY','MY']={t:(1000.,100.) for t in range(l.F-54,l.F+6)}
        for r in fake:
            r['history_sha256']=a.p.window(l.number(r['origin']),2,12,db.reader('MY','MY',2))[1]
        with patch.object(a,'inspect',wraps=a.inspect) as ref:
            a.replay(db,fake)
            self.assertEqual(ref.call_count,14)
        fake[1]['history_sha256']='bad'
        with self.assertRaises(ValueError):a.replay(db,fake)

    def test_controls(self):
        from metrics.test_metrics import row
        data=[dict(row(t),CE=103.) for t in a.dates('2000-01',3)]
        s=a.comparison(data)
        self.assertEqual(s['gain'],{'C0':2.,'CE':-1.})
        self.assertIsNone(s['models']['CE']['worst_four'])
        with patch('metrics.extended._diagnostic',side_effect=AssertionError):
            public,_=a.revised([row(t) for t in a.FULL],[row(t) for t in a.dates('2017-12',107)])
            self.assertNotIn('diagnostic',public)

    def test_timing(self):
        start,end,b,label=capture(0,0)[0]
        retry=(start+timedelta(minutes=30),end+timedelta(minutes=30),b,label)
        for first in [(start,None,b'',label),(start,start+timedelta(minutes=31),b,label),
                      (None,None,b'',label),(start,end,b'bad',label)]:
            self.assertTrue(l.select(l.F,0,[first,retry],parser)[0])
        for first in [capture(0,0,True)[0],capture(0,0)[0]]:
            with self.assertRaises(ValueError):l.select(l.F,0,[first,retry],parser)
        with self.assertRaises(ValueError):
            l.select(l.F,0,[(l.instant(l.F,17,1),end,b,label)],parser)
        values=json.loads(b)
        for v in [[[l.F-70,0]]+values,values+[values[0]],[[l.F-54,0]]+values[1:]]:
            result,log=l.select(l.F,0,[(start,end,l.encode(v),label)]+([] if len(v)>54 and v[0][1]==0 else [retry]),parser)
            self.assertTrue(result)
            self.assertEqual(log[0]['status'],'selected' if v[0][0]==l.F-70 else 'invalid')

    def test_custody(self):
        records,raw,proofs={},{},{}
        for j in range(63):
            raw[j]=[capture(j,0),capture(j,1,j==2)]
            records[j]=l.seal_record(j,records,raw[j],parser,'mock')
            proofs[j]=proof(j,records[j])
        def run():
            return l.rebuild(records,raw,proofs,verify,'mock','2032-03',parser)
        r=run()
        self.assertEqual(r['matched_controls']['n'],47)
        self.assertEqual(r['counts']['abstained'],1)
        self.assertEqual(r['ledger'][0]['first_offset'],4)
        for h in (18,23):
            proofs[0]['backup']=(l.digest(records[0]),l.instant(l.F,h))
            result=run()
            self.assertEqual(result['unsupported'],['2027-01'])
            self.assertNotIn('screens',result)
        proofs[0]=proof(0,records[0])
        original=raw[5]
        raw[5]=[capture(5,0,True),capture(5,1)]
        self.assertIn(5,run()['failures'])
        raw[5]=original
        records[9]['freeze']['L']+=1
        proofs[9]=proof(9,records[9])
        result=run()
        self.assertEqual(result['status'],'withdrawn')
        self.assertIn(9,result['failures'])
        self.assertIn(10,result['broken_links'])

    def test_parquet(self):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:self.skipTest('optional live adapter needs PyArrow')
        for k,r in enumerate([dict(sector='local',consumption=100.),dict(section='C',series='abs',index=100.)]):
            stream=pa.BufferOutputStream()
            pq.write_table(pa.Table.from_pylist([dict(r,date=date(2026,11,1))]),stream)
            self.assertEqual(list(l.parquet(stream.getvalue().to_pybytes(),k)),[(l.F-2,100.)])

if __name__=='__main__':unittest.main()
