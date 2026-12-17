"""Builds the profile SVGs. Usage: python profile/gen.py  (GH_TOKEN enables the activity cards).
Only public data is read."""
import datetime as dt, json, os, textwrap, urllib.request
from html import escape
from pathlib import Path

USER = "joseeduardomarinho28-creator"
OUT = Path(__file__).parent
BG, CARD, LINE, TXT, MUTED = "#080c1f", "#0e1433", "#27306a", "#eef0fb", "#a3a9cf"
PINK, BLUE, GOLD = "#f0508c", "#5aa6ff", "#edbb00"      # light tones, readable on dark
GARNET, ROYAL = "#a50044", "#004d98"
SANS = "'Segoe UI',Inter,Roboto,Arial,sans-serif"
MONO = "'Cascadia Code','JetBrains Mono',Consolas,Menlo,monospace"
CSS = """.up{animation:up .7s cubic-bezier(.2,.7,.2,1) both}@keyframes up{from{opacity:0;transform:translateY(10px)}}
.pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""

def text(x, y, s, size=14, fill=TXT, font=SANS, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(s)}</text>'

def save(name, w, h, title, body):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
                            f'<title>{escape(title)}</title><style>{CSS}</style>{body}</svg>', encoding="utf-8")

def panel(w, h):
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{w/2}" height="4" fill="{ROYAL}"/><rect x="{w/2}" width="{w/2}" height="4" fill="{GARNET}"/></g>')

def header():
    body = f'<rect width="1200" height="360" rx="16" fill="{BG}"/><clipPath id="h"><rect width="1200" height="360" rx="16"/></clipPath><g clip-path="url(#h)">'
    body += "".join(f'<rect x="{660+i*90}" width="90" height="360" fill="{GARNET if i%2 else ROYAL}"/>' for i in range(6)) + '</g>'
    body += f'<circle class="pulse" cx="62" cy="50" r="5" fill="{GOLD}"/>' + text(78, 55, "~/" + USER, 13, MUTED, MONO)
    body += text(58, 150, "Eduardo Marinho", 62, weight=800, extra='class="up"')
    body += f'<rect x="62" y="172" width="130" height="5" rx="2" fill="{ROYAL}"/><rect x="198" y="172" width="44" height="5" rx="2" fill="{PINK}"/>'
    body += text(62, 210, "COMPUTER SCIENCE  /  SPORTS TECHNOLOGY", 15, BLUE, MONO, 700, 'letter-spacing="1.5"')
    body += text(64, 262, "›", 24, GOLD, MONO, 700)
    phrases = ["tracking football with computer vision", "scouting players with data",
               "rating CS2 performance", "shipping apps in Java and Python"]
    slot = 3.5; total = slot * len(phrases)
    for i, ph in enumerate(phrases):
        a, b, c, d = i*slot/total, (i*slot+1.3)/total, (i*slot+3.1)/total, (i+1)*slot/total
        w = len(ph) * 10.6
        pts = [(a, 0), (b, w), (c, w), (d, 0)]
        if a > 0: pts.insert(0, (0, 0))
        if d < 1: pts.append((1, 0))
        body += (f'<clipPath id="t{i}"><rect x="90" y="240" height="32" width="0"><animate attributeName="width" dur="{total}s" repeatCount="indefinite" '
                 f'keyTimes="{";".join(f"{k:.4f}" for k, _ in pts)}" values="{";".join(f"{v:.0f}" for _, v in pts)}"/></rect></clipPath>'
                 f'<g clip-path="url(#t{i})">' + text(90, 262, ph, 17, TXT, MONO) + '</g>')
    body += text(64, 318, "DATA · COMPUTER VISION · BACKEND · ESPORTS", 12, MUTED, MONO, extra='letter-spacing="2.5"')
    body += (f'<rect x="700" y="60" width="448" height="244" rx="12" fill="{CARD}" stroke="{LINE}"/>'
             '<circle cx="722" cy="80" r="5.5" fill="#ff5f57"/><circle cx="740" cy="80" r="5.5" fill="#febc2e"/><circle cx="758" cy="80" r="5.5" fill="#28c840"/>'
             + text(924, 85, "eduardo.py", 12, MUTED, MONO, extra='text-anchor="middle"'))
    code = [("eduardo = {", TXT), ('  "degree": "Computer Science",', BLUE), ('  "focus": ["data", "vision"],', PINK),
            ('  "sports": ["football", "CS2"],', BLUE), ('  "vision": ["YOLO", "BoT-SORT"],', PINK),
            ('  "stack": ["Python", "Java"],', BLUE), ("}", TXT)]
    for i, (line, c) in enumerate(code):
        body += text(724, 128+i*25, str(i+1), 11, MUTED, MONO)
        body += text(748, 128+i*25, line, 13.5, c, MONO, extra=f'xml:space="preserve" class="up" style="animation-delay:{.4+i*.18}s"')
    save("header.svg", 1200, 360, "Eduardo Marinho, Computer Science student", body)

def title(name, cmd):
    body = (f'<rect x=".5" y=".5" width="479" height="45" rx="10" fill="{CARD}" stroke="{LINE}"/>'
            f'<text x="18" y="29" font-family="{MONO}" font-size="15"><tspan fill="{BLUE}">eduardo@github</tspan><tspan fill="{MUTED}">:~$ </tspan>'
            f'<tspan fill="{TXT}" font-weight="700">{escape(cmd)}</tspan></text>')
    save(f"title-{name}.svg", 480, 46, cmd, body)

def about():
    body = panel(880, 280)
    for i, line in enumerate(["Computer Science student working where technology meets sport:",
                              "from match video to player data, and from scouting to CS2 stats.",
                              "I learn by building projects end to end."]):
        body += text(40, 52+i*28, line, 17)
    body += f'<path d="M40 134H840" stroke="{LINE}"/><rect x="40" y="132" width="56" height="4" rx="2" fill="{PINK}"/>'
    rows = [("STUDYING", "Computer Science", BLUE), ("BUILDING", "TaticAnalytics and CS2 Analytics Hub", PINK),
            ("RESEARCH", "Football scouting and the limits of efficiency metrics", GOLD), ("LANGUAGES", "Python and Java", BLUE)]
    for i, (k, v, c) in enumerate(rows):
        y = 172 + i*30
        body += (f'<g class="up" style="animation-delay:{.3+i*.12}s"><path d="M46 {y-13}l6 6-6 6-6-6z" fill="{c}"/>'
                 + text(64, y-2, k, 12, c, MONO, 700, 'letter-spacing="2"') + text(200, y-1, v, 16) + '</g>')
    save("about.svg", 880, 280, "About Eduardo Marinho: " + "; ".join(v for _, v, _ in rows), body)

def log(slug, name, rows):
    """Technical log for one project: (tag, message) lines."""
    body = panel(430, 290) + text(20, 34, f"$ tail -f {slug}.log", 13, TXT, MONO, 700)
    body += f'<path d="M20 48H410" stroke="{LINE}"/>'
    colors = [BLUE, PINK, GOLD, BLUE, PINK, GOLD]
    y = 72
    for i, (tag, msg) in enumerate(rows):
        body += f'<g class="up" style="animation-delay:{.2+i*.25}s">' + text(20, y, f"[{tag}]", 11.5, colors[i], MONO, 700)
        for j, part in enumerate(textwrap.wrap(msg, 44)):
            body += text(104, y, part, 11.5, TXT if j == 0 else MUTED, MONO); y += 17
        body += '</g>'; y += 8
    assert y <= 300, f"{slug} log overflows: {y}"
    save(f"log-{slug}.svg", 430, 290, f"{name}: " + ". ".join(m for _, m in rows), body)

def project(slug, name, desc, tags, status, color):
    body = panel(430, 210) + text(24, 46, name, 24, weight=800)
    w = len(status)*6.6 + 30
    body += (f'<rect x="24" y="62" width="{w}" height="22" rx="11" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".5"/>'
             f'<circle class="pulse" cx="36" cy="73" r="3.5" fill="{color}"/>' + text(45, 77, status, 10, color, MONO, 700))
    for i, line in enumerate(textwrap.wrap(desc, 55)[:3]):
        body += text(24, 112+i*21, line, 13.5, MUTED)
    x = 24
    for t in tags:
        tw = len(t)*6.7 + 18
        body += f'<rect x="{x}" y="174" width="{tw}" height="22" rx="6" fill="none" stroke="{LINE}"/>' + text(x+9, 189, t, 11, BLUE, MONO)
        x += tw + 8
    save(f"project-{slug}.svg", 430, 210, f"{name}: {desc}", body)

def footer():
    def wave(color, a, b, dur, op):
        return f'<path fill="{color}" fill-opacity="{op}" d="{a}"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{a};{b};{a}"/></path>'
    body = (wave(ROYAL, "M0 70C200 30 400 110 600 70S1000 30 1200 70V150H0Z", "M0 80C200 110 400 30 600 80S1000 110 1200 60V150H0Z", 9, .75)
            + wave(GARNET, "M0 100C250 80 450 130 650 100S1000 80 1200 105V150H0Z", "M0 105C250 125 450 85 650 108S1000 125 1200 95V150H0Z", 7, .85)
            + f'<rect x="440" y="14" width="320" height="30" rx="15" fill="{CARD}"/>'
            + text(600, 34, "✓ build passed · thanks for visiting", 14, BLUE, MONO, extra='text-anchor="middle"'))
    save("footer.svg", 1200, 150, "Thanks for visiting", body)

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

    nums = [(totals["commit"], "commits"), (totals["pr"], "pull requests"), (totals["issue"], "issues")]
    body = panel(880, 130) + text(28, 30, "PUBLIC ACTIVITY, LAST 12 MONTHS", 11, PINK, MONO, 700)
    for i, (n, label) in enumerate(nums):
        body += text(147+i*293, 80, str(n), 40, PINK, SANS, 800, 'text-anchor="middle"')
        body += text(147+i*293, 108, label, 13, MUTED, extra='text-anchor="middle"')
    save("stats.svg", 880, 130, "Public activity, last 12 months: " + ", ".join(f"{n} {l}" for n, l in nums), body)

    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(langs.values()) or 1
    h = 70 + 34*len(top)
    body = panel(880, h) + text(28, 38, f"TOP LANGUAGES · {len(repos)} public repositories, {len(langs)} languages (notebooks excluded)", 11, PINK, MONO, 700)
    for i, (n, s) in enumerate(top):
        y, p = 66 + i*34, s/total
        body += (text(28, y+4, n, 13) + f'<rect x="170" y="{y-6}" width="600" height="10" rx="5" fill="{LINE}"/>'
                 f'<rect x="170" y="{y-6}" width="{max(8, 600*p):.0f}" height="10" rx="5" fill="{[PINK, BLUE, GARNET, ROYAL, GOLD][i]}"/>'
                 + text(790, y+4, f"{p:.0%}", 12, MUTED, MONO))
    save("langs.svg", 880, h, "Top languages: " + ", ".join(n for n, _ in top), body)

    peak = max(days.values(), default=1)
    body = panel(880, 340) + text(28, 38, "PUBLIC COMMITS, PULL REQUESTS AND ISSUES IN 3D", 11, PINK, MONO, 700)
    cells = sorted((w+d, w, d) for w in range(53) for d in range(7) if start + dt.timedelta(w*7+d) <= today)
    for _, w, d in cells:
        c = days.get(start + dt.timedelta(w*7+d), 0)
        x, y = 110 + w*13 - d*9, 80 + w*3.2 + d*9
        hh = 3 + (c/peak)**.5*55 if c else 2
        col = PINK if c else "#25306a"
        body += (f'<g class="up" style="animation-delay:{w*.025:.2f}s">'
                 f'<path d="M{x-6} {y-hh}v{hh}l6 3v{-hh}z" fill="{col}" opacity=".55"/><path d="M{x} {y+3-hh}v{hh}l6-3v{-hh}z" fill="{col}" opacity=".35"/>'
                 f'<path d="M{x-6} {y-hh}l6-3 6 3-6 3z" fill="{col}"/></g>')
    save("heatmap-3d.svg", 880, 340, "Public commits, pull requests and issues over the last year in 3D", body)

header()
for slug, cmd in [("about", "whoami"), ("highlights", "tail -f highlights.log"), ("projects", "ls projects/"),
                  ("stack", "cat stack.json"), ("activity", "git log --stat"), ("contact", "./contact.sh")]:
    title(slug, cmd)
about(); footer()
log("tatic", "TaticAnalytics", [("vision", "BoT-SORT tracking with a dedicated ball detector"),
    ("geometry", "Camera-motion calibration onto a 105 x 68 m pitch"),
    ("backend", "Spring Boot REST API, versioned JSON contract"),
    ("design", "Strategy and Observer patterns, possession state machine"),
    ("ci", "Maven tests on every pull request")])
log("scouting", "Scouting Série A", [("etl", "Two sources joined by layered fuzzy name matching"),
    ("filter", "Players with 900+ minutes, metrics per 90"),
    ("score", "Percentile ranks within position, weighted by role"),
    ("ml", "K-Means per position group, seeded and reproducible"),
    ("bi", "Power BI dashboard: score, value and style")])
log("cs2", "CS2 Analytics Hub", [("api", "FastAPI endpoints for player stats and history"),
    ("storage", "SQLite snapshot per analyzed date"),
    ("inputs", "KDR, ADR, headshot % and KAST %, normalized"),
    ("aim", "Mechanics = 50% HS + 25% KDR + 25% ADR"),
    ("impact", "Impact = 40% KDR + 40% ADR + 20% HS")])
log("web", "tech4sports website", [("stack", "One static file, no framework, no build step"),
    ("motion", "CSS scroll-driven animations with a JS fallback"),
    ("a11y", "Honors reduced motion and works without JavaScript"),
    ("ui", "Expandable sections with aria-expanded state"),
    ("deploy", "Static hosting on Vercel")])
project("tatic", "TaticAnalytics", "Windows desktop app for football tracking data: distance, top speed, heatmaps and estimated possession.", ["Java", "JavaFX", "Spring Boot", "Python"], "PUBLIC", BLUE)
project("scouting", "Scouting Série A", "Moneyball for Brazilian football: a position-aware cost-benefit score for the 2024 season.", ["Python", "pandas", "Power BI"], "PHASE 1 DONE", PINK)
project("cs2", "CS2 Analytics Hub", "Performance ratings for Counter-Strike 2 players, built from their match history.", ["Python", "FastAPI", "SQLite"], "IN PROGRESS", GOLD)
project("tech4sports", "tech4sports", "Website for a community about technology applied to sports.", ["HTML", "CSS", "JavaScript"], "PUBLIC", BLUE)
if os.environ.get("GH_TOKEN"): activity()
