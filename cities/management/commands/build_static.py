"""Render the Django site into site/ for Shadw and Vercel (static, no build step on the host)."""
import shutil
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from django.test import Client, override_settings
from cities import services as S

PAGES = {"/": "index.html", "/browse": "browse.html", "/atlas": "atlas.html", "/names": "names.html", "/about": "about.html",
         "/404": "404.html", "/data/cities.json": "data/cities.json", "/data/world-cities.csv": "data/world-cities.csv"}

class Command(BaseCommand):
    help = "Write every page and the static assets to site/."
    def handle(self, *a, **o):
        base = Path(settings.BASE_DIR); out = base / "site"; static = base / "cities/static"
        (static / "tokens.css").write_text(S.tokens_css()); (static / "favicon.svg").write_text(S.favicon_svg())
        (base / "_src").mkdir(exist_ok=True); (base / "_src/og.svg").write_text(S.og_svg())
        (out / "assets").mkdir(parents=True, exist_ok=True); (out / "data").mkdir(exist_ok=True)
        for f in static.iterdir():
            if f.is_file(): shutil.copy(f, out / "assets" / f.name)   # og.png stays: _src/og.py renders it
        with override_settings(DEBUG=False):
            c = Client()
            for url, name in PAGES.items():
                r = c.get(url); body = b"".join(r.streaming_content) if r.streaming else r.content
                assert r.status_code == 200, (url, r.status_code)
                (out / name).write_bytes(body)
        self.stdout.write(f"built {len(PAGES)} files into site/ ({S.N} cities)")
