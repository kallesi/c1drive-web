from pathlib import Path
from html import escape
from translations import en,fi,nl

email='kalle.t.sipila@outlook.com'
languages={'en':('English',en),'fi':('Suomi',fi),'nl':('Nederlands',nl)}
colors=['#438ce7','#de4d50','#dce0e7','#24262c','#2ca66b','#f39b42','#23babc','#ac83f2','#657189']
files=['wide','paint-red','paint-white','paint-black','paint-green','paint-orange','paint-teal','paint-violet','paint-slate']
icons={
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
    nav=''.join(f'<a href="#{key}">{text}</a>' for key,text in zip(['demo','process','story','faq'],t['nav']))
    def href(code):return 'index.html' if code=='en' else code+'.html'
    alternatives=''.join(f'<link rel="alternate" hreflang="{k}" href="{href(k)}">' for k in languages)
    links=''.join(f'<a lang="{k}" hreflang="{k}" href="{href(k)}" {"aria-current=page" if lang==k else ""}>{v[0]}</a>' for k,v in languages.items())
    logo='<a class="brand" href="#top"><img src="assets/mark.svg" alt="" width="43" height="32">C1Drive</a>'
    benefits=''.join(f'<article>{icon(k)}<div><h3>{a}</h3><span>{b}</span></div></article>' for (a,b),k in zip(t['benefits'],['car','screen','offline']))
    paints=''.join(f'<button type="button" class="paint" data-file="{f}" style="--swatch:{v}" aria-label="{label}" title="{label}" aria-pressed="{str(i==0).lower()}"></button>' for i,(v,f,label) in enumerate(zip(colors,files,t['colours'])))
    tabs=''.join(f'<button class="tab" data-file="{k}" aria-pressed="{str(i==0).lower()}">{name}</button>' for i,(k,name) in enumerate(zip(['wide','native-home','light','gps-speed','controls'],t['layouts'])))
    steps=''.join(f'<article><b>0{i+1}</b><h3>{a}</h3><p>{b}</p></article>' for i,(a,b) in enumerate(t['steps']))
    faq=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in t['questions'])
    fields=''.join(f'<label>{label}<input name="field{i}" maxlength="80" {"required" if i<2 else ""} autocomplete="{"organization" if i==0 else "off"}"></label>' for i,label in enumerate(t['fields'][:3]))
    return f'''<!doctype html>
<html lang="{lang}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>C1Drive — {t['title']}</title><meta name="description" content="{escape(t['body'])}">
<meta name="theme-color" content="#0b0e11"><link rel="icon" href="assets/mark.svg">{alternatives}
<link rel="preload" href="assets/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css"><script defer src="site.js"></script></head>
<body id="top">
<header><div class="wrap bar">{logo}<nav id="nav">{nav}</nav>
<div class="tools"><details id="lang"><summary aria-label="{t['language']}">{icon('globe')}{lang.upper()}{icon('down')}</summary><div>{links}</div></details>
<a class="btn small" href="#contact">{t['contact']}{icon('up')}</a>
<button id="menu" aria-label="{t['menu']}" aria-controls="nav" aria-expanded="false">{icon('menu')}</button></div></div></header>
<main>
<section class="hero">
<div class="cabin"><img fetchpriority="high" src="assets/cabin.webp" width="1774" height="887" alt="">
<button class="display" aria-label="{t['expand']}"><img class="shot" fetchpriority="high" alt="C1Drive · Citroën C1" src="assets/wide.webp"></button></div>
<div class="wrap intro"><div class="pitch">
<div class="eyebrow">{t['tag']}</div><h1>{t['headline']}</h1>
<p>{t['body']}</p><div class="actions"><a href="#demo" class="btn">{t['tryit']}{icon('arrow')}</a><a href="#contact" class="btn outline">{t['quote']}</a></div>
</div></div></section>
<div class="strip"><div class="wrap benefits">{benefits}</div></div>
<section class="wrap block demo" id="demo">
<div class="desc"><div class="eyebrow">{t['demo']}</div><h2>{t['demoTitle']}</h2><p>{t['demoBody']}</p>
<div class="label">{t['layout']}</div><div class="tabs" role="group" aria-label="{t['layout']}">{tabs}</div>
<div class="label">{t['paint']} <span id="current" aria-live="polite">{t['colours'][0]}</span></div>
<div class="paints" role="group" aria-label="{t['paint']}">{paints}</div></div>
<figure><button class="monitor" aria-label="{t['full']}"><img class="shot" alt="C1Drive · Citroën C1" width="1024" height="600" src="assets/wide.webp"></button>
<figcaption><span>{t['note']}</span><button class="zoom" aria-label="{t['full']}">{icon('expand')}</button></figcaption></figure></section>
<section class="process" id="process"><div class="wrap block"><div class="eyebrow">{t['process']}</div><h2>{t['stepsTitle']}</h2><div class="steps">{steps}</div><aside><div><h3>{t['listTitle']}</h3><p>{t['listBody']}</p></div><div><span class="eyebrow">{t['sample']}</span><blockquote>{t['listing']}</blockquote></div></aside></div></section>
<section id="story" class="wrap block story"><img loading="lazy" src="assets/c1.webp" width="1448" height="1086" alt="{t['photo']}">
<div><div class="eyebrow">{t['story']}</div><h2>{t['origin']}</h2><blockquote>{t['first']}</blockquote><strong>{t['founder']}</strong><p>{t['second']}</p></div></section>
<section id="faq" class="wrap block faq"><h2>{t['faq']}</h2><div>{faq}</div></section>
<section id="contact"><div class="wrap block contact"><div><div class="eyebrow">{t['contact']}</div><h2>{t['cta']}</h2><p>{t['ctaBody']}</p><div class="address"><a href="mailto:{email}" id="mail">{email}</a><button type="button" id="copy" aria-label="{t['copy']}" data-done="{t['copied']}">{icon('copy')}</button></div></div>
<form data-subject="{t['subject']}" action="mailto:{email}" method="post" enctype="text/plain">{fields}
<label>{t['fields'][3]}<textarea name="details" maxlength="400" rows="3"></textarea></label>
<small>{t['hint']}</small><button class="btn">{t['send']}{icon('up')}</button><small>{t['privacy']}</small></form>
</div></section></main>
<footer><div class="wrap">{logo}<span>© 2026 C1Drive · {t['legal']}</span><a href="#top">{t['top']} ↑</a></div></footer>
<dialog aria-label="{t['demo']}"><button aria-label="{t['close']}">{icon('close')}</button><img class="shot" alt="C1Drive · Citroën C1" src="assets/wide.webp"></dialog></body></html>'''
for code,(_,strings) in languages.items():
    Path('docs',('index' if code=='en' else code)+'.html').write_text(page(code,strings),encoding='utf-8')
