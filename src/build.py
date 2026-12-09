#!/usr/bin/env python3
"""Build the Phoenix Heating & Air demo site into docs/ for GitHub Pages.

Usage:  python3 src/build.py
Sections live in parts/*.html (each with its own <style> + markup + <script>).
Service and town pages are generated from src/data/*.json.
"""
import base64, html, json, os, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS, DATA, OUT = ROOT / 'parts', ROOT / 'src' / 'data', ROOT / 'docs'
BASE = os.environ.get('SITE_BASE', '/phoenix-heating-air-demo/')
SITE = 'https://drewb-it.com' + BASE
PHONE, TEL = '(209) 606-2800', 'tel:+12096062800'
e = html.escape

# ---------------------------------------------------------------- parts ----
def load(name):
    return (PARTS / name).read_text()

def split_styles(src):
    css = '\n'.join(re.findall(r'<style>(.*?)</style>', src, re.S))
    return css, re.sub(r'<style>.*?</style>', '', src, flags=re.S)

def guard(js):
    js = re.sub(r"document\.getElementById\(('[^']+')\)\.innerHTML", r"(document.getElementById(\1)||{}).innerHTML", js)
    return js

def scripts(src):
    out = []
    for body in re.findall(r'<script>(.*?)</script>', src, re.S):
        out.append('<script>\ntry{' + guard(body) + '}catch(err){console.warn(err)}\n</script>')
    return '\n'.join(out)

def between(src, start, end=None):
    a = src.index(start)
    b = src.index(end, a) if end else len(src)
    return src[a:b]

css_all, sec = [], {}
for f in sorted(PARTS.glob('*.html')):
    c, rest = split_styles(f.read_text())
    css_all.append(f'/* {f.name} */\n' + c)
    sec[f.stem] = rest

# images: pull base64 out into files
IMG = OUT / 'assets' / 'img'
def extract_images(txt, names):
    def repl(m):
        data = base64.b64decode(m.group(2))
        name = names.pop(0) if names else f'img{len(data)}.jpg'
        IMG.mkdir(parents=True, exist_ok=True)
        (IMG / name).write_bytes(data)
        return f'src="{BASE}assets/img/{name}"'
    return re.sub(r'src="data:image/(jpeg|png);base64,([^"]+)"', repl, txt)

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
sec['10-hero'] = extract_images(sec['10-hero'], ['logo.jpg'])
sec['16-team'] = extract_images(sec['16-team'], ['van.jpg'])

hero_src = sec['10-hero']
UTIL = between(hero_src, '<div class="s-util band">', '<header')
HERO = between(hero_src, '<section class="s-hero band">', '<section class="s-trust')
TRUST = between(hero_src, '<section class="s-trust', '<script>')
HERO_JS = scripts(hero_src)
LOGO = re.search(r'<img src="[^"]+"[^>]*>', between(hero_src, '<header', '</header>')).group(0)

offer_src = sec['15-offer']
OFFER = between(offer_src, '<section class="s-offer', '<a class="s-textus"')
TEXTUS = between(offer_src, '<a class="s-textus"') .strip()
TEAM = sec['16-team'].strip()

svc_src = sec['20-services']
svc_src = svc_src.replace("services.map(([k,t,d]) =>", "services.map(([k,t,d],i) =>")
svc_src = svc_src.replace('<a class="s-more" href="#book"', '<a class="s-more" href="' + BASE + 'services/${SLUGS[i]}/"')
svc_src = svc_src.replace('const services = [', "const SLUGS=['ac-repair','ac-installation','furnace-repair','heat-pumps','ductwork','indoor-air-quality','smart-thermostats','commercial'];\n  const services = [", 1)
SERVICES_GRID = between(svc_src, '<section id="services"', '<section class="s-tools')
TOOLS = between(svc_src, '<section class="s-tools', '<script>')
SVC_JS = scripts(svc_src)

