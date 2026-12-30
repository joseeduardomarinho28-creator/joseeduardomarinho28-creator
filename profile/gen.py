"""Builds the profile SVGs. Usage: python profile/gen.py  (GH_TOKEN enables the activity cards).
Only public data is read. Standard library only; fonts and portrait are embedded in each SVG,
because GitHub blocks external resources inside images."""
import base64, datetime as dt, json, os, random, textwrap, urllib.request
from html import escape
from pathlib import Path

USER = "joseeduardomarinho28-creator"
OUT = Path(__file__).parent
BG, LINE, TXT, MUTED = "#0f0b0b", "#3b2523", "#f6ede1", "#b9a79b"
RED, DEEP, EMBER, GOLD = "#b4232d", "#4a1015", "#ec6a5e", "#e0b35c"     # EMBER is the red that stays readable as text
SERIF, ITALIC, SANS = "Display,Georgia,serif", "DisplayItalic,Georgia,serif", "Text,'Segoe UI',Arial,sans-serif"
FONTS = {"Display": "serif", "DisplayItalic": "serif-italic", "Text": "sans"}  # avoid CSS generic names: "Serif" would match serif

def b64(path):
    return base64.b64encode((OUT / path).read_bytes()).decode()

def text(x, y, s, size=16, fill=TXT, font=SANS, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(s)}</text>'

def save(name, w, h, title, body, css=""):
    faces = "".join(f"@font-face{{font-family:{fam};font-weight:400 700;src:url(data:font/woff2;base64,{b64(f'fonts/{file}.woff2')}) format('woff2')}}"
                    for fam, file in FONTS.items() if f'font-family="{fam},' in body)
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
                            f'<title>{escape(title)}</title><style>{faces}{css}</style>{body}</svg>', encoding="utf-8")

def panel(w, h, rx=16):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{BG}" stroke="{LINE}"/>'

def header():
    w, h = 880, 420
    arch = lambda x, y, aw, ah: f"M{x} {y+ah}V{y+aw/2}A{aw/2} {aw/2} 0 0 1 {x+aw} {y+aw/2}V{y+ah}"
    body = ('<defs><radialGradient id="g" cx=".82" cy=".3" r=".75"><stop stop-color="#8d1a23"/><stop offset=".5" stop-color="#3a0f13"/>'
            f'<stop offset="1" stop-color="{BG}"/></radialGradient><clipPath id="a"><path d="{arch(604, 58, 208, 312)}Z"/></clipPath></defs>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="url(#g)" stroke="{LINE}"/>')
    body += text(52, 158, "Eduardo", 88, font=SERIF, extra='letter-spacing="-1.5"')
    body += text(52, 244, "Marinho", 88, GOLD, ITALIC, extra='letter-spacing="-1.5"')
    body += text(56, 306, "Computer Science student", 26, weight=600)
    body += text(56, 342, "João Pessoa, Brazil", 23, MUTED)
    body += f'<image href="data:image/jpeg;base64,{b64("portrait.jpg")}" x="604" y="58" width="208" height="312" clip-path="url(#a)" preserveAspectRatio="xMidYMid slice"/>'
    body += f'<path d="{arch(604, 58, 208, 312)}Z" fill="none" stroke="{GOLD}" stroke-width="2"/>'
    body += f'<path class="draw" pathLength="1" d="{arch(588, 42, 240, 328)}" fill="none" stroke="{GOLD}" stroke-opacity=".55"/>'
    css = ("@media (prefers-reduced-motion:no-preference){.draw{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.16,1,.3,1) both}}"
           "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}")
    save("header.svg", w, h, "Eduardo Marinho, Computer Science student in João Pessoa, Brazil", body, css)

def link(slug, label):
    w = 200
    body = f'<rect x="1" y="1" width="{w-2}" height="46" rx="8" fill="{DEEP}" stroke="{GOLD}"/>' + text(w/2, 30, label, 17, TXT, weight=600, extra='text-anchor="middle"')
    save(f"link-{slug}.svg", w, 48, label, body)

