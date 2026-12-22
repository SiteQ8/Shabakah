#!/usr/bin/env python3
# Renders the terminal screenshots shown on the website and in the README.
# Author: Ali AlEnezi (SiteQ8)
#
# Runs the real guide under a pseudo terminal against the real practice
# services, with a learner part way through (five lessons done, three flags
# found), turns its colour output into HTML in the colours of the site, and
# photographs each screen with a headless browser. Arabic lines run from the
# right and commands from the left, as terminals that support Arabic do.
#
# Writes docs/screenshots/<view>.png (English) and docs/screenshots/ar/<view>.png
# (Arabic). Needs python3, openssl and the playwright package with Chromium.
# Usage: python3 tools/screenshots.py

import html
import json
import os
import pty
import re
import select
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "screenshots")

VIEWS = [
    ("menu", [], b"9\n"),
    ("lesson", ["lesson", "03"], b""),
    ("ctf", ["ctf"], b""),
    ("achievements", ["achievements"], b""),
    ("targets", ["targets"], b""),
    ("cheat", ["cheat"], b""),
]
PALETTE = {"31": "#FF9B8F", "32": "#7FE0BB", "33": "#F5CB6B", "34": "#8FB2FF",
           "35": "#D3A6F2", "36": "#7DD3E8"}

GREEN = "color:" + PALETTE["32"]

PAGE = """<!doctype html><html lang="LANG"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+Arabic:wght@400;600&display=swap" rel="stylesheet">
<style>
body{margin:0;display:inline-block;background:#0A1F4D}
.term{box-sizing:border-box;width:780px;padding:22px 18px;background:#0A1F4D;color:#E6EDFB;font-family:'IBM Plex Mono','IBM Plex Sans Arabic',monospace;font-size:14px;line-height:1.6}
.term div{position:relative;min-height:1.6em;white-space:pre-wrap;word-break:break-word;text-align:start}
.term span[dir]{unicode-bidi:isolate}
.term i{position:absolute;font-style:normal;white-space:pre}
</style></head><body><div class="term">BODY</div></body></html>"""


def styled_lines(text):
    """The output as lines, each a list of (text, css) pieces."""
    text = text.replace("\r\n", "\n").replace("\r", "")
    text = re.sub(r"\x1b\[\?[0-9;]*[a-zA-Z]", "", text)
    text = re.sub(r"\x1b\][^\x07]*\x07", "", text)
    text = re.sub(r"\x1b\[[0-9;]*[A-HJKfX]", "", text)
    lines, bold, dim, colour = [[]], False, False, ""
    for m in re.finditer(r"\x1b\[([0-9;]*)m|([^\x1b]+)", text):
        if m.group(1) is not None:
            for code in m.group(1).split(";"):
                if code in ("", "0"):
                    bold, dim, colour = False, False, ""
                elif code == "1":
                    bold = True
                elif code == "2":
                    dim = True
                elif code in PALETTE:
                    colour = "color:" + PALETTE[code]
            continue
        css = ";".join(x for x in ("font-weight:600" if bold else "", "opacity:.72" if dim else "", colour) if x)
        for i, chunk in enumerate(m.group(2).split("\n")):
            if i:
                lines.append([])
            if chunk:
                lines[-1].append((chunk, css))
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def piece(text, css):
    return '<span style="%s">%s</span>' % (css, text) if css else text


def words(chunk):
    """Commands and Latin names keep their own direction inside an Arabic line."""
    out = []
    for part in re.split(r"([^\u0600-\u06ff]*[A-Za-z][^\u0600-\u06ff]*)", chunk):
        if not re.search("[A-Za-z]", part):
            out.append(html.escape(part))
            continue
        before = re.match(r"[\s:.(]*", part).group(0)
        after = re.search(r"[\s:.]*$", part).group(0)
        inner = part[len(before):len(part) - len(after)]
        if inner.endswith(")") and "(" not in inner:
            inner, after = inner[:-1], ")" + after
        out.append(html.escape(before) + '<span dir="ltr">%s</span>' % html.escape(inner) + html.escape(after))
    return "".join(out)