mid = sec['30-middle'].replace("`<li>${t}${t === 'Ceres' ? '<small>Home base</small>' : ''}</li>`",
      "`<li><a href=\"" + BASE + "service-area/${t.toLowerCase()}/\">${t}</a>${t === 'Ceres' ? '<small>Home base</small>' : ''}</li>`")
PLANS = between(mid, '<section id="plans"', '<section class="s-money')
MONEY = between(mid, '<section class="s-money', '<section id="area"')
AREA = between(mid, '<section id="area"', '<section class="s-process')
PROCESS = between(mid, '<section class="s-process', '<script>')
MID_JS = scripts(mid)

ct = sec['40-contact']
CONTACT = between(ct, '<section id="contact"', '<section class="s-faq')
FAQ = between(ct, '<section class="s-faq', '<footer')
FOOTER = between(ct, '<footer', '<nav class="s-mbar"')
MBAR = between(ct, '<nav class="s-mbar"', '<script>')
CT_JS = scripts(ct)

# ----------------------------------------------------------- data ----------
services = json.loads((DATA / 'services.json').read_text())
towns = json.loads((DATA / 'towns.json').read_text())
SVC = {s['slug']: s for s in services}
TOWN = {t['slug']: t for t in towns}

ICONS = {
 'wrench':'<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
 'snow':'<rect x="3" y="4" width="18" height="14" rx="2"/><circle cx="12" cy="11" r="4"/><path d="M12 8.5v5M9.5 11h5M6 21v-3M18 21v-3"/>',
 'flame':'<path d="M12 3c.8 3.4 5 5.4 5 10.2a5 5 0 0 1-10 0c0-2.4 1.3-4 2.6-5.1.2 1.6 1 2.7 2.3 3.1-.6-3 .1-5.6.1-8.2z"/>',
 'cycle':'<path d="M20 11a8 8 0 0 0-14.6-4.4L4 8"/><path d="M4 3v5h5"/><path d="M4 13a8 8 0 0 0 14.6 4.4L20 16"/><path d="M20 21v-5h-5"/>',
 'duct':'<path d="M3 5h9a7 7 0 0 1 7 7v9"/><path d="M3 11h8a2 2 0 0 1 2 2v8"/><path d="M7 5v6M14 9l-2 3"/>',
 'air':'<path d="M3 8h11a3 3 0 1 0-3-3"/><path d="M3 12h15a3 3 0 1 1-3 3"/><path d="M3 16h7"/>',
 'thermostat':'<rect x="4" y="3" width="16" height="18" rx="3"/><circle cx="12" cy="11" r="4"/><path d="M12 11l2-2M9 17.5h6"/>',
 'building':'<path d="M4 21V5a1 1 0 0 1 1-1h9a1 1 0 0 1 1 1v16M15 9h4a1 1 0 0 1 1 1v11M2.5 21h19M8 8h3M8 12h3M8 16h3"/>',
 'pin':'<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
}
def icon(k): return f'<span class="icon" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS.get(k, ICONS["wrench"])}</svg></span>'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

# --------------------------------------------------------- layout ----------
NAV = [('Services','services/'),('Maintenance plans','maintenance-plans/'),('Specials','specials/'),
       ('Service area','service-area/'),('About','about/'),('Contact','contact/')]

def header(active):
    cur = ' aria-current="page"'
    links = ''.join(f'<a href="{BASE}{u}"{cur if active==u else ""}>{n}</a>' for n,u in NAV)
    return f'''{UTIL}<header class="s-header band">
  <div class="wrap">
    <a class="s-header-logo" href="{BASE}" aria-label="Phoenix Heating &amp; Air, home">{LOGO}</a>
    <nav aria-label="Primary">{links}</nav>
    <div class="s-header-right">
      <a class="s-header-tel" href="{TEL}">{PHONE}</a>
      <a class="btn btn-primary s-header-book" href="{BASE}book/">Book service</a>
      <button class="btn btn-secondary s-menu-btn" type="button" aria-expanded="false" aria-controls="site-drawer">Menu</button>
    </div>
  </div>
  <div class="s-drawer" id="site-drawer" hidden>{links}<a class="btn btn-primary" href="{BASE}book/">Book service</a><a class="btn btn-secondary" href="{TEL}">Call {PHONE}</a></div>
</header>'''

