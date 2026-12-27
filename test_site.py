from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
def check_theme(img, dark=False):
    # Sample the dock to catch wrong-theme exports even when URLs are correct.
    light = img.evaluate("""async el => {
        await el.decode()
        const canvas = document.createElement('canvas')
        const ctx = canvas.getContext('2d')
        ctx.drawImage(el,0,510,20,20,0,0,20,20)
        return ctx.getImageData(6,5,1,1).data[0] > 65
    }""")
    assert light != dark, img.get_attribute("src")

def check_clock(img, wide):
    # The clock must have a dark text core on every light paint variant.
    ratio = img.evaluate("""(el,wide) => {
        const ctx=document.createElement('canvas').getContext('2d')
        const [x,y,w,h]=wide?[48,98,300,82]:[886,4,110,49]
        ctx.drawImage(el,x,y,w,h,0,0,w,h)
        const pixels=ctx.getImageData(0,0,w,h).data
        let dark=0
        for(let i=0;i<pixels.length;i+=4)
            if(pixels[i+1]<100) dark++
        return dark/(w*h)
    }""",wide)
    assert ratio > .01, (img.get_attribute("src"),ratio)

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
        assert not page.evaluate(r'''/citro[eë]n|\bC1\b|peugeot|aygo/i.test(document.documentElement.outerHTML)''')
        assert page.locator('.tab[aria-pressed=true]').get_attribute('data-file')=='light'
        for img in page.locator('.shot').all():
            assert 'light.webp' in img.get_attribute('src')
            img.evaluate('el=>el.decode()')
        page.click('.display')
        assert 'light.webp' in page.locator('dialog img').get_attribute('src')
        page.keyboard.press('Escape')
        page.click('#stock')
        page.locator('.factory').evaluate('img=>img.decode()')
        assert page.locator('.factory').is_visible() and page.locator('.quick').is_hidden()
        assert page.locator('.stockNote').is_visible()
        assert page.locator(".lighting").is_hidden()
        page.click('.display')
        assert 'stock-radio.svg' in page.locator('dialog img').get_attribute('src')
        page.click('#next')
        assert 'light.webp' in page.locator('dialog img').get_attribute('src')
        page.click('#dismiss')
        page.click('#custom')
        assert page.locator('.factory').is_hidden() and page.locator('.quick').is_visible()
        page.click('[data-scene=native-home]')
        check_theme(page.locator('.display .shot'),True)
        page.click('#enlargeCabin')
        assert page.locator('.ticks i').count()==10
        page.keyboard.press('ArrowRight')
        assert 'gps-speed' in page.locator('dialog img').get_attribute('src')
        assert page.locator('#viewerCaption').inner_text()
        page.click('#prev')
        assert 'native-home' in page.locator('dialog img').get_attribute('src')
        frame=page.locator('dialog img').bounding_box()
        x,y=frame['x']+.8*frame['width'],frame['y']+.5*frame['height']
        def swipe(start,end):
            page.mouse.move(start,y)
            page.mouse.down()
            page.mouse.move(end,y,steps=6)
            page.mouse.up()
        swipe(x,x-125)
        assert 'wide.webp' in page.locator('dialog img').get_attribute('src')
        swipe(x-125,x)
        assert 'native-home' in page.locator('dialog img').get_attribute('src')
        page.click('#dismiss')
        assert 'native-home' in page.locator('.display .shot').get_attribute('src')
        page.click('[data-scene=light]')
        for variant,asset in [(1,'car'),(0,'basic')]:
            page.click(f'[data-variant="{variant}"]')
            assert 'package-'+asset in page.locator('.packageImage img').get_attribute('src')
        page.evaluate('window.scrollTo(0,0)')
        assert '2 G' in page.locator('#performance p').inner_text()
        assert '2 MB' in page.locator('.downloadSize').inner_text()
        for w in [1440,1024,840,768,390,320]:
            page.set_viewport_size(dict(width=w,height=900))
            if page.locator('#heroDrive span').is_hidden():
                button=page.locator('#heroDrive')
                for _ in range(2):
                    size=button.bounding_box()
                    assert size['width']==size['height']==40,(lang,w,size)
                    button.click()
            for dock in ['.sceneTools','.quick']:
                box=page.locator(dock).bounding_box()
                assert box['x']>=0 and box['x']+box['width']<=w,(lang,w,dock)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,w)
            for selector in ('.display .shot','.monitor img','.obdScreen img','.packageImage img'):
                box=page.locator(selector).bounding_box()
                assert abs(box['width']/box['height']-1024/600)<.01,(lang,w,selector,box)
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
            for selector in ('.display .shot','.monitor img','.obdScreen img','.packageImage img'):
                box=page.locator(selector).bounding_box()
                assert abs(box['width']/box['height']-1024/600)<.01,(lang,w,selector,box)
            for button in page.locator('.animation').all():
                check_icon(button, False)
            if w in [390,1440]:
                page.locator('.services img').last.scroll_into_view_if_needed()
                for img in page.locator('.services img').all(): img.evaluate('el=>el.decode()')
                page.locator('#margin').screenshot(path=f'/tmp/margin-{lang}-{w}.jpg')
                page.locator('#pricing').screenshot(path=f'/tmp/pricing-{lang}-{w}.jpg')
                page.screenshot(full_page=True,path=f'/tmp/long-{lang}-{w}.jpg',quality=84)
                page.evaluate('window.scrollTo(0,0)')
        page.click('#heroDrive')
        assert page.locator('.display .shot').get_attribute('src').startswith('assets/drive.gif')
        assert page.locator('#heroDrive').get_attribute('aria-pressed')=='true'
        page.click('#heroDrive')
        assert page.locator('#heroDrive').get_attribute('aria-pressed')=='false'
        page.locator('.swatch').nth(1).click()
        assert 'light-paint-red' in page.locator('.display .shot').get_attribute('src')
        page.click('#menu')
        page.click('nav a')
        assert page.url.endswith('#demo')
        assert 'light-paint-red' in page.locator('.monitor img').get_attribute('src')
        page.locator('.paint').first.click()
        assert page.locator('.tabs .tab').count()==8
        assert page.locator('.tab[data-file=showroom]').is_visible()
        for tab in page.locator('.tab').all():
            tab.click()
            assert tab.get_attribute('data-file') in page.locator('.monitor img').get_attribute('src')
            page.locator('.monitor img').evaluate('img=>img.decode()')
            assert page.locator('.monitor img').evaluate('img=>img.naturalWidth') >= 896
            check_theme(page.locator('.monitor img'),tab.get_attribute('data-file')=='native-home')
            if tab.get_attribute('data-file') in ('drive','orbit'):
                check_icon(tab, True)
                assert page.locator('.monitor img').get_attribute('src').endswith('.gif?v=2.7.0')
                page.locator('.monitor img').evaluate('img=>img.decode()')
                tab.click()
                assert page.locator('.monitor img').get_attribute('src').endswith('.webp?v=2.7.0')
                tab.click()
                check_icon(tab, True)
                assert page.locator('.monitor img').get_attribute('src').endswith('.gif?v=2.7.0')
                tab.click()
        for layout in ['wide','native-home','light']:
            page.click(f'.tab[data-file="{layout}"]')
            for i,btn in enumerate(page.locator('.paint').all()):
                btn.click()
                name=layout if i==0 else {'wide':'','light':'light-','native-home':'dark-'}[layout]+btn.get_attribute('data-file')
                for target in ['.display .shot','.monitor img']:
                    img=page.locator(target)
                    assert img.get_attribute('src')==f'assets/{name}.webp?v=2.7.0'
                    check_theme(img,layout=="native-home")
                    if layout!="native-home": check_clock(img,layout=="wide")
        page.click('.monitor')
        assert page.locator('dialog').is_visible()
        page.keyboard.press('Escape')
        page.locator('.services img').last.scroll_into_view_if_needed()
        page.locator('.services img').last.evaluate('img=>img.decode()')
        inputs=page.locator('.inputs input[type=number]')
        extras=page.locator('.extras input')
        assert inputs.count()==4 and '190 €' not in page.inner_text('body') and '€190' not in page.inner_text('body')
        assert inputs.nth(2).input_value()=='50'
        for amount in (199,169,199):
            if inputs.nth(1).input_value()!=str(amount):
                page.click(f'[data-uplift="{amount}"]')
            assert page.locator('[data-uplift][aria-pressed=true]').get_attribute('data-uplift')==str(amount)
            assert page.locator('output').inner_text()==page.evaluate('v=>currency.format(v)',amount-89)
        assert page.locator('#breakEven').inner_text()==page.evaluate('perCar.format(89)')
        features=page.locator('.feature input')
        assert features.count()==2
        page.fill('#stockCar','Test model 2016')
        for n,base in [(1,19),(5,80)]:
            assert page.locator(f'.batch button[data-cars="{n}"]').text_content().strip().startswith({"en":["One car","Five cars"],"fi":["Yksi auto","Viisi autoa"],"nl":["Eén auto","Vijf auto’s"]}[lang][int(n)==5])
            page.click(f'.batch button[data-cars="{n}"]')
            for index,fee in enumerate([0,20,30,50]):
                features.first.set_checked(bool(index&1))
                features.last.set_checked(bool(index&2))
                price=page.evaluate("amount=>currency.format(amount)",base+n*fee)
                img=page.locator('.packageImage img')
                filename=['basic','car','manual','both'][index]
                assert 'package-'+filename+'.webp' in img.get_attribute('src')
                img.evaluate('el=>el.decode()')
                assert page.locator('#packagePrice').inner_text()==price
                margin=n*(199-50-20-fee)-base
                assert margin>0 and page.locator("output").inner_text()==page.evaluate("amount=>currency.format(amount)",margin)
                assert page.locator('#licenceCost').inner_text()==price
                page.click('.packageImage')
                assert page.locator('dialog img').get_attribute('src')==img.get_attribute('src')
                page.keyboard.press('Escape')
                page.click('#requestPackage')
                assert page.locator('select').evaluate('el=>el.selectedIndex')==[3,4,5,7][index]
                assert page.locator('input[name=cars]').input_value()==str(n)
                assert page.locator('[data-tip]:visible').get_attribute('data-tip')==str(index)
                assert page.locator('#artwork').is_visible()==bool(index&1)
                assert 'Test model 2016' in page.evaluate('enquiryBody()')
                assert price in page.evaluate('enquiryBody()')
                assert page.locator('#packageName').inner_text() in page.evaluate('enquiryBody()')
        page.click('.batch button[data-cars="1"]')
        features.first.uncheck()
        features.last.uncheck()
        for n,base in [(1,19),(4,76),(5,80),(6,99),(10,160),(13,217)]:
            inputs.first.fill(str(n))
            assert page.locator('#licenceCost').inner_text()==page.evaluate("amount=>currency.format(amount)",base)
        for n,price,radio,fitting,licenses in [(5,95,50,20,80),(2,40,90,10,38),(1,19,0,0,19),(6,200,0,0,99)]:
            for i,val in enumerate([n,price,radio,fitting]): inputs.nth(i).fill(str(val))
            assert page.locator('[data-uplift][aria-pressed=true]').count()==0
            expected=n*(price-radio-fitting)-licenses
            assert page.locator('output').inner_text()==page.evaluate("amount=>currency.format(amount)",expected)
            assert page.locator('.summary.loss').count()==int(expected<0)
        for val in ['-1','0','1.5','']:
            inputs.first.fill(val)
            assert page.locator('output').inner_text()=='—'
        page.click('#reset')
        assert inputs.first.input_value()=='1' and inputs.last.input_value()=='20'
        for a,b,choice,total in [(False,False,3,19),(True,False,4,39),(False,True,5,49),(True,True,7,69)]:
            extras.nth(0).set_checked(a)
            extras.nth(1).set_checked(b)
            assert page.locator('#licenceCost').inner_text()==page.evaluate('amount=>currency.format(amount)',total)
            page.click('#checkOrder')
            assert page.locator('select').evaluate('el=>el.selectedIndex')==choice
        inputs.first.fill('5')
        assert page.locator('#licenceCost').inner_text()==page.evaluate('currency.format(330)')
        page.click('#reset')
        assert not extras.first.is_checked() and not extras.last.is_checked()
        for link in page.locator('.offer').all():
            link.click()
            assert page.locator('select').evaluate('el=>el.selectedIndex')==int(link.get_attribute('data-option'))
        assert '✓' not in page.evaluate('enquiryBody()')
        page.click('.bundleLink')
        assert page.is_checked('#website')
        page.click('.stockDeal a')
        assert page.locator('input[name=cars]').input_value()=='5'
        assert page.locator('.bundleField span').inner_text() in page.evaluate('enquiryBody()')
        page.fill('input[name=cars]','6')
        assert page.evaluate('currency.format(99)') in page.evaluate('enquiryBody()')
        page.click('.tools .small') if page.locator('.tools .small').is_visible() else page.locator('select').select_option(index=0)
        assert page.locator('.quoteSummary').is_hidden()
        page.uncheck('#website')
        assert '✓' not in page.evaluate('enquiryBody()')
        assert page.locator('.obdTabs button').count()==6
        for tab in page.locator('.obdTabs button').all():
            tab.click()
            assert tab.get_attribute('aria-pressed')=='true'
            assert page.locator('.obdHelp').inner_text()==tab.get_attribute('data-help')
            check_theme(page.locator('.obdScreen img'))
            page.click('.obdScreen')
            assert tab.get_attribute('data-screen') in page.locator('dialog img').get_attribute('src')
            page.keyboard.press('Escape')
        page.click('.monitor')
        assert page.locator('dialog img').get_attribute('src')==page.locator('.monitor img').get_attribute('src')
        page.keyboard.press('Escape')
        page.click('.faq summary')
        assert page.locator('.faq p').first.is_visible()
        page.fill('input[name=field0]','Auto & Co')
        page.fill('input[name=field1]','City car')
        assert page.locator('#stockCar').input_value()=='City car'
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
        json={'revision':revision,'files':{'light.png':'b'*64,'light-paint-red.png':'c'*64}}))
    page.route(remote+'light.png',lambda route:route.fulfill(path='docs/assets/native-home.webp',content_type='image/webp'))
    page.route(remote+'light-paint-red.png',lambda route:route.fulfill(status=404,body='missing'))
    page.goto(f'http://127.0.0.1:{server.server_port}/docs/index.html')
    page.wait_for_selector('.display .shot[src="'+remote+'light.png"]')
    page.click('.display')
    page.wait_for_selector('dialog img[src="'+remote+'light.png"]')
    page.keyboard.press('Escape')
    with page.expect_response(remote+'light-paint-red.png'):
        page.locator('.swatch').nth(1).click()
    page.locator('.display .shot').evaluate('img=>img.decode()')
    assert page.locator('.display .shot').get_attribute('src').startswith('assets/light-paint-red.webp')
    print('Upstream refresh and fallback passed')
    browser.close()
