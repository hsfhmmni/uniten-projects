"""Independent synthetic incident and degradation tests for A4."""
import unittest,json,tempfile,random
from unittest.mock import patch
from pathlib import Path
from datetime import timedelta,date
from test_a3 import capture,proof,parser,verify
import runner as r
import live_a3 as l

class Incidents(unittest.TestCase):
    def test_commit_boundary(self):
        actual=Path.rename
        for before in (True,False):
            def stop(src,dest):
                if not before: actual(src,dest)
                raise KeyboardInterrupt
            with tempfile.TemporaryDirectory() as tmp,patch.object(Path,'rename',stop):
                dest=Path(tmp)
                obj={k:{} for k in ['MY','monthend','clocks','panel','extended','matched_controls','interpretation']}
                with self.assertRaises(KeyboardInterrupt):
                    r.transact(lambda b:l.encode(dict(release=obj)) if b else b'a',dest,'mock',lambda:None)
                self.assertEqual(r.classify(dest,'mock'),'hold' if before else 'installed-review-required')
                self.assertEqual(len(list(dest.iterdir())),1)
                (dest/'pending').write_bytes(b'orphan')
                self.assertEqual(r.classify(dest,'mock'),'quarantine')
                with self.assertRaises(ValueError):r.transact(None,dest,'mock',None)

    def test_late_dispatch(self):
        s,e,b,m=capture(0,0)[0]
        v,log=l.select(l.F,0,[(s+timedelta(seconds=64),e+timedelta(seconds=64),b,m),
                             (s+timedelta(minutes=30),e+timedelta(minutes=30),b,m)],parser)
        self.assertTrue(v)
        self.assertEqual(log[0]['status'],'outside-window')
        self.assertIn('17:01:05',log[0]['sent'])
        self.assertEqual(log[1]['status'],'selected')

    def test_exceptions(self):
        first=capture(0,0)[0]
        s,e,b,m=first
        retry=(s+timedelta(minutes=30),e+timedelta(minutes=30),b,m)
        for error in [OSError,IndexError,AttributeError,MemoryError,NotImplementedError]:
            with patch('test_a3.parser',side_effect=[error(),parser(b,0)]) as parse:
                self.assertTrue(l.select(l.F,0,[first,retry],parse)[0])

    def test_decoder(self):
        try:
            import pyarrow as pa,pyarrow.parquet as pq
        except ImportError:self.skipTest('PyArrow needed for corruption exercise')
        st=pa.BufferOutputStream()
        pq.write_table(pa.Table.from_pylist([dict(sector='local',consumption=100.+t,date=date(2026,1+t,1)) for t in range(11)]),st)
        g=st.getvalue().to_pybytes()
        rng=random.Random(1213)
        s,e,_,m=capture(0,0)[0]
        retry=(s+timedelta(minutes=30),e+timedelta(minutes=30),g,m)
        errors=retry_count=0
        for _ in range(400):
            z=bytearray(g)
            for _ in range(3): z[rng.randrange(len(z))]^=rng.randrange(1,256)
            first=(s,e,bytes(z),m)
            try: list(l.parquet(first[2],0))
            except Exception: errors+=1
            try:
                values,log=l.select(l.F,0,[first,retry],l.parquet)
            except ValueError as err:
                self.assertEqual(str(err),'retry after success')
                values,log=l.select(l.F,0,[first],l.parquet)
            if len(log)==2:
                self.assertEqual(len(values),11)
                retry_count+=1
        print('400 mutations, decoder errors',errors,'retries',retry_count,'parseable',400-retry_count)
        self.assertGreaterEqual(retry_count,errors)
        self.assertGreater(errors,0)

    def world(self,gaps=()):
        rec,raw,proofs={},{},{}
        for j in range(63):
            if j in gaps:continue
            raw[j]=[capture(j,0),capture(j,1)]
            rec[j]=l.seal_record(j,rec,raw[j],parser,'mock')
            proofs[j]=proof(j,rec[j])
        return rec,raw,proofs

    def test_gaps(self):
        for gaps in [(5,),(0,1),(9,10,11),(62,)]:
            rec,raw,p=self.world(gaps)
            x=l.rebuild(rec,raw,p,verify,'mock','2032-03',parser)
            self.assertEqual(x['status'],'withdrawn')
            self.assertNotIn('screens',x)
            self.assertTrue(set(gaps)<=x['failures'].keys())
            self.assertEqual(len(rec),63-len(gaps))
            if gaps==(5,):
                self.assertEqual(rec[6]['previous'],{'missing':'2027-06'})
                self.assertIn('unavailable',rec[9]['freeze'])
                self.assertNotIn('L',rec[9]['freeze'])
                self.assertGreater(x['verified_slots'],0)

    def test_masked_freeze(self):
        rec,raw,p=self.world()
        rec[9]['freeze']['L']+=1
        for j in range(9,63):
            rec[j]['previous']=l.digest(rec[j-1])
            p[j]=proof(j,rec[j])
        p[5]['backup']=None
        x=l.rebuild(rec,raw,p,verify,'mock','2032-03',parser)
        self.assertEqual(set(x['failures']),{5,9})
        self.assertIn('2027-10',x['unsupported'])

    def test_verifier(self):
        rec,raw,p=self.world()
        p[0]['primary']='bad'
        def verifier(route,t,h):
            if t=='bad':raise OSError
            return verify(route,t,h)
        x=l.rebuild(rec,raw,p,verifier,'mock','2032-03',parser)
        self.assertEqual(x['status'],'complete')
        self.assertEqual(x['routes'][0]['primary'],'verifier-error')
        p[0]['backup']='bad'
        x=l.rebuild(rec,raw,p,verifier,'mock','2032-03',parser)
        self.assertEqual(x['status'],'withdrawn')
        self.assertIn(0,x['failures'])
