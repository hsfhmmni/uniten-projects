"""Build only the registered inputs. No estimation, rankings or scoring."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
ONE = ROOT / '01-energy-dashboard/data'
TWO = ROOT / '02-electricity-forecast/data/clean'
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
SOURCE = OUT / 'sources'
SOURCE.mkdir(exist_ok=True)
CLEAN = OUT / 'tables'
CLEAN.mkdir(exist_ok=False)
REG = json.loads((PROJECT / 'settings.json').read_text(encoding='utf8'))
YEARS = pd.Index(range(1980, 2025), name='year')
MONTHS = pd.period_range('2018-01', '2024-12', freq='M', name='date')
RELEASES = {
    2004: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr040929',
    2005: 'https://www.imf.org/en/publications/weo/weo-database/2005/september',
    2006: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr060914',
    2007: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr071017',
    2008: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr081008',
    2009: 'https://www.imf.org/en/publications/weo/weo-database/2009/october',
    2010: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr101006',
    2011: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr092011a',
    2012: 'https://www.imf.org/en/publications/weo/weo-database/2012/october',
    2013: 'https://www.imf.org/en/News/Articles/2015/09/28/04/54/tr100813',
    2014: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr100714',
    2015: 'https://www.imf.org/en/news/articles/2015/09/28/04/54/tr100615',
    2016: 'https://www.imf.org/en/news/articles/2016/10/04/am16-tr100416-transcript-of-october-2016-world-economic-outlook',
    2017: 'https://www.imf.org/en/news/articles/2017/10/11/transcript-of-the-press-conference-on-the-release-of-the-october-2017-world-economic-outlook',
    2018: 'https://www.imf.org/en/news/articles/2018/10/09/tr100918-transcript-of-press-conference-on-release-of-october-2018-world-economic-outlook',
    2019: 'https://www.imf.org/en/news/articles/2019/10/16/tr101519-weo-world-economic-outlook-press-conference-transcript',
    2020: 'https://www.imf.org/en/News/Articles/2020/10/13/tr101320-transcript-of-october-2020-world-economic-outlook-press-briefing',
    2021: 'https://www.imf.org/en/Publications/WEO/Issues/2021/10/12/world-economic-outlook-october-2021',
    2022: 'https://www.imf.org/en/Publications/WEO/Issues/2022/10/11/world-economic-outlook-october-2022',
    2023: 'https://www.imf.org/en/publications/weo/issues/2023/10/10/world-economic-outlook-october-2023',
}
inventory = {}
sources = []


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def exact(d, index):
    check(d.index.is_unique and d.index.sort_values().equals(index.sort_values()),
          'Unexpected calendar or duplicate keys')
    d = d.loc[index].copy()
    check(np.isfinite(d.to_numpy(dtype=float)).all(), 'Nonfinite value')
    return d


def same(a, b):
    np.testing.assert_allclose(a, b, atol=1e-6, rtol=0, equal_nan=False)


def save(name, d, count):
    check(len(d) == count and d.index.is_unique and not d.isna().any().any(), name)
    check(np.isfinite(d.select_dtypes('number').to_numpy()).all(), name)
    p = CLEAN / (name + '.csv')
    d.to_csv(p, lineterminator='\n')
    check(len(pd.read_csv(p)) == count, 'Round trip ' + name)
    inventory[name] = dict(rows=count, sha256=digest(p), columns=list(d.columns))
    print('PASS', name, count, flush=True)


def acquire(pair):
    url, sha = pair
    path = SOURCE / url.split('/')[-1]
    cached = path.exists()
    if not cached:
        for attempt in range(3):
            try:
                with requests.get(url, stream=True, timeout=(15, 150)) as r:
                    r.raise_for_status()
                    with path.open('wb') as f:
                        for chunk in r.iter_content(1024**2):
                            f.write(chunk)
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(4)
    check(digest(path) == sha, 'Changed source, stop for amendment: ' + url)
    print('Verified', path.name, sha, flush=True)
    if 'dosm.gov.my' in url:
        units, terms = ('thousand people' if 'population' in url else 'million 2015 MYR'), 'CC BY 4.0'
    elif 'imf.org' in url:
        units, terms = 'percent', 'https://www.imf.org/en/About/copyright-and-terms'
    else:
        units = 'kg oil equivalent/person, kWh/person, 2021 international dollars/person, people, 2015 USD'
        terms = 'https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets'
    return dict(url=url, sha256=sha, units=units, terms=terms, cached=cached,
                verified_utc=datetime.now(timezone.utc).isoformat())


def accounts():
    g = pd.read_csv(SOURCE / 'gdp_gni_annual_real.csv').query("series == 'abs'")
    p = pd.read_csv(SOURCE / 'population_malaysia.csv').query(
        "sex == 'both' and age == 'overall' and ethnicity == 'overall'")
    def annual(d, col):
        d = d.set_index('date')[[col]]
        dates = YEARS.map(lambda y: f'{y}-01-01')
        d = exact(d.loc[d.index.isin(dates)], dates)
        return d[col].to_numpy()
    a = pd.DataFrame(index=YEARS)
    a['Y'] = annual(g, 'gdp')
    a['P'] = annual(p, 'population') * 1000
    for dim, key, size in [('sector','S',8), ('commodity','E',13)]:
        stem = 'energy_consumption_' + dim
        d = pd.read_parquet(ONE / 'raw' / (stem+'.parquet'))
        d['year'] = pd.to_datetime(d.date).dt.year
        w = exact(d.pivot(index='year', columns=dim, values='consumption'), YEARS)
        check(w.shape[1] == size and (w >= 0).all().all(), dim)
        c = pd.read_csv(ONE / 'clean' / (stem+'.csv'))
        check(c.unit.eq('ktoe').all(), stem)
        c = c.pivot(index='year', columns='category', values='value')
        check(c.columns.equals(w.columns) and c.index.equals(YEARS[-7:]), stem)
        same(w.loc[2018:], c)
        w.loc[2018:] = c.to_numpy()
        gap = w.drop(columns='total').sum(axis=1) - w.total
        check(gap[gap.ne(0)].to_dict() == ({2024:-2} if key=='E' else {}), 'Component discrepancy')
        a[key] = w.total
        if key == 'E':
            a['X'] = w.electricity
    check((a > 0).all().all(), 'Annual positivity')
    a['S_minus_E'] = a.S - a.E
    check(a.S_minus_E.ne(0).sum()==28 and a.loc[1996,'S_minus_E']==-1755, 'Energy history')
    flags = {1990,1991,1992,1993,1994,1995,1996,2011,2017}
    a['disputed'] = YEARS.isin(flags)
    a['fishery_change'] = YEARS == 2012
    a['rounding'] = YEARS == 2024
    save('annual', a, 45)
    y = YEARS[1:]
    changes = pd.DataFrame(index=y)
    for k in ['X','Y','E','S']:
        changes['d'+k] = 100*np.log(a.loc[y,k].to_numpy()/a.loc[y-1,k].to_numpy())
    changes['touches_dispute'] = y.isin(flags) | (y-1).isin(flags)
    changes['exclude_pandemic'] = y.isin([2020,2021,2022])
    save('annual_changes', changes, 44)
    return changes


def forecasts(changes):
    d = pd.read_excel(SOURCE/'WEOhistorical.xlsx', sheet_name='ngdp_rpch')
    m = d[d.ISOAlpha_3Code=='MYS'].set_index('year')
    check(m.index.is_unique, 'IMF duplicate')
    rows = []
    for t in range(2005,2025):
        col = f'F{t-1}ngdp_rpch'
        f = float(m.at[t,col])
        check(np.isfinite(f) and f > -100 and t-1 in RELEASES, 'IMF forecast')
        month = 9 if t-1 in [2004,2005,2006,2011] else 10
        issue = pd.Period(year=t-1, month=month, freq='M')
        check(issue.end_time < pd.Timestamp(t,1,1), 'release cutoff')
        rows.append(dict(target=t, edition=str(issue), evidence=RELEASES[t-1], column=col,
                         forecast_pct=f, forecast_log=100*np.log1p(f/100),
                         train_first=1983, train_last=t-2, lag_X_year=t-2,
                         lag_dX=changes.at[t-2,'dX']))
    save('annual_origins', pd.DataFrame(rows).set_index('target'),20)


def monthly():
    d = pd.read_csv(ONE/'clean/electricity_consumption.csv')
    check(d.unit.eq('MKWh').all(), 'Electricity unit')
    w = d.pivot(index='date', columns='category', values='value')
    raw = pd.read_parquet(ONE/'raw/electricity_consumption.parquet')
    raw['date'] = pd.to_datetime(raw.date).dt.strftime('%Y-%m-%d')
    same(w, raw.pivot(index='date', columns='sector', values='consumption').loc[w.index,w.columns])
    w.index = pd.PeriodIndex(w.index, freq='M')
    w = exact(w, MONTHS)
    check(w.shape==(84,6), 'Consumption grid')
    same(w.local, w.local_domestic+w.local_commercial)
    def read(name):
        a = pd.read_csv(TWO / (name+'.csv')).set_index('date')
        a.index = pd.PeriodIndex(a.index, freq='M')
        return exact(a, MONTHS)
    p = read('monthly')
    m = w[['local','local_commercial','local_domestic']].copy()
    same(m, p[['total','commercial','domestic']])
    m['M'] = p.ipi_manufacturing
    check((m>0).all().all(), 'Positive monthly levels')
    m = m.join(read('drivers')[['temperature','working_days','ramadan_share']])
    check(m.ramadan_share.between(0,1).all() and m.working_days.between(0,31).all(), 'Calendar')
    save('monthly',m,84)
    t = MONTHS[12:]
    g = pd.DataFrame(index=t)
    for k in m:
        now, old = m.loc[t,k].to_numpy(), m.loc[t-12,k].to_numpy()
        g[k] = 100*(now/old-1) if k in m.columns[:4] else now-old
    g['pandemic_free'] = ~t.year.isin([2020,2021,2022])
    g['no_2023_crossing'] = t.year!=2023
    check(g.pandemic_free.sum()==36 and g.no_2023_crossing.sum()==60, 'Exclusions')
    save('monthly_changes',g,72)
    windows = pd.DataFrame({'end':t[35:], 'start':t[35:]-35}).set_index('end')
    save('windows',windows,37)
    return m


def features(m, t, h, b):
    o = t-h
    end = o-b
    angle = 2*np.pi*t.month/12
    return dict(origin=o, cutoff=end, temp_date=o-1,
                **{f'local_{j}':m.at[end-j,'local'] for j in (0,1,2,11)},
                temperature=m.at[o-1,'temperature'], sin=np.sin(angle), cos=np.cos(angle),
                M_0=m.at[end,'M'], M_2=m.at[end-2,'M'])


def designs(m):
    rows = []
    for h in REG['Q7']['horizons_months']:
        for b in [2,3]:
            days = MONTHS[11+b+h:]
            x = pd.DataFrame([features(m,t,h,b) for t in days], index=days)
            save(f'features_h{h}_b{b}',x,len(days))
            for t in pd.period_range(*REG['Q7']['targets'],freq='M'):
                end = t-h-b
                train = days[days<=end]
                check(len(train)>=18 and train[-1]==end and train[0]==MONTHS[0]+11+b+h,'Train dates')
                season = t-12 if t-12<=end else t-24
                check(season<=end<season+12 and season.month==t.month, 'Seasonal cutoff')
                # Perturb every unavailable measurement, then rebuild eligible rows.
                changed = m.copy()
                changed.loc[changed.index>end,['local','M']] = -999
                changed.loc[changed.index>t-h-1,'temperature'] = -999
                for s in [*train,t]:
                    check(features(changed,s,h,b)==x.loc[s].to_dict(), 'Future feature leakage')
                same(changed.loc[train,'local'],m.loc[train,'local'])
                check(changed.at[season,'local']==m.at[season,'local'], 'Season leakage')
                rows.append(dict(target=t,horizon=h,delay=b,train_start=train[0],train_end=end,
                                 n_train=len(train),season_date=season))
    plan = pd.DataFrame(rows).set_index(['target','horizon','delay'])
    save('monthly_origins',plan,144)
    print('Training counts',plan.groupby(['horizon','delay']).n_train.agg(['min','max']).to_string())


def regional():
    cfg = REG['Q8']
    codes, countries = cfg['indicators'], cfg['countries']
    years = list(map(str,range(1990,2024)))
    with zipfile.ZipFile(SOURCE/'WDI_CSV.zip') as z, z.open('WDICSV.csv') as f:
        reader = pd.read_csv(f,encoding='utf-8-sig',usecols=['Country Code','Indicator Code']+years,
                             chunksize=10000,low_memory=False)
        d = pd.concat([c[c['Country Code'].isin(countries)&c['Indicator Code'].isin(codes)]
                       for c in reader]).set_index(['Country Code','Indicator Code'])
    d = exact(d[years], pd.MultiIndex.from_product([countries,codes]))
    check((d>0).all().all() and d.size==1020,'Regional coverage')
    panel = d.reset_index().melt(id_vars=['Country Code','Indicator Code'], var_name='year')
    panel = panel.pivot(index=['Country Code','year'],columns='Indicator Code',values='value')[codes]
    panel.columns = ['primary_kg_per_person','kwh_per_person','ppp_per_person','people','real_usd']
    save('regional',panel,204)


def main():
    check(REG['data']['annual']==[1980,2024] and REG['primary']=='Q3','Registration')
    for f in pd.read_csv(ONE/'raw/downloads.csv').itertuples():
        check(digest(ONE/'raw'/f.file)==f.sha256, f.file)
    with ThreadPoolExecutor(3) as pool:
        sources.extend(pool.map(acquire,REG['data']['external_sha256'].items()))
    forecasts(accounts())
    designs(monthly())
    regional()
    for directory in (ONE/'clean', TWO):
        for f in sorted(directory.glob('*.csv')):
            sources.append(dict(path=str(f.relative_to(ROOT)),sha256=digest(f)))
    manifest = dict(registration='fc3528a1bee2beb3ee01b1f14365e7b29787b948',settings_sha256=digest(PROJECT/'settings.json'),
                    sources=sources,tables=inventory)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    print('PASS all inputs. No models fitted.')


if __name__ == '__main__':
    main()
