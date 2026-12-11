#!/usr/bin/env python3
"""Generates site/ from data/world-cities.csv. Run: python3 _src/build.py   (the host runs no build; site/ is committed)."""
import csv, json, math, os, re, shutil, sys, unicodedata, collections, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from continents import CONTINENT_OF, ORDER
import palette as P

SITE = os.path.join(ROOT, "site"); BASE = "https://world-cities.shadw.app"
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/world-cities.csv"), encoding="utf-8")))
N = len(rows)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
fold = lambda s: unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower() or s.lower()
fmt = lambda n: f"{n:,}"
esc = lambda s: (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))
short = lambda c: {"Russian Federation": "Russia", "Viet Nam": "Vietnam", "Iran, Islamic Republic of": "Iran", "Korea, Republic of": "South Korea",
    "Korea, Democratic People's Republic of": "North Korea", "Tanzania, United Republic of": "Tanzania", "Venezuela, Bolivarian Republic of": "Venezuela",
    "Bolivia, Plurinational State of": "Bolivia", "Congo, The Democratic Republic of the": "DR Congo", "Syrian Arab Republic": "Syria",
    "Taiwan, Province of China": "Taiwan", "United States": "United States", "United Kingdom": "UK", "United Arab Emirates": "UAE",
    "Lao People's Democratic Republic": "Laos", "Moldova, Republic of": "Moldova", "Micronesia, Federated States of": "Micronesia",
    "Holy See (Vatican City State)": "Vatican", "Palestine, State of": "Palestine"}.get(c, c.split(",")[0])

# ---------- computed facts (every printed figure comes from here) ----------
by_country = collections.Counter(r["country"] for r in rows)
by_cont = collections.Counter(CONTINENT_OF[r["country"]] for r in rows)
regions_of = collections.defaultdict(set)
for r in rows: regions_of[r["country"]].add(r["subcountry"])
names = collections.Counter(r["name"] for r in rows)
name_ctry = collections.defaultdict(collections.Counter)
for r in rows: name_ctry[r["name"]][r["country"]] += 1
top_names = names.most_common(40)
n_countries = len(by_country); n_regions = len({(r["country"], r["subcountry"]) for r in rows if r["subcountry"]})
top_country, top_count = by_country.most_common(1)[0]
FACTS = dict(cities=N, countries=n_countries, continents=len(by_cont), regions=n_regions,
             top_country=top_country, top_country_n=top_count, top_name=top_names[0][0], top_name_n=top_names[0][1],
             top_name_countries=len(name_ctry[top_names[0][0]]), no_region=sum(1 for r in rows if not r["subcountry"]))

# ---------- data for the browser ----------
cn = sorted(by_country, key=lambda c: fold(c)); cidx = {c: i for i, c in enumerate(cn)}
reg_list = []; reg_idx = {}
for r in rows:
    k = (r["country"], r["subcountry"])
    if k not in reg_idx: reg_idx[k] = len(reg_list); reg_list.append(k)
reg_list_sorted = sorted(range(len(reg_list)), key=lambda i: (fold(reg_list[i][0]), fold(reg_list[i][1])))
remap = {old: new for new, old in enumerate(reg_list_sorted)}
regs = [reg_list[i] for i in reg_list_sorted]
srt = sorted(rows, key=lambda r: (fold(r["name"]), r["geonameid"]))
data = {"continents": ORDER, "countries": [[c, ORDER.index(CONTINENT_OF[c])] for c in cn],
        "regions": [[cidx[c], s] for c, s in regs],
        "n": [r["name"] for r in srt], "r": [remap[reg_idx[(r["country"], r["subcountry"])]] for r in srt],
        "id": [int(r["geonameid"]) for r in srt]}
