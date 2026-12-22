#!/usr/bin/env python3
"""Writes docs/index.html from the copy below.

The page keeps the markers that tools/build_site.py fills in (lesson list,
counts, Arabic number agreement), so run build_site.py after this script.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import logo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "index.html")

# Ports of the lab, what runs there, which lessons touch it, which flags hide there.
PORTS = [
    {"port": "8080", "proto": "tcp", "lessons": ["02", "03", "04", "05", "12", "16", "17"],
     "flags": ["recon", "html", "backup"],
     "en": ("Cleartext web", "An HTTP service with a telling banner, hidden paths and a page it should never show."),
     "ar": ("ويب بنص صريح", "خدمة HTTP تقول لافتتها أكثر مما ينبغي، ومعها مسارات مخفية وصفحة ما كان ينبغي أن تظهر.")},
    {"port": "8443", "proto": "tcp", "lessons": ["02", "03", "07", "16", "17"],
     "flags": ["cert"],
     "en": ("TLS web", "The same service over TLS, with a self-signed certificate to inspect."),
     "ar": ("ويب بتشفير TLS", "الخدمة نفسها لكن بتشفير TLS، ومعها شهادة موقعة ذاتيا تفحصها بنفسك.")},
    {"port": "9000", "proto": "tcp", "lessons": ["03", "04", "09", "17"],
     "flags": ["debug"],
     "en": ("Enumeration service", "A raw TCP service with a chatty banner and a command it does not list."),
     "ar": ("خدمة تعداد", "خدمة TCP ترحب بك بلافتة كثيرة الكلام، وفيها أمر لا تذكره بين أوامرها.")},
    {"port": "2323", "proto": "tcp", "lessons": ["03", "12", "17"],
     "flags": ["reuse"],
     "en": ("Cleartext console", "A forgotten admin console that reuses a password, which is how one leak becomes three."),
     "ar": ("وحدة تحكم بنص صريح", "وحدة تحكم إدارية منسية تعيد استخدام كلمة مرور، وهكذا يصير التسريب الواحد ثلاثة.")},
    {"port": "5353", "proto": "udp", "lessons": ["06"],
     "flags": [],
     "en": ("Lab DNS resolver", "A resolver for the shabakah.lab zone, with A, MX and TXT records to query."),
     "ar": ("خادم أسماء المختبر", "خادم أسماء لنطاق shabakah.lab، فيه سجلات A وMX وTXT تستعلم عنها.")},
    {"port": "9001", "proto": "udp", "lessons": ["09", "11"],
     "flags": [],
     "en": ("UDP service", "A UDP service that says nothing until you write to it, which is why a quick scan misses it."),
     "ar": ("خدمة UDP", "خدمة لا تقول شيئا حتى تكتب إليها، ولهذا تفوت من يمسح المنافذ على عجل.")},
]

FLAGS = {
    "recon":  (10, "8080", "Recon rookie", "The web service has a page it should not. A first curl finds it.",
               "مستكشف مبتدئ", "في خدمة الويب صفحة ما كان ينبغي أن تظهر، ويكشفها أول طلب بأداة curl."),
    "html":   (10, "8080", "Source reader", "The home page hides a note in its HTML source, not in the text you see.",
               "قارئ المصدر", "في مصدر HTML للصفحة الرئيسية ملاحظة لا تظهر في النص الذي أمامك."),
    "backup": (20, "8080", "Left the door open", "robots.txt points at paths that were never meant to be public. One holds a config backup.",
               "باب لم يغلق", "يدلك ملف robots.txt على مسارات ما كان ينبغي أن تنشر، وفي أحدها نسخة احتياطية من ملف الإعداد."),
    "debug":  (20, "9000", "Undocumented", "A service answers more commands than it admits to. Enumeration finds the one it hides.",
               "غير موثق", "تنفذ إحدى الخدمات أوامر أكثر مما تعلن، والتعداد الجيد يكشف الأمر الخفي."),
    "reuse":  (30, "2323", "One leak, three doors", "A cleartext console reuses a password you already saw cross the wire.",
               "تسريب واحد وثلاثة أبواب", "وحدة تحكم بنص صريح تستخدم كلمة مرور رأيتها من قبل تمر على الشبكة."),
    "cert":   (20, "8443", "Hidden in plain sight", "The TLS certificate carries a field it never should. Read the whole subject.",
               "مخبأ على مرأى", "في شهادة TLS حقل ما كان ينبغي أن يكون فيها، فاقرأ حقل الموضوع كاملا."),
}
FLAG_ORDER = ["recon", "html", "backup", "debug", "reuse", "cert"]


def ar_points(n):
    return "%d %s" % (n, "نقاط" if 3 <= n <= 10 else "نقطة")


def e(s):
    return html.escape(s, quote=False)


def port_map(lang):
    ar = lang == "ar"
    sfx = "-ar" if ar else ""
    t = {
        "you": "جهازك" if ar else "Your computer",
        "box": "مختبر شبكة" if ar else "Shabakah lab",
        "guide": "ومعه المرشد netsec" if ar else "with the netsec guide",
        "ports": "خدمات التدريب" if ar else "Practice services",
        "lessons": "الدروس التي تستخدمه" if ar else "Lessons that use it",
        "flags": "الرموز المخبأة فيه" if ar else "Flags hidden here",
        "none": "ليس فيه رمز سري، لكن الدروس تحتاج إليه" if ar else "No flag here, but the lessons need it",
        "cap": ("اختر منفذا لترى الخدمة التي تعمل خلفه، والدروس التي تستخدمه، والرمز السري المخبأ فيه."
                if ar else "Pick a port to see the service behind it, the lessons that use it and the flag hidden there."),
    }
    out = []
    out.append('<figure class="map" data-map>')
    out.append('  <div class="map-row">')
    out.append('    <div class="node-you"><svg viewBox="0 0 48 36" aria-hidden="true"><rect x="7" y="3" width="34" height="23"/><path d="M2 31h44"/></svg>'
               '<b>%s</b><code>ssh -p 2222</code></div>' % t["you"])
    out.append('    <div class="wire" aria-hidden="true"><span>SSH</span></div>')
    out.append('    <div class="box">')
    out.append('      <div class="box-head"><b>%s</b><span>%s</span></div>' % (t["box"], t["guide"]))
    out.append('      <div class="ports" role="tablist" aria-label="%s">' % t["ports"])
    for i, p in enumerate(PORTS):
        out.append('        <button type="button" class="port" role="tab" id="t%s-%s" aria-controls="p%s-%s" aria-selected="%s">'
                   '<b>%s</b><span>%s</span></button>'
                   % (sfx, p["port"], sfx, p["port"], "true" if i == 0 else "false", p["port"], e(p[lang][0])))
    out.append('      </div>')
    for i, p in enumerate(PORTS):
        name, desc = p[lang]
        lessons = "".join('<a href="#l%s-%s">%s</a>' % (sfx, lid, lid) for lid in p["lessons"])
        if p["flags"]:
            items = []
            for fid in p["flags"]:
                pts, _, ten, _, tar, _ = FLAGS[fid]
                items.append("<li>%s <span>%s</span></li>" % (e(tar if ar else ten), ar_points(pts) if ar else "%d pts" % pts))
            flags = "<ul>%s</ul>" % "".join(items)
        else:
            flags = '<p>%s</p>' % t["none"]
        out.append('      <div class="pdetail" role="tabpanel" id="p%s-%s" aria-labelledby="t%s-%s">'
                   '<h2>%s <code>%s %s</code></h2><p>%s</p>'
                   '<div class="pmeta"><div><h3>%s</h3><div class="lnums">%s</div></div><div><h3>%s</h3>%s</div></div></div>'
                   % (sfx, p["port"], sfx, p["port"], e(name), p["proto"], p["port"], e(desc),
                      t["lessons"], lessons, t["flags"], flags))
    out.append('    </div>')
    out.append('  </div>')
    out.append('  <figcaption>%s</figcaption>' % t["cap"])
    out.append('</figure>')
    return "\n".join(out)


def scoreboard(lang):
    ar = lang == "ar"
    head = ("<tr><th>الرمز</th><th>المنفذ</th><th>النقاط</th></tr>" if ar
            else "<tr><th>Flag</th><th>Port</th><th>Points</th></tr>")
    rows = []
    for fid in FLAG_ORDER:
        pts, port, ten, den, tar, dar = FLAGS[fid]
        rows.append('<tr><td><b>%s</b><span>%s</span></td><td class="num">%s</td><td class="num pts">%d</td></tr>'
                    % (e(tar if ar else ten), e(dar if ar else den), port, pts))
    total = ('<tr class="total"><td colspan="2">المجموع</td><td class="num"><!--n:points-->110<!--/n--></td></tr>'
             if ar else
             '<tr class="total"><td colspan="2">Total</td><td class="num"><!--n:points-->110<!--/n--></td></tr>')
    return '<table class="board"><thead>%s</thead><tbody>%s%s</tbody></table>' % (head, "".join(rows), total)


TOOLS = "nmap tcpdump ngrep openssl dig whois netcat socat curl wget hping3 nftables iptables mtr traceroute".split()

CMDS = {
    "en": [("netsec", "open the guide"), ("netsec next", "open the next lesson"),
           ("netsec lesson 05", "read one lesson"), ("netsec check 05 &lt;answer&gt;", "check your answer"),
           ("netsec ctf", "show the flag board"), ("netsec submit flag{...}", "submit a flag you found"),
           ("netsec targets", "see which services are up"), ("netsec cert", "print your certificate when you finish"),
           ("netsec lang ar", "switch to Arabic")],
    "ar": [("netsec", "افتح المرشد"), ("netsec next", "افتح الدرس التالي"),
           ("netsec lesson 05", "اقرأ درسا محددا"), ("netsec check 05 &lt;answer&gt;", "تحقق من إجابتك"),
           ("netsec ctf", "اعرض لوحة الرموز السرية"), ("netsec submit flag{...}", "أرسل رمزا كشفته"),
           ("netsec targets", "اعرض حالة الخدمات"), ("netsec cert", "اطبع شهادتك بعد أن تنهي كل شيء"),
           ("netsec lang ar", "اختر العربية")],
}


def tools_block(lang):
    ar = lang == "ar"
    names = "".join("<li>%s</li>" % t for t in TOOLS)
    cmds = "".join("<tr><td><code>%s</code></td><td>%s</td></tr>" % c for c in CMDS[lang])
    return ('<div class="tools"><div><h3>%s</h3><ul class="toollist">%s</ul></div>'
            '<div><h3>%s</h3><table class="cmds">%s</table></div></div>'
            % ("الأدوات" if ar else "Tools", names,
               "أوامر المرشد" if ar else "Commands of the guide", cmds))


SHOTS = [
    ("menu", "The guide", "It opens when you log in and remembers where you stopped.",
     "المرشد", "يظهر عند الدخول ويتذكر أين وصلت."),
    ("lesson", "A lesson", "The objective, the material and a challenge to answer.",
     "درس", "هدف الدرس ومادته وتحد تجيب عنه."),
    ("ctf", "The flags", "What you have found and what it is worth.",
     "الرموز السرية", "ما كشفته منها ومجموع نقاطك."),
    ("achievements", "Badges", "Seven of them, for lessons finished and flags found.",
     "الشارات", "سبع شارات للدروس التي تنهيها والرموز التي تكشفها."),
    ("targets", "Services", "Which practice services are up.",
     "الخدمات", "أي خدمات التدريب تعمل الآن."),
    ("cheat", "Cheat sheet", "The command for each task.",
     "الأوامر السريعة", "الأمر المناسب لكل مهمة."),
]

EN = {
    "h1": "A network security lab you SSH into",
    "lead": ("Shabakah runs on your own machine as one Docker image. You log in over SSH, and a guide in English and Arabic "
             "takes you through <!--n:lessons-->17<!--/n--> hands-on lessons against services that run inside the lab. "
             "Each one ends with a challenge, and the guide checks your answer on the spot."),
    "cta1": "Run the lab", "cta2": "Code on GitHub",
}

AR = {
    "h1": "مختبر لأمن الشبكات على&nbsp;جهازك",
    "lead": ("يعمل مختبر «شبكة» في بيئة Docker معزولة على جهازك وحده، فتدخل إليه ببروتوكول SSH ويأخذك مرشد بالعربية والإنجليزية "
             "في <!--ar:lesson_applied:lessons-->17 درسا تطبيقيا<!--/ar--> على خدمات تعمل داخل المختبر، وينتهي كل درس بتحد "
             "يتحقق المرشد من إجابتك عنه في الحال."),
    "cta1": "شغل المختبر", "cta2": "الشيفرة على GitHub",
}


def main_block(lang):
    ar = lang == "ar"
    c = AR if ar else EN
    s = "-ar" if ar else ""
    T = (lambda a, b: a) if ar else (lambda a, b: b)

    tabs = "".join('<button type="button" role="tab" aria-selected="%s" data-shot="%s"><b>%s</b><span>%s</span></button>'
                   % ("true" if i == 0 else "false", k, a if ar else en, da if ar else den)
                   for i, (k, en, den, a, da) in enumerate(SHOTS))

    faq = [
        (T("هل في تشغيله خطر؟", "Is it dangerous to run?"),
         T("خدمات التدريب ضعيفة عمدا، لكنها لا تستقبل اتصالا إلا من داخل المختبر، ولا ينشر المختبر غير منفذ SSH، فأبق هذا المنفذ بعيدا عن الشبكات المشتركة، ولا تستخدم الأدوات إلا على المختبر أو على أنظمة تملكها.",
           "The practice services are weak on purpose, but they listen only inside the lab, and SSH is the one port it publishes. Keep that port off shared networks, and point the tools only at the lab or at systems you own.")),
        (T("هل أحتاج إلى خبرة بسطر الأوامر؟", "Do I need to know the command line?"),
         T("القليل منها يكفي، فكل درس يعرض أوامره كما تكتب، والأمر <code>netsec cheat</code> يجمع أهمها في شاشة واحدة.",
           "A little helps. Each lesson shows its commands in full, and <code>netsec cheat</code> puts the main ones on one screen.")),
        (T("هل يحتاج إلى الإنترنت؟", "Does it need the internet?"),
         T("مرة واحدة عند تنزيل الصورة أو بنائها، وبعدها يعمل المختبر كله دون اتصال حتى خادم الأسماء فيه.",
           "Once, to pull or build the image. After that the lab works offline, its DNS resolver included.")),
        (T("هل يصلح لتدريس صف أو ورشة؟", "Can I teach a class with it?"),
         T("نعم، فشغل لكل متدرب مختبره على منفذ خاص به ليبقى تقدمه له وحده، ثم نفذ <code>netsec reset</code> قبل الصف التالي.",
           "Yes. Run one lab per learner, each on its own port, and everyone keeps their own progress. <code>netsec reset</code> clears it for the next class.")),
        (T("أين أبلغ عن مشكلة أو أقترح درسا؟", "Where do I report a problem or suggest a lesson?"),
         T("اكتبها في صفحة المشكلات (Issues) على GitHub، ونرحب بالدروس والخدمات الجديدة.",
           "Open an issue on GitHub. New lessons and services are welcome.")),
    ]
    faq_html = "".join("<details><summary>%s</summary><p>%s</p></details>" % q for q in faq)

    parts = []
    parts.append('<main lang="%s" dir="%s"%s>' % (lang, "rtl" if ar else "ltr", " hidden" if ar else ""))
    parts.append('''
<section class="hero"><div class="wrap hero-grid">
  <div class="hero-copy">
    <h1>%s</h1>
    <p class="lead">%s</p>
    <div class="cta"><a class="btn btn-primary" href="#start%s">%s</a><a class="btn btn-quiet" href="https://github.com/SiteQ8/Shabakah">%s</a></div>
  </div>
  %s
</div></section>''' % (c["h1"], c["lead"], s, c["cta1"], c["cta2"], port_map(lang)))

    parts.append('''
<section class="tint" id="screens%s"><div class="wrap">
  <h2>%s</h2>
  <p class="lead">%s</p>
  <div class="shots">
    <div class="shot-tabs" role="tablist" aria-label="%s">%s</div>
    <div class="shot-stage" tabindex="0"><img src="screenshots/%smenu.png" width="1560" height="1100" alt="%s"></div>
    <p class="shot-cap">%s</p>
  </div>
</div></section>''' % (s, T("المرشد داخل الطرفية", "The guide in the terminal"),
                       T("هذه شاشات المرشد بعد الدخول، مصورة من البرنامج نفسه.", "The screens you see after you log in, taken from the program itself."),
                       T("شاشات المرشد", "Screens of the guide"), tabs, "ar/" if ar else "",
                       SHOTS[0][3 if ar else 1], SHOTS[0][4 if ar else 2]))

    parts.append('''
<section id="lessons%s"><div class="wrap split">
  <div class="split-head">
    <h2>%s</h2>
    <p class="lead">%s</p>
  </div>
  <div class="lessons"><!--lessons:%s-->
    <!--/lessons-->
  </div>
</div></section>''' % (s, T("<!--ar:lesson:lessons-->17 درسا<!--/ar--> في كل منها تحد",
                             "<!--n:lessons-->17<!--/n--> lessons, each with a challenge"),
                       T("أغلب التحديات تسأل عما لا تراه إلا إذا جربت الأدوات على خدمات المختبر، وعنوان كل درس يفتح نصه على GitHub.",
                         "Most challenges ask for something you can see only by using the tools on the lab. Each title opens the text of its lesson on GitHub."),
                       lang))

    parts.append('''
<section class="tint" id="ctf%s"><div class="wrap split">
  <div class="split-head">
    <h2>%s</h2>
    <p class="lead">%s</p>
    <p class="lead">%s</p>
  </div>
  <div>%s</div>
</div></section>''' % (s, T("<!--ar:code:flags-->6 رموز سرية<!--/ar--> مجموعها <!--ar:point:points-->110 نقاط<!--/ar-->",
                             "<!--n:flags-->6<!--/n--> flags worth <!--n:points-->110<!--/n--> points"),
                       T("الرمز السري سطر قصير مخبأ حيث يتركه مشرف مهمل، ويعرف هذا التدريب بالتقاط الأعلام، فاكشف كل رمز بأدوات المختبر ثم أرسله بالأمر <code>netsec submit flag{...}</code> لتكسب نقاطه.",
                         "A flag is a short code hidden where a careless admin would leave it. Each can be found with a tool already in the lab. Find one, then run <code>netsec submit flag{...}</code>."),
                       T("يأخذك الدرس 12 إلى عدد منها خطوة بخطوة، وإذا أنهيت الدروس وكشفت الرموز كلها طبع لك المرشد شهادة إتمام.",
                         "Lesson 12 walks you to several of them. When every lesson is done and every flag is found, the guide prints your certificate."),
                       scoreboard(lang)))

    parts.append('''
<section id="tools%s"><div class="wrap">
  <h2>%s</h2>
  <p class="lead">%s</p>
  %s
</div></section>''' % (s, T("ما تجده داخل المختبر", "What is in the lab"),
                       T("لا تثبت شيئا أثناء الدرس، فالأدوات كلها في الصورة ومعها المرشد.",
                         "Nothing to install in the middle of a lesson: the tools are in the image, and the guide with them."),
                       tools_block(lang)))

    qa = "qs-ar" if ar else "qs-en"
    copy = T("نسخ", "Copy")
    parts.append('''
<section class="tint" id="start%s"><div class="wrap split">
  <div class="split-head">
    <h2>%s</h2>
    <p class="lead">%s</p>
  </div>
  <ol class="starts">
    <li><h3>%s</h3>
      <div class="copywrap"><button type="button" class="copybtn" data-copy="%s">%s</button><pre id="%s">git clone https://github.com/SiteQ8/Shabakah.git
cd Shabakah
docker compose up -d --build</pre></div>
      <p>%s</p>
      <div class="copywrap"><button type="button" class="copybtn" data-copy="%s2">%s</button><pre id="%s2">docker run -d --name shabakah --cap-add NET_ADMIN \\
  -p 2222:22 ghcr.io/siteq8/shabakah:latest</pre></div>
      <p>%s</p></li>
    <li><h3>%s</h3>
      <div class="copywrap"><button type="button" class="copybtn" data-copy="%s3">%s</button><pre id="%s3">ssh -p 2222 learner@localhost</pre></div>
      <p>%s</p></li>
    <li><h3>%s</h3>
      <div class="copywrap"><button type="button" class="copybtn" data-copy="%s4">%s</button><pre id="%s4">%s</pre></div></li>
  </ol>
</div></section>''' % (s, T("التشغيل", "Run it"),
                       T("تحتاج إلى Docker وحده، فالمختبر كله في صورة واحدة.", "You need Docker. The whole lab is one image."),
                       T("شغل المختبر", "Start the lab"), qa, copy, qa,
                       T("أو بالصورة الجاهزة، وهي لأجهزة Intel وARM:", "Or with the prebuilt image, for Intel and ARM machines:"), qa, copy, qa,
                       T("درس جدار الحماية وحده يحتاج إلى <code>NET_ADMIN</code>.", "Only the firewall lesson needs <code>NET_ADMIN</code>."),
                       T("ادخل إليه", "Log in"), qa, copy, qa,
                       T("تدخل بكلمة المرور <code>shabakah</code> أول مرة، فاختر غيرها في المتغير <code>LEARNER_PASSWORD</code> قبل أن يشاركك أحد المختبر.",
                         "The password is <code>shabakah</code>. Set your own in <code>LEARNER_PASSWORD</code> before anyone shares the lab with you."),
                       T("ابدأ أول درس", "Open the first lesson"), qa, copy, qa,
                       T("netsec lang ar\nnetsec next", "netsec next")))

    parts.append('''
<section id="faq%s"><div class="wrap split">
  <div class="split-head"><h2>%s</h2></div>
  <div class="faq">%s</div>
</div></section>''' % (s, T("أسئلة", "Questions"), faq_html))

    parts.append('''
<footer><div class="wrap foot">
  <span>%s</span>
  <a href="https://github.com/SiteQ8/Shabakah">%s</a>
</div></footer>
</main>''' % (T("أعده علي العنزي، ورخصته MIT", "By Ali AlEnezi, under the MIT licence"), T("الشيفرة على GitHub", "Code on GitHub")))
    return "\n".join(parts)


def guide_parts(old):
    """The notice and the tour of the page are written by another script; they stay when the page is written again."""
    style = re.search(r'<link rel="stylesheet" href="about/guide\.css">\n', old)
    block = re.search(r"<!-- guide -->.*?<!-- /guide -->\n", old, re.S)
    return (style.group(0) if style else ""), (block.group(0) if block else "")


def build():
    old = open(OUT, encoding="utf-8").read()
    head = old.split("<style>", 1)[0]
    head = re.sub(r'<link rel="icon"[^>]*>', '<link rel="icon" href="favicon.svg" type="image/svg+xml">', head)
    guide_css, guide = guide_parts(old)
    css = open(os.path.join(ROOT, "tools", "page.css"), encoding="utf-8").read()
    js = open(os.path.join(ROOT, "tools", "page.js"), encoding="utf-8").read()
    header = '''<header><div class="wrap bar">
  <a class="brand" href="./" aria-label="Shabakah">
    LOGO_WORD<b>Shabakah</b>
  </a>
  <nav>
    <a class="navlink part" href="#screens" data-nav="screens" data-en="Screens" data-ar="الشاشات">Screens</a>
    <a class="navlink part" href="#lessons" data-nav="lessons" data-en="Lessons" data-ar="الدروس">Lessons</a>
    <a class="navlink part" href="#ctf" data-nav="ctf" data-en="Flags" data-ar="الرموز السرية">Flags</a>
    <a class="navlink part" href="#start" data-nav="start" data-en="Run it" data-ar="التشغيل">Run it</a>
    <a class="navlink sq-l" href="about/"><span data-l="ar" lang="ar">عن المختبر</span><span data-l="en" lang="en">About</span></a>
    <button type="button" class="navlink sq-l" data-tour><span data-l="ar" lang="ar">جولة</span><span data-l="en" lang="en">Tour</span></button>
    <div class="lang" role="group" aria-label="Language"><button type="button" data-lang="en" lang="en" aria-pressed="true">English</button><button type="button" data-lang="ar" lang="ar" aria-pressed="false">العربية</button></div>
  </nav>
</div></header>'''
    header = header.replace("LOGO_WORD", logo.svg(logo.WORD, extra=' aria-hidden="true"'))
    page = (head + "<style>\n" + css + "</style>\n<script>document.documentElement.classList.add('js');</script>\n" + guide_css + "</head>\n<body>\n"
            + header + "\n\n" + main_block("en") + "\n\n" + main_block("ar") + "\n\n<script>\n" + js + "</script>\n" + guide + "</body>\n</html>\n")
    open(OUT, "w", encoding="utf-8").write(page)


if __name__ == "__main__":
    build()
    print("wrote", OUT)
