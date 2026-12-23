#!/usr/bin/env python3
# Renders docs/og.png, the 1200 x 630 card shown when the site is shared.
# Author: Ali AlEnezi (SiteQ8)
#
# The numbers on the card come from the lab itself (via build_site.counts), so
# rerun this after adding lessons or flags.
# Needs the playwright package with Chromium. Usage: python3 tools/social_card.py

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_site  # noqa: E402
import page_src  # noqa: E402

FONTS = "file://" + os.path.join(ROOT, "docs", "about", "fonts") + "/"
CARD = """<!doctype html><html><head><meta charset="utf-8">
<style>
@font-face{font-family:"Readex Pro";font-weight:160 700;src:url("FONTSreadex-pro-arabic-wght-normal.woff2") format("woff2");unicode-range:U+0600-06FF}
@font-face{font-family:"Readex Pro";font-weight:160 700;src:url("FONTSreadex-pro-latin-wght-normal.woff2") format("woff2");unicode-range:U+0000-00FF}
*{box-sizing:border-box}
body{margin:0;width:1200px;height:630px;overflow:hidden;font-family:'Readex Pro',sans-serif;color:#0A1F4D;background:#EEF2F8}
.wrap{position:absolute;inset:0;padding:64px 72px;display:grid;grid-template-columns:1fr 460px;gap:64px;align-items:stretch}
.brand{display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600}
.brand svg{width:56px;height:56px}
h1{font-size:62px;line-height:1.08;margin:66px 0 22px;letter-spacing:-.03em;font-weight:600}
.ar{font-size:34px;line-height:1.5;color:#34477A;margin:0;direction:rtl;text-align:left}
.url{position:absolute;left:72px;bottom:60px;font-size:20px;color:#51618A}
ol{list-style:none;margin:0;padding:0;border-top:3px solid #0A1F4D;align-self:center}
li{display:grid;grid-template-columns:104px 64px 1fr;align-items:baseline;border-bottom:1px solid #B9C6DF;padding:13px 0;font-size:21px;color:#34477A}
li b{font-size:25px;font-weight:600;color:#0033A0;font-variant-numeric:tabular-nums}
li i{font-style:normal;color:#51618A;font-size:18px}
.sum{margin:18px 0 0;font-size:20px;color:#34477A}
</style></head><body><div class="wrap"><div>
<div class="brand">SIGN Shabakah</div>
<h1>A network security lab you SSH into</h1>
<p class="ar">مختبر لأمن الشبكات على جهازك</p>
</div>
<div style="align-self:center"><ol>PORTS</ol>
<p class="sum">LESSONS lessons and FLAGS hidden flags</p></div>
</div>
<div class="url">shabakah.3li.info</div>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    c = build_site.counts()
    sign = open(os.path.join(ROOT, "docs", "favicon.svg"), encoding="utf-8").read()
    ports = "".join("<li><b>%s</b><i>%s</i>%s</li>" % (p["port"], p["proto"], p["en"][0]) for p in page_src.PORTS)
    page_html = (CARD.replace("LESSONS", str(c["lessons"])).replace("FLAGS", str(c["flags"]))
                 .replace("SIGN", sign).replace("PORTS", ports).replace("FONTS", FONTS))
    card = os.path.join(tempfile.mkdtemp(), "card.html")
    with open(card, "w", encoding="utf-8") as fh:
        fh.write(page_html)
    out = os.path.join(ROOT, "docs", "og.png")
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        page.goto("file://" + card)
        page.wait_for_timeout(400)
        page.screenshot(path=out)
        browser.close()
    print("wrote docs/og.png")


if __name__ == "__main__":
    main()
