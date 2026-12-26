from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
def check_icon(button, playing):
    svg=button.locator('svg')
    circle=svg.locator('circle').bounding_box()
    symbol=svg.locator('rect' if playing else 'path').bounding_box()
    assert symbol and circle
    for axis,dim in [('y','height'),('x','width')]:
        # A triangle balances at its centroid, a third of its width from the base.
        fraction=1/3 if axis=='x' and not playing else .5
        assert abs(symbol[axis]+symbol[dim]*fraction-circle[axis]-circle[dim]/2)<.1
server=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for lang in ['en','fi','nl']:
        page=browser.new_page(reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.route('**/demo-media/demo.json',lambda route:route.abort())
        page.goto(f'http://127.0.0.1:{server.server_port}/docs/'+('index' if lang=='en' else lang)+'.html')
        page.evaluate('document.fonts.ready')
        assert page.locator('.tab[aria-pressed=true]').get_attribute('data-file')=='native-home'
        for img in page.locator('.shot').all():
            assert 'native-home.webp' in img.get_attribute('src')
            img.evaluate('el=>el.decode()')
        page.click('.display')
        assert 'native-home.webp' in page.locator('dialog img').get_attribute('src')
        page.keyboard.press('Escape')
        assert '2 G' in page.locator('#performance p').inner_text()
        assert '2 MB' in page.locator('.downloadSize').inner_text()
        for w in [1440,1024,840,768,390,320]:
            page.set_viewport_size(dict(width=w,height=900))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,w)
            for button in page.locator('.animation').all():
                check_icon(button, False)
            if w in [390,1440]:
                page.locator('.clips').screenshot(path=f'/tmp/clips-{lang}-{w}.png')
                page.locator('#performance').screenshot(path=f'/tmp/perf-{lang}-{w}.jpg')
                page.locator('.bundle').screenshot(path=f'/tmp/bundle-{lang}-{w}.jpg')
                page.locator('#demo').screenshot(path=f'/tmp/studio-{lang}-{w}.jpg')
                section=page.locator('#diagnostics')
                section.scroll_into_view_if_needed()
                page.locator('.obdScreen img').evaluate('img=>img.decode()')
                section.screenshot(path=f'/tmp/obd-{lang}-{w}.jpg')
                page.evaluate('window.scrollTo(0,0)')
            page.screenshot(path=f'/tmp/web-{lang}-{w}.jpg',quality=84)
            for button in page.locator('.animation').all():
                check_icon(button, False)
            if w in [390,1440]:
                page.locator('.services img').last.scroll_into_view_if_needed()
                for img in page.locator('.services img').all(): img.evaluate('el=>el.decode()')
                page.locator('#pricing').screenshot(path=f'/tmp/pricing-{lang}-{w}.jpg')
                page.screenshot(full_page=True,path=f'/tmp/long-{lang}-{w}.jpg',quality=84)
                page.evaluate('window.scrollTo(0,0)')
        page.locator('.swatch').nth(1).click()
        assert 'dark-paint-red' in page.locator('.display img').get_attribute('src')
        page.click('#menu')
        page.click('nav a')
        assert page.url.endswith('#demo')
        assert 'dark-paint-red' in page.locator('.monitor img').get_attribute('src')
        page.locator('.paint').first.click()
        for tab in page.locator('.tab').all():
            tab.click()
            assert tab.get_attribute('data-file') in page.locator('.monitor img').get_attribute('src')
            page.locator('.monitor img').evaluate('img=>img.decode()')
            assert page.locator('.monitor img').evaluate('img=>img.naturalWidth') >= 896
            if tab.get_attribute('data-file') in ('drive','orbit'):
                check_icon(tab, True)
                assert page.locator('.monitor img').get_attribute('src').endswith('.gif?v=2.2.6-dock')
                page.locator('.monitor img').evaluate('img=>img.decode()')
                tab.click()
                assert page.locator('.monitor img').get_attribute('src').endswith('.webp?v=2.2.6-dock')
                tab.click()
                check_icon(tab, True)
                assert page.locator('.monitor img').get_attribute('src').endswith('.gif?v=2.2.6-dock')
                tab.click()
        for layout in ['wide','native-home']:
            page.click(f'.tab[data-file="{layout}"]')
            for i,btn in enumerate(page.locator('.paint').all()):
                btn.click()
                name=layout if i==0 else ('dark-' if layout=='native-home' else '')+btn.get_attribute('data-file')
                for target in ['.display img','.monitor img']:
                    img=page.locator(target)
                    assert img.get_attribute('src')==f'assets/{name}.webp?v=2.2.6-dock'
                    img.evaluate('img=>img.decode()')
        page.click('.monitor')
        assert page.locator('dialog').is_visible()
        page.keyboard.press('Escape')
        page.locator('.services img').last.scroll_into_view_if_needed()
        page.locator('.services img').last.evaluate('img=>img.decode()')
        inputs=page.locator('.inputs input')
        assert inputs.last.input_value()=='50'
        assert page.locator('output').inner_text()==page.evaluate('currency.format(2000)')
        assert page.locator('.plans article').count()==3
        for n,price,cost in [(10,250,50),(2,40,90),(0,10,10),(8,200,200)]:
            for i,val in enumerate([n,price,cost]): inputs.nth(i).fill(str(val))
            expected=page.evaluate("amount=>currency.format(amount)",n*(price-cost))
            assert page.locator('output').inner_text()==expected
        inputs.first.fill('-1')
        assert page.locator('output').inner_text()=='—'
        page.click('#reset')
        assert inputs.first.input_value()=='10' and inputs.last.input_value()=='50'
        prices=page.locator('.plans article > strong').all_text_contents()
        assert [''.join(filter(str.isdigit, price)) for price in prices]==['1470','2770',''],prices
        for i,link in enumerate(page.locator('.offer').all()):
            link.click()
            assert page.locator('select').evaluate('el=>el.selectedIndex')==i+1
        assert '✓' not in page.evaluate('enquiryBody()')
        page.click('.bundleLink')
        assert page.is_checked('#website')
        for i in [3,4,5]:
            page.locator('.offer').nth(i-1).click()
            assert page.locator('select').evaluate('el=>el.selectedIndex')==i
            assert page.locator('.bundleField span').inner_text() in page.evaluate('enquiryBody()')
        page.uncheck('#website')
        assert '✓' not in page.evaluate('enquiryBody()')
        assert page.locator('.obdTabs button').count()==6
        for tab in page.locator('.obdTabs button').all():
            tab.click()
            assert tab.get_attribute('aria-pressed')=='true'
            assert page.locator('.obdHelp').inner_text()==tab.get_attribute('data-help')
            page.locator('.obdScreen img').evaluate('img=>img.decode()')
            page.click('.obdScreen')
            assert tab.get_attribute('data-screen') in page.locator('dialog img').get_attribute('src')
            page.keyboard.press('Escape')
        page.click('.monitor')
        assert page.locator('dialog img').get_attribute('src')==page.locator('.monitor img').get_attribute('src')
        page.keyboard.press('Escape')
        page.click('.faq summary')
        assert page.locator('.faq p').first.is_visible()
        page.fill('input[name=field0]','Auto & Co')
        page.fill('input[name=field1]','C1 2010')
        assert page.locator('form').evaluate('f=>f.checkValidity()')
        assert page.locator('#mail').get_attribute('href')=='mailto:kalle.t.sipila@outlook.com'
        page.click('#lang summary')
        page.locator('#lang a').nth(1).click()
        assert page.locator('html').get_attribute('lang')=='fi'
        assert not errors,errors
        print(lang,'passed')
        page.close()
    # A new upstream image replaces the local one. A broken image leaves
    # the current local screenshot intact, including in the enlarged view.
    page=browser.new_page(reduced_motion='reduce')
    base='https://raw.githubusercontent.com/kallesi/c1drive/'
    revision='a'*40
    remote=base+revision+'/docs/screenshots/'
    page.route(base+'demo-media/demo.json',lambda route:route.fulfill(
        headers={'Access-Control-Allow-Origin':'*'},
        json={'revision':revision,'files':{'native-home.png':'b'*64,'dark-paint-red.png':'c'*64}}))
    page.route(remote+'native-home.png',lambda route:route.fulfill(path='docs/assets/light.webp',content_type='image/webp'))
    page.route(remote+'dark-paint-red.png',lambda route:route.fulfill(status=404,body='missing'))
    page.goto(f'http://127.0.0.1:{server.server_port}/docs/index.html')
    page.wait_for_selector('.display img[src="'+remote+'native-home.png"]')
    page.click('.display')
    page.wait_for_selector('dialog img[src="'+remote+'native-home.png"]')
    page.keyboard.press('Escape')
    with page.expect_response(remote+'dark-paint-red.png'):
        page.locator('.swatch').nth(1).click()
    page.locator('.display img').evaluate('img=>img.decode()')
    assert page.locator('.display img').get_attribute('src').startswith('assets/dark-paint-red.webp')
    print('Upstream refresh and fallback passed')
    browser.close()
