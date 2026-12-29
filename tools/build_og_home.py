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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..700&display=block">
<style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;padding:0 64px;background:#FBFCFD;color:#101A26;
font-family:Archivo,sans-serif;display:grid;grid-template-columns:1fr 480px;gap:48px;align-items:center}}
h1{{font-size:62px;line-height:1.08;letter-spacing:-.03em;font-weight:640;margin:0 0 32px}}
p{{font-size:27px;line-height:1.4;margin:0;color:#4A596A}}b{{color:#101A26;font-weight:620}}svg{{width:100%;font-family:Archivo}}.tri{{stroke:#FBFCFD}}.ln{{stroke:#101A26}}.soft{{stroke:#A9B8C7}}.fill{{fill:#101A26}}.note{{fill:#4A596A}}</style>
<div><h1>{escape(me["headline"])}</h1><p><b>Mohammad Reza Bayat</b><br>Computational engineer<br>morebyt.com</p></div>{mesh}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1200, "height": 630})
    page.set_content(PAGE, wait_until="networkidle")
    page.screenshot(path=ROOT / "public" / "assets" / "og-home.png")
    b.close()
