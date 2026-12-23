from playwright.sync_api import sync_playwright
import re, shutil
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('google-chrome'))
    page=browser.new_page(timezone_id='Asia/Kuala_Lumpur')
    page.set_default_timeout(3500)
    def shape(j,depth=0):
        if depth>5: return '...'
        if isinstance(j,dict): return {k:shape(v,depth+1) for k,v in list(j.items())[:8]}
        if isinstance(j,list): return [len(j),shape(j[0],depth+1) if j else None,shape(j[-1],depth+1) if j else None]
        return j if isinstance(j,str) and re.search(r'20\d\d|:\d\d',j) else type(j).__name__
    weekly=[]
    def response(r):
        if r.url.endswith('/week-ahead-load-forecast'): weekly.append(r.url)
        if '/ops-forecasting/' in r.url:
            print('OBS',r.request.method,r.url.split('/')[-1],r.status,str(shape(r.json()))[:1200])
    page.on('response',response)
    page.goto('https://www.singlebuyer.com.my/market/market-data/demand',wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(4500)
    import csv
    def export():
        try:
            page.locator('[data-download]:visible').first.click()
            with page.expect_download(timeout=6000) as event:
                page.get_by_text('Save as CSV',exact=True).filter(visible=True).first.click()
            with event.value.path().open(encoding='utf-8-sig') as f:
                rows=list(csv.reader(f))
                print('TEST file',event.value.suggested_filename,len(rows),rows[0][:5],rows[1][0],rows[-1][0])
        except Exception as e: print('ERR export',str(e)[:100])
    page.locator('button.sf-tabs__tab').filter(has_text='Week Ahead').first.click()
    page.wait_for_timeout(900)
    badge=page.locator('button.sb-chart-widget__datepicker-badge:visible').first
    badge.click()
    print('TEST picker',page.locator('button:visible').evaluate_all("els=>els.slice(4,14).concat(els.slice(-4)).map(e=>[e.textContent.trim().slice(0,30),e.getAttribute('aria-label'),e.className,e.disabled])"))
    print('TEST days',page.get_by_text('14',exact=True).filter(visible=True).evaluate_all('els=>els.map(e=>e.outerHTML.slice(0,260))'))
    try:
        page.get_by_text('14',exact=True).filter(visible=True).first.click()
        page.wait_for_timeout(600)
        apply=page.get_by_text('Apply',exact=True).filter(visible=True).first
        if apply.count() and apply.is_enabled(): apply.click()
        page.wait_for_timeout(2200)
        print('TEST week',badge.text_content().strip())
    except Exception as e: print('ERR calendar',str(e)[:120])
    page.keyboard.press('Escape')
    export()
    page.reload(wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(3500)
    print('TEST daily date buttons',page.locator('button.sb-chart-widget__datepicker-badge:visible').count())
    export()
    from datetime import date, timedelta, datetime
    import math
    assert weekly
    for start in ['2026-12-14','2026-11-02','2026-06-01','2026-01-05','2025-01-06','2024-12-30','2024-12-23','2024-07-01','2024-01-01','2020-01-06','2018-01-01']:
        end=date.fromisoformat(start)+timedelta(days=6)
        page.wait_for_timeout(950)
        r=page.request.get(weekly[0]+'?startDate='+start+'&endDate='+end.isoformat(),timeout=20000)
        if r.status in (403,429): print('TEST stop',r.status); break
        try:
            j=r.json()
            d=j.get('data') or []
            stamps=[x['dateTime'] for x in d]
            print('TEST range',start,r.status,len(d),len(set(stamps)),stamps[:1],stamps[-1:],j.get('uploadedAt'),sum(isinstance(x.get('megawatt'),(int,float)) and x['megawatt']>0 for x in d))
        except Exception as e: print('TEST missing',start,r.status,str(e)[:40])
    browser.close()
