"""A5 descriptive comparisons and private export. No spectral calculation."""
import csv,io
from statistics import fmean
from metrics.core import model,gain,level,NAMES,checked
from pipeline import check
from custody import month,number
NAMES5=(*NAMES,'CE','CM3','CM12','HW')
ORDER=('revised_us','monthend','preoutlook','MY','panel')
TEXT="""Three months ahead. C1 uses the size of annual manufacturing change, ignoring direction.
A tie or loss to C0 means this rule did not improve here. A gain over C0 without a gain over CE
can reflect weight. If either moving average matches or beats C1, smoothing remains an explanation.
Beating all four is consistent with value for this rule only. Never infer unique information,
causation, significance or deployment value. HW is a separate fixed benchmark.
Eight synthetic electricity echoes beat C0 and CE in 42–79%, 52–94%, 48–100% of runs
at 45, 107, 586 months respectively. With CM3 and CM12 the ranges were 3–27%, 1–19% and 0–3%.
A simulated 70% directional oracle won against all four in 30%, 17%, 3%. These are artificial
scenarios, not empirical probabilities. Malaysian results pool 27 development, 12 exposed and
6 provisional observations. Earlier Malaysian raw comparisons were public. Pandemic overlap
refers to the rank window only. Month length, moving holidays, shock echoes, revisions and
overlapping arms limit interpretation. No secrecy claim or independent replication across arms."""
def compare(rows):
    checked(rows)
    keys=('C0','CE','CM3','CM12','HW','C1')
    models={}
    for k in keys:
        for r in rows:level(r[k])
        m=model(rows,k)
        models[k]={field:m[field] for field in ('mae','maximum','worst_four')}
    gains={k:fmean(gain(r,k) for r in rows) for k in keys[:-1]}
    reading=next((text for k,text in [('C0','no primary improvement'),('CE','weight may explain'),
                   ('CM3','smoothing may explain'),('CM12','smoothing may explain')] if gains[k]<=0),
                  'ahead of four specified controls only')
    return dict(n=len(rows),models=models,gain=gains,reading=reading)

def extend(result,cells):
    result['interpretation']=TEXT
    result['evidence_order']=list(ORDER)
    result['daily']={}
    for arm,c,d in [('MY','MY',2),('monthend','US',3)]:
        rows=cells[arm,c,d,12,False]
        result['daily'][arm]=compare([dict(target=r['target'],Y=r['Y'],**r['per_day']) for r in rows])
    my=cells['MY','MY',2,12,False]
    check(len(my)==45 and my[31]['target']=='2025-05' and my[32]['target']=='2025-06','split')
    result['rank_overlap']={'through_2025_05':compare(my[:32]),'from_2025_06':compare(my[32:])}
    check(all(all(x[k]==y[k] for k in NAMES5) for x,y in zip(cells['panel','US',3,12,False],
        cells['revised_us','US',3,12,False][-166:],strict=True)),'US panel parity')

def export(cells):
    fp=io.StringIO(newline='')
    cols=['arm','area','lag','window','separate','origin','target','Y','official',*NAMES5,
          *['daily_'+k for k in NAMES5]]
    w=csv.DictWriter(fp,fieldnames=cols,lineterminator='\n')
    w.writeheader()
    for key in sorted(cells,key=lambda k:(ORDER.index(k[0]),*k[1:])):
        a,c,d,n,s=key
        for row in cells[key]:
            t=row['target']
            fields={k:row[k] for k in NAMES5 if k in row}
            check(set(fields)==set(NAMES if s else NAMES5),'export coverage')
            w.writerow(dict(arm=a,area=c,lag=d,window=n,separate=int(s),origin=month(number(t)-3),
                target=t,Y=row['Y'],official=row.get('official',''),**fields,
                **{'daily_'+k:row['per_day'][k] for k in NAMES5 if 'per_day' in row}))
    return fp.getvalue()
