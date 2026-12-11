"""Everything computed from data/world-cities.csv: facts, the browser's columnar data, and the treemap SVG. Imported by cities.views."""
import collections, csv, math, random, re, unicodedata
from pathlib import Path
from django.conf import settings
from . import palette as P
from .continents import CONTINENT_OF, ORDER

BASE = settings.SITE_ORIGIN
ROOT = Path(settings.BASE_DIR)
rows = list(csv.DictReader(open(ROOT / "data/world-cities.csv", encoding="utf-8")))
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


# ---------- page contexts ----------
def _q(s): return s.replace(" ", "%20")
def _plural(n, one, many): return one if n == 1 else many

def home_context():
    chips = [dict(name=c, slug=slug(c), n=fmt(by_cont[c]), q=_q(c)) for c in ORDER]
    top_cont_n = by_cont.most_common(1)[0][1]
    glyph_browse = "".join(f'<circle cx="{6+i*14}" cy="9" r="{2+3*math.sqrt(by_cont[c]/top_cont_n):.1f}" fill="{P.LIGHT[c]}"/>' for i, c in enumerate(ORDER))
    cum = 0; bars = []
    for c in ORDER:
        bars.append(f'<rect x="{cum/N*100:.1f}" y="0" width="{by_cont[c]/N*100:.1f}" height="10" fill="{P.LIGHT[c]}"/>'); cum += by_cont[c]
    glyph_atlas = "".join(bars)
    glyph_names = "".join(f'<rect x="0" y="{i*7}" width="{n/top_names[0][1]*100:.1f}" height="5" fill="{P.SIGNAL}" fill-opacity="{1-i*.18:.2f}"/>' for i, (_, n) in enumerate(top_names[:5]))
    tn, tnn = top_names[0]; tc = len(name_ctry[tn])
    return dict(facts=FACTS, N=fmt(N), n_countries=n_countries, n_regions=fmt(n_regions), chips=chips,
        glyph_browse=glyph_browse, glyph_atlas=glyph_atlas, glyph_names=glyph_names,
        top_country=short(top_country), top_country_n=fmt(top_count), top_name=tn, top_name_n=tnn,
        top_name_countries=f"{tc} {_plural(tc, 'country', 'countries')}",
        svg_wide=hero_svg(940, 470, "wide"), svg_tall=hero_svg(343, 330, "tall"),
        ld=dict(name="Major cities of the world", n=fmt(N)))

def atlas_context():
    out = []
    for c in ORDER:
        cs = sorted((k for k in by_country if CONTINENT_OF[k] == c), key=lambda k: (-by_country[k], k)); mx = by_country[cs[0]]
        out.append(dict(name=c, slug=slug(c), n_countries=len(cs), n=fmt(by_cont[c]), pct=f"{by_cont[c]/N*100:.1f}",
            rows=[dict(name=k, q=_q(k), n=fmt(by_country[k]), w=f"{max(by_country[k]/mx*100, 1.2):.1f}", reg=len(regions_of[k] - {""})) for k in cs]))
    return dict(conts=out, N=n_countries)

def names_context():
    mx = top_names[0][1]; rows_ = []
    for nme, n in top_names:
        cc = name_ctry[nme]; co = CONTINENT_OF[cc.most_common(1)[0][0]]
        rows_.append(dict(name=nme, q=_q(nme), n=n, w=f"{n/mx*100:.1f}", cslug=slug(co),
            abbr=co.replace("North ", "N. ").replace("South ", "S. "), ncountries=f"{len(cc)} {_plural(len(cc), 'country', 'countries')}"))
    return dict(rows=rows_, n_top=len(top_names), shared=fmt(N - len(names)), top_name=top_names[0][0], top_n=top_names[0][1])

def about_context():
    dmin = min(P.de(a, b) for a in P.LIGHT.values() for b in P.LIGHT.values() if a != b)
    return dict(N=fmt(N), no_region=FACTS["no_region"], dmin=f"{dmin:.0f}")

def og_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="{P.NIGHT}"/>'
        f'<style>text{{font-family:system-ui,sans-serif;paint-order:stroke;stroke:{P.NIGHT};stroke-width:3px}}.cl{{font-size:12px;font-weight:700;letter-spacing:.06em}}.tl,.tn{{font-size:12px;font-weight:600}}</style>'
        f'<g transform="translate(130,152)">' + hero_svg(940, 470, "wide").split(">", 1)[1].rsplit("</svg>", 1)[0] +
        f'</g><text x="40" y="92" font-family="Georgia,serif" font-size="52" fill="{P.SIGNAL}">{fmt(N)} cities. {n_countries} countries. Drawn from the list.</text>'
        f'<text x="40" y="128" font-family="Georgia,serif" font-size="22" fill="#9aa3c0">world-cities.shadw.app · data: GeoNames CC BY 4.0</text></svg>')

def tokens_css():
    def mix(h, bg, a):
        f = lambda i: round(int(h[1+2*i:3+2*i], 16) * a + int(bg[1+2*i:3+2*i], 16) * (1 - a)); return "#%02x%02x%02x" % (f(0), f(1), f(2))
    tok = ":root{" + f"--night:{P.NIGHT};--night2:#141a33;--paper:{P.PAPER};--signal:{P.SIGNAL};" + "}\n"
    for c in ORDER:
        tok += f".c-{slug(c)}{{--hue:{P.LIGHT[c]};--ink:{P.INK[c]};--wash:{mix(P.INK[c], P.PAPER, .09)};}}\n"
    return tok

def favicon_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="{P.NIGHT}"/><g fill="{P.LIGHT["Asia"]}"><circle cx="8" cy="9" r="1.8"/><circle cx="15" cy="8" r="1.8"/></g><g fill="{P.LIGHT["Europe"]}"><circle cx="12" cy="14" r="1.8"/></g><circle cx="17" cy="16" r="1.4" fill="{P.LIGHT["North America"]}"/><circle cx="7" cy="17" r="1.4" fill="{P.LIGHT["Africa"]}"/></svg>')