os.makedirs(os.path.join(SITE, "data"), exist_ok=True); os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
json.dump(data, open(os.path.join(SITE, "data/cities.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
shutil.copy(os.path.join(ROOT, "data/world-cities.csv"), os.path.join(SITE, "data/world-cities.csv"))

# ---------- treemap ----------
def squarify(items, x, y, w, h):
    out = []; items = [(k, v) for k, v in items if v > 0]; tot = sum(v for _, v in items)
    if not items: return out
    sc = w * h / tot; items = [(k, v * sc) for k, v in items]
    def worst(row, side):
        s = sum(a for _, a in row); return max(max(side * side * a / (s * s), s * s / (side * side * a)) for _, a in row)
    while items:
        side = min(w, h); row = [items[0]]; i = 1
        while i < len(items) and worst(row + [items[i]], side) <= worst(row, side): row.append(items[i]); i += 1
        items = items[i:]; s = sum(a for _, a in row)
        if w >= h:
            cw = s / h; yy = y
            for k, a in row: out.append((k, x, yy, cw, a / cw)); yy += a / cw
            x += cw; w -= cw
        else:
            rh = s / w; xx = x
            for k, a in row: out.append((k, xx, y, a / rh, rh)); xx += a / rh
            y += rh; h -= rh
    return out

CSLUG = {c: slug(c) for c in ORDER}
def hero_svg(W, H, variant, band=17, gap=3):
    parts = [f'<svg class="tm tm-{variant}" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="group" aria-label="Treemap: each tile is a country, sized by its number of cities, coloured by continent. One light is 40 cities.">']
    cont_items = [(c, by_cont[c]) for c in ORDER]
    rnd = random.Random(7)
    for c, cx, cy, cw, ch in squarify(cont_items, 0, 0, W, H):
        hue = P.LIGHT[c]
        x0, y0, w0, h0 = cx + gap / 2, cy + gap / 2, cw - gap, ch - gap
        parts.append(f'<g class="cont c-{CSLUG[c]}"><rect x="{x0:.1f}" y="{y0:.1f}" width="{w0:.1f}" height="{h0:.1f}" fill="{hue}" fill-opacity=".07" stroke="{hue}" stroke-opacity=".55"/>')
        full = f"{c.upper()} · {fmt(by_cont[c])}"; lab = full if w0 - 12 >= 7.4 * len(full) else c.upper()
        has_band = h0 > 50 and w0 - 12 >= 7.4 * len(lab)
        by = 17 if has_band else 0
        if has_band: parts.append(f'<text x="{x0+6:.1f}" y="{y0+12.5:.1f}" class="cl" fill="{hue}">{lab}</text>')
        ctry = [(k, by_country[k]) for k in sorted((k for k in by_country if CONTINENT_OF[k] == c), key=lambda k: -by_country[k])]
        for k, tx, ty, tw, th in squarify(ctry, x0 + 2, y0 + by + 2, w0 - 4, h0 - by - 4):
            ax, ay, aw, ah = tx + .75, ty + .75, tw - 1.5, th - 1.5
            if aw < 1 or ah < 1: continue
            n = by_country[k]; dots = round(n / 40)
            g = [f'<rect x="{ax:.1f}" y="{ay:.1f}" width="{aw:.1f}" height="{ah:.1f}" fill="{hue}" fill-opacity=".12" stroke="{hue}" stroke-opacity=".7" stroke-width=".6" class="tile"/>']
            dg = []
            if dots:
                cols = max(1, round(math.sqrt(dots * aw / ah))); rws = math.ceil(dots / cols)
                dx, dy = aw / cols, ah / rws; made = 0
                for r_ in range(rws):
                    for c_ in range(cols):
                        if made >= dots: break
                        px = ax + dx * (c_ + .5) + (rnd.random() - .5) * dx * .5; py = ay + dy * (r_ + .5) + (rnd.random() - .5) * dy * .5
                        dg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.5" fill="{hue}"/>'); made += 1
            if dg: g.append('<g aria-hidden="true">' + "".join(dg) + "</g>")
            label = short(k); est = 6.8 * len(label) + 10
            if aw >= est and ah >= 26:
                g.append(f'<text x="{ax+5:.1f}" y="{ay+14:.1f}" class="tl" fill="{P.SIGNAL}">{esc(label)}</text>')
                if ah >= 42 and aw >= 60: g.append(f'<text x="{ax+5:.1f}" y="{ay+28:.1f}" class="tn" fill="{hue}">{fmt(n)}</text>')
            inner = "".join(g)
            tgt = f'browse#country={esc(k).replace(" ", "%20")}'
            if variant == "tall" and min(aw, ah) < 50:
                parts.append(f'<g class="ct">{inner}</g>')
            else:
                ti = ' tabindex="-1"' if min(aw, ah) < 50 else ""
                parts.append(f'<a href="{tgt}"{ti} class="ct" aria-label="{esc(k)}, {fmt(n)} cities, {c}"><title>{esc(k)} · {fmt(n)} cities</title>{inner}</a>')
        parts.append("</g>")
    parts.append("</svg>")
    return "".join(parts)

# ---------- shared page pieces ----------
NAV = [("", "Home"), ("browse", "Browse"), ("atlas", "Atlas"), ("names", "Names"), ("about", "About")]
def head(title, desc, path, dark=False, extra=""):
    url = f"{BASE}/{path}"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="theme-color" content="{P.NIGHT}">
<link rel="canonical" href="{url}"><link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/assets/og.png">
<link rel="stylesheet" href="assets/style.css">{extra}</head>'''
def header(cur):
    AC = ' aria-current="page"'
    items = "".join(f'<a href="{p or "./"}"{AC if p == cur else ""}>{t}</a>' for p, t in NAV)
    return f'<a class="skip" href="#main">Skip to content</a><header class="top"><a class="brand" href="./"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="none" stroke="currentColor" stroke-width="1.5"/><g fill="currentColor"><circle cx="8" cy="9" r="1.6"/><circle cx="15" cy="8" r="1.6"/><circle cx="12" cy="14" r="1.6"/><circle cx="17" cy="15" r="1.2"/><circle cx="7" cy="16" r="1.2"/></g></svg><span>World Cities</span></a><nav aria-label="Main">{items}</nav></header>'
FOOT = f'<footer class="foot"><p>{fmt(N)} cities from <a href="https://www.geonames.org/">GeoNames</a> (CC BY 4.0), country names from pycountry. Not endorsed by GeoNames.</p><p><a href="about">Data &amp; licence</a> · <a href="https://github.com/SolutionsAsService/world-cities">Source on GitHub</a></p></footer>'
def page(path, title, desc, cur, body, cls="", extra="", scripts=""):
    open(os.path.join(SITE, path + ".html" if path else "index.html"), "w", encoding="utf-8").write(
        head(title, desc, path, extra=extra) + f'<body class="{cls}">' + header(cur) + f'<main id="main">{body}</main>' + FOOT + scripts + "</body></html>")

# ---------- splash ----------
chips = "".join(f'<a class="chip c-{CSLUG[c]}" href="browse#continent={esc(c).replace(" ", "%20")}"><i></i><b>{c}</b><span>{fmt(by_cont[c])}</span></a>' for c in ORDER)
share = "".join(f'<rect x="{x:.1f}" y="0" width="{w:.1f}" height="10" fill="{P.LIGHT[c]}"/>' for c, x, w in
                ((c, sum(by_cont[o] for o in ORDER[:i]) / N * 100, by_cont[c] / N * 100) for i, c in enumerate(ORDER)))
nm = "".join(f'<rect x="0" y="{i*7}" width="{n/top_names[0][1]*100:.1f}" height="5" fill="{P.SIGNAL}" fill-opacity="{1-i*.18:.2f}"/>' for i, (_, n) in enumerate(top_names[:5]))
dotsg = "".join(f'<circle cx="{6+i*14}" cy="9" r="{2+3*math.sqrt(by_cont[c]/by_cont.most_common(1)[0][1]):.1f}" fill="{P.LIGHT[c]}"/>' for i, c in enumerate(ORDER))
topics = f'''<nav class="topics" aria-label="Sections">
<a href="browse" class="tp"><svg viewBox="0 0 84 18" aria-hidden="true">{dotsg}</svg><b>Browse</b><strong>{fmt(N)}</strong><span>cities. Search, filter, export.</span></a>
<a href="atlas" class="tp"><svg viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">{share}</svg><b>Atlas</b><strong>{n_countries}</strong><span>countries, {fmt(n_regions)} regions. {esc(short(top_country))} leads with {fmt(top_count)}.</span></a>
<a href="names" class="tp"><svg viewBox="0 0 100 34" preserveAspectRatio="none" aria-hidden="true">{nm}</svg><b>Names</b><strong>×{top_names[0][1]}</strong><span>“{esc(top_names[0][0])}” is the most shared name: {top_names[0][1]} cities, {len(name_ctry[top_names[0][0]])} {"country" if len(name_ctry[top_names[0][0]])==1 else "countries"}.</span></a>
<a href="about" class="tp"><svg viewBox="0 0 100 10" aria-hidden="true"><rect y="1" width="100" height="1.5" fill="{P.SIGNAL}"/><rect y="4.2" width="76" height="1.5" fill="{P.SIGNAL}" fill-opacity=".7"/><rect y="7.4" width="52" height="1.5" fill="{P.SIGNAL}" fill-opacity=".45"/></svg><b>About</b><strong>CC BY</strong><span>4 columns from GeoNames, rebuilt monthly.</span></a></nav>'''
wide = hero_svg(940, 470, "wide"); tall = hero_svg(343, 330, "tall")
home = f'''<section class="hero"><div class="wrap"><h1><span>{fmt(N)} cities.</span> <span>{n_countries} countries.</span> <span class="lit">Drawn from the list.</span></h1>
<div class="stage"><div class="fig"><div class="chips">{chips}</div>{wide}{tall}<p class="key"><i></i> One light = 40 listed cities. Area = listed cities, not population. Select a country to browse it. <a href="atlas">Every country’s count: Atlas</a>.</p></div>{topics}</div></div></section>'''
ld = json.dumps({"@context": "https://schema.org", "@type": "Dataset", "name": "Major cities of the world", "description": f"{fmt(N)} cities with country and first-level region, from GeoNames.",
   "license": "https://creativecommons.org/licenses/by/4.0/", "url": BASE, "isBasedOn": "https://www.geonames.org/", "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE}/data/world-cities.csv"}})
page("", f"World Cities: {fmt(N)} cities, {n_countries} countries, drawn from the list", f"Browse {fmt(N)} cities of the world by country, region and name. Data from GeoNames.", "", home, "home", extra=f'<script type="application/ld+json">{ld}</script>')

# ---------- atlas ----------
sec = []
for c in ORDER:
    cs = sorted((k for k in by_country if CONTINENT_OF[k] == c), key=lambda k: (-by_country[k], k)); mx = by_country[cs[0]]
    lines = "".join(f'<li><a href="browse#country={esc(k).replace(" ", "%20")}"><span class="nm">{esc(k)}</span><span class="bar"><i style="width:{max(by_country[k]/mx*100,1.2):.1f}%"></i></span><span class="num">{fmt(by_country[k])}</span><span class="rg">{len(regions_of[k] - {""}) } reg.</span></a></li>' for k in cs)
    sec.append(f'<section class="band c-{CSLUG[c]}" id="{CSLUG[c]}"><div class="wrap"><h2><i></i>{c} <small>{len(cs)} countries · {fmt(by_cont[c])} cities · {by_cont[c]/N*100:.1f}%</small></h2><ol class="atl">{lines}</ol></div></section>')
page("atlas", "Atlas · World Cities", f"All {n_countries} countries by number of cities, grouped by continent.", "atlas",
     f'<section class="pagehead"><div class="wrap"><h1>Atlas</h1><p>{n_countries} countries and territories, ranked within six continents by the cities this dataset lists. Bars compare inside a continent, not across. “reg.” counts first-level regions that have at least one city.</p><p class="jump">' + "".join(f'<a class="chip c-{CSLUG[c]}" href="#{CSLUG[c]}"><i></i><b>{c}</b></a>' for c in ORDER) + '</p></div></section>' + "".join(sec), "atlasp")

# ---------- names ----------
mx = top_names[0][1]; li = []
for nme, n in top_names:
    cc = name_ctry[nme]; main = cc.most_common(1)[0][0]; co = CONTINENT_OF[main]
    li.append(f'<li class="c-{CSLUG[co]}"><a href="browse#q={esc(nme).replace(" ", "%20")}"><span class="nm">{esc(nme)}</span><span class="bar"><i style="width:{n/mx*100:.1f}%"></i></span><span class="num">×{n}</span><span class="rg" title="{len(cc)} {"country" if len(cc)==1 else "countries"}">{co.replace("North ","N. ").replace("South ","S. ")}</span></a></li>')
page("names", "Names · World Cities", f"The most repeated city names: “{top_names[0][0]}” appears {top_names[0][1]} times.", "names",
 f'''<section class="pagehead dark"><div class="wrap"><h1>Names</h1><p>A name is not an identity: {fmt(N-len(names))} rows share a name with another city. Use <code>geonameid</code> to tell them apart.</p>
<form class="nmq" onsubmit="return false"><label for="q">Look up a name</label><input id="q" type="search" autocomplete="off" placeholder="e.g. Springfield" enterkeyhint="search"><p id="out" aria-live="polite"></p><ul id="hits"></ul></form></div></section>
<section class="band names"><div class="wrap"><h2>The {len(top_names)} most shared names <small>bar colour: continent of the name’s most common country</small></h2><ol class="atl">{"".join(li)}</ol></div></section>''',
 "namesp", scripts='<script src="assets/common.js"></script><script src="assets/names.js"></script>')

# ---------- browse ----------
page("browse", "Browse · World Cities", f"Search and filter {fmt(N)} cities by name, continent, country and region. Export what you find.", "browse",
'''<section class="pagehead"><div class="wrap"><h1>Browse</h1>
<form class="ctl" onsubmit="return false" role="search"><div class="f f-q"><label for="q">City name</label><input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="Try Zürich, 東京, Santa…"></div>
<div class="f f-c"><label for="country">Country</label><select id="country"><option value="">All countries</option></select></div>
<div class="f"><label for="region">Region (choose a country first)</label><select id="region" disabled><option value="">All regions</option></select></div>
<div class="f"><label for="sort">Sort</label><select id="sort"><option value="name">City name</option><option value="country">Country</option><option value="region">Region</option><option value="id">GeoNames id</option></select></div></form>
<div class="chips" id="chips" role="group" aria-label="Continents"></div>
<p class="sum" id="sum" aria-live="polite">Loading cities…</p></div></section>
<section class="results"><div class="wrap"><ol class="rows" id="rows"></ol>
<div class="more"><button id="more" type="button" hidden>Show 100 more</button><button id="csv" type="button" class="ghost" hidden>Download these as CSV</button><button id="reset" type="button" class="ghost" hidden>Clear filters</button></div>
<noscript><p>The browser needs JavaScript. The full list is <a href="data/world-cities.csv">world-cities.csv</a>.</p></noscript></div></section>''',
"browsep", scripts='<script src="assets/common.js"></script><script src="assets/browse.js"></script>')

# ---------- about ----------
page("about", "About the data · World Cities", "Where the cities come from, what each column means, the licence, and how this site is built.", "about",
f'''<section class="pagehead"><div class="wrap"><h1>About the data</h1></div></section>
<section class="prose"><div class="wrap">
<h2>What is in it</h2><p>{fmt(N)} rows, one per city, from GeoNames <code>cities15000</code>: places with more than 15,000 inhabitants, plus capitals and seats of government, which can be smaller. {FACTS["no_region"]} rows have no first-level region (for example Singapore).</p>
<table class="cols"><thead><tr><th>Column</th><th>Meaning</th></tr></thead><tbody><tr><td><code>name</code></td><td>GeoNames name, UTF-8, may contain accents and non-Latin letters</td></tr><tr><td><code>country</code></td><td>ISO 3166-1 official short name (Kosovo added by the script)</td></tr><tr><td><code>subcountry</code></td><td>First-level region in ASCII; empty when GeoNames has none</td></tr><tr><td><code>geonameid</code></td><td>GeoNames id, the primary key. Names repeat; ids do not</td></tr></tbody></table>
<h2>Download</h2><p><a class="btn" href="data/world-cities.csv" download>world-cities.csv</a> <a class="btn ghost" href="data/cities.json" download>cities.json (columnar, what the browser loads)</a></p>
<h2>Licence and credit</h2><p>Cities: <a href="https://www.geonames.org/">GeoNames</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Country names: <a href="https://github.com/pycountry/pycountry">pycountry</a> (LGPL-2.1, from Debian iso-codes). Not endorsed by or affiliated with either. See <a href="https://github.com/SolutionsAsService/world-cities/blob/main/ATTRIBUTION.txt">ATTRIBUTION.txt</a>.</p>
<h2>About this site</h2><p>The continent of each country is an editorial choice, a hand-kept table in <code>_src/continents.py</code>, not part of the GeoNames data; the build stops if a country is missing from it. Every figure on this site is computed from the CSV when <code>python3 _src/build.py</code> runs, and <code>python3 _src/check.py</code> recomputes them from the CSV and compares.</p>
<p>Colours: the six continent hues are the lamps you see from orbit on the night side: high-pressure sodium (Asia), mercury-blue LED (Europe), low-pressure orange (Africa), metal halide (North America), magenta fluorescent (South America), cool white (Oceania). Each pair differs by CIE76 ΔE ≥ {min(P.de(a,b) for a in P.LIGHT.values() for b in P.LIGHT.values() if a!=b):.0f}; the dark-on-paper twins pass 4.5:1.</p>
<p>The site is plain static files served by Shadw and Vercel with no build step on the host.</p></div></section>''', "aboutp")
page("404", "Not found · World Cities", "Page not found.", "", '<section class="pagehead"><div class="wrap"><h1>No such place</h1><p><a href="./">Back to the splash</a> or <a href="browse">browse the cities</a>.</p></div></section>')

# ---------- css tokens, og ----------
def mix(h, bg, a):
    f = lambda i: round(int(h[1+2*i:3+2*i], 16) * a + int(bg[1+2*i:3+2*i], 16) * (1 - a)); return "#%02x%02x%02x" % (f(0), f(1), f(2))
tok = ":root{" + f"--night:{P.NIGHT};--night2:#141a33;--paper:{P.PAPER};--signal:{P.SIGNAL};" + "}\n"
for c in ORDER:
    tok += f".c-{CSLUG[c]}{{--hue:{P.LIGHT[c]};--ink:{P.INK[c]};--wash:{mix(P.INK[c], P.PAPER, .09)};}}\n"
open(os.path.join(SITE, "assets/tokens.css"), "w").write(tok)
json.dump(FACTS, open(os.path.join(HERE, "facts.json"), "w"), indent=1)
open(os.path.join(SITE, "assets/favicon.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="{P.NIGHT}"/><g fill="{P.LIGHT["Asia"]}"><circle cx="8" cy="9" r="1.8"/><circle cx="15" cy="8" r="1.8"/></g><g fill="{P.LIGHT["Europe"]}"><circle cx="12" cy="14" r="1.8"/></g><circle cx="17" cy="16" r="1.4" fill="{P.LIGHT["North America"]}"/><circle cx="7" cy="17" r="1.4" fill="{P.LIGHT["Africa"]}"/></svg>')
og = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="{P.NIGHT}"/><style>text{{font-family:system-ui,sans-serif;paint-order:stroke;stroke:{P.NIGHT};stroke-width:3px}}.cl{{font-size:12px;font-weight:700;letter-spacing:.06em}}.tl,.tn{{font-size:12px;font-weight:600}}</style><g transform="translate(130,152)">' + hero_svg(940, 470, "wide").split(">", 1)[1].rsplit("</svg>", 1)[0] + f'</g><text x="40" y="92" font-family="Georgia,serif" font-size="52" fill="{P.SIGNAL}">{fmt(N)} cities. {n_countries} countries. Drawn from the list.</text><text x="40" y="128" font-family="Georgia,serif" font-size="22" fill="#9aa3c0">world-cities.shadw.app · data: GeoNames CC BY 4.0</text></svg>'
open(os.path.join(HERE, "og.svg"), "w").write(og)
print("built", FACTS)