def chapter(n, slug, name, line):
    body = panel(880, 118) + text(40, 78, f"{n:02d}", 46, GOLD, ITALIC) + text(118, 78, name, 46, font=SERIF, extra='letter-spacing="-.5"')
    body += text(840, 74, line, 24, MUTED, ITALIC, extra='text-anchor="end"')
    save(f"chapter-{slug}.svg", 880, 118, f"{n:02d} {name}: {line}", body)

# Abstract cover drawings, one per project. They illustrate the subject and carry no data.
def art_tatic():
    s = f'<g fill="none" stroke="{TXT}" stroke-opacity=".3"><path d="M45 16H385V124H45ZM215 16V124M45 42H90V98H45M385 42H340V98H385"/><circle cx="215" cy="70" r="24"/></g>'
    for d, x, y in [("M70 110C120 60 160 120 232 52", 232, 52), ("M120 30C170 40 210 100 300 88", 300, 88), ("M250 114C290 110 300 40 362 34", 362, 34)]:
        s += f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="5" fill="{GOLD}"/>'
    return s

def art_scouting():
    r, s = random.Random(7), f'<path d="M45 16V124H385" fill="none" stroke="{TXT}" stroke-opacity=".35"/>'
    for cx, cy, color in [(125, 92, TXT), (215, 72, EMBER), (318, 46, GOLD)]:
        s += "".join(f'<circle cx="{r.gauss(cx, 23):.0f}" cy="{min(116, max(20, r.gauss(cy, 11))):.0f}" r="4" fill="{color}" fill-opacity=".85"/>' for _ in range(15))
    return s

def art_cs2():
    r = random.Random(4)
    s = "".join(f'<circle cx="215" cy="70" r="{q}" fill="none" stroke="{TXT}" stroke-opacity="{o}"/>' for q, o in [(20, .5), (42, .32), (66, .2), (96, .14)])
    s += f'<path d="M215 14V56M215 84V126M120 70H201M229 70H310" stroke="{GOLD}" stroke-width="2"/>'
    return s + "".join(f'<circle cx="{r.gauss(215, 26):.0f}" cy="{r.gauss(70, 15):.0f}" r="3.5" fill="{EMBER}"/>' for _ in range(12))

def art_web():
    s = ""
    for i, x in enumerate([60, 105, 150]):
        s += f'<rect x="{x}" y="{42-i*13}" width="220" height="130" rx="8" fill="{DEEP}" stroke="{GOLD if i == 2 else TXT}" stroke-opacity="{[.25, .45, 1][i]}"/>'
    return s + (f'<path d="M150 34H370" stroke="{GOLD}"/><path d="M168 58H270M168 74H240" stroke="{TXT}" stroke-width="5" stroke-linecap="round" stroke-opacity=".75"/>'
                f'<path d="M168 122C220 122 240 92 280 96S330 66 354 58" fill="none" stroke="{EMBER}" stroke-width="2.5"/>')

def project(slug, name, status, desc, facts, tags, art):
    w, h = 430, 462
    body = panel(w, h) + (f'<clipPath id="c"><path d="M1 140V17A16 16 0 0 1 17 1H413A16 16 0 0 1 429 17V140Z"/></clipPath>'
                          f'<linearGradient id="r" x2="1" y2="1"><stop stop-color="#7a1820"/><stop offset="1" stop-color="#2a0c0f"/></linearGradient>'
                          f'<g clip-path="url(#c)"><rect width="{w}" height="140" fill="url(#r)"/>{art}</g>')
    body += text(26, 188, name, 32, font=SERIF, extra='letter-spacing="-.3"') + text(404, 186, status, 17, GOLD, ITALIC, extra='text-anchor="end"')
    y = 218
    for part in textwrap.wrap(desc, 50):
        body += text(26, y, part, 15.5); y += 22
    assert y <= 286, f"{slug} description overflows"
    body += f'<path d="M26 290H404" stroke="{LINE}"/>'
    for i, f in enumerate(facts):
        body += text(26, 318+i*25, f, 14.5, MUTED)
    body += f'<path d="M26 412H404" stroke="{LINE}"/>' + text(26, 440, " · ".join(tags), 14.5, GOLD, weight=600)
    save(f"project-{slug}.svg", w, h, f"{name} ({status}): {desc} " + ". ".join(facts) + ". Built with " + ", ".join(tags), body)