FOOTER_HTML = FOOTER
for old, new in [('href="#services">AC repair', f'href="{BASE}services/ac-repair/">AC repair'),
                 ('href="#services">Furnace repair', f'href="{BASE}services/furnace-repair/">Furnace repair'),
                 ('href="#services">Heat pumps', f'href="{BASE}services/heat-pumps/">Heat pumps'),
                 ('href="#plans">Maintenance plans', f'href="{BASE}maintenance-plans/">Maintenance plans')]:
    FOOTER_HTML = FOOTER_HTML.replace(old, new)
FOOTER_HTML = FOOTER_HTML.replace('<li>phoenixheatandair.com</li>',
    f'<li><a href="{BASE}service-area/">Service area</a></li><li><a href="{BASE}faq/">FAQ</a></li><li><a href="{BASE}reviews/">Reviews</a></li><li><a href="{BASE}privacy/">Privacy</a></li><li><a href="{BASE}credits/">Photo credits</a></li><li><a href="https://www.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx">Verify Lic. #1135124 at CSLB</a></li>')
MBAR_HTML = MBAR.replace('href="#book"', f'href="{BASE}book/"')

def localize(body, home):
    """On inner pages, in-page anchors point at the real pages."""
    if home:
        return body
    for a, u in [('#book', 'book/'), ('#contact', 'contact/'), ('#plans', 'maintenance-plans/'),
                 ('#services', 'services/'), ('#area', 'service-area/')]:
        body = body.replace(f'href="{a}"', f'href="{BASE}{u}"')
    return body

def page(path, title, desc, body, active='', home=False, js=''):
    full = f'{title} | Phoenix Heating &amp; Air' if not home else 'Phoenix Heating &amp; Air | Heating and air conditioning in Ceres, CA'
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>{full}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="{BASE}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}assets/css/site.css">
</head>
<body>
<div class="preview">Demo site for Phoenix Heating &amp; Air · designed by Drew Babbitt · not the live business site · plan prices are samples</div>
{header(active)}
<main id="main">
{localize(body, home)}
</main>
{FOOTER_HTML}
{MBAR_HTML}
{TEXTUS}
{js}
<script src="{BASE}assets/js/site.js" defer></script>
</body>
</html>
'''
    out = OUT / path / 'index.html' if path else OUT / 'index.html'
    if path.endswith('.html'):
        out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)
    PAGES.append(path)

PAGES = []


# ------------------------------------------------------------ images -------
# images/placements.json is written by the image review: [{slot,file,alt,credit,license,page_url,position}]
STOCK_SRC = ROOT / 'images' / 'candidates'
PLACE = {}
_pf = ROOT / 'images' / 'placements.json'
if _pf.exists():
    for it in json.loads(_pf.read_text()):
        if it.get('file') and (STOCK_SRC / it['file']).exists():
            PLACE[it['slot']] = it
STOCK_OUT = OUT / 'assets' / 'img' / 'stock'
def img_url(it):
    STOCK_OUT.mkdir(parents=True, exist_ok=True)
    name = Path(it['file']).name
    dst = STOCK_OUT / name
    if not dst.exists():
        shutil.copy(STOCK_SRC / it['file'], dst)
        os.system(f'sips -Z 1280 -s format jpeg -s formatOptions 55 "{dst}" --out "{dst}" >/dev/null 2>&1')
    return f'{BASE}assets/img/stock/{name}'
def needs_credit(it):
    lic = (it.get('license') or '').lower()
    return 'by' in lic and 'unsplash' not in lic and 'pexels' not in lic
def figure(slot, cls='pg-fig'):
    it = PLACE.get(slot)
    if not it:
        return ''
    cap = f'<figcaption>{e(it["credit"])}</figcaption>' if needs_credit(it) and it.get('credit') else ''
    pos = e(it.get('position') or 'center')
    return f'<figure class="{cls}"><img src="{img_url(it)}" alt="{e(it.get("alt",""))}" loading="lazy" style="object-position:{pos}">{cap}</figure>'

# ------------------------------------------------------- components --------
def crumbs(items):
    li = ''.join(f'<li><a href="{BASE}{u}">{e(n)}</a></li>' if u is not None else f'<li aria-current="page">{e(n)}</li>' for n,u in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{BASE}">Home</a></li>{li}</ol></nav>'

def pg_hero(title, lead, trail, extra='', slot=None, banner=False):
    fig = figure(slot, 'pg-fig') if slot and not banner else ''
    inner = f"""{crumbs(trail)}
  <h1>{e(title)}</h1>
  <p class="lead">{lead}</p>
  <div class="pg-ctas"><a class="btn btn-primary" href="{BASE}book/">Book service</a><a class="btn btn-secondary" href="{TEL}">Call {PHONE}</a></div>
  <ul class="pg-trust"><li>{CHECK}CSLB Lic. #1135124</li><li>{CHECK}5.0 on Yelp</li><li>{CHECK}24/7 emergency service</li><li>{CHECK}Family-owned in Ceres</li></ul>
  {extra}"""
    if fig:
        out = f'<section class="pg-hero band has-img"><div class="wrap"><div class="pg-hero-txt">{inner}</div>{fig}</div></section>'
    else:
        out = f'<section class="pg-hero band"><div class="wrap">{inner}</div></section>'
    if slot and banner and PLACE.get(slot):
        out += f'<section class="pg-banner">{figure(slot, "pg-wide")}</section>'
    return out

ASIDE = f'''<aside class="pg-aside">
  <div class="aside-card">
    <h3>Need service today?</h3>
    <p>Call or text and a real person answers, day or night.</p>
    <a class="aside-phone" href="{TEL}">{PHONE}</a>
    <a class="btn btn-primary" href="{BASE}book/">Book online</a>
  </div>
  <div class="aside-card aside-offer">
    <span>Current special</span>
    <strong>$79<sup>.99</sup></strong>
    <p>Maintenance and thorough inspection</p>
    <a href="{BASE}specials/">See the offer →</a>
  </div>
  <p class="aside-fine">CSLB Lic. #1135124 · Licensed and insured</p>
