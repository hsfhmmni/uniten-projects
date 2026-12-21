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
    def inspect():
        for el in page.locator('input:not([type=hidden])').all():
            print('CONTROL',el.evaluate("e=>[e.type,e.id,e.className,e.value,e.min,e.max,e.readOnly,e.offsetWidth]"))
        print('BTN',page.locator('button:visible').evaluate_all("els=>els.map(e=>[e.textContent.trim(),e.title,e.className]).slice(-9)"))
    inspect()
    for name in ['Day Ahead','Week Ahead Load Forecast']:
        try:
            page.locator('button:visible').filter(has_text=re.compile(r'^\s*'+name+r'\s*.click()
            page.wait_for_timeout(2200)
            inspect()
        except Exception as e:print('ERR',str(e)[:130])
    print('TEST',page.locator('button:visible').evaluate_all("els=>els.slice(-5).map(e=>e.outerHTML.slice(0,240))"))
    for btn in page.locator('button.sb-chart-widget__icon-btn:visible').all():
        label=btn.get_attribute('aria-label') or ''
        print('TEST',label)
        if re.search(r'prev|earlier|back',label,re.I):
            for _ in range(2):
                if btn.is_enabled():
                    btn.click()
                    page.wait_for_timeout(2000)
    print('TEST',page.locator('input[type=date]:visible').count())
    browser.close()
)).first.click()
            page.wait_for_timeout(2200)
            inspect()
        except Exception as e:print('ERR',str(e)[:130])
    browser.close()