def footer():
    body = ('<radialGradient id="g" cx=".5" cy="1.1" r=".8"><stop stop-color="#7a1820"/>' f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
            f'<rect x=".5" y=".5" width="879" height="179" rx="16" fill="url(#g)" stroke="{LINE}"/>')
    body += text(440, 88, "Eduardo Marinho", 52, GOLD, ITALIC, extra='text-anchor="middle"')
    body += text(440, 128, "Open to conversations about technology in sport.", 23, extra='text-anchor="middle"')
    save("footer.svg", 880, 180, "Eduardo Marinho. Open to conversations about technology in sport.", body)

def get(path, payload=None):
    req = urllib.request.Request("https://api.github.com/" + path, json.dumps(payload).encode() if payload else None,
                                 {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-gen"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def activity():
    q = ('{user(login:"%s"){repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name '
         'languages(first:10){edges{size node{name}}}}}}}' % USER)
    repos = [r for r in get("graphql", {"query": q})["data"]["user"]["repositories"]["nodes"] if r["name"] != USER]
    today = dt.date.today()
    start = today - dt.timedelta(days=today.weekday() + 1 + 52*7)   # a Sunday, 53 weeks back
    days, langs = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] != "Jupyter Notebook":             # notebook outputs skew the totals
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
        page = 1
        while True:
            commits = get(f"repos/{USER}/{r['name']}/commits?author={USER}&since={start}T00:00:00Z&per_page=100&page={page}")
            for c in commits:
                d = dt.date.fromisoformat(c["commit"]["author"]["date"][:10])
                days[d] = days.get(d, 0) + 1
            if len(commits) < 100: break
            page += 1

    year_ago = today - dt.timedelta(days=365)
    totals = {"commit": sum(n for d, n in days.items() if d > year_ago)}
    for kind in ("pr", "issue"):
        totals[kind], page = 0, 1
        while True:
            found = get(f"search/issues?q=author:{USER}+type:{kind}+is:public+created:>={start}&per_page=100&page={page}")
            for item in found["items"]:
                d = dt.date.fromisoformat(item["created_at"][:10])
                days[d] = days.get(d, 0) + 1
                totals[kind] += d > year_ago
            if len(found["items"]) < 100: break
            page += 1

    active = sorted(d for d in days if d > year_ago)
    streak = run = 0
    for i, d in enumerate(active):
        run = run + 1 if i and d - active[i-1] == dt.timedelta(1) else 1
        streak = max(streak, run)
    nums = [(totals["commit"], "commits in a year"), (totals["pr"], "pull requests"), (len(repos), "public projects"), (streak, "days, best streak")]
    body = panel(880, 150) + f'<path d="M220 34V116M440 34V116M660 34V116" stroke="{LINE}"/>'
    for i, (n, label) in enumerate(nums):
        body += text(110+i*220, 82, str(n), 58, GOLD if i == 0 else TXT, SERIF, extra='text-anchor="middle"')
        body += text(110+i*220, 116, label, 21, MUTED, extra='text-anchor="middle"')
    save("stats.svg", 880, 150, "Public activity, last 12 months: " + ", ".join(f"{n} {l}" for n, l in nums), body)

    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(langs.values()) or 1
    shades = [GOLD, RED, TXT, EMBER, "#8a6a35"]
    body = panel(880, 170) + text(40, 50, "Languages in public projects", 24, font=SERIF) + '<clipPath id="c"><rect x="40" y="72" width="800" height="16" rx="8"/></clipPath>'
    body += f'<g clip-path="url(#c)"><rect x="40" y="72" width="800" height="16" fill="{LINE}"/>'
    x = 40
    for (n, s), c in zip(top, shades):
        body += f'<rect x="{x:.1f}" y="72" width="{max(2, 800*s/total-2):.1f}" height="16" fill="{c}"/>'; x += 800*s/total
    body += '</g>'
    for i, ((n, s), c) in enumerate(zip(top, shades)):
        body += f'<circle cx="{47+i*162}" cy="125" r="6" fill="{c}"/>' + text(61+i*162, 131, n, 20) + text(61+i*162, 154, f"{s/total:.0%}" if s/total >= .01 else "<1%", 18, MUTED)
    save("langs.svg", 880, 170, "Languages in public projects, notebooks excluded: " + ", ".join(f"{n} {s/total:.0%}" for n, s in top), body)

    peak = max(days.values(), default=1)
    body = panel(880, 350) + text(40, 50, "Commits, pull requests and issues, day by day", 24, font=SERIF)
    cells = sorted((w+d, w, d) for w in range(53) for d in range(7) if start + dt.timedelta(w*7+d) <= today)
    for _, w, d in cells:
        c = days.get(start + dt.timedelta(w*7+d), 0)
        x, y = 110 + w*13 - d*9, 90 + w*3.2 + d*9
        level = (c/peak)**.5
        hh = 3 + level*55 if c else 2
        col = LINE if not c else RED if level < .45 else EMBER if level < .75 else GOLD
        body += (f'<path d="M{x-6} {y-hh:.1f}v{hh:.1f}l6 3v{-hh:.1f}z" fill="{col}" opacity=".6"/><path d="M{x} {y+3-hh:.1f}v{hh:.1f}l6-3v{-hh:.1f}z" fill="{col}" opacity=".35"/>'
                 f'<path d="M{x-6} {y-hh:.1f}l6-3 6 3-6 3z" fill="{col}"/>')
    save("heatmap-3d.svg", 880, 350, "Public commits, pull requests and issues over the last year in 3D", body)

header(); footer()
for slug, label in [("linkedin", "LinkedIn"), ("instagram", "Instagram"), ("demo", "TaticAnalytics demo")]:
    link(slug, label)
for n, (slug, name, line) in enumerate([("about", "About", "Where technology meets sport"), ("work", "Selected work", "Four projects, end to end"),
                                        ("toolkit", "Toolkit", "What I build with"), ("log", "Commit log", "The last twelve months"),
                                        ("connect", "Connect", "Let’s talk")], 1):
    chapter(n, slug, name, line)
project("tatic", "TaticAnalytics", "Public", "Windows desktop app for football tracking data: distance, top speed, heatmaps and estimated possession.",
        ["BoT-SORT tracking with a dedicated ball detector", "Camera calibration onto a 105 x 68 m pitch",
         "Spring Boot REST API, versioned JSON contract", "Maven tests on every pull request"], ["Java", "JavaFX", "Spring Boot", "Python"], art_tatic())
project("scouting", "Scouting Série A", "Phase 1 done", "Moneyball for Brazilian football: a position-aware cost-benefit score for the 2024 season.",
        ["Two sources joined by layered fuzzy name matching", "Players with 900+ minutes, metrics per 90",
         "Percentile ranks within position, weighted by role", "K-Means per position group, seeded"], ["Python", "pandas", "Power BI"], art_scouting())
project("cs2", "CS2 Analytics Hub", "In progress", "Performance ratings for Counter-Strike 2 players, built from their match history.",
        ["FastAPI endpoints for player stats and history", "SQLite snapshot per analyzed date",
         "Mechanics = 50% HS + 25% KDR + 25% ADR", "Impact = 40% KDR + 40% ADR + 20% HS"], ["Python", "FastAPI", "SQLite"], art_cs2())
project("tech4sports", "tech4sports", "Public", "Website for a community about technology applied to sports.",
        ["One static file, no framework, no build step", "CSS scroll-driven animations with a JS fallback",
         "Honors reduced motion, works without JavaScript", "Static hosting on Vercel"], ["HTML", "CSS", "JavaScript"], art_web())
if os.environ.get("GH_TOKEN"): activity()
