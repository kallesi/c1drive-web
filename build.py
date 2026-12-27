from pathlib import Path
import json
from html import escape
from translations import en,fi,nl

release='2.7.0'
media=json.dumps(json.loads(Path('media.json').read_text()),separators=(',',':'))
email='kalle.t.sipila@outlook.com'
languages={'en':('English',en),'fi':('Suomi',fi),'nl':('Nederlands',nl)}
colors=['#438ce7','#de4d50','#dce0e7','#24262c','#2ca66b','#f39b42','#23babc','#ac83f2','#657189']
files=['native-home','paint-red','paint-white','paint-black','paint-green','paint-orange','paint-teal','paint-violet','paint-slate']
icons={
'sun':'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
'moon':'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z',
'badge':'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M3 12h5l4-4 4 4h5M12 8v13',
'play':'M6 4l13 8-13 8z','check':'M4 12l5 5L20 6',
'parcel':'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5v4',
'cube':'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10',
'pulse':'M2 12h5l3-9 4 18 3-9h5',
'arrow':'M4 12h16m-7-7 7 7-7 7','up':'M5 19 19 5M6 5h13v13','down':'M5 9l7 7 7-7',
'globe':'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c-6 5-6 15 0 20 6-5 6-15 0-20',
'play':'M9 6l9 6-9 6z','menu':'M3 8h18M3 16h18',
'car':'M3 11l3-6h12l3 6M2 11h20v7H2zM4 18v2m16-2v2M5 14h2m10 0h2M1 9l2 2m18 0 2-2',
'screen':'M2 4h20v14H2zM8 21h8M5 15h1m3 0h10',
'offline':'M3 3l18 18M2 9a15 15 0 0 1 4-2m4-1a15 15 0 0 1 12 3M5 13a10 10 0 0 1 5-2m5 0 4 2M8 17a6 6 0 0 1 7-1M12 20h.1',
'expand':'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6','close':'M5 5l14 14M19 5 5 19','copy':'M8 8h12v13H8zM4 16V4h12'}
def icon(k):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icons[k]}"/></svg>'
def page(lang,t):
    assert set(t)==set(en)
    nav=''.join(f'<a href="#{key}">{text}</a>' for key,text in zip(['demo','process','pricing','margin','faq'],t['nav']))
    def href(code):return 'index.html' if code=='en' else code+'.html'
    alternatives=''.join(f'<link rel="alternate" hreflang="{k}" href="{href(k)}">' for k in languages)
    links=''.join(f'<a lang="{k}" hreflang="{k}" href="{href(k)}" {"aria-current=page" if lang==k else ""}>{v[0]}</a>' for k,v in languages.items())
    logo='<a class="brand" href="#top"><img src="assets/mark.svg" alt="" width="43" height="32">C1Drive</a>'
    benefits=''.join(f'<article>{icon(k)}<div><h3>{a}</h3><span>{b}</span></div></article>' for (a,b),k in zip(t['benefits'],['car','screen','parcel']))
    paints=''.join(f'<button type="button" class="paint" data-file="{f}" style="--swatch:{v}" aria-label="{label}" title="{label}" aria-pressed="{str(i==0).lower()}"></button>' for i,(v,f,label) in enumerate(zip(colors,files,t['colours'])))
    tabs=''.join(f'<button class="tab" data-file="{k}" aria-pressed="{str(i==0).lower()}">{name}</button>' for i,(k,name) in enumerate(zip(['light','wide','native-home','gps-speed','controls','showroom','preferences','vehicle-settings'],t['layouts'])))
    motion=''.join(f'<button class="tab animation" data-file="{file}" aria-pressed="false" data-stop="{t["motion"][3]}"><svg aria-hidden="true" viewBox="0 0 22 22"><circle cx="11" cy="11" r="11"/><path d="M8.5 6.5 16 11 8.5 15.5Z"/><rect x="7" y="7" width="8" height="8" rx="1"/></svg> {title}</button>' for file,title in zip(['drive','orbit'],t['motion'][1:]))
    obdLink,obdTag,obdTitle,obdBody,obdViews,obdHelp,obdNote=t['obd']
    diagnostics=''.join(f'<button data-screen="{file}" data-help="{escape(helptext)}" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,(file,label,helptext) in enumerate(zip(['readings','history','codes','handbook','upshift','downshift'],obdViews,obdHelp)))
    services=''.join(f"""<article><img src="assets/{picture}.webp" loading="lazy" alt="">
    <div><h3>{title}</h3><p>{body}</p><a class="offer" href="#contact" data-option="{i+1}">{cta}{icon('arrow')}</a></div></article>"""
    for i,((title,body,cta),picture) in enumerate(zip(t['services'],['city-car','supplier'])))
    trust=''.join(f'<span>{icon("check")}{item}</span>' for item in t['trust'].split(' · '))
    ui=t['builder']
    tips=''.join(f'<p data-tip="{i}" {"hidden" if i else ""}>{text}</p>' for i,text in enumerate(t['pitch'][1:5]))
    basic,car,diagnosticsPlan=t['plans']
    pack=t['pack']
    addons=''.join(f"""<label class="feature"><input type="checkbox" value="{fee}"><span><b>{icon('cube' if fee==20 else 'pulse')}{label}</b><small>{plan[3][0]}. {plan[3][1]}.</small></span><strong>{plan[1]}</strong></label>"""
        for plan,label,fee in [(car,ui[3],20),(diagnosticsPlan,ui[4],30)])
    # Eurostat road_eqs_carage (2025), NR, Y10-20 divided by TOTAL
    market=''
    for country,(count,total) in zip(t['countries'],[(1247286,3792918),(3656146,9415540)]):
        pct=round(count/total*100,1)
        display=str(pct) if lang=='en' else str(pct).replace('.',',')
        market+=f'<div class="country"><strong>{country}</strong><b>{display}%</b></div><div class="track"><div style="width:{pct}%"></div></div>'
    inputs=''.join(f'<label>{label}<input type="number" step="1" inputmode="numeric" min="0" max="{maximum}" value="{default}" required></label>'
                   for label,maximum,default in zip(t['inputs'],[10000,100000,100000,100000],[1,199,50,20]))
    inputs=inputs.replace('min="0"','min="1"',1)
    extras=''.join(f'<label><input type="checkbox" value="{fee}"><span>{label}</span><b>+€{fee}</b></label>' for label,fee in zip(t['money'][6:8],[20,30]))
    bars=''.join(f'<div class="country"><span>{name}</span><b></b></div><div class="track"><div></div></div>' for name in t['money'][1:3])
    options=''.join(f'<option>{o}</option>' for o in t['options']+[t['money'][8]])
    gallery=t['gallery']
    variants=''.join(f'<a href="#pricing" data-variant="{i}">{icon(k)}<span>{gallery[i]}</span><b>{price}</b></a>' for i,(k,price) in enumerate(zip(['badge','cube'],['19 €','39 €'] if lang=='fi' else ['€19','€39'])))
    line1,line2=t['headline'].split('<br>')
    faq=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in t['questions'])
    fields=''.join(f'<label>{label}<input name="field{i}" maxlength="80" {"required" if i==1 else ""} autocomplete="{"organization" if i==0 else "off"}"></label>' for i,label in enumerate(t['fields'][:3]))
    return f'''<!doctype html>
<html lang="{lang}" data-release="{release}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>C1Drive — {t['title']}</title><meta name="description" content="{escape(t['body'])}">
<meta name="theme-color" content="#0b0e11"><link rel="icon" href="assets/mark.svg">{alternatives}
<link rel="preload" href="assets/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css?v=studio15"><script type="application/json" id="media">{media}</script><script defer src="site.js?v={release}-studio15"></script></head>
<body id="top">
<header><div class="wrap bar">{logo}<nav id="nav">{nav}</nav>
<div class="tools"><details id="lang"><summary aria-label="{t['language']}">{icon('globe')}{lang.upper()}{icon('down')}</summary><div>{links}</div></details>
<a class="btn small" href="#contact">{t['contact']}{icon('up')}</a>
<button id="menu" aria-label="{t['menu']}" aria-controls="nav" aria-expanded="false">{icon('menu')}</button></div></div></header>
<main>
<section class="hero">
<svg class="lightTrail" aria-hidden="true" viewBox="0 0 1000 130" preserveAspectRatio="none">
<defs><linearGradient id="tail"><stop stop-color="#75beff" stop-opacity=".2"/><stop offset=".26" stop-color="#80dee9"/><stop offset=".55" stop-color="#bbfb76"/><stop offset=".98" stop-color="#bbfb76" stop-opacity="0"/></linearGradient></defs>
<g stroke="url(#tail)" fill="none">
<path stroke-width="1.5" d="M-10 42C310 166 410 -10 1020 87"/>
<path opacity=".6" stroke-width=".75" d="M-10 36C306 162 421 -11 1020 87M-10 68C300 173 401 -7 1020 87"/>
<path opacity=".4" stroke-width=".7" d="M-10 9C370 161 399 -21 1020 87M-10 100C270 185 397 2 1020 87"/>
<path stroke-width="12" opacity=".23" style="filter:blur(8px)" d="M-10 42C310 166 410 -10 1020 87"/>
</g></svg>
<div class="cabin"><img fetchpriority="high" src="assets/cabin.webp" width="1774" height="887" alt="">
<div class="sceneTools"><div class="compare" role="group" aria-label="{t['compare'][2]}"><button id="stock" aria-pressed="false">{t['compare'][0]}</button><button id="custom" aria-pressed="true">C1Drive</button></div><div class="lighting" role="group" aria-label="{t['layout']}"><button data-scene="light" aria-label="{t['layouts'][0]}" aria-pressed="true">{icon('sun')}<span>{t['layouts'][0]}</span></button><button data-scene="native-home" aria-label="{t['layouts'][2]}" aria-pressed="false">{icon('moon')}<span>{t['layouts'][2]}</span></button></div><button id="enlargeCabin" aria-label="{t['expand']}">{icon('expand')}</button></div>
<button class="display" aria-label="{t['expand']}"><img class="factory" src="assets/stock-radio.svg" alt="{t['compare'][1]}" hidden><img class="shot" fetchpriority="high" alt="C1Drive · {t['vehicle'][0]}" src="assets/light.webp?v={release}"></button>
<div class="stockNote" hidden>{t['compare'][1]}</div>
<div class="quick"><button id="heroDrive" aria-label="{t['motion'][1]}" aria-pressed="false" data-start="{t['motion'][1]}" data-stop="{t['motion'][3]}">{icon('play')}<span>{t['motion'][1]}</span></button><div class="palette" role="group" aria-label="{t['paint']}">{paints.replace('class="paint"', 'class="swatch"')}</div></div></div>
<div class="wrap intro"><div class="pitch">
<div class="eyebrow">{t['tag']}</div><h1>{line1}<br><em>{line2}</em></h1>
<p>{t['body']}</p><div class="versions" role="group" aria-label="{gallery[4]}">{variants}</div><div class="actions"><a href="#pricing" class="btn">{ui[0]}{icon('arrow')}</a><a href="#demo" class="btn outline">{icon('screen')}{t['tryit']}</a></div>
<small class="trust">{trust}</small>
</div></div></section>
<div class="strip"><div class="wrap benefits">{benefits}</div></div>
<section class="wrap block demo" id="demo">
<div class="desc"><div class="eyebrow">{t['demo']}</div><h2>{t['demoTitle']}</h2><p>{t['demoBody']}</p>
<div class="configuration">
<div class="vehicleName">{t['vehicle'][0]}</div>
<div class="label">{t['layout']}</div><div class="tabs" role="group" aria-label="{t['layout']}">{tabs}</div>
<div class="label">{t['paint']} <span id="current" aria-live="polite">{t['colours'][0]}</span></div>
<div class="paints" role="group" aria-label="{t['paint']}">{paints}</div>
<div class="clips" role="group" aria-label="{t['motion'][0]}">{motion}</div>
<a class="diagnosticsLink" href="#diagnostics">{obdLink} ↓</a></div></div>
<figure><div class="stage"><button class="monitor" aria-label="{t['full']}"><img class="shot" alt="C1Drive · {t['vehicle'][0]}" width="1024" height="600" src="assets/light.webp?v={release}"></button></div>
<figcaption><span>{t['note']}</span><button class="zoom" aria-label="{t['full']}">{icon('expand')}</button></figcaption></figure><p class="audit">{t['audit']} <a href="https://github.com/kallesi/c1drive">{t['sample']} ↗</a></p>
<aside id="performance"><div><h3>{t['performance'][0]}</h3><p>{t['performance'][1]}</p></div>
<div class="downloadSize"><strong>≈ 2 MB</strong><span>{t['performance'][2]}</span></div></aside></section>
<section id="pricing" class="wrap block"><div class="eyebrow">{t['pricing']}</div>
<h2>{ui[1]}</h2><p>{t['included']}</p>
<div class="builder">
<div class="configure">
<div class="batch" role="group" aria-label="{ui[14]}"><button data-cars="1" aria-pressed="true">{ui[12]}</button><button data-cars="5" aria-pressed="false">{ui[13]} <span>{pack[3]}</span></button></div>
<div class="baseLine"><div><b>{basic[0]}</b><span>{ui[2]}</span></div><strong id="baseFee">{basic[1]}</strong></div>
<p class="baseInfo">{basic[3][0]}. {basic[3][1]}. {basic[3][2]}</p>
<div class="features">{addons}</div>
<div class="driveTip"><b>{t['pitch'][0]}</b>{tips}</div>
</div>
<div class="proposal">
<button class="packageImage" aria-label="{t['expand']}"><img width="1024" height="600" src="assets/package-basic.webp?v={release}" alt="{basic[0]}">{icon('expand')}</button>
<small>{ui[16]}</small>
<div aria-live="polite" class="totals">
<div><small>{ui[5]}</small><h3 id="packageName"></h3></div>
<div><small>{ui[6]}</small><strong id="packagePrice"></strong></div>
</div>
<div id="unitPrice" data-unit="{ui[7]}" data-saving="{pack[3]} {ui[9]}"></div>
<label class="firstCar">{t['pitch'][5]}<input id="stockCar" maxlength="80" placeholder="{t['fields'][1]}" autocomplete="off"></label>
<a class="btn" href="#contact" id="requestPackage">{ui[10]}{icon('arrow')}</a>
<small class="assurance">{t['pitch'][6]}</small>
<small id="artwork" hidden>{ui[11]}</small>
</div>
</div>
<div class="stockDeal">{icon('parcel')}<div><h3>{pack[0]} · {pack[1]} ({pack[2]})</h3><p>{pack[4]}</p></div><a class="offer" href="#contact" data-option="3" data-count="5">{pack[5]}{icon('arrow')}</a></div>
<a class="btn outline estimate" href="#margin">{ui[17]}{icon('arrow')}</a>
<a class="offer commission" href="#contact" data-option="6">{t['commission']}{icon('arrow')}</a></section>
<section id="diagnostics" class="wrap block">
<div class="obdCopy"><div class="eyebrow">{obdTag}</div><h2>{obdTitle}</h2><p>{obdBody}</p>
<div class="obdTabs" role="group" aria-label="{obdTag}">{diagnostics}</div>
<p class="obdHelp" aria-live="polite">{obdHelp[0]}</p></div>
<figure><button class="obdScreen" aria-label="{t['full']}"><img width="1024" height="600" src="assets/readings.webp?v={release}" loading="lazy" alt="{obdViews[0]}"></button>
<figcaption>{obdNote}<button class="obdZoom" aria-label="{t['full']}">{icon('expand')}</button></figcaption></figure>
</section>
<section class="process" id="process"><div class="wrap block">
<div class="eyebrow">{t['process']}</div><h2>{t['stepsTitle']}</h2><div class="services">{services}</div>
<article class="bundle" id="website-bundle">
<div><div class="eyebrow">{t['bundle'][0]}</div><h3>{t['bundle'][1]}</h3><p>{t['bundle'][2]}</p>
<a class="bundleLink" href="#contact">{t['bundle'][3]}{icon('arrow')}</a></div>
<div class="sampleSite" aria-hidden="true"><div>● ● ●</div><img loading="lazy" src="assets/city-car.webp" alt=""><div class="sampleFoot"><strong>{t['vehicle'][1]}</strong><span>{t['bundle'][6]}</span></div></div>
</article>
<div class="compat"><div>{icon('screen')}<h3>{t['keep']}</h3></div><p>{t['keepBody']}</p></div>
</div></section>
<section class="wrap block market"><div><div class="eyebrow">{t['market']}</div><h2>{t['marketTitle']}</h2><p>{t['marketBody']}</p></div>
<figure><h3>{t['share']} · 2025</h3>{market}
<figcaption><span>{t['study']}<br>{t['source']} · <a href="https://doi.org/10.2908/ROAD_EQS_CARAGE">Eurostat</a> · <a href="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/road_eqs_carage?lang=en&amp;geo=FI&amp;geo=NL&amp;time=2025">{t['data']}</a></span></figcaption></figure></section>
<section id="margin"><div class="wrap block calculator">
<div><div class="eyebrow">{t['calc']}</div><h2>{t['calcTitle']}</h2><p>{t['calcBody']}</p>
<div class="scenarios" role="group" aria-labelledby="scenarioTitle">
<span id="scenarioTitle">{t['scenarios'][0]}</span>
<button data-uplift="169" aria-pressed="false">{t['scenarios'][1]} · {('169 €' if lang=='fi' else '€169')}</button>
<button data-uplift="199" aria-pressed="true">{t['scenarios'][2]} · {('199 €' if lang=='fi' else '€199')}</button>
</div>
<div class="inputs">{inputs}
<div class="extras">{extras}</div>
</div><button id="reset">{t['reset']} ↺</button></div>
<div class="summary"><h3>{t['money'][0]}</h3><output aria-live="polite"></output><div class="each">{t['money'][3]} <strong></strong></div>
<div class="bars">{bars}</div>
<div class="costLine">{t['money'][4]}<strong id="licenceCost"></strong></div>
<div class="costLine">{t['money'][5]}<strong id="breakEven"></strong></div>
<p>{t['disclaimer']}</p><a class="btn" id="checkOrder" href="#contact">{t['money'][9]}{icon('up')}</a></div>
</div></section>
<section id="faq" class="wrap block faq"><h2>{t['faq']}</h2><div>{faq}</div></section>
<section id="contact"><div class="wrap block contact"><div><div class="eyebrow">{t['contact']}</div><h2>{t['cta']}</h2><p>{t['ctaBody']}</p><p class="team">{t['team']}</p><div class="address"><a href="mailto:{email}" id="mail">{email}</a><button type="button" id="copy" aria-label="{t['copy']}" data-done="{t['copied']}">{icon('copy')}</button></div></div>
<form data-subject="{t['subject']}" action="mailto:{email}" method="post" enctype="text/plain"><label><span>{t['choice']}</span><select name="service">{options}</select></label>
<label>{t['quantity']}<input name="cars" type="number" min="1" max="10000" value="1" step="1" required></label>
<div class="quoteSummary" data-label="{ui[6]}" data-selection="{ui[15]}" aria-live="polite" hidden></div>{fields}
<label>{t['fields'][3]}<textarea name="details" maxlength="400" rows="3"></textarea></label>
<label class="bundleField"><span>{t['bundle'][5]}</span><input id="website" type="checkbox" name="website" value="✓"></label>
<small>{t['hint']}</small><button class="btn">{t['send']}{icon('up')}</button><small>{t['privacy']}</small></form>
</div></section></main>
<footer><div class="wrap">{logo}<span>© 2026 C1Drive · {t['legal']}</span><a href="#top">{t['top']} ↑</a></div></footer>
<dialog aria-label="{t['demo']}">
<div class="viewerHead"><span>C1Drive</span><strong aria-live="polite"></strong><button id="dismiss" aria-label="{t['close']}">{icon('close')}</button></div>
<img width="1024" height="600" alt="" draggable="false">
<p id="viewerCaption" data-captions="{escape(json.dumps(t['captions'],ensure_ascii=False))}"></p>
<div class="viewerNav"><button id="prev" aria-label="{gallery[2]}">{icon('arrow')}</button><div class="ticks" aria-hidden="true"></div><button id="next" aria-label="{gallery[3]}">{icon('arrow')}</button></div>
</dialog></body></html>'''
for code,(_,strings) in languages.items():
    Path('docs',('index' if code=='en' else code)+'.html').write_text(page(code,strings),encoding='utf-8')
