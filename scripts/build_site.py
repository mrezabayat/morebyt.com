#!/usr/bin/env python3
"""Builds the static pages of morebyt.com into public/.

    python3 scripts/build_site.py      -> public/index.html, work/, research/, about/, contact/, consulting/, projects/, career/, 404.html

The C++ roadmap page (/career/cpp-roadmap/) has its own generator (build_roadmap.py) but uses the same
head(), header() and footer() from here.
"""
import hashlib
import re
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public"

NAME = "Mohammad Reza Bayat"
YT = "https://www.youtube.com/@morebyt"
EMAIL = "hello@morebyt.com"
KIT_ACTION = "https://app.kit.com/forms/10219372/subscriptions"
FONTS = ("https://fonts.googleapis.com/css2?family=Onest:wght@400..800"
         "&family=IBM+Plex+Mono:wght@400;500;600&display=swap")
import json as _json
from itertools import cycle
DATA = _json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
NOW = DATA["now_building"]
PLAYLIST_URL = f"https://www.youtube.com/playlist?list={NOW['playlist_id']}"
LINKS = DATA["profile"]["links"]      # links with an empty url are left out


def nb(text):
    """Keep tokens like CHIP-8 on one line."""
    return re.sub(r"\b([A-Z]+-\d+)\b", r'<span class="nb">\1</span>', escape(text))


# the logo: a rotor with one hot blade (drawn by brand/logo/make.py, outside this repo)
ROTOR = '''<path fill="#EE7B30" d="M12.00 7.80Q12.37 3.95 16.95 1.84A11.3 11.3 0 0 1 21.79 6.35Q15.75 5.22 14.14 8.38z"/><path fill="currentColor" d="M14.97 9.03Q17.95 6.57 22.68 8.32A11.3 11.3 0 0 1 22.91 14.92Q19.45 9.85 16.07 10.96z"/><path fill="currentColor" d="M16.20 12.00Q20.05 12.37 22.16 16.95A11.3 11.3 0 0 1 17.65 21.79Q18.78 15.75 15.62 14.14z"/><path fill="currentColor" d="M14.97 14.97Q17.43 17.95 15.68 22.68A11.3 11.3 0 0 1 9.08 22.91Q14.15 19.45 13.04 16.07z"/><path fill="currentColor" d="M12.00 16.20Q11.63 20.05 7.05 22.16A11.3 11.3 0 0 1 2.21 17.65Q8.25 18.78 9.86 15.62z"/><path fill="currentColor" d="M9.03 14.97Q6.05 17.43 1.32 15.68A11.3 11.3 0 0 1 1.09 9.08Q4.55 14.15 7.93 13.04z"/><path fill="currentColor" d="M7.80 12.00Q3.95 11.63 1.84 7.05A11.3 11.3 0 0 1 6.35 2.21Q5.22 8.25 8.38 9.86z"/><path fill="currentColor" d="M9.03 9.03Q6.57 6.05 8.32 1.32A11.3 11.3 0 0 1 14.92 1.09Q9.85 4.55 10.96 7.93z"/><circle cx="12" cy="12" r="2.6" fill="currentColor"/>'''
LOGO = f'<svg class="logo" viewBox="0 0 24 24" width="38" height="38" aria-hidden="true">{ROTOR}</svg>'


def asset(name):
    """URL of a file in public/assets that changes with its content, so browsers never keep an old copy."""
    return f"/assets/{name}?v={hashlib.sha256((ROOT / 'public' / 'assets' / name).read_bytes()).hexdigest()[:8]}"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def md_links(text):
    """escape text, then turn [label](url) into links"""
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', escape(text))


def profile_links(skip=()):
    return "".join(f'<a href="{escape(l["url"])}">{escape(l["label"])}</a>' for l in LINKS if l["url"] and l["label"] not in skip)


THEME_HEAD_JS = """<script>
(function(){var r=document.documentElement;r.classList.add('js');
try{var t=localStorage.getItem('morebyt-theme');if(t==='light'||t==='dark')r.dataset.theme=t;}catch(e){}
r.dataset.themeNow=r.dataset.theme||(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');})();
</script>"""