</aside>'''

def cta_band(text):
    return f'''<section class="cta-band band"><div class="wrap">
  <div><h2>{e(text)}</h2><p>Same-day service across Ceres, Modesto, Turlock and Stanislaus County.</p></div>
  <div class="cta-btns"><a class="btn btn-light" href="{BASE}book/">Book service</a><a class="btn btn-ghost" href="{TEL}">Call {PHONE}</a></div>
</div></section>'''

def faq_list(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in items) + '</div>'

def card(href, ic, title, text):
    return f'<a class="mcard" href="{href}">{icon(ic)}<h3>{e(title)}</h3><p>{e(text)}</p><span class="more">Learn more →</span></a>'

# ------------------------------------------------------------ pages --------
RV = json.loads((DATA / 'reviews.json').read_text())
YR = RV['yelp']
HERO = HERO.replace('<b>5.0</b> on Yelp', f'<b>{YR["rating"]:.1f}</b> on Yelp ({YR["count"]} reviews)')

# home: photo backgrounds on the two dark service cards, photo in "What to expect"
CARD_CSS = ''
for n in (1, 6):
    it = PLACE.get(f'home-services-card-{n}')
    if it:
        CARD_CSS += f'.s-services .s-card:nth-child({n}){{background:linear-gradient(180deg,rgba(29,33,39,.55),rgba(29,33,39,.92)),url("{img_url(it)}") center/cover!important}}\n'
if PLACE.get('home-process'):
    PROCESS = PROCESS.replace('<section class="s-process band">', '<section class="s-process band">' + f'<div class="wrap process-fig">{figure("home-process", "pg-wide short")}</div>', 1)

# Home
page('', 'Home', 'Heating and air conditioning repair, installation and maintenance in Ceres, Modesto and Stanislaus County. Family-owned, CSLB Lic. #1135124.',
     HERO + TRUST + HERO_JS + OFFER + TEAM + SERVICES_GRID + TOOLS + SVC_JS + PLANS + MONEY + AREA + PROCESS + MID_JS + CONTACT + FAQ + CT_JS,
     home=True)

# Services index
page('services/', 'HVAC services', 'AC repair and installation, furnace repair, heat pumps, ductwork, indoor air quality, smart thermostats and commercial HVAC in Ceres and Modesto.',
     pg_hero('Heating and air conditioning services', 'Repair, replacement and maintenance for homes and light commercial buildings, on every major brand.', [('Services', None)], slot='services')
     + SERVICES_GRID + TOOLS + SVC_JS + cta_band('Not sure what you need? Start with a diagnosis.'), active='services/')

# Service detail pages
for s in services:
    rel = ''.join(card(f'{BASE}services/{r}/', SVC[r]['icon'], SVC[r]['name'], SVC[r]['intro'].split('. ')[0] + '.') for r in s['related'] if r in SVC)
    body = pg_hero(s['title'], e(s['intro']), [('Services', 'services/'), (s['name'], None)], slot='svc-' + s['slug']) + f'''
