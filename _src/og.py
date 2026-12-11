#!/usr/bin/env python3
"""Renders _src/og.svg to site/assets/og.png (1200x630) with the pre-installed Chromium via Playwright (node)."""
import subprocess, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1200,height:630}}}});
await p.goto('file://{H}/og.svg');await p.screenshot({{path:'{R}/site/assets/og.png'}});await b.close()}})()"""
subprocess.run(["node", "-e", js], check=True)