THEME_FOOT_JS = """<script>
(function(){var r=document.documentElement,b=document.querySelector('.theme-toggle'),
mq=window.matchMedia?matchMedia('(prefers-color-scheme: dark)'):{matches:false};
function now(){return r.dataset.theme||(mq.matches?'dark':'light');}
function apply(){var n=now();r.dataset.themeNow=n;
[].forEach.call(document.querySelectorAll('picture source[data-dark]'),function(s){
s.media=r.dataset.theme?(r.dataset.theme==='dark'?'all':'not all'):'(prefers-color-scheme: dark)';});
if(b){b.setAttribute('aria-label',n==='dark'?'Switch to light mode':'Switch to dark mode');b.title=b.getAttribute('aria-label');}}
if(b)b.addEventListener('click',function(){var next=now()==='dark'?'light':'dark';r.dataset.theme=next;
try{localStorage.setItem('morebyt-theme',next);}catch(e){}apply();});
if(mq.addEventListener)mq.addEventListener('change',apply);apply();
var m=document.querySelector('.menu-btn'),n=document.getElementById('nav');
if(m&&n){var set=function(o){n.classList.toggle('open',o);m.setAttribute('aria-expanded',o);m.setAttribute('aria-label',o?'Close menu':'Open menu');};
m.addEventListener('click',function(){set(m.getAttribute('aria-expanded')!=='true');});
n.addEventListener('click',function(e){if(e.target.closest('a'))set(false);});
document.addEventListener('click',function(e){if(!n.contains(e.target)&&!m.contains(e.target))set(false);});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){set(false);m.focus();}});}
})();
</script>"""

TOGGLE_BUTTON = ('<button class="theme-toggle" type="button" aria-label="Switch colour theme">'
    '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>'
    '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg></button>')

MENU_BUTTON = ('<button class="menu-btn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<path class="bars" d="M4 7h16M4 12h16M4 17h16"/><path class="x" d="M6 6l12 12M18 6 6 18"/></svg></button>')


def head(title, description, path, extra_css="", og_image=None, og_image_alt=None, og_type="website"):
    url = "https://morebyt.com" + path
    css = f'<link rel="stylesheet" href="{asset("site.css")}">' + (
        f'\n<link rel="stylesheet" href="{extra_css}">' if extra_css else "")
    if not og_image:
        og_image, og_image_alt = "/assets/og-home.png", f"{NAME}, computational engineer"
    if og_image:
        img = og_image if og_image.startswith("http") else "https://morebyt.com" + og_image
        css += (f'\n<meta property="og:image" content="{img}">'
                '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
                f'\n<meta property="og:image:alt" content="{escape(og_image_alt or title)}">'
                '\n<meta name="twitter:card" content="summary_large_image">'
                f'\n<meta name="twitter:image" content="{img}">')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{THEME_HEAD_JS}
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#F7F8FC" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0C0F22" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
{css}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>"""


def header(current):
    items = [("/omsys", "OMSYS"), ("/work", "Work"), ("/research", "Research"), ("/projects", "Projects"),
             ("/blog", "Blog"), ("/about", "About"), ("/contact", "Contact")]
    cur = ' aria-current="page"'
    # Internal links end in "/" so they don't go through a 308 redirect first.
    links = "".join(f'<a href="{h}/"{cur if h == current else ""}>{n}</a>' for h, n in items)
    return f"""<header class="site-head"><div class="wrap">
  <a class="mark" href="/">{LOGO}{NAME}</a>
  <div class="head-right">{TOGGLE_BUTTON}{MENU_BUTTON}<nav class="nav" id="nav" aria-label="Main">{links}</nav></div>
</div></header>"""


def footer(contact=True):
    """contact=False leaves out the email block, on the page that already is the contact page."""
    first = (f'<div><h2>Contact</h2><a class="mail" href="mailto:{EMAIL}">{EMAIL}</a></div>' if contact else
             f'<div class="plain">{NAME}<br>Computational engineer</div>')
    return f"""<footer class="site-foot"><div class="wrap"><div class="foot">
  {first}
  <nav aria-label="Profiles">{profile_links()}</nav>
  <nav aria-label="More on this site"><a href="/career/cpp-roadmap/">C++ Roadmap 2027</a><a href="/career/">Career guides</a><a href="/consulting/">C++ consulting</a><a href="/feed.xml">RSS feed</a></nav>
</div></div></footer>
{THEME_FOOT_JS}
</body>
</html>
"""


def signup(field_id, button="Send me the roadmap", label="Your email",
           fine="Free. You get the one-page C++ Roadmap 2027 checklist, then an email when a new video or post is out. Unsubscribe any time."):
    return f"""<form class="signup" action="{KIT_ACTION}" method="post">
  <label for="{field_id}">{label}</label>
  <div class="row">
    <input id="{field_id}" name="email_address" type="email" autocomplete="email" required placeholder="you@example.com">
    <button class="btn btn-primary" type="submit">{button}</button>
  </div>
  <p class="fine">{fine}</p>
