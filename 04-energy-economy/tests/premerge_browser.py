"""Static GitHub Pages path check and touch emulation. No deployment."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import http.server, threading, json, os
import shutil
from functools import partial

stage=Path("site-check/uniten-projects")
for path in ['04-energy-economy/index.html','04-energy-economy/output/dashboard.html','04-energy-economy/output/asean.html','framework/page/texture.css','framework/page/texture.js','02-electricity-forecast/assets/fonts/public-sans.woff2']:
    target=stage/path
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(path,target)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(http.server.SimpleHTTPRequestHandler,directory='site-check'))
threading.Thread(target=server.serve_forever,daemon=True).start()
uri=f'http://127.0.0.1:{server.server_port}/uniten-projects/04-energy-economy/'
problems=[]
with sync_playwright() as pw:
    for engine,device in [('chromium','Pixel 7'),('webkit','iPhone 13'),('firefox',None)]:
        b=getattr(pw,engine).launch()
        opts=dict(pw.devices[device]) if device else dict(viewport={'width':1366,'height':768})
        opts.pop('default_browser_type',None)
        page=b.new_page(**opts)
        page.set_default_timeout(8000)
        page.on('pageerror',lambda e:problems.append(str(e)))
        page.on('response',lambda r:problems.append(r.url) if r.status>=400 else None)
        for suffix in ['', 'output/asean.html']:
            page.set_viewport_size(opts["viewport"])
            page.goto(uri+suffix)
            page.wait_for_selector('svg')
            if not suffix:
                assert page.url==uri+'output/dashboard.html'
                assert page.locator('main figure svg').count()==5
                if device:
                    page.tap('[data-pair="02"]')
                    assert page.input_value('#y')=='2'
                    page.tap('#covid')
                    assert '0.049' in page.inner_text('#sector')
                    page.tap('#reset')
                else:
                    page.keyboard.press('Tab')
                    assert page.evaluate("document.activeElement.className")=='skip'
                    page.keyboard.press('Enter')
                    page.locator('.cell').first.focus()
                    page.keyboard.press('Enter')
                    assert page.input_value('#y')=='0'
            for w,h in [(320,640),(844,390),(1024,768),(1920,1080)]:
                page.set_viewport_size(dict(width=w,height=h))
                page.wait_for_timeout(480)
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(engine,w)
            assert page.evaluate("document.fonts.ready.then(()=>document.fonts.check('16px \"Public Sans\"'))")
            page.set_viewport_size(opts["viewport"])
            page.wait_for_timeout(480)
            if suffix:
                for region in page.locator('.scroll').all():
                    region.focus()
                    assert region.evaluate('el => el === document.activeElement')
                    if region.evaluate('el => el.scrollWidth > el.clientWidth'):
                        page.keyboard.press('ArrowRight')
                        page.wait_for_function('el => el.scrollLeft > 0', arg=region.element_handle())
                        region.evaluate('el => el.scrollLeft = 0')
                print('PASS table keyboard access', engine)
            if engine=='chromium':
                page.add_script_tag(path='node_modules/axe-core/axe.min.js')
                issues=page.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes[0].target,v.nodes[0].failureSummary])""")
                print('AXE',suffix,issues,flush=True)
                problems.extend(issues)
            print('PASS route',engine,device,suffix)
        page.context.set_offline(True)
        folder = Path('portable').resolve()
        page.goto((folder/'dashboard.html').as_uri())
        for name in ('asean.html', 'dashboard.html'):
            page.locator(f'a[href="{name}"]').click()
            page.wait_for_url((folder/name).as_uri())
            page.wait_for_selector('main svg')
        print('PASS offline round trip', engine)
        b.close()
server.shutdown()
assert not problems,problems
print('PASS no automatic accessibility violations in scanned views')
