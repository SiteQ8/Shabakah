#!/usr/bin/env python3
# Renders docs/og.png, the 1200 x 630 card shown when the site is shared.
# Author: Ali AlEnezi (SiteQ8)
#
# The numbers on the card come from the lab itself (via build_site.counts), so
# rerun this after adding lessons or flags.
# Needs the playwright package with Chromium. Usage: python3 tools/social_card.py

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_site  # noqa: E402

CARD = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@300..700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;width:1200px;height:630px;overflow:hidden;font-family:'Readex Pro',sans-serif;color:#0A1F4D;background:#EEF2F8}
.wrap{position:absolute;inset:0;padding:60px 72px 84px;display:grid;grid-template-columns:1fr 440px;gap:64px;align-items:center}
.brand{display:flex;align-items:center;gap:20px;font-size:28px;font-weight:600}
.brand svg{height:46px;width:auto}
h1{font-size:62px;line-height:1.08;margin:36px 0 22px;letter-spacing:-.03em;font-weight:600}
.ar{font-size:34px;line-height:1.5;color:#34477A;margin:0;direction:rtl;text-align:left}
.box{background:#fff;border:2px solid #0A1F4D;border-radius:5px;padding:26px}
.box b{display:block;font-size:22px;font-weight:600;margin-bottom:18px}
.ports{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.port{background:#EEF2F8;border:1px solid #CCD6EA;border-radius:4px;padding:12px 16px;font-size:24px;font-weight:600}
.port.on{background:#0033A0;border-color:#0033A0;color:#fff}
.sum{margin:20px 0 0;border-top:1px solid #CCD6EA;padding-top:18px;font-size:19px;color:#34477A}
.url{position:absolute;left:72px;bottom:44px;font-size:20px;color:#51618A}
</style></head><body><div class="wrap"><div>
<div class="brand"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 130 90"><path fill="#0033A0" d="M10 0h40v10h-40zM100 0h10v10h-10zM40 10h10v10h-10zM0 20h10v10h-10zM20 20h10v10h-10zM40 20h10v10h-10zM90 20h10v10h-10zM110 20h10v10h-10zM40 30h10v10h-10zM0 40h30v10h-30zM40 40h10v10h-10zM60 40h10v10h-10zM80 40h10v10h-10zM100 40h10v10h-10zM120 40h10v10h-10zM0 50h10v10h-10zM20 50h10v10h-10zM40 50h10v10h-10zM60 50h10v10h-10zM80 50h10v10h-10zM100 50h10v10h-10zM120 50h10v10h-10zM0 60h130v10h-130zM60 80h10v10h-10z"/></svg>Shabakah</div>
<h1>A network security lab you SSH into</h1>
<p class="ar">مختبر لأمن الشبكات على جهازك</p>
</div>
<div class="box"><b>Shabakah lab</b>
<div class="ports"><div class="port on">8080</div><div class="port">8443</div><div class="port">9000</div><div class="port">2323</div><div class="port">5353</div><div class="port">9001</div></div>
<p class="sum">LESSONS lessons and FLAGS hidden flags</p>
</div></div>
<div class="url">shabakah.3li.info</div>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    c = build_site.counts()
    page_html = CARD.replace("LESSONS", str(c["lessons"])).replace("FLAGS", str(c["flags"]))
    out = os.path.join(ROOT, "docs", "og.png")
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        page.set_content(page_html, wait_until="networkidle")
        page.wait_for_timeout(400)
        page.screenshot(path=out)
        browser.close()
    print("wrote docs/og.png")


if __name__ == "__main__":
    main()
