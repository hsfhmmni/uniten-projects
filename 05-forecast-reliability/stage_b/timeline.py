"""Phase 07. Calendar and origin inputs only. Requires no repository checkout."""
import calendar
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import sys

def month(s):
    d=date.fromisoformat(s+'-01')
    if d.strftime('%Y-%m')!=s: raise ValueError('Noncanonical month')
    return 12*d.year+d.month-1

def label(k):
    y,m=divmod(k,12)
    return f'{y:04}-{m+1:02}'

def close(k):
    y,m=divmod(k,12)
    return date(y,m+1,calendar.monthrange(y,m+1)[1]).isoformat()+'T23:59:59+08:00'

END=month('2024-12')
START=month('2018-01')
FILES={'development.csv','early_manufacturing.csv','january.csv','february.csv',
       'differences.csv','dates.csv','settings.json','settings_v1_1.json'}

def hashes(folder):
    return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir())}

def checked(folder):
    if {f.name for f in folder.iterdir()}!=FILES or any(f.is_symlink() for f in folder.iterdir()):
        raise ValueError('Development file inventory')
    for name in FILES:
        if name.endswith('.csv'):
            with (folder/name).open() as f:
                for row in csv.DictReader(f):
                    if month(row['month'])>END: raise ValueError('Reserved month')
    rules=json.loads((folder/'settings.json').read_text())
    policy=json.loads((folder/'settings_v1_1.json').read_text())
    if policy['decision']!='descriptive_only' or policy['pilot_tests']:
        raise ValueError('Policy mismatch')
    return rules

def values(folder,name,column,first,last):
    out={}
    with (folder/name).open() as f:
        for r in csv.DictReader(f):
            k=month(r['month'])
            v=float(r[column])
            if k in out or not math.isfinite(v) or v<=0:
                raise ValueError('Duplicate or invalid value')
            out[k]=v
    if set(out)!=set(range(first,last+1)): raise ValueError('Incomplete series')
    return out

def paths(folder,rules):
    y=values(folder,'development.csv','local',START,END)
    m=values(folder,'early_manufacturing.csv','index',month('2015-01'),START-1)
    m.update(values(folder,'development.csv','manufacturing_2015_100',START,END))
    old=y | values(folder,'january.csv','local',month('2023-01'),END)
    routes={
        'archived':(y,y),
        'replace_local_2023_2024':(old,old),
        'replace_inputs_only_2023_2024':(old,y),
        'replace_scoring_only_2023_2024':(y,old)}
    if list(routes)!=rules['sensitivity']['sources']: raise ValueError('Source paths')
    return routes,m

def inputs(t,b,d,y,m):
    """A fresh copy of exactly the months required. No target value or precomputed loss."""
    if not month('2020-01')<=t<=END: raise ValueError('Outside development')
    if (b,d) not in ((2,2),(3,2),(4,2),(3,3),(4,4)): raise ValueError('Unknown delay pair')
    e=t-3-b
    i=t-3-d
    keys={t-12,e,e-12}
    ikeys={i,i-12}
    past=[]
    if t>=month('2022-01'):
        for k in range(25):
            keys.update([e-k,e-k-12])
            ikeys.update([i-k,i-k-12])
        for j in range(e-11,e+1):
            at=j-3-b
            past.append((j,j-3,j-12,at,at-12))
            keys.update([j,j-12,at,at-12])
    if max(keys)>e or max(ikeys)>i: raise ValueError('Cutoff exceeded')
    return {k:y[k] for k in sorted(keys)},{k:m[k] for k in sorted(ikeys)},past

def main(folder,out):
    rules=checked(folder)
    c=rules['calendar']
    routes,m=paths(folder,rules)
    with (folder/'dates.csv').open() as f:
        dates={(r['publication'],month(r['month'])):r['published'] for r in csv.DictReader(f)}
    out.mkdir()
    delays=[c['primary']]+c['sensitivity']
    with (out/'calendar.csv').open('w',newline='') as cf, (out/'history.csv').open('w',newline='') as hf, (out/'input_index.csv').open('w',newline='') as af:
        cal=csv.writer(cf,lineterminator='\n')
        hist=csv.writer(hf,lineterminator='\n')
        audit=csv.writer(af,lineterminator='\n')
        cal.writerow('target issue_time electricity_delay manufacturing_delay electricity_cutoff manufacturing_cutoff seasonal_anchor electricity_base manufacturing_base rank_start_y rank_start_i msb_publication ipi_publication full_pair_overlap omit_score_diagnostic scope'.split())
        hist.writerow('target b d prior_target prior_origin prior_anchor prior_e prior_base'.split())
        audit.writerow('target b d route electricity_first electricity_last manufacturing_first manufacturing_last input_sha256'.split())
        for b,d in delays:
            overlap=0
            for t in range(month('2020-01'),END+1):
                o=t-c['horizon']
                e,i=o-b,o-d
                adaptive=t>=month(c['periods']['exploration'][0])
                inside=min(t-12,e,e-12)>=month('2023-01')
                overlap+=inside
                evidence=[dates.get(('MSB',e),''),dates.get(('IPI',i),'')]
                if any(stamp>close(o)[:10] for stamp in evidence):
                    raise ValueError('Publication after simulated cutoff')
                cal.writerow([label(t),close(o),b,d,*map(label,[e,i,t-12,e-12,i-12]),
                              label(e-24) if adaptive else '',label(i-24) if adaptive else '',
                              *evidence,int(inside),int(label(t) in rules['sensitivity']['omit_for_scoring']),
                              'all' if adaptive else 'pair_only'])
                for route,(y,_) in routes.items():
                    yy,mm,past=inputs(t,b,d,y,m)
                    digest=hashlib.sha256(json.dumps([yy,mm,past],separators=(',',':')).encode()).hexdigest()
                    audit.writerow([label(t),b,d,route,*map(label,[min(yy),max(yy),min(mm),max(mm)]),digest])
                    if route=='archived':
                        for row in past:
                            hist.writerow([label(t),b,d,*map(label,row)])
            if overlap!={2:7,3:6,4:5}[b]: raise ValueError('Overlap')
            print('OVERLAP',b,d,overlap)

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