<section class="band pg-body"><div class="wrap pg-grid">
  <div class="pg-main">
    <div class="pg-block"><h2>{e(s['signs_title'])}</h2><ul class="chk">{''.join(f'<li>{CHECK}<span>{e(x)}</span></li>' for x in s['signs'])}</ul></div>
    <div class="pg-block"><h2>{e(s['what_we_do_title'])}</h2><div class="grid2">{''.join(f'<div class="fcard"><h3>{e(w["h"])}</h3><p>{e(w["p"])}</p></div>' for w in s['what_we_do'])}</div></div>
    <div class="pg-block"><h2>How the visit works</h2><ol class="steps">{''.join(f'<li><span>{i+1}</span><p>{e(x)}</p></li>' for i,x in enumerate(s['process']))}</ol></div>
    <div class="pg-block callout"><h2>{e(s['valley_note']['h'])}</h2><p>{e(s['valley_note']['p'])}</p></div>
    <div class="pg-block"><h2>Questions about {e(s['name'].lower())}</h2>{faq_list(s['faqs'])}</div>
  </div>
  {ASIDE}
</div></section>
<section class="band pg-related"><div class="wrap"><h2>Related services</h2><div class="cards3">{rel}</div></div></section>
''' + cta_band(s['cta'])
    page(f'services/{s["slug"]}/', s['name'], s['meta'], body, active='services/')

# Service area index
town_cards = ''.join(f'<a class="tcard" href="{BASE}service-area/{t["slug"]}/">{icon("pin")}<div><h3>{e(t["name"])}{" <small>Home base</small>" if t.get("home_base") else ""}</h3><p>{e(t["county"])}</p></div></a>' for t in towns)
page('service-area/', 'Service area', 'Phoenix Heating & Air serves Ceres, Modesto, Turlock, Salida, Riverbank, Oakdale and communities across Stanislaus and San Joaquin counties.',
     pg_hero('Serving Ceres and the surrounding area', 'Based on Morgan Road in Ceres, with same-day service across most of Stanislaus County.', [('Service area', None)], slot='service-area', banner=True)
     + f'<section class="band"><div class="wrap"><div class="cards-towns">{town_cards}</div></div></section>' + cta_band("Don't see your town? Call and ask."), active='service-area/')

# Town pages
svc_links = ''.join(f'<li><a href="{BASE}services/{s["slug"]}/">{e(s["name"])}</a></li>' for s in services)
for t in towns:
    near = ''.join(f'<a class="tcard" href="{BASE}service-area/{n}/">{icon("pin")}<div><h3>{e(TOWN[n]["name"])}</h3><p>{e(TOWN[n]["county"])}</p></div></a>' for n in t['nearby'] if n in TOWN)
    body = pg_hero(t['title'], e(t['intro']), [('Service area', 'service-area/'), (t['name'], None)], slot='town-' + t['slug'], banner=True) + f'''
