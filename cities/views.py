import json
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from . import services as S

def _page(request, template, title, desc, path, cur, ctx=None, status=200):
    ctx = dict(ctx or {}, title=title, desc=desc, canonical=f"{S.BASE}/{path}", og_image=f"{S.BASE}/assets/og.png", cur=cur,
               nav=[("", "Home"), ("browse", "Browse"), ("atlas", "Atlas"), ("names", "Names"), ("about", "About")], night=S.P.NIGHT, total=S.fmt(S.N))
    return render(request, f"cities/{template}", ctx, status=status)

def home(request):
    ctx = S.home_context()
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Major cities of the world",
          "description": f"{S.fmt(S.N)} cities with country and first-level region, from GeoNames.",
          "license": "https://creativecommons.org/licenses/by/4.0/", "url": S.BASE, "isBasedOn": "https://www.geonames.org/",
          "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{S.BASE}/data/world-cities.csv"}}
    ctx["ld_json"] = json.dumps(ld)
    return _page(request, "index.html", f"World Cities: {S.fmt(S.N)} cities, {S.n_countries} countries, drawn from the list",
                 f"Browse {S.fmt(S.N)} cities of the world by country, region and name. Data from GeoNames.", "", "", ctx)

def browse(request):
    return _page(request, "browse.html", "Browse · World Cities",
                 f"Search and filter {S.fmt(S.N)} cities by name, continent, country and region. Export what you find.", "browse", "browse")

def atlas(request):
    return _page(request, "atlas.html", "Atlas · World Cities", f"All {S.n_countries} countries by number of cities, grouped by continent.", "atlas", "atlas", S.atlas_context())

def names(request):
    return _page(request, "names.html", "Names · World Cities", f"The most repeated city names: “{S.top_names[0][0]}” appears {S.top_names[0][1]} times.", "names", "names", S.names_context())

def about(request):
    return _page(request, "about.html", "About the data · World Cities", "Where the cities come from, what each column means, the licence, and how this site is built.", "about", "about", S.about_context())

def not_found_page(request):
    return _page(request, "404.html", "Not found · World Cities", "Page not found.", "404", "")

def not_found(request, exception=None):
    return _page(request, "404.html", "Not found · World Cities", "Page not found.", "404", "", status=404)

def cities_json(request):
    return HttpResponse(json.dumps(S.data, ensure_ascii=False, separators=(",", ":")), content_type="application/json")

def cities_csv(request):
    return FileResponse(open(S.ROOT / "data/world-cities.csv", "rb"), content_type="text/csv")
