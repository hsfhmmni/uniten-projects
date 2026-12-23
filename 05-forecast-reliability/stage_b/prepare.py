"""Trusted archive stage. Write only development values and historical releases."""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import pandas as pd
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = json.loads((HERE/'sources.json').read_text())
rules = json.loads((HERE.parent/'settings.json').read_text())
end = pd.Period(spec['development_end'], 'M')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def verified(name):
    item = spec['files'][name]
    if 'path' in item:
        data = subprocess.check_output(['git','show',spec['source_tree']+':'+item['path']],cwd=ROOT)
    else:
        data = subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','100',item['url']])
    require(hashlib.sha256(data).hexdigest()==item['sha256'], 'Blocked: fingerprint changed for '+name)
    print('VERIFIED', name, datetime.now(timezone.utc).isoformat(), item['sha256'])
    return io.BytesIO(data)

def indexed(frame, start, stop):
    df = frame.copy()
    dates = pd.to_datetime(df.pop('date'))
    df.index = dates
    df = df.sort_index()
    require(df.index.equals(pd.date_range(start+'-01',stop+'-01',freq='MS')), 'Missing, misaligned or duplicate month')
    require(np.isfinite(df.values).all() and (df.values>0).all(), 'Nonpositive or nonfinite observation')
    return df.to_period('M')

def archive():
    require(str(end)=='2024-12','Development boundary')
    for key,name in [('electricity','electricity'),('manufacturing','manufacturing'),('bulletin','january')]:
        require(spec['files'][name]['sha256']==rules['input_contract'][key]['prior_sha256'],'Unregistered source')
    data = pd.read_parquet(verified('electricity'))
    cols = ['local','local_commercial','local_domestic']
    e = indexed(data.pivot(index='date',columns='sector',values='consumption')[cols].reset_index(),'2018-01','2026-06')
    require((abs(e.local-e.local_commercial-e.local_domestic)<1e-6).all(),'Component balance')
    data = pd.read_parquet(verified('manufacturing'))
    m = indexed(data.loc[(data.section=='C') & (data.series=='abs'),['date','index']],'2015-01','2026-10')
    # Calendar partitions only. Never serialize reserved measurements.
    reserved = e.index[e.index>end]
    require(reserved.equals(m.index[(m.index>end)&(m.index<=reserved[-1])]) and len(reserved)==18,'Reserved dates')
    for key,dates in spec['partitions'].items():
        expected=pd.period_range(*dates,freq='M')
        actual=m.index[m.index>reserved[-1]] if key=='unused_manufacturing' else reserved[reserved.year==expected[0].year]
        require(expected.equals(actual),'Partition mismatch')
    return e.loc[:end].copy(),m.loc[:end].copy()

def cleaned(name,cols):
    df=pd.read_csv(verified(name))
    df=df.loc[(df.date.str[:7]<='2024-12') & df.category.isin(cols)]
    require(set(df.unit)=={'MKWh'},'Electricity unit')
    return indexed(df.pivot(index='date',columns='category',values='value')[cols].reset_index(),'2018-01','2024-12')

def integrate():
    e,m=archive()
    y=cleaned('clean',list(e.columns))
    supply=cleaned('supply',['local_public','local_private'])
    ref=pd.read_csv(verified('crosscheck'))
    ref=indexed(ref.loc[ref.date.str[:7]<='2024-12',['date','total','commercial','domestic','ipi_manufacturing']],'2018-01','2024-12')
    require(np.allclose(e,y,rtol=0,atol=1e-6),'Project 1 mismatch')
    merged=y.join(m.rename(columns={'index':'manufacturing_2015_100'}),validate='one_to_one')
    require(np.allclose(merged,ref,rtol=0,atol=1e-6),'Project 2 mismatch')
    print('PASS 102 and 142 required months, 18 reserved, 4 unused, 84 matched development months')
    return merged,m.iloc[:-len(y)],supply

def bulletin(name):
    months=['Jan.', 'Feb.', 'Mac', 'Apr.', 'Mei', 'Jun', 'Jul.', 'Ogos', 'Sep.', 'Okt.', 'Nov.', 'Dis.']
    with pymupdf.open(stream=verified(name).getvalue(),filetype='pdf') as doc:
        def table(page,width):
            found=[]
            lines=doc[page-1].get_text('text',sort=True).splitlines()
            require(re.search(r'juta|million|gwh|mkwh',' '.join(lines),re.I),'Check bulletin unit heading')
            for line in lines:
                vals=re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))
                if len(vals)!=width or not any(k in line for k in months):
                    continue
                j=len(found)
                require(months[j%12] in line and (j%12!=0 or str(2023+j//12) in line),'Bulletin date order')
                found.append(list(map(float,vals)))
                if len(found)==24: break
            require(len(found)==24,'Bulletin coverage')
            return np.array(found)
        g=table(106,6)
        c=table(107,5)
    require((c[:,:3]>0).all() and (g[:,1:4]>0).all(),'Bulletin positivity')
    require(max(abs(c[:,0]-c[:,1]-c[:,2]))<.11,'Bulletin consumption components')
    return pd.DataFrame(np.column_stack((c[:,:3],g[:,2:4],abs(g[:,1]-g[:,2]-g[:,3])>.200001)),
        index=pd.period_range('2023-01','2024-12',freq='M'),
        columns=['local','local_commercial','local_domestic','local_public','local_private','generation_flag'])

def write_stage(out):
    merged,early,supply=integrate()
    baseline=merged.iloc[-24:,:3].join(supply)
    jan,feb=bulletin('january'),bulletin('february')
    require((abs(feb.iloc[:,:5]-baseline)<=.050001).all().all(),'Revised source mismatch')
    gap=baseline-jan.iloc[:,:5]
    annual=gap.local.groupby(gap.index.year).sum()
    require(max(abs(annual.values-[3895.89,4003.03]))<=.01,'Annual revision mismatch')
    require(jan.generation_flag.sum()==12,'Unexpected generation flag count')
    require(max(abs(gap.local-gap.local_private))<=.19,'Private generation difference')
    require(max(abs(gap.local_domestic))<=.050001 and max(abs(gap.local_public))<=.050001,'Rounding check')
    print('RECONCILE',annual.round(2).to_dict(),'generation flags',int(jan.generation_flag.sum()))
    print('RANGES',[(k,round(gap[k].min(),3),round(gap[k].max(),3)) for k in gap])
    for name,df in [('development',merged),('early_manufacturing',early),('january',jan),('february',feb),('differences',gap.round(6))]:
        require(df.index.max()<=end,'Reserved output prohibited')
        df.to_csv(out/(name+'.csv'),index_label='month',lineterminator='\n')
    dates=verified('dates').getvalue().decode()
    rows=list(csv.DictReader(io.StringIO(dates),delimiter='\t'))
    with (out/'dates.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['publication','month','published'])
        for r in rows:
            if r['month']<='2024-12':
                writer.writerow([r['publication'],r['month'],r['published']])
    for name in ['settings.json','settings_v1_1.json']:
        (out/name).write_bytes((HERE.parent/name).read_bytes())

if __name__=='__main__':
    destination=Path(sys.argv[1]).resolve()
    if destination.exists(): raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        folder=Path(tmp)/'development'
        folder.mkdir()
        write_stage(folder)
        folder.rename(destination)
