"""Synthetic-only parity and invariance checks. Run python -B independent/check.py."""
import math
from pathlib import Path
import random
import sys

from reference import inspect, assert_matches

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import models

if not __debug__:
    raise RuntimeError('Enable assertions')


def blocks_for(sales, editions, origin, lag, width):
    cutoff = origin-lag
    historical = range(cutoff-width+1-3, cutoff-3+1)
    blocks = []
    for issue in (*historical, origin):
        months = range(issue-lag-36, issue-lag+1)
        blocks.append(([sales[m] for m in months], [editions[issue][m] for m in months]))
    return blocks


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-8), (a, b)


def run():
    seed = random.Random(20261223)
    cases = future = floors = flipped = corrections = 0
    signs = set()
    keys = {'S','G','A','P','E','F0','F1','C0','C1'}
    for d, w in [(2,6),(2,12),(2,24),(3,6),(3,12),(3,24),(4,12)]:
        for i in range(48):
            o = seed.randrange(1000, 9999)
            cutoff = o-d
            months = range(o-90, o+5)
            y = {m:seed.uniform(10,400) for m in months}
            x = {m:seed.uniform(80,150) for m in months}
            if i == 0:
                y = dict.fromkeys(months, 100.)
                x = dict.fromkeys(months, 200.)
            if i == 1:
                # Exact ties at some, but not all, annual magnitudes.
                y = {m: float(100+100*(m%7==0)) for m in months}
                x = {m: float(100+100*(m%11==0)) for m in months}
            if i == 2:
                # Abrupt contraction. Earlier annual anchors all much larger.
                y = {m: (10. if m >= cutoff-w+1 else 10000.) for m in months}
            if i == 3:
                y = {m:100. for m in months}
                y[cutoff] = math.nextafter(100., 200.)
            # Similar but distinct factory editions at historical origins.
            issues = [*range(cutoff-w-2, cutoff-2),o]
            editions = {k: {m: (x[m] if i<4 else x[m]+seed.randrange(3)) for m in months}
                        for k in issues}
            blocks = blocks_for(y, editions, o, d, w)
            alt = {m:(y[m] if m<=cutoff else y[m]*7.) for m in months}
            later = {k:{m:(v if m<=k-d else v+50.) for m,v in issue.items()}
                     for k,issue in editions.items()}
            new = blocks_for(alt, later, o, d, w)
            assert new == blocks
            factory_only = [(ys, [1.]*37) for ys,xs in blocks]
            historic_only = factory_only[:-1]+blocks[-1:]
            baseline = None
            for separate in ([False, True] if w==12 else [False]):
                cases += 1
                ref = inspect(blocks, d, separate)
                check = models.details(blocks, d, separate=separate)
                pred = models.predict(blocks, d, separate=separate)
                assert set(pred)==set(ref['forecast'])==keys
                assert_matches(blocks, d, separate, pred)
                if i == 0:
                    for bad in [{**pred, 'C0':pred['C0']+1}, {**pred, 'F0':float('nan')}, {}]:
                        try:
                            assert_matches(blocks,d,separate,bad)
                        except ValueError:
                            pass
                        else:
                            raise AssertionError('corruption not detected')
                assert check['forecast']==pred
                for name in keys:
                    close(pred[name], ref['forecast'][name])
                for name in ('B','Zy','Zi','p','shift0','shift1'):
                    close(check[name], ref[name])
                for f in ('floor0','floor1'):
                    assert bool(check[f]) == bool(ref[f])
                    floors += int(bool(ref[f]))
                assert pred==models.predict(new, d, separate=separate)
                future += 1
                if i==0:
                    assert all(v == 100. for v in pred.values())
                    assert check['Zy']==check['Zi']==check['B']==0
                if i==3:
                    assert check['Zy']==-1.
                neutral = models.predict(factory_only, d, separate=separate)
                for name in keys-{'F1','C1'}:
                    assert neutral[name]==pred[name]
                assert neutral['F0']==neutral['F1'] and neutral['C0']==neutral['C1']
                signs.add((check['shift0']>0)-(check['shift0']<0))
                if separate:
                    assert all(baseline[k]==pred[k] for k in keys-{'C1'})
                    corrections += int(pred['C1']!=baseline['C1'])
                else:
                    baseline = pred
                    assert pred==models.predict(historic_only,d)
                    if not check['floor0'] and not check['floor1']:
                        close(pred['C1']-pred['C0'], .125*check['Zi']*(pred['G']-pred['S']))
                    # Mutating an eligible factory input must sometimes change predictions.
                    flipped += int(pred['F1']!=neutral['F1'])
    assert signs=={-1,0,1} and floors>0 and flipped>0 and corrections>0
    print('independent synthetic cases:', cases, 'future checks:', future,
          'strict floor events:',floors,'factory positive controls:',flipped,
          'separate shift changes:',corrections)


if __name__=='__main__':
    run()
