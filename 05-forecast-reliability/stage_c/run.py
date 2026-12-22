"""Complete historical tables. No optimisation or reserved scoring."""
import csv,json,hashlib
from pathlib import Path
from timeline import END,paths,checked,hashes,label,month
from methods import start,common,late,mean,paired,correlations,ranges,replay,forecast

root=Path('development')
assert __debug__ and hashes(root)==json.loads(Path('output_hashes.json').read_text())['development']
rules=checked(root)
routes,m=paths(root,rules)
y=routes['archived'][0]
cfg=json.loads(Path('r1.json').read_text())
assert cfg['delays']==[rules['calendar']['primary']]+rules['calendar']['sensitivity']
older=json.loads(Path('older.json').read_text())
assert list(older)==[r['issue'] for r in cfg['issues']]
out=Path('results')
out.mkdir()
def save(name,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def log(*args):
    print('RESULT',*(round(x,6) if isinstance(x,float) else x for x in args))

def group(issue,patch,b,d):
    old=y|patch
    allrows=[]
    for idx,(a,z) in enumerate([(y,y),(old,old),(old,y),(y,old)]):
        path=cfg['paths'][idx]
        meta=dict(issue=issue,b=b,d=d,path=path)
        rows=[]
        for t in range(start,END+1):
            r,v=replay(t,b,d,a,m,z)
            if idx==0:
                baseviews={} if t==start else baseviews
                baseviews[t]=v
            ref=allrows[0][t-start] if idx else r
            r.update(meta,input_changed=v!=baseviews[t],target_changed=r['actual']!=ref['actual'],
                     in_issue=t in patch,inside_sg=all(k in patch for k in [t,t-12,t-3-b,t-15-b]))
            rows.append(r)
        allrows.append(rows)
    for a,h,i,z in zip(*allrows):
        for k in 'SGAPEMN':
            assert a.get(k)==z.get(k) and h.get(k)==i.get(k)
        assert a['actual']==i['actual'] and h['actual']==z['actual']
        assert not z['input_changed'] and h['input_changed']==i['input_changed']
    return allrows

monthly=[]; tables=[]; diag=[]; blocks=[]; controls={}
for b,d in cfg['delays']:
    patch={k:v for k,v in list(routes.values())[1][0].items() if k>=late}
    for rows in group('2026-01',patch,b,d):
        path=rows[0]['path']
        meta=dict(b=b,d=d,path=path)
        monthly.extend(rows)
        if path=='archive': controls[b,d]=rows
        windows={'full':rows,'early':rows[:36],'late':rows[36:],'common':rows[24:],
                 'inside':[r for r in rows if r['inside_sg']]}
        for name,rr in list(windows.items()):
            if name in ['full','early','late','common']:
                for trim in [False,True]:
                    sub=[r for r in rr if not trim or r['abs_m']<.20]
                    c=correlations(sub)
                    diag.append(dict(meta,window=name,trim=trim,**c))
                    if path=='archive' and b==d==2: log('corr',name,trim,*c.values())
            if name in ['full','common','late']:
                windows[name+'_omitJan']=[r for r in rr if r['target'] not in rules['sensitivity']['omit_for_scoring']]
        for yr in ['2022','2023','2024']:
            windows['drop'+yr]=[r for r in rows[24:] if r['target'][:4]!=yr]
        for name,rr in windows.items():
            for pair in ['SG']+(['EM','SM','GM','AM','PM','NM'] if 'M' in rr[0] else []):
                s=paired(rr,pair)
                tables.append(dict(meta,window=name,pair=pair,**s))
                if path=='archive' and b==d==2 and (name=='common' or pair in ('SG','EM')):
                    log('score',name,pair,*s.values())
        for x in ranges(rows[24:]):
            blocks.append(dict(meta,**x))
            if path=='archive' and b==d==2: log('block',*x.values())
        log('grid',b,d,path,*[mean(r[p] for r in windows[w]) for w,p in [
            ('common','EM'),('late','EM'),('early','SG'),('late','SG'),('common','NM'),
            ('common_omitJan','EM'),('inside','SG'),('full','SG')]])
assert len(monthly)==1200
for name,rr in [('monthly',monthly),('scores',tables),('correlations',diag),('ranges',blocks)]:
    save(name,rr)
log('original complete',len(tables))

records=[]; cells=[]
for issue,data in older.items():
    patch={month(k):v for k,v in data.items()}
    for b,d in cfg['delays']:
        for rows in group(issue,patch,b,d):
            assert len(rows)==60
            if rows[0]['path']=='archive':
                for a,c in zip(rows,controls[b,d]):
                    assert all(a[k]==c[k] for k in a if k not in ['issue','inside_sg','in_issue'])
            records.extend(rows)
            for window,pair,sl in [('early','SG',slice(0,36)),('common','EM',slice(24,60)),('nested','EM',slice(24,36))]:
                rr=rows[sl]
                ref=controls[b,d][sl]
                s=paired(rr,pair)
                delta=s['saving']-mean(r[pair] for r in ref)
                def sign(x): return (x>0)-(x<0)
                cells.append(dict(issue=issue,b=b,d=d,path=rr[0]['path'],window=window,pair=pair,
                    covered=sum(r['in_issue'] for r in rr),inputs=sum(r['input_changed'] for r in rr),
                    targets=sum(r['target_changed'] for r in rr),
                    change_control=mean(abs(a[pair[0]]-c[pair[0]]) for a,c in zip(rr,ref)),
                    change_candidate=mean(abs(a[pair[1]]-c[pair[1]]) for a,c in zip(rr,ref)),
                    delta=delta,sign=sign(s['saving']),switch=sign(s['saving'])!=sign(mean(r[pair] for r in ref)),**s))
assert len(cells)==420 and len(records)==8400
save('r1_monthly',records)
save('r1_scores',cells)
for window in ['early','common','nested']:
    for b,d in cfg['delays']:
        rr=[x for x in cells if x['window']==window and (x['b'],x['d'])==(b,d)]
        vals=[x['saving'] for x in rr]
        log('R1',window,b,d,vals[0],min(vals),max(vals),sum(x['switch'] for x in rr),
            max(abs(x['delta']) for x in rr),max(x['change_candidate'] for x in rr))
        if b==d==2:
            for j in range(0,28,4): log('edition',window,rr[j]['issue'],*vals[j:j+4])
log('hashes',json.dumps(hashes(out),sort_keys=True))
