"""Target-aligned historical comparisons and exclusion accounting."""
from statistics import fmean
from .core import (NAMES, checked, compact, annually, dates, gain, require, summary,
                   revisions_on)


def omission(rows,w):
    # Base calendars are validated as complete, so each slice is a calendar block.
    blocks=[]
    for j in range(len(rows)-w+1):
        left=rows[:j]+rows[j+w:]
        if left:
            blocks.append(dict(start=rows[j]['target'],end=rows[j+w-1]['target'],**compact(left)))
    v=[b['mean_gain'] for b in blocks]
    return dict(blocks=blocks,minimum=min(v),maximum=max(v),
                positive_share=sum(x>0 for x in v)/len(v))


def historical(rows,arm,variants,separate,revisions,exclusions):
    require(arm in ('MY','monthend'),'main clocks only')
    my=arm=='MY'
    calendar=dates('2022-10',45) if my else dates('2017-12',107)
    main=checked(rows,calendar)
    vs={'3/12':43,'4/12':41,'2/6':45,'2/24':33} if my else {
        '2/12':38,'4/12':106,'3/6':107,'3/24':95}
    require(set(variants)==set(vs) and set(exclusions)<=set(vs),'sensitivity grid')
    studies={}
    for name,n in vs.items():
        other=checked(variants[name])
        missing=exclusions.get(name,{})
        require(len(other)==n and set(other)<=set(main),'unexpected eligibility')
        require(set(missing)==set(main)-set(other) and all(missing.values()),'exclusion ledger')
        require(all(other[k]['Y']==main[k]['Y'] for k in other),'variant truth changed')
        a=summary([main[k] for k in other])
        b=summary(variants[name])
        studies[name]=dict(main=a,variant=b,excluded=missing,
                           gain_change=b['mean_gain']-a['mean_gain'] if n else None)
    checked(separate,calendar)
    for r,s in zip(rows,separate):
        require(all(r[k]==s[k] for k in ('Y',*NAMES) if k!='C1'),'separate changed reference')
    result=dict(arm=arm,main=summary(rows),annual=annually(rows),sensitivity=studies,
                separate=summary(separate),no_correction=summary(rows)['comparisons']['raw'],
                omission={str(w):omission(rows,w) for w in (6,12)})
    if my:
        require(not revisions,'no first-edition claim in Malaysia')
        result.update(without_provisional=summary(rows[:39]),development=summary(rows[:27]),
                      replication=summary(rows[27:39]),provisional=summary(rows[39:]))
    else:
        result['outcome_revision']=revisions_on(rows,revisions)
    return result


def clocks(monthend,preoutlook):
    required=[dates('2017-12',107),dates('2018-02',105)]
    a,b=checked(monthend),checked(preoutlook,names=NAMES+('official',))
    ia,ib=set(a),set(b)
    require(ia<=set(required[0]) and ib<=set(required[1]),'unexpected target')
    require(all(a[t]['Y']==b[t]['Y'] for t in ia&ib),'US clocks disagree on truth')
    complete=[sorted(idx)==req for idx,req in zip((ia,ib),required)]
    m=summary(monthend)
    p=summary(preoutlook,official=True)
    return dict(monthend=m,preoutlook=p,overlap=sorted(ia&ib),overlap_n=len(ia&ib),
                missing_monthend=sorted(set(required[0])-ia),
                missing_preoutlook=sorted(set(required[1])-ib),
                concordant=bool(m['mean_gain']>0 and p['mean_gain']>0) if all(complete) else None)