</form>"""


# ------------------------------------------------------------------ home
MESH_CSS = """
<style>
figure{margin:0;display:flex;flex-direction:column;justify-content:space-between}
.mesh{display:block;width:100%;height:auto;font-family:var(--sans)}
.tri{stroke:#fff}
:root[data-theme-now="dark"] .tri{stroke:var(--tile)}
.mesh .ln{stroke:var(--ink)}
.mesh .soft{stroke:var(--ink-2)}
.mesh .fill{fill:var(--ink)}
.mesh .note{fill:var(--ink-2)}
.mesh .curve{stroke-dasharray:1;animation:draw 1.4s ease-out}
.mesh .area{animation:fade .8s 1s ease-out backwards}
@keyframes draw{from{stroke-dashoffset:1}}
@keyframes fade{from{opacity:0}}
figcaption{font-size:15px;line-height:1.5;color:var(--ink-2);margin-top:16px}
</style>"""

HOME_CSS = """
<style>
.intro{display:flex;flex-direction:column;justify-content:space-between;padding:clamp(28px,4vw,60px)}
.intro h1{font-size:clamp(38px,4.9vw,76px);line-height:1.02}
.intro .lede{font-size:19px;line-height:1.55;margin:32px 0;max-width:56ch}
.actions{gap:12px 24px}
.om dl{margin:24px 0;display:grid;gap:14px}
.om dt{font-weight:650}
.om dd{margin:0}
.col{display:flex;flex-direction:column}
.col > :last-child{margin-top:auto;padding-top:22px}
#work > div{flex:1;display:flex;flex-direction:column;justify-content:space-between}
.about .actions{margin:0}
</style>"""


def latest_posts(n):
    """The newest posts, read from the front matter in content/blog (drafts are skipped)."""
    posts = []
    for f in (ROOT / "content" / "blog").glob("*/index.md"):
        front = f.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        meta = {k: v.strip().strip("\"'") for k, v in re.findall(r"^(\w+):(.*)$", front, re.M)}
        if meta.get("draft") != "true":
            posts.append((date.fromisoformat(meta["date"]), f.parent.name, meta["title"]))
    return sorted(posts, reverse=True)[:n]


def software(s):
    """The box under a job for the software built there."""
    links = "".join(f'<a href="{escape(l["url"])}">{escape(l["label"])}</a>' for l in s["links"])
    points = "".join(f"<li>{escape(x)}</li>" for x in s["points"])
    return (f'<div class="soft"><span class="tile"><img src="/assets/logos/{escape(s["logo"])}" alt="" loading="lazy"></span>'
            f'<div><h4>{escape(s["name"])}</h4><p>{escape(s["text"])}</p><ul>{points}</ul><p class="links">{links}</p></div></div>')


def rows(items, text=True):
    """Work or education entries; text=False leaves out the descriptions."""
    return "".join(
        (f'<div class="job has-logo"><span class="tile"><img src="/assets/logos/{escape(j["logo"])}" alt="" loading="lazy"></span>' if j.get("logo") else '<div class="job">')
        + f'<h3>{escape(j["company"])}</h3>'
        + (f'<span class="dates">{escape(j["dates"])}</span>' if j.get("dates") else "")
        + f'<span class="role">{escape(j["role"])}</span>'
        + (f'<p>{md_links(j["text"])}</p>' if text and j.get("text") else "")
        + (software(j["software"]) if text and j.get("software") else "") + "</div>"
        for j in items)


def paper(p, authors=False):
    who = f'<span>{escape(p["authors"])}</span>' if authors else ""
    # drawn by tools/paper_drawings.py
    art = (ROOT / "content" / "research" / f'{p["drawing"]}.svg').read_text(encoding="utf-8").strip().replace("<svg ", '<svg class="sketch" aria-hidden="true" ', 1)
    return f'<li class="paper">{art}<div><a href="https://doi.org/{escape(p["doi"])}">{escape(p["title"])}</a>{who}<span>{escape(p["where"])}</span></div></li>'


def home():
    me = DATA["profile"]
    jobs = rows(DATA["work"], text=False)
    by_doi = {p["doi"]: p for g in DATA["research"]["groups"] for p in g["papers"]}
    papers = "".join(paper(by_doi[doi]) for doi in DATA["research"]["home"])
    posts = "".join(f'<li><a href="/blog/{slug}/">{escape(title)}</a><span>{d.day} {d:%B %Y}</span></li>'
                    for d, slug, title in latest_posts(4))
    # OMSYS has its own tile, and the last one isn't out yet
    built = "".join(f'<li><a href="/projects/#{slug(p["name"])}">{nb(p["name"])}</a><span>{escape(p["status"])}</span></li>'
                    for p in DATA["projects"] if p.get("links") and p["name"] != "OMSYS")
    facts = "".join(f'<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>' for k, v in DATA["omsys"]["facts"])
    ld = _json.dumps({"@context": "https://schema.org", "@type": "Person", "name": NAME, "url": "https://morebyt.com/",
                      "image": "https://morebyt.com/assets/portrait.jpg",
                      "sameAs": [l["url"] for l in LINKS if l["url"]]}, ensure_ascii=False)
    page = head(f"{NAME}, computational engineer", me["description"], "/")
    page = page.replace("</head>", f'<script type="application/ld+json">{ld}</script>\n</head>')
    mesh = (ROOT / "content" / "home" / "le1.svg").read_text(encoding="utf-8").strip()
    return (page + MESH_CSS + HOME_CSS + header("/") + f"""
<main id="main"><div class="wrap tiles">
<section class="t t7 indigo intro">
  <h1>{escape(me["headline"])}</h1>
  <div><p class="lede">{escape(me["intro"])}</p>
  <div class="actions"><a class="btn btn-primary" href="/contact/">Get in touch</a>{profile_links(skip=("YouTube",))}</div></div>
</section>
<figure class="t t5 pink">{mesh}
  <figcaption>{md_links(me["figure_caption"])}</figcaption></figure>

<section class="t t5 yellow om" id="omsys">
  <h2>{escape(DATA["omsys"]["title"])}</h2>
  <p>{escape(DATA["omsys"]["text"])}</p><dl>{facts}</dl>
  <p class="actions"><a href="/omsys/">More about OMSYS</a><a href="{escape(DATA["omsys"]["url"])}">See it on GitHub</a></p>
</section>

<section class="t t7 lilac col" id="work">
  <h2>Work</h2>
  <div>{jobs}</div><p><a href="/work/">What I did in each job</a></p>
</section>

<section class="t t7 blue col" id="research">
  <h2>Research</h2>
  <ul class="items">{papers}</ul><p><a href="/research/">All papers</a></p>
</section>

<section class="t t5 green col" id="blog">
  <h2>Blog</h2>
  <ul class="items">{posts}</ul><p><a href="/blog/">All posts</a></p>
</section>

<section class="t t7 pink about" id="about">
  <img src="/assets/portrait.jpg" width="660" height="825" loading="lazy" alt="{NAME}">
  <div><h2>About</h2><p>{md_links(me["about"]["short"])}</p><p><a href="/about/">More about me</a></p></div>
</section>

<section class="t t5 peach col" id="projects">
  <h2>Projects</h2>
  <ul class="items">{built}</ul><p><a href="/projects/">All projects</a></p>
</section>
</div></main>
""" + footer())


PAGE_CSS = """
<style>
.services{list-style:none;margin:0;padding:0;display:contents}
.services h2{font-size:24px;margin-bottom:var(--s2)}
.services p{margin:0;color:var(--ink-2)}
.services .fit{margin-top:var(--s2);font-size:16px}
.steps{margin:0;padding-left:1.4em;max-width:var(--measure)}
.steps li{margin-bottom:var(--s2);padding-left:6px}
.steps li::marker{color:var(--ink-2)}
.aside{grid-column:1/-1;margin:8px 16px}
.story p,.block > p{max-width:var(--measure)}
.contact{margin:0}
.contact div{display:grid;grid-template-columns:160px minmax(0,1fr);padding:16px 0;border-top:1px solid var(--rule)}
.contact div:first-child{border-top:0;padding-top:0}
.contact div:last-child{padding-bottom:0}
.contact dt{color:var(--ink-2)}
.contact dd{margin:0;overflow-wrap:anywhere}
@media (max-width:560px){.contact div{grid-template-columns:1fr}}
</style>"""

SERVICES = [
    ("C++ code review",
     "I read your code or your pull requests and send back what I'd change and why: ownership and lifetimes, error handling, design, and where modern C++ makes it simpler.",
     "For teams who want a second pair of senior eyes, or solo developers shipping something that matters."),
    ("Performance and debugging",
     "Slow builds, slow programs, crashes that only happen in production, memory that keeps growing. I measure first, find the cause with profilers and sanitizers, and show you the fix.",
     "For a specific problem you've been stuck on."),
    ("One-to-one mentoring",
     "Video calls about what you're learning or building: reviewing your projects, planning what to learn next, or practising for C++ interviews.",
     "For learners and junior engineers."),
    ("Team workshops",
     "Hands-on sessions on modern C++, memory and object lifetime, or how the machine runs your code. Built around your codebase where possible.",
     "For teams moving to modern C++ or onboarding new people."),
]


def lead(title, text, tone, extra=""):
    """The coloured tile that opens a page."""
    return f'<header class="t lead {tone}"><h1>{title}</h1><p class="lede">{text}</p>{extra}</header>'


def simple_page(title, description, path, body, css=""):
    return (head(f"{title} | {NAME}", description, path + "/") + PAGE_CSS + css + header(path) + f"""
<main id="main"><div class="wrap tiles">
{body}
</div></main>
""" + footer(contact=path != "/contact"))


def work():
    return simple_page("Work", "Where Mohammad Reza Bayat has worked: Cisco ThousandEyes, V-Nova, Siemens, UPC Barcelona and MAPNA Generator.", "/work", f"""
  {lead("Work", escape(DATA["profile"]["work_intro"]), "lilac")}
  <div class="t">{rows(DATA["work"])}</div>""")


def research():
    r = DATA["research"]
    groups = "".join(f'<section class="t block"><h2>{escape(g["name"])}</h2><ul class="items two">{"".join(paper(p, authors=True) for p in g["papers"])}</ul></section>'
                     for g in r["groups"])
    return simple_page("Research", "Papers by Mohammad Reza Bayat on pH-sensitive hydrogels, fluid-solid interaction and composite shells under impact.", "/research", f"""
  {lead("Research", escape(r["text"]), "blue", f'<p style="margin:20px 0 0"><a href="{escape(r["all"])}">Citations and the full list on Google Scholar</a></p>')}
  {groups}
  <p class="aside muted">The drawings are simple sketches of what each paper is about, not figures from the papers.</p>""")


def about():
    me = DATA["profile"]
    a = me["about"]
    paras = lambda s: "".join(f"<p>{md_links(x)}</p>" for x in s["text"])
    # wide tiles for the longer texts; colours follow the topic where there is one
    looks = ("t7 blue", "t5 peach", "t7 lilac", "t5 yellow", "t7 green")
    story = "".join(f'<section class="t {look} block story"><h2>{escape(s["title"])}</h2>{paras(s)}</section>'
                    for s, look in zip(a["sections"], looks, strict=True))
    return simple_page("About", "Mohammad Reza Bayat: from hydrogels and power-plant generators to parallel simulation code, software engineering and OMSYS.", "/about", f"""
  <div class="t lead pink about">
    <img src="/assets/portrait.jpg" width="660" height="825" alt="{NAME}">
    <div><h1>About</h1><p class="lede">{escape(a["lede"])}</p></div>
  </div>
  {story}
  <section class="t t5 pink block"><h2>Languages</h2><p>{escape(me["languages"])}</p></section>
  <section class="t block"><h2>Education</h2><p class="muted">{escape(DATA["education"]["text"])}</p>{rows(DATA["education"]["items"])}</section>""")


OMSYS_CSS = """
<style>
.links{display:flex;flex-wrap:wrap;gap:8px 24px;margin:24px 0 0}
.lead .status{margin:20px 0 0;font-weight:600}
.case pre{margin:0;padding:20px 22px;background:var(--panel);border-radius:18px;overflow-x:auto;font:14px/1.65 var(--mono)}
.case .k{color:var(--hl-kw)}.case .c{color:var(--hl-com)}
.session ol{list-style:none;margin:32px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.session li{display:grid;grid-template-rows:subgrid;grid-row:span 2;gap:10px}
.session p{margin:0}
.session li p{padding:16px 18px;border-radius:20px;font-size:16px;line-height:1.45}
.session .who{display:block;font-size:14px;margin-bottom:4px;opacity:.85}
.session .ask{border:1.5px solid rgb(255 255 255 / .45);border-bottom-left-radius:4px;align-self:end}
.session .reply{background:var(--yellow-lit);color:#161B3D;border-top-left-radius:4px}
.session .reply.no{background:#FFC9BF}
.session .more{margin-top:28px}
.checks{margin:0;padding-left:1.2em}.checks li{margin-bottom:10px}
.engines{margin:24px 0 0}
.engines div{display:grid;grid-template-columns:130px minmax(0,1fr);gap:4px 16px;padding:13px 0;border-top:1px solid var(--rule)}
.engines dt{font-weight:650}.engines dd{margin:0}
.steps-done{list-style:none;margin:24px 0 0;padding:0}
.steps-done li{display:grid;grid-template-columns:72px minmax(0,1fr);gap:14px;padding-bottom:16px;align-items:start}
.steps-done b,.steps-done span{display:block}.steps-done span{color:var(--ink-2)}
.steps-done i{font:600 14px/1 var(--sans);text-align:center;padding:7px 0;border-radius:99px;border:1.5px solid var(--ink)}
.steps-done .done i{background:var(--ink);color:var(--tile)}
@media (max-width:900px){.session ol{grid-template-columns:1fr;gap:22px}.session .ask{margin-right:32px}.session .reply{margin-left:32px}}
@media (max-width:560px){.engines div{grid-template-columns:1fr}}
</style>"""


def yaml_colours(text):
    """Colour the comments and keys of a small YAML file."""
    lines = []
    for line in escape(text.rstrip(), quote=False).split("\n"):
        if line.lstrip().startswith("#"):
            lines.append(f'<span class="c">{line}</span>')
        else:
            lines.append(re.sub(r"(?<![\w/])([a-z_]+)(?=:(?:\s|$))", r'<span class="k">\1</span>', line))
    return "\n".join(lines)


def omsys():
    o, me = DATA["omsys"], DATA["profile"]
    p = o["page"]
    # the case file and the session are from omsys's own docs/agents/transcripts/le1.md
    case = yaml_colours((ROOT / "content" / "omsys" / "le1.yaml").read_text(encoding="utf-8"))
    mesh = (ROOT / "content" / "home" / "le1.svg").read_text(encoding="utf-8").strip()
    steps = "".join(f'<li><p class="ask"><span class="who">Agent</span>{escape(a)}</p>'
                    f'<p class="reply{" no" if b.startswith("Refused") else ""}"><span class="who">OMSYS</span>{escape(b)}</p></li>' for a, b in p["session"]["steps"])
    checks = "".join(f"<li>{escape(x)}</li>" for x in p["checks"]["items"])
    engines = "".join(f"<div><dt>{escape(a)}</dt><dd>{md_links(b)}</dd></div>" for a, b in p["engines"]["rows"])
    done = p["roadmap"]["done"]
    road = "".join(f'<li{" class=\"done\"" if n < done else ""}><i>{"Done" if n < done else "Next" if n == done else "Later"}</i>'
                   f"<div><b>{escape(a)}</b><span>{escape(b)}</span></div></li>" for n, (a, b) in enumerate(p["roadmap"]["items"]))
    why = "".join(f"<p>{escape(x)}</p>" for x in p["why"]["text"])
    more, more_url = p["session"]["link"]
    links = f'<p class="status">{escape(p["status"])}</p><p class="links"><a href="{escape(o["url"])}">See OMSYS on GitHub</a><a href="{escape(o["site"])}">Read the documentation</a></p>'
    return simple_page("OMSYS", "OMSYS is an open-source tool that lets an AI agent run engineering simulations on real solvers, and checks every result.", "/omsys", f"""
  {lead(escape(o["title"]), escape(o["text"]), "yellow", links)}
  <section class="t t7 case"><h2>{escape(p["case"]["title"])}</h2><p>{escape(p["case"]["text"])}</p><pre tabindex="0" aria-label="The case file"><code>{case}</code></pre></section>
  <figure class="t t5 pink">{mesh}<figcaption>{md_links(me["figure_caption"])}</figcaption></figure>
  <section class="t indigo session"><h2>{escape(p["session"]["title"])}</h2><p class="lede">{escape(p["session"]["text"])}</p>
    <ol>{steps}</ol><p class="more"><a href="{escape(more_url)}">{escape(more)}</a></p></section>
  <section class="t t5 lilac"><h2>{escape(p["checks"]["title"])}</h2><ul class="checks">{checks}</ul></section>
  <section class="t t7 blue"><h2>{escape(p["engines"]["title"])}</h2><p>{escape(p["engines"]["text"])}</p><dl class="engines">{engines}</dl></section>
  <section class="t t7 green"><h2>{escape(p["roadmap"]["title"])}</h2><p>{escape(p["roadmap"]["text"])}</p><ol class="steps-done">{road}</ol></section>
  <section class="t t5 peach"><h2>{escape(p["why"]["title"])}</h2>{why}</section>""", MESH_CSS + OMSYS_CSS)


def contact():
    me = DATA["profile"]
    phone = me.get("phone")
    lines = [("Email", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')]
    if phone:
        lines.append(("Phone", f'<a href="tel:{phone.replace(" ", "")}">{phone}</a>'))
    lines += [(l["label"], f'<a href="{escape(l["url"])}">{escape(re.sub("^https://(www[.])?", "", l["url"]).split("?")[0])}</a>') for l in LINKS if l["url"]]
    return simple_page("Contact", "How to reach Mohammad Reza Bayat.", "/contact", f"""
  {lead("Contact", escape(me["contact"]), "indigo")}
  <dl class="t contact">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in lines)}</dl>""")


def consulting():
    svc = "".join(f'<li class="t t6 {tone}"><h2>{escape(n)}</h2><p>{escape(d)}</p><p class="fit">{escape(f)}</p></li>'
                  for (n, d, f), tone in zip(SERVICES, ("lilac", "yellow", "peach", "blue"), strict=True))
    subject = "C%2B%2B%20help"
    return (head(f"C++ consulting and mentoring | {NAME}",
                 "C++ code review, performance and debugging, one-to-one mentoring and team workshops from Mohammad Reza Bayat, a senior software engineer.",
                 "/consulting/") + PAGE_CSS + header("/consulting") + f"""
<main id="main"><div class="wrap tiles">
  <header class="t lead indigo"><h1>C++ help from a working engineer</h1>
  <p class="lede">I'm Mohammad Reza Bayat, a computational engineer. I've written C++ for finite element solvers, low-latency video and engineering software. If you're stuck on a C++ problem, or want someone to check your work, I can help.</p></header>
  <ul class="services">{svc}</ul>

  <section class="t" aria-labelledby="how-h">
    <h2 id="how-h">How it works</h2>
    <ol class="steps">
      <li>Email me what you need: a few lines about the code, the problem and your deadline.</li>
      <li>We have a short call to check I'm the right person for it.</li>
      <li>I send a fixed price and a date. You only pay for what we agreed.</li>
    </ol>
    <div class="actions" style="margin-top:var(--s4)">
      <a class="btn btn-primary" href="mailto:{EMAIL}?subject={subject}">Email {EMAIL}</a>
    </div>
  </section>
</div></main>
""" + footer())


PROJECT_ICONS = {
    "mesh": '<ellipse cx="60" cy="55" rx="48" ry="40"/><ellipse cx="60" cy="55" rx="22" ry="12"/>'
            '<path d="M38 55 12 55M82 55h26M60 43V15M60 67v28M44 47 26 27M76 47l18-20M44 63 26 83M76 63l18 20M26 27l34 16 34-16M26 83l34-16 34 16M26 27 38 55 26 83M94 27 82 55l12 28" stroke-width="1.1"/>'
            '<circle class="acc" cx="38" cy="55" r="4" stroke="none"/><circle class="acc" cx="82" cy="55" r="4" stroke="none"/>',
    "frames": "".join(f'<rect x="{10 + i * 17}" y="{70 - h}" width="12" height="{h}" rx="1"/>' for i, h in enumerate((52, 18, 24, 46, 16, 22)))
              + '<path d="M8 82h104M16 78v8M33 78v8M50 78v8M67 78v8M84 78v8M101 78v8" stroke-width="1.2"/><rect class="acc" x="61" y="92" width="12" height="6" stroke="none"/>',
    "chip8": '<rect x="18" y="14" width="84" height="50" rx="3"/><rect x="28" y="30" width="4" height="14" fill="currentColor" stroke="none"/><rect x="88" y="38" width="4" height="14" fill="currentColor" stroke="none"/><rect class="acc" x="58" y="36" width="5" height="5" stroke="none"/><path d="M60 18v42" stroke-dasharray="2 4" stroke-width="1.2"/>'
             + "".join(f'<rect x="{30 + c * 16}" y="{74 + r * 13}" width="12" height="9" rx="1" stroke-width="1.2"/>' for r in range(2) for c in range(4)),
    "csmap": '<circle cx="60" cy="54" r="10"/><circle cx="22" cy="24" r="7"/><circle cx="98" cy="22" r="7"/><circle cx="20" cy="88" r="7"/><circle cx="100" cy="90" r="7"/><circle cx="60" cy="12" r="5"/>'
             '<path d="M52 47 28 29M68 47l24-19M52 61 26 83M68 61l26 24M60 44V17M29 23l26-9M65 14l26 6" stroke-width="1.3"/><circle class="acc" cx="60" cy="54" r="5" stroke="none"/>',
    "chess": "".join(f'<rect x="{20 + c * 20}" y="{12 + r * 20}" width="20" height="20"' + (' fill="currentColor" fill-opacity=".14"' if (r + c) % 2 else "") + "/>" for r in range(4) for c in range(4))
             + '<path class="acc" d="M74 70l14-16" stroke-width="3"/><circle class="acc" cx="90" cy="52" r="4" stroke="none"/>',
}

PROJECTS_CSS = """
<style>
.plist{list-style:none;margin:0;padding:0;display:contents}
.plist > li{display:grid;grid-template-columns:132px minmax(0,1fr);gap:24px;align-items:start}
.picon{background:var(--panel);border-radius:18px;aspect-ratio:12/11;color:var(--line);padding:14px}
.picon svg{display:block;width:100%;height:100%}
.picon .acc{fill:var(--amber)} .picon path.acc{stroke:var(--amber);fill:none}
.plist h2{font-size:clamp(20px,2.4vw,24px);margin:0 0 6px}
.plist .st{font:500 14px var(--sans);color:var(--good);margin:0 0 10px}
.plist .eps{margin:0 0 14px;padding-left:1.3em;font-size:16px}
.plist .eps li{display:list-item;border:0;padding:2px 0}
.plist p{max-width:68ch;color:var(--ink-2)}
.plist .links{display:flex;flex-wrap:wrap;gap:8px 20px;font:500 15px var(--sans);margin:0}
@media (max-width:640px){.plist > li{grid-template-columns:1fr;gap:var(--s3)}.picon{width:112px}}
</style>"""


EPISODES = '<ol class="eps">' + "".join(
    f'<li><a href="https://www.youtube.com/watch?v={e["id"]}&amp;list={NOW["playlist_id"]}">{escape(e["title"])}</a></li>'
    for e in NOW["episodes"]) + "</ol>"


def projects():
    items = []
    tones = cycle(("yellow", "lilac", "blue", "peach", "pink", "green"))
    for pr, tone in zip(DATA["projects"], tones):
        icon = (f'<div class="picon logo-tile"><img src="/assets/logos/{escape(pr["logo"])}" alt="" loading="lazy"></div>' if pr.get("logo") else
                f'<div class="picon"><svg viewBox="0 0 120 110" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">{PROJECT_ICONS.get(pr.get("icon"), PROJECT_ICONS["chip8"])}</svg></div>')
        links = "".join(f'<a href="{escape(l["url"])}">{escape(l["label"])}</a>' for l in pr.get("links", []))
        items.append(
            f'<li class="t t6 {tone}" id="{slug(pr["name"])}">{icon}'
            f'<div><h2>{nb(pr["name"])}</h2><p class="st">{escape(pr["status"])}</p><p>{escape(pr["text"])}</p>'
            + (EPISODES if pr.get("show_episodes") else "")
            + (f'<p class="links">{links}</p>' if links else "") + "</div></li>")
    return (head(f"Projects | {NAME}",
                 "Software by Mohammad Reza Bayat: OMSYS for engineering simulation, the hiperlife finite element library, MediaXray for video streams, a CHIP-8 emulator in C++ and more.",
                 "/projects/") + PROJECTS_CSS + header("/projects") + f"""
<main id="main"><div class="wrap tiles">
  {lead("Projects", "Things I've built or am building in the open. The code is public, so you can read it and run it.", "indigo")}
  <ul class="plist">{"".join(items)}</ul>
</div></main>
""" + footer())


CAREER_CSS = """
<style>
.clist{list-style:none;margin:0;padding:0;display:contents}
.clist h2{font-size:clamp(20px,2.4vw,24px);margin:0 0 6px}
.clist h2 a{color:var(--ink);text-decoration:none}
.clist h2 a:hover{text-decoration:underline}
.clist .st{font:500 14px var(--sans);color:var(--good);margin:0 0 10px}
.clist p{max-width:68ch;color:var(--ink-2)}
</style>
"""


def career():
    items = "".join(
        f'<li class="t t6 {tone}"><h2><a href="{escape(c["url"])}">{nb(c["name"])}</a></h2><p class="st">{escape(c["status"])}</p><p>{escape(c["text"])}</p></li>'
        for c, tone in zip(DATA.get("career", []), cycle(("yellow", "lilac"))))
    return (head(f"Career guides | {NAME}",
                 "Plans and roadmaps for growing as a software engineer: the free C++ Roadmap 2027 and project lists for experienced engineers.",
                 "/career/") + CAREER_CSS + header("/career") + f"""
<main id="main"><div class="wrap tiles">
  {lead("Career guides", "Plans for getting a job in systems programming and getting better once you have one. Each one comes from what I've seen working as a software engineer.", "green")}
  <ul class="clist">{items}</ul>
</div></main>
""" + footer())


def not_found():
    page = head(f"Page not found | {NAME}", "This page doesn't exist.", "/404")
    page = re.sub(r'<link rel="canonical"[^>]*>\n', '<meta name="robots" content="noindex">\n', page)
    page = re.sub(r'<meta property="og:url"[^>]*>\n', "", page)
    return (page + PAGE_CSS + header("") + """
<main id="main"><div class="wrap tiles"><div class="t lead indigo">
  <h1>Nothing at this address</h1>
  <p class="lede" style="margin-bottom:28px">The page may have moved, or the link has a typo.</p>
  <div class="actions"><a class="btn btn-primary" href="/">Go to the home page</a><a class="btn btn-ghost" href="/career/cpp-roadmap/">C++ roadmap</a></div>
</div></div></main>
""" + footer())


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
<style>svg{color:#3557E0}@media (prefers-color-scheme:dark){svg{color:#A9BCFF}}</style>""" + ROTOR + "</svg>"


def new_tabs(html):
    """Make links to other sites open in a new tab; links inside morebyt.com stay in the same one."""
    def fix(m):
        tag = re.sub(r'\s(?:target|rel)="[^"]*"', "", m.group(0))
        return tag[:-1] + ' target="_blank" rel="noopener">'
    return re.sub(r'<a\b[^>]*\bhref="https?://(?!(?:www\.)?morebyt\.com)[^>]*>', fix, html)


def write(rel, text):
    p = PUB / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(new_tabs(text), encoding="utf-8")
    print("built", p.relative_to(ROOT))


if __name__ == "__main__":
    write("index.html", home())
    for name, page in (("work", work), ("omsys", omsys), ("research", research), ("about", about), ("contact", contact)):
        write(f"{name}/index.html", page())
    write("consulting/index.html", consulting())
    write("projects/index.html", projects())
    write("career/index.html", career())
    # blog/index.html is built by build_blog.py
    write("404.html", not_found())
    write("assets/favicon.svg", FAVICON)
