from playwright.sync_api import sync_playwright
import re,subprocess
from urllib.parse import urlsplit
import json, zipfile, io
try:
    j=json.loads(subprocess.check_output(['curl','--max-time','20','-fsSL','https://api.iea.org/rte/list/countries?type=demand']))
    def walk(item):
        if isinstance(item,list):
            for v in item: walk(v)
        elif isinstance(item,dict):
            if any(str(v) in ('MYS','Malaysia') for v in item.values()): print('META',str(item)[:500])
            else:
                for v in item.values(): walk(v)
    walk(j)
except Exception: print('META IEA unavailable')
try:
    z=zipfile.ZipFile(io.BytesIO(subprocess.check_output(['curl','--max-time','20','-fsSL','--max-filesize','25000000','https://zenodo.org/records/17175212/files/data.zip?download=1'])))
    for f in z.namelist():
        if 'MYS' in f and not f.startswith('__') and f.endswith(('.yaml','.yml')):
            print('META',f,z.read(f).decode()[:900].replace('\n',' '))
except Exception: print('META archive unavailable')
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(timezone_id='Asia/Kuala_Lumpur')
    page.set_default_timeout(6000)
    def shape(j,depth=0):
        if depth>5: return '...'
        if isinstance(j,dict): return {k:shape(v,depth+1) for k,v in list(j.items())[:8]}
        if isinstance(j,list): return [len(j),shape(j[0],depth+1) if j else None,shape(j[-1],depth+1) if j else None]
        return j if isinstance(j,str) and re.search(r'20\d\d|:\d\d',j) else type(j).__name__
    def response(r):
        if '/ops-forecasting/' in r.url:
            print('OBS',r.request.method,r.url.split('/')[-1],r.status,str(shape(r.json()))[:1200])
    page.on('response',response)
    page.goto('https://www.singlebuyer.com.my/market/market-data/demand',wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(4500)
    def state():
        print('TEST',page.locator('button:visible').evaluate_all("els=>els.slice(4,14).map(e=>[e.textContent.trim().slice(0,28),e.getAttribute('aria-label'),e.className,e.disabled])"))
        print('TEST end',page.locator('button:visible').evaluate_all("els=>els.slice(-4).map(e=>[e.textContent.trim().slice(0,28),e.getAttribute('aria-label'),e.className,e.disabled])"))
    page.on('download',lambda d:print('TEST download',d.suggested_filename))
    for name in ['Daily Load Forecast','Week Ahead Load Forecast']:
        print('TEST tab',name)
        page.locator('button:visible').filter(has_text=name).first.click()
        page.wait_for_timeout(700)
        try:
            page.locator('[data-download]:visible').first.click(timeout=2000)
            page.wait_for_timeout(1100)
            state()
            page.keyboard.press('Escape')
            page.mouse.click(5,250)
        except Exception as e: print('ERR',str(e)[:80])
        try:
            page.locator('button[aria-label="Select date range"]:visible').first.click(timeout=2000)
            state()
            print('TEST dates',page.locator('input[type=date]:visible').count())
            print('TEST calendar',page.locator('body').inner_text().splitlines()[-36:])
            for day in ['14','15']:
                el=page.get_by_text(day,exact=True).filter(visible=True).first
                if el.count() and el.is_enabled():
                    el.click(timeout=1500)
                    page.wait_for_timeout(650)
                    break
            el=page.get_by_text('Apply',exact=True).filter(visible=True).first
            if el.count() and el.is_enabled():el.click(timeout=1500)
            page.wait_for_timeout(1800)
        except Exception as e: print('ERR',str(e)[:90])
        page.keyboard.press('Escape')
        page.locator('h1').first.click(timeout=2000)
    browser.close()
