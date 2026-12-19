from playwright.sync_api import sync_playwright
from pathlib import Path
from math import isclose
import csv, io
root=Path('04-energy-economy')
file=Path('portable/Malaysia-energy-economy.html').resolve()
with sync_playwright() as pw:
    for engine in ['chromium','webkit']:
        browser=getattr(pw,engine).launch()
        ctx=browser.new_context(offline=True,accept_downloads=True)
        page=ctx.new_page()
        page.set_default_timeout(7000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
        ev=page.evaluate
        for url in [(root/'index.html').resolve().as_uri(),file.as_uri()]:
            page.goto(url)
            page.wait_for_selector('#s13')
            page.wait_for_function("document.querySelectorAll('main figure svg').length === 5")
            assert page.locator('section').count()==13
            print('Charts',ev("Array.from(document.querySelectorAll('main figure svg')).map(s=>s.parentElement.id)"),errors)
            assert page.locator('main figure svg').count()==5,errors
            assert page.locator('details').count()==14,page.locator('details').count()
            assert '0.662 to 0.175' in page.inner_text('#s12')
            assert '9.71%' in page.inner_text('#s1')
            assert '1.243' in page.inner_text('#sector')
            assert '0.000285' in page.inner_text('#forecast')
            assert not errors,errors
        for w in [320,375,430,768,1440]:
            page.set_viewport_size(dict(width=w,height=850))
            page.wait_for_timeout(600)
            overflow=ev("""() => [...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+0.5&&!e.closest('.scroll')).map(e=>[e.tagName,e.id,e.className.toString(),e.getBoundingClientRect().right]).slice(0,8)""")
            assert ev('document.documentElement.scrollWidth<=innerWidth'),(w,overflow)
            assert ev("Array.from(document.querySelectorAll('svg')).every(s=>!s.innerHTML.includes('NaN')&&s.clientWidth>220)")
            assert ev("document.fonts.check('16px \"Public Sans\"')")
            if engine=='chromium' and w in [375,1440]:
                page.screenshot(path=f'check-{w}.png')
            print('PASS',engine,w)
        page.select_option('#jump','2')
        page.check('#covid')
        assert '0.049' in page.inner_text('#sector')
        for i in range(4):
            page.select_option('#years',str(i))
            assert 'NaN' not in page.inner_text('#main')
        page.locator('[data-pair="23"]').focus()
        page.keyboard.press('Enter')
        assert page.input_value('#x')=='2' and page.input_value('#y')=='3'
        page.select_option('#pickdots','0')
        assert '2023-01' in page.inner_text('#outdots')
        for key in ['period','annualUse','roll','source','start','c1','c2','metric','h','delay','model']:
            page.select_option('#'+key,'1')
        assert '−15.03%' in page.inner_text('#intensity') or '-15.03%' in page.inner_text('#intensity')
        assert page.input_value('#c1')!=page.input_value('#c2')
        assert ev("document.querySelectorAll('svg [data-i]').length>100")
        assert ev("!document.querySelector('main').innerHTML.match(/NaN|undefined|Infinity/)")
        page.click('#reset')
        assert not page.is_checked('#covid')
        for i in range(4):
            for j in range(2):
                for k in range(2):
                    for key,value in [('h',i),('delay',j),('model',k)]:
                        page.select_option('#'+key,str(value))
                    assert 'NaN' not in page.inner_text('#forecast')
        page.locator('#explore summary').first.click()
        with page.expect_download() as d:
            page.locator('[data-file=monthly]').click()
        rows=list(csv.reader(io.StringIO(d.value.path().read_text())))
        assert len(rows)==73 and rows[1][0]=='2019-01'
        assert ev('Object.keys(tables).length===14')
        if engine=='chromium':
            page.emulate_media(media='print')
            assert not page.is_visible('nav')
            page.pdf(path='preview.pdf',format='A4',print_background=True)
            assert Path('preview.pdf').stat().st_size>20000
        assert not errors,errors
        print('PASS offline, controls, keyboard, CSV',engine)
        browser.close()