<section class="band pg-body"><div class="wrap pg-grid">
  <div class="pg-main">
    <div class="pg-block"><h2>{e(t['local']['h'])}</h2><p class="prose">{e(t['local']['p'])}</p></div>
    <div class="pg-block"><h2>Common calls in {e(t['name'])}</h2><ul class="chk">{''.join(f'<li>{CHECK}<span>{e(x)}</span></li>' for x in t['common_calls'])}</ul></div>
    <div class="pg-block callout"><h2>Rebates and utility rates</h2><p>{e(t['utility_note'])}</p></div>
    <div class="pg-block"><h2>Services in {e(t['name'])}</h2><ul class="links2">{svc_links}</ul></div>
    <div class="pg-block"><h2>{e(t['name'])} questions</h2>{faq_list(t['faq'])}</div>
  </div>
  {ASIDE}
</div></section>
<section class="band pg-related"><div class="wrap"><h2>Nearby communities</h2><div class="cards-towns">{near}</div></div></section>
''' + cta_band(f'Heating or cooling trouble in {t["name"]}? We can help today.')
    page(f'service-area/{t["slug"]}/', f'HVAC in {t["name"]}, CA', t['meta'], body, active='service-area/')

# Maintenance plans
page('maintenance-plans/', 'Maintenance plans', 'HVAC maintenance plans with two tune-ups a year, priority scheduling and repair discounts in Ceres and Modesto.',
     pg_hero('Maintenance plans', 'Two tune-ups a year, priority scheduling during heat waves and discounts on repairs. Month to month, cancel anytime.', [('Maintenance plans', None)], slot='maintenance-plans')
     + PLANS + OFFER + PROCESS + MID_JS + cta_band('Keep your system running all summer.'), active='maintenance-plans/')

# Specials
page('specials/', 'Specials', 'Current Phoenix Heating & Air specials: $79.99 maintenance and thorough inspection, free estimates on new systems and financing.',
     pg_hero('Current specials', 'Mention the offer when you call or book online.', [('Specials', None)], slot='specials') + OFFER + MONEY + cta_band('Book your $79.99 tune-up.'), active='specials/')

# Financing & rebates
page('financing/', 'Financing and rebates', 'Financing options and utility rebates for new heating and cooling systems in the Central Valley.',
     pg_hero('Financing and rebates', 'Monthly payment options on qualifying equipment, and help with PG&amp;E, MID and TID rebates.', [('Financing and rebates', None)], slot='financing')
     + MONEY + f"""<section class="band"><div class="wrap"><h2>Rebate programs by utility</h2><p class="lead">Programs change during the year. We check current offers for your address before you choose equipment.</p>
<div class="cards3 refs">
  <a class="mcard" href="https://www.tid.org/">{icon("building")}<h3>TID customers</h3><p>Turlock Irrigation District serves Turlock, Ceres, Hughson, Denair, Keyes and nearby areas.</p><span class="more">Visit tid.org →</span></a>
  <a class="mcard" href="https://www.mid.org/">{icon("building")}<h3>MID customers</h3><p>Modesto Irrigation District serves Modesto and surrounding areas.</p><span class="more">Visit mid.org →</span></a>
  <a class="mcard" href="https://www.pge.com/">{icon("flame")}<h3>PG&amp;E customers</h3><p>PG&amp;E provides natural gas and, in some areas, electric service.</p><span class="more">Visit pge.com →</span></a>
</div>
<p class="note">Also see the <a href="https://www.energystar.gov/rebate-finder">ENERGY STAR rebate finder</a> and <a href="https://www.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx">verify our license at CSLB</a>.</p>
</div></section>""" + TOOLS + SVC_JS + cta_band('Ask about financing on a new system.'))

# About
page('about/', 'About us', 'Phoenix Heating & Air is a family-owned HVAC contractor in Ceres, CA with 20 years in the trade. CSLB Lic. #1135124.',
     pg_hero('About Phoenix Heating &amp; Air', 'Owner-operated out of Ceres, with 20 years in the trade and a simple promise: rising above the rest to keep you comfortable.', [('About', None)], slot='about')
     + TEAM + PROCESS + AREA + MID_JS + cta_band('Work with a local crew.'), active='about/')

# Reviews (data refreshed daily by src/fetch_reviews.py via the official APIs)
def stars(n):
    n = round(n or 0)
    return '★' * n + '<span class="muted">' + '★' * (5 - n) + '</span>'

def src_card(key, label):
    d = RV[key]
    if d.get('rating'):
        return (f'<div class="rv-card"><span class="rv-src">{label}</span><strong>{d["rating"]:.1f}</strong>'
                f'<div class="rv-stars">{stars(d["rating"])}</div><p class="rv-upd">{d["count"]} reviews · updated {e(d["updated"])}</p>'
                f'<a class="btn btn-secondary" href="{e(d["url"])}">Read all on {label}</a></div>')
    return (f'<div class="rv-card"><span class="rv-src">{label}</span><strong>—</strong><div class="rv-stars"><span class="muted">★★★★★</span></div>'
            f'<p class="rv-upd">Connects when the Google Business Profile is linked.</p><span class="btn btn-secondary is-off">Not connected yet</span></div>')

quotes = [dict(r, src=lab) for k, lab in (('yelp', 'Yelp'), ('google', 'Google')) for r in RV[k].get('reviews', [])]
quote_html = ''.join(
    f'<figure class="rv-q"><div class="rv-stars">{stars(q["rating"])}</div><blockquote>{e(q["text"])}</blockquote>'
    f'<figcaption>{e(q["author"])} · {e(q["date"])} · <a href="{e(q["url"])}">via {q["src"]}</a></figcaption></figure>' for q in quotes)
quote_block = (f'<div class="rv-quotes">{quote_html}</div>' if quotes else
    '<p class="note rv-none">Review excerpts appear here automatically once the Yelp and Google API keys are added. Ratings above come from the public listings.</p>')
page('reviews/', 'Reviews', f'Phoenix Heating & Air is rated {YR["rating"]:.1f} on Yelp. Read reviews and share your experience.',
     pg_hero('Customer reviews', f'Rated {YR["rating"]:.1f} on Yelp from {YR["count"]} reviews. Ratings update from the public listings.', [('Reviews', None)], slot='reviews')
     + f'<section class="band"><div class="wrap"><div class="rv-grid">{src_card("yelp", "Yelp")}{src_card("google", "Google")}'
     + f'<div class="rv-card rv-ask"><h3>Had a great visit?</h3><p>Reviews help neighbors find a contractor they can trust. It takes about a minute.</p>'
     + f'<a class="btn btn-primary" href="{e(YR["url"])}">Leave a review on Yelp</a></div></div>{quote_block}</div></section>'
     + cta_band('Join our five-star customers.'))

# FAQ
page('faq/', 'FAQ', 'Answers to common questions about HVAC service, financing, scheduling and licensing at Phoenix Heating & Air.',
     pg_hero('Frequently asked questions', 'Straight answers about service, pricing, scheduling and licensing.', [('FAQ', None)]) + FAQ)

# Contact
CONTACT = CONTACT.replace('<section id="contact" class="s-contact band">', '<section id="contact" class="s-contact band">' + (f'<div class="wrap contact-fig">{figure("contact", "pg-wide short")}</div>' if PLACE.get('contact') else ''), 1)
page('contact/', 'Contact', 'Contact Phoenix Heating & Air in Ceres, CA. Call (209) 606-2800, 24/7 emergency service.',
     CONTACT + CT_JS + f'''<section class="band map-band"><div class="wrap map-grid">
  <div><h2>Visit or send mail</h2><p class="lead">2818 Morgan Rd, Ceres, CA 95307</p><p class="note">Service calls are by appointment. Emergency line open 24/7.</p></div>
  <a class="map-card" href="https://maps.google.com/?q=2818+Morgan+Rd+Ceres+CA+95307">{icon("pin")}<div><h3>Get directions</h3><p>Opens in Google Maps</p></div></a>
