"""Renders public/assets/og-home.png, the link preview for pages without their own image.

    uv run --with playwright python tools/build_og_home.py    (uses the installed Chrome)

Run it again when the headline in content/site.json changes.
"""
import json
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
me = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))["profile"]
mesh = (ROOT / "content" / "home" / "le1.svg").read_text(encoding="utf-8")
PAGE = f"""<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Onest:wght@400..800&display=block">
<style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;padding:20px;background:#EEF0F5;color:#161B3D;
font-family:Onest,sans-serif;display:grid;grid-template-columns:1fr 500px;gap:16px}}
body>*{{background:#fff;border-radius:34px;padding:44px}}body>div{{background:#2B2F8F;color:#fff;display:flex;flex-direction:column;justify-content:space-between}}
h1{{font-size:62px;line-height:1.08;letter-spacing:-.03em;font-weight:700;margin:0}}
p{{font-size:27px;line-height:1.4;margin:0;color:#DADDFB}}b{{color:#fff;font-weight:620}}svg{{width:100%;height:590px;font-family:Onest}}.tri{{stroke:#FFFFFF}}.ln{{stroke:#161B3D}}.soft{{stroke:#8D95B5}}.fill{{fill:#161B3D}}.note{{fill:#4A5176}}</style>
<div><h1>{escape(me["headline"])}</h1><p><b>Mohammad Reza Bayat</b><br>Computational engineer<br>morebyt.com</p></div>{mesh}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1200, "height": 630})
    page.set_content(PAGE, wait_until="networkidle")
    page.screenshot(path=ROOT / "public" / "assets" / "og-home.png")
    b.close()
