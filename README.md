<!-- logo -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/about/logo-dark.svg">
    <img src="docs/about/logo.svg" height="84" alt="Shabakah">
  </picture>
</p>
<!-- /logo -->

# Shabakah | شبكة

A network security lab you SSH into. It runs on your own machine as one Docker image, and a guide in English and Arabic takes you through <!--n:lessons-->17<!--/n--> hands-on lessons against services that run inside it. Each lesson ends with a challenge that the guide checks on the spot, and <!--n:flags-->6<!--/n--> hidden flags worth <!--n:points-->110<!--/n--> points are there for whoever goes looking.

[![tests](https://github.com/SiteQ8/Shabakah/actions/workflows/docker-image.yml/badge.svg)](https://github.com/SiteQ8/Shabakah/actions/workflows/docker-image.yml)
[![release](https://img.shields.io/github/v/release/SiteQ8/Shabakah?color=0033a0)](https://github.com/SiteQ8/Shabakah/releases)
[![licence](https://img.shields.io/badge/licence-MIT-0033a0)](LICENSE)

Website: https://shabakah.3li.info

![The menu of the guide in the terminal](docs/screenshots/menu.png)

## Quick start

With Docker Compose:

```
git clone https://github.com/SiteQ8/Shabakah.git
cd Shabakah
docker compose up -d --build
ssh -p 2222 learner@localhost
```

The default password is `shabakah`. Change it with the `LEARNER_PASSWORD`
environment variable before anyone shares the lab with you.

Or pull the prebuilt image from the GitHub Container Registry. It is built for
Intel and ARM machines, Apple Silicon included:

```
docker run -d --name shabakah --cap-add NET_ADMIN -p 2222:22 ghcr.io/siteq8/shabakah:latest
ssh -p 2222 learner@localhost
```

Only the firewall lesson needs `NET_ADMIN`. Everything else works without it.

## The guide

The guide is a program called `netsec`, and it opens when you log in. It shows
the objective and the challenge of each lesson, checks your answer against the
running services and keeps your progress between sessions.

```
netsec                      open the guide
netsec lessons              list all lessons
netsec lesson <id>          read one lesson
netsec next                 open the next unfinished lesson
netsec check <id> <answer>  check your challenge answer
netsec targets              show which practice services are up
netsec cheat                command cheat sheet
netsec progress             show your progress and score
netsec ctf                  show the flag board and your score
netsec ctf hint <flag-id>   show where a flag is hidden
netsec submit flag{...}     submit a flag you found
netsec achievements         show your badges
netsec certificate [name]   print your certificate once everything is done
netsec reset                erase your progress and start over
netsec lang [en|ar]         get or set the language
```

## The lessons

This table is written from the lesson files, so it always matches what the guide
shows.

<!--table:en-->
| # | Lesson | Objective |
|---|---|---|
| 01 | [The network stack and sockets](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/01-stack-and-sockets.md) | See how your host talks to the network and how to read what is listening. |
| 02 | [Reading the wire with tcpdump](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/02-tcpdump.md) | Capture live traffic, apply a filter, and read what a request and reply contain. |
| 03 | [Port scanning with nmap](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/03-nmap.md) | Discover which ports are open on a host and reason about scan types. |
| 04 | [Service enumeration and banners](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/04-enumeration.md) | Talk to a service by hand and pull useful detail out of its responses. |
| 05 | [HTTP recon and cleartext exposure](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/05-http-cleartext.md) | Inspect an HTTP service and see why cleartext protocols are dangerous. |
| 06 | [DNS reconnaissance](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/06-dns.md) | Query different record types and understand what DNS reveals. |
| 07 | [TLS and certificates](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/07-tls.md) | Inspect a TLS service, read its certificate, and judge its trust. |
| 08 | [Host firewalling](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/08-firewall.md) | Read and reason about firewall rules and the default deny idea. |
| 09 | [Traffic analysis and spotting attacks](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/09-traffic-analysis.md) | Recognise the shape of common activity, including a scan, in captured traffic. |
| 10 | [Detection and hardening](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/10-defense.md) | Tie the lessons together into a defender mindset and a repeatable routine. |
| 11 | [UDP services and why they hide](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/11-udp.md) | Scan and talk to a UDP service, and understand why UDP is easy to miss. |
| 12 | [Chaining findings into access](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/12-loot-chain.md) | Follow a trail from one small leak to real access, the way a real assessment runs. |
| 13 | [Read a capture like an investigator](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/13-pcap-forensics.md) | Open a saved packet capture and reconstruct what happened from the packets alone. |
| 14 | [Find the attack in the logs](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/14-log-analysis.md) | Read an authentication log and pick out a brute force attempt and its source. |
| 15 | [Harden the door you came in through](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/15-ssh-hardening.md) | Understand the settings that make an SSH server hard to attack, and see them in place. |
| 16 | [Reading security headers](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/16-security-headers.md) | Read the HTTP response headers that tell a browser how to protect its users, and spot the ones that are missing. |
| 17 | [Scripted scanning with nmap](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/en/17-nmap-scripts.md) | Use the Nmap Scripting Engine to pull titles, certificates and banners in one pass, and know which scripts are safe to run. |
<!--/table-->

![A lesson in the terminal](docs/screenshots/lesson.png)

## The practice services

| Port | Service | What it is for |
|------|---------|----------------|
| tcp 8080 | Cleartext web | A telling banner, hidden paths and pages it should never show |
| tcp 8443 | TLS web | The same service over TLS, with a self-signed certificate and an incomplete set of security headers |
| tcp 9000 | Enumeration service | A chatty banner and a command it does not list |
| tcp 2323 | Cleartext console | A forgotten console that reuses a password |
| udp 5353 | Lab DNS resolver | An offline resolver for the shabakah.lab zone |
| udp 9001 | UDP service | Says nothing until you write to it |

## The flags

A flag is a short code hidden where a careless admin would leave it. Find one
with the tools in the lab and send it with `netsec submit flag{...}` to earn its
points. Lesson 12 walks you to several of them.

![The flag board](docs/screenshots/ctf.png)

## The tools in the image

nmap with its scripting engine, tcpdump, ngrep, openssl, dig, whois, netcat,
socat, curl, wget, hping3, nftables, iptables, mtr and traceroute.

## Safety

The practice services are weak on purpose, so they bind to the loopback address
inside the lab and only SSH is published. Never publish their ports to a real
network. An instructor who needs them reachable on the lab's own network
interface can set `SHABAKAH_BIND=0.0.0.0`, and should then keep the lab on an
isolated network. Scan only the lab or systems you own.

## Teaching with it

Run one lab per learner, each on its own host port, and set a password per lab
with `LEARNER_PASSWORD` or a public key with `SSH_PUBKEY`. Progress lives in the
learner's home directory inside the lab, and `netsec reset --yes` clears it for
the next class.

## Building and testing

```
docker build -t shabakah:latest .
docker run -d --name shabakah --cap-add NET_ADMIN -p 2222:22 shabakah:latest
```

The lab lives under `lab/`. Lessons are markdown with a small front matter block
in `lab/lessons/<lang>/`. The guide is `lab/bin/netsec` and the practice services
are `lab/targets/targets.py`, both plain Python 3 with no dependencies.

```
sh tests/smoke.sh                       guide and live checks, no Docker needed
python3 -m unittest discover -s tests   guide strings, Arabic rules, site sync
python3 tools/lint_lessons.py           lesson parity and Arabic house rules
python3 tools/build_site.py --check     site and README match the lessons
sh tests/e2e.sh                         full run inside the built image
```

The workflow runs all of these, then solves every lesson inside the built image
before it publishes anything. New lessons, services and translations are welcome:
[CONTRIBUTING.md](CONTRIBUTING.md) says how the pieces fit, and
[SECURITY.md](SECURITY.md) how to report a security problem.

<div dir="rtl">

## شبكة بالعربية

مختبر لأمن الشبكات يعمل في بيئة Docker معزولة على جهازك وحده، فتدخل إليه ببروتوكول SSH ويأخذك مرشد بالعربية والإنجليزية في <!--ar:lesson_applied:lessons-->17 درسا تطبيقيا<!--/ar--> على خدمات تعمل داخله، وينتهي كل درس بتحد يتحقق المرشد من إجابتك عنه في الحال.

وفي المختبر <!--ar:code:flags-->6 رموز سرية<!--/ar--> تكشفها بأدواته ثم ترسلها لتجمع <!--ar:point:points-->110 نقاط<!--/ar-->، وإذا أنهيت الدروس وكشفت الرموز كلها طبع لك المرشد شهادة إتمام بالأمر `netsec certificate`.

### البدء

</div>

```
git clone https://github.com/SiteQ8/Shabakah.git
cd Shabakah
docker compose up -d --build
ssh -p 2222 learner@localhost
netsec lang ar
```

<div dir="rtl">

تدخل بكلمة المرور `shabakah` أول مرة، فاختر غيرها في المتغير `LEARNER_PASSWORD` قبل أن يشاركك أحد المختبر.

### الدروس

<!--table:ar-->
| الدرس | العنوان | الهدف |
|---|---|---|
| 01 | [طبقات الشبكة والمقابس](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/01-stack-and-sockets.md) | تعلم كيف يتصل جهازك بالشبكة، وكيف تتعرف على الخدمات التي تستمع على منافذه. |
| 02 | [التقاط الحزم وقراءتها باستخدام tcpdump](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/02-tcpdump.md) | التقط حركة الشبكة لحظة مرورها، وحدد بمرشح ما تريد الاحتفاظ به منها، ثم اقرأ ما يحمله الطلب والاستجابة. |
| 03 | [مسح المنافذ باستخدام nmap](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/03-nmap.md) | اعرف المنافذ المفتوحة على الجهاز، وافهم الفرق بين أنواع المسح ومتى تستخدم كلا منها. |
| 04 | [تعداد الخدمات وقراءة لافتاتها](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/04-enumeration.md) | تواصل مع الخدمة يدويا، واستخلص من استجاباتها تفاصيل مفيدة. |
| 05 | [استطلاع خدمات HTTP ومخاطر النص الصريح](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/05-http-cleartext.md) | افحص خدمة HTTP، وتبين بنفسك خطورة البروتوكولات التي تنقل البيانات بنص صريح. |
| 06 | [الاستطلاع بنظام أسماء النطاقات](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/06-dns.md) | استعلم عن أنواع مختلفة من السجلات، وافهم ما يكشفه نظام أسماء النطاقات من معلومات. |
| 07 | [بروتوكول TLS والشهادات الرقمية](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/07-tls.md) | افحص خدمة تعمل ببروتوكول TLS واقرأ شهادتها، ثم احكم على مدى جدارتها بالثقة. |
| 08 | [جدار الحماية على الجهاز](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/08-firewall.md) | اقرأ قواعد جدار الحماية وافهم منطقها، وتعرف على فكرة المنع الافتراضي. |
| 09 | [تحليل حركة الشبكة ورصد الهجمات](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/09-traffic-analysis.md) | ميز ملامح النشاط الشائع في حركة الشبكة الملتقطة، ومنها مسح المنافذ. |
| 10 | [الكشف والتحصين](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/10-defense.md) | اربط الدروس السابقة بعضها ببعض لتخرج منها بطريقة تفكير المدافع وخطوات ثابتة تعيدها على أي جهاز. |
| 11 | [خدمات UDP ولماذا تغيب عن المسح](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/11-udp.md) | امسح خدمة UDP وخاطبها بنفسك، وافهم لماذا يسهل أن تفوتك. |
| 12 | [من تسريب صغير إلى دخول كامل](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/12-loot-chain.md) | اتبع أثر تسريب صغير حتى تدخل النظام، كما يجري في التقييم الأمني الحقيقي. |
| 13 | [اقرأ ملف الحزم بعين المحقق](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/13-pcap-forensics.md) | افتح ملف حزم محفوظا، واعرف ما جرى من الحزم وحدها. |
| 14 | [ابحث عن الهجوم في السجلات](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/14-log-analysis.md) | اقرأ سجل الدخول، واستخرج منه هجوما تخمينيا ومصدره. |
| 15 | [حصن الباب الذي دخلت منه](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/15-ssh-hardening.md) | تعرف على الإعدادات التي تصعب مهاجمة خادم SSH، وشاهدها مطبقة في المختبر. |
| 16 | [قراءة ترويسات الأمان](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/16-security-headers.md) | اقرأ ترويسات استجابة HTTP التي تخبر المتصفح كيف يحمي مستخدميه، واعرف الغائب منها. |
| 17 | [المسح بالبرامج النصية في nmap](https://github.com/SiteQ8/Shabakah/blob/main/lab/lessons/ar/17-nmap-scripts.md) | استخدم محرك البرامج النصية في nmap لتستخرج عناوين الصفحات والشهادات ولافتات الخدمات في مسح واحد، واعرف ما يمكنك تشغيله منها بأمان. |
<!--/table-->

### الأمان

خدمات التدريب ضعيفة عمدا، فلا تستقبل اتصالا إلا من داخل المختبر، ولا تنشر منافذها على شبكة حقيقية، ويكفيك منفذ SSH كما في ملف `docker-compose.yml`.

</div>

<!-- about -->
## The author and the book

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="360" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

Shabakah is by [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait who leads security architecture at one of the largest financial institutions in the country and chairs cybersecurity risk committees in the financial sector in Kuwait and the Arabian Gulf.

Its information is used to update his textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/). The commands are tried in the lab whenever a lesson is added or one of its tools changes, so an exercise the book takes from it has been solved before it reaches the reader. It adds:

- Exercises in packet capture, port scanning and firewall rules that readers solve on their own machine (chapter 8, Network and Cloud Security, Residency and Sovereignty)
- A login record with a brute force attack in it, to follow from the first failure to the way in (chapter 19, Security Operations, Threat Intelligence and Incident Response)
- A packet capture of a small incident, from which readers work out who scanned the server (chapter 19, Security Operations, Threat Intelligence and Incident Response)
- The whole path from one small leak to a console login, as an attacker walks it (chapter 20, Offensive Security and Assurance)

The [About page](https://shabakah.3li.info/about/) shows where each of these lands in the book.

<br clear="both">

<div dir="rtl">

## عن الأداة والكتاب

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="360" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

مختبر «شبكة» يتدرب فيه طالب أمن الشبكات على جهازه، فيدخل إليه ببروتوكول SSH ويتدرج في دروسه مع مرشد يصحح إجاباته.

الأداة من إعداد [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات يقود هندسة الأمن في إحدى كبرى المؤسسات المالية في الكويت، ويرأس لجانا لمخاطر الأمن السيبراني في القطاع المالي في الكويت والخليج العربي.

تستخدم معلومات الأداة في تحديث كتابه [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/).

تجرب الأوامر في المختبر كلما أضيف إليه درس أو تغيرت أداة من أدواته، فالتمرين الذي يأخذه الكتاب منه محلول قبل أن يصل إلى القارئ.

- الطريق كله من تسريب صغير إلى الدخول من وحدة تحكم منسية، كما يمشيه المهاجم (الفصل 2، التهديدات والمهاجمون)
- تمارين على التقاط الحزم ومسح المنافذ وقواعد جدار الحماية يحلها القارئ على جهازه (الفصل 7، أمن الشبكات)
- سجل دخول فيه هجوم تخميني يتتبعه القارئ من أول محاولة فاشلة إلى الدخول (الفصل 14، مراقبة الأمن والعمليات الأمنية)
- ملف حزم لحادثة صغيرة يعرف منه القارئ أي جهاز مسح الخادم (الفصل 15، الاستجابة للحوادث والتحقيق الرقمي)

في [صفحة عن الأداة](https://shabakah.3li.info/about/ar/) موضع كل إضافة من فصول الكتاب.

<br clear="both">

</div>
<!-- /about -->

## Licence

MIT. See [LICENSE](LICENSE).