</div></section>''', active='contact/')

# Book
book_hero = HERO.replace('<h1>Heating and air conditioning in Ceres, Modesto and Stanislaus County</h1>', '<h1>Book heating or air conditioning service</h1>')
if PLACE.get('book'):
    book_hero = book_hero.replace('<div class="s-hero-card" id="book">', '<div class="book-col">' + figure('book', 'book-fig') + '<div class="s-hero-card" id="book">', 1).replace('</form>\n      </div>\n    </div>', '</form>\n      </div>\n    </div></div>', 1)
page('book/', 'Book service', 'Book HVAC service online with Phoenix Heating & Air. Pick a day and arrival window and we confirm by text.',
     book_hero + HERO_JS + TRUST, home=False)

# Privacy
page('privacy/', 'Privacy policy', 'How Phoenix Heating & Air handles information submitted through this website.',
     pg_hero('Privacy policy', 'Template for the live site. To be reviewed by the business before launch.', [('Privacy', None)]) + '''<section class="band"><div class="wrap prose-wrap">
<h2>Information we collect</h2><p>When you request service or an estimate, we collect the details you enter, such as your name, phone number, address or ZIP code and a description of the problem.</p>
<h2>How we use it</h2><p>We use this information only to schedule and complete your service, send appointment updates you ask for, and follow up about your visit. We do not sell your information.</p>
<h2>Text messages</h2><p>If you opt in, we send appointment confirmations and reminders by text. Reply STOP at any time to opt out.</p>
<h2>Contact</h2><p>Questions about this policy: (209) 606-2800 or Info.phoenixheatingair@gmail.com.</p>
</div></section>''')


# Photo credits
if PLACE:
    rows = ''.join(f'<li><a href="{e(it.get("page_url",""))}">{e(it.get("alt") or it["slot"])}</a><span>{e(it.get("credit") or "")} · {e(it.get("license") or "")}</span></li>' for it in PLACE.values())
    page('credits/', 'Photo credits', 'Credits and licenses for photos used on this site.',
         pg_hero('Photo credits', 'Stock and reference photos used under their licenses. The service van photo is the business\'s own.', [('Photo credits', None)])
         + f'<section class="band"><div class="wrap"><ul class="credits">{rows}</ul></div></section>')

# 404
page('404.html', 'Page not found', 'Page not found.',
     pg_hero('Page not found', 'That page moved or never existed. Try one of these instead, or call us.', [('Not found', None)])
     + f'<section class="band"><div class="wrap"><ul class="links2"><li><a href="{BASE}services/">Services</a></li><li><a href="{BASE}book/">Book service</a></li><li><a href="{BASE}service-area/">Service area</a></li><li><a href="{BASE}contact/">Contact</a></li></ul></div></section>')

# ------------------------------------------------------------ assets -------
(OUT / 'assets' / 'css').mkdir(parents=True, exist_ok=True)
(OUT / 'assets' / 'js').mkdir(parents=True, exist_ok=True)
css = '\n'.join(css_all) + '\n' + (ROOT / 'src' / 'pages.css').read_text() + '\n' + CARD_CSS
(OUT / 'assets' / 'css' / 'site.css').write_text(css)
shutil.copy(ROOT / 'src' / 'site.js', OUT / 'assets' / 'js' / 'site.js')
(IMG / 'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#c4321e"/><path d="M16 5c1.2 4 6 7 6 13a6 6 0 0 1-12 0c0-3.1 1.6-5.3 3.4-7 .2 2.6 1.1 4.2 2.6 5-.9-4-.6-7.5 0-11z" fill="#fff"/></svg>')
(OUT / '.nojekyll').write_text('')
(OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
urls = ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p in PAGES if not p.endswith('.html'))
(OUT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
print(f'Built {len(PAGES)} pages into {OUT}')