def arabic_line(line):
    """Commands, which the guide prints in green, run from the left and the rest from the right. The parts of a table
    stand in the columns they have in the terminal."""
    first = next((css for text, css in line if text.strip()), "")
    if first == GREEN:
        return '<div dir="ltr">%s</div>' % "".join(piece(html.escape(t), css) for t, css in line)
    plain = "".join(t for t, _ in line)
    starts = [m.start() for m in re.finditer(r"\S+(?: \S+)*", plain)]
    if len(starts) < 3:
        return '<div dir="rtl">%s</div>' % "".join(piece(words(t), css) for t, css in line)
    cells, at = {n: "" for n in starts}, 0
    for text, css in line:
        for m in re.finditer(r"\S+(?: \S+)*", text):
            cell = max(n for n in starts if n <= at + m.start())
            gap = " " if cells[cell] and plain[at + m.start() - 1] == " " else ""
            cells[cell] += gap + piece(words(m.group(0)), css)
        at += len(text)
    return '<div dir="rtl">%s</div>' % "".join('<i style="inset-inline-start:%dch">%s</i>' % c for c in cells.items())


def screen(text, lang):
    if lang == "ar":
        return "".join(arabic_line(line) for line in styled_lines(text))
    return "".join("<div>%s</div>" % "".join(piece(html.escape(t), css) for t, css in line) for line in styled_lines(text))


def capture(env, args, feed):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(ROOT)
        os.execvpe(sys.executable, [sys.executable, os.path.join(ROOT, "lab", "bin", "netsec")] + args, env)
    import fcntl
    import termios
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 48, 92, 0, 0))
    if feed:
        time.sleep(0.4)
        os.write(fd, feed)
    data = b""
    while True:
        try:
            ready, _, _ = select.select([fd], [], [], 2.0)
        except OSError:
            break
        if not ready:
            break
        try:
            chunk = os.read(fd, 65536)
        except OSError:
            break
        if not chunk:
            break
        data += chunk
    try:
        os.close(fd)
        os.waitpid(pid, 0)
    except OSError:
        pass
    return data.decode("utf-8", "replace")


def hold(port):
    """sshd and dnsmasq run only inside the image. Holding their ports makes the services screen read as it does there."""
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", port))
        s.listen(8)
    except OSError as err:
        print("port %d not held (%s), it will show as down" % (port, err))
    return s


def main():
    from playwright.sync_api import sync_playwright
    work = tempfile.mkdtemp(prefix="shabakah-shots-")
    cert, key = os.path.join(work, "lab.crt"), os.path.join(work, "lab.key")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key,
                    "-out", cert, "-days", "3650", "-subj",
                    "/C=KW/O=Shabakah Lab/OU=flag{shabakah_cert_metadata}/CN=shabakah.lab",
                    "-addext", "subjectAltName=DNS:shabakah.lab"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    env = dict(os.environ, SHABAKAH_CERT=cert, SHABAKAH_KEY=key, TERM="xterm-256color",
               SHABAKAH_LESSONS=os.path.join(ROOT, "lab", "lessons"), SHABAKAH_NOPAGER="1",
               COLUMNS="92", LINES="48", HOME=os.path.join(work, "home"))
    env.pop("NO_COLOR", None)
    os.makedirs(os.path.join(env["HOME"], ".shabakah"))
    targets = subprocess.Popen([sys.executable, os.path.join(ROOT, "lab", "targets", "targets.py")],
                               env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    held = [hold(22), hold(5353)]
    time.sleep(2)
    with open(os.path.join(env["HOME"], ".shabakah", "progress.json"), "w") as fh:
        json.dump({"completed": ["01", "02", "03", "04", "05"], "flags": ["recon", "html", "debug"]}, fh)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            for lang in ("en", "ar"):
                with open(os.path.join(env["HOME"], ".shabakah", "config.json"), "w") as fh:
                    json.dump({"lang": lang}, fh)
                folder = OUT if lang == "en" else os.path.join(OUT, "ar")
                os.makedirs(folder, exist_ok=True)
                for name, args, feed in VIEWS:
                    page_html = PAGE.replace("LANG", lang).replace("BODY", screen(capture(env, args, feed), lang))
                    page = browser.new_page(device_scale_factor=2)
                    page.set_content(page_html, wait_until="networkidle")
                    page.wait_for_timeout(300)
                    page.query_selector(".term").screenshot(path=os.path.join(folder, name + ".png"))
                    page.close()
                    print("wrote", os.path.relpath(os.path.join(folder, name + ".png"), ROOT))
            browser.close()
    finally:
        targets.terminate()
        for s in held:
            s.close()
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
