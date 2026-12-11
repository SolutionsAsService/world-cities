#!/usr/bin/env python3
"""Checks that the site is Shadw/Vercel-configured, every printed figure matches the CSV, and the palette holds. Exit 1 on any failure."""
import csv, json, os, re, sys, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import cities.palette as P
from cities.continents import CONTINENT_OF
bad = []
def need(ok, msg):
    if not ok: bad.append(msg)
J = lambda p: json.load(open(os.path.join(ROOT, p)))
R = J("vercel.json")
need(R == {"framework": None, "installCommand": "", "buildCommand": "", "outputDirectory": "site", "cleanUrls": True, "fluid": True}, "root vercel.json")
I = J("site/vercel.json"); need(I.get("outputDirectory") == "." and I.get("framework") is None and I.get("fluid") is True and I.get("cleanUrls") is True and I.get("installCommand") == "" and I.get("buildCommand") == "", "site/vercel.json")
F = J("fluid.json"); need(F == {"project": "world-cities", "static_dir": "site", "routes": [{"pattern": "/", "target": "static"}]}, "fluid.json must be exactly project/static_dir/routes[{pattern:'/',target:'static'}]")
need('url=site/' in open(os.path.join(ROOT, "index.html")).read(), "root index.html redirect")
vi = [l.strip() for l in open(os.path.join(ROOT, ".vercelignore")) if l.strip()]
need("/_src/" in vi and all(l.startswith("/") for l in vi), ".vercelignore entries must be root-anchored")
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/world-cities.csv"), encoding="utf-8")))
N = len(rows); cs = collections.Counter(r["country"] for r in rows); nm = collections.Counter(r["name"] for r in rows)
bc = collections.Counter(CONTINENT_OF[r["country"]] for r in rows)
reg = len({(r["country"], r["subcountry"]) for r in rows if r["subcountry"]})
fm = lambda n: f"{n:,}"
home = open(os.path.join(ROOT, "site/index.html"), encoding="utf-8").read()
for must in [f"{fm(N)} cities.", f"{len(cs)} countries.", f"{fm(reg)} regions", f"{fm(cs.most_common(1)[0][1])}", f"×{nm.most_common(1)[0][1]}"] + [fm(bc[c]) for c in bc]:
    need(must in home, f"index.html missing computed figure {must!r}")
for p in os.listdir(os.path.join(ROOT, "site")):
    if p.endswith(".html"):
        h = open(os.path.join(ROOT, "site", p), encoding="utf-8").read()
        need('property="og:image" content="https://world-cities.shadw.app/assets/og.png"' in h, f"{p}: og:image absolute")
        need(os.path.exists(os.path.join(ROOT, "site/assets/og.png")), "og.png missing")
        for m in re.findall(r'(?:href|src)="([^"#?:]+?)(?:#[^"]*)?"', h):
            t = m if "." in os.path.basename(m) else (m + ".html" if m not in ("./", "") else "index.html")
            if not os.path.exists(os.path.join(ROOT, "site", t)): bad.append(f"{p}: broken link {m}")
d = json.load(open(os.path.join(ROOT, "site/data/cities.json"), encoding="utf-8")); need(len(d["n"]) == N, "cities.json row count")
for nme, pal, bg, mn in (("night", P.LIGHT, P.NIGHT, 3), ("paper", P.INK, P.PAPER, 4.5)):
    for a, b in itertools.combinations(pal, 2): need(P.de(pal[a], pal[b]) >= 30, f"{nme} dE {a}/{b}")
    for k, v in pal.items(): need(P.cr(v, bg) >= mn, f"{nme} contrast {k}")
print("FAIL\n" + "\n".join(bad) if bad else "check ok"); sys.exit(1 if bad else 0)
