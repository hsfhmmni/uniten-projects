from playwright.sync_api import sync_playwright
import re,subprocess
from urllib.parse import urlsplit
for f in ['IEA_scraper','IEA_parser']:
    lines=subprocess.check_output(['curl','-fsSL','https://raw.githubusercontent.com/C4ntasaur/sasea-demand/main/code/IEA/'+f+'.py']).decode().splitlines()
    for l in lines:
        if re.search('http|source|demand|frequency|daily|hour|24|MYS|country',l,re.I):
            print('SRC',l[:150])
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(timezone_id='Asia/Kuala_Lumpur')
    def response(r):
        if r.request.resource_type in ('xhr','fetch') and 'singlebuyer.com.my' in r.url:
            print('REQUEST',r.status,urlsplit(r.url).path[:120],list(dict(re.findall(r'[?&](\w+)=([^&]*)',r.url))))
            try:
                j=r.json()
                print('SCHEMA',list(j)[:10] if isinstance(j,dict) else (len(j),list(j[0])[:10] if j and isinstance(j[0],dict) else ''))
            except Exception: pass
    page.on('response',response)
    page.goto('https://www.singlebuyer.com.my/market/market-data/demand',wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(6500)
    print('TITLE',page.title())
    for el in page.locator('input:visible').all():
        print('CONTROL',el.evaluate("e=>[e.type,e.id,e.className,e.value,e.min,e.max,e.readOnly]"))
    print('BTN',page.locator('button:visible').all_text_contents()[-16:])
    print('CHART',page.locator('canvas,svg.highcharts-root').count())
    browser.close()
