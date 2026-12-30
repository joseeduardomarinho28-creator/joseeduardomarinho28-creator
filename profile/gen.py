"""Builds the profile SVGs. Usage: python profile/gen.py  (GH_TOKEN enables the activity cards).
Only public data is read. Standard library only; fonts and portrait are embedded in each SVG,
because GitHub blocks external resources inside images."""
import base64, datetime as dt, json, os, random, textwrap, urllib.request
from html import escape
from pathlib import Path

USER = "joseeduardomarinho28-creator"
OUT = Path(__file__).parent
BG, LINE, TXT, MUTED = "#0f0b0b", "#3b2523", "#f6ede1", "#c6b5a9"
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

# Every wide image has a "-m" twin drawn for phones; the README picks one with <picture>.
W, M, PAD = 880, 430, 40      # desktop width, phone width, desktop inner margin

def header():
    def draw(name, w, h, tx, base, size, ax, ay, aw, ah, sub, subsize):
        arch = lambda x, y, aw, ah: f"M{x} {y+ah}V{y+aw/2}A{aw/2} {aw/2} 0 0 1 {x+aw} {y+aw/2}V{y+ah}"
        gap = aw * .075
        body = (f'<defs><radialGradient id="g" cx="{(ax+aw/2)/w:.2f}" cy=".35" r=".72"><stop stop-color="#8d1a23"/><stop offset=".5" stop-color="#3a0f13"/>'
                f'<stop offset="1" stop-color="{BG}"/></radialGradient><clipPath id="a"><path d="{arch(ax, ay, aw, ah)}Z"/></clipPath></defs>'
                f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="url(#g)" stroke="{LINE}"/>')
        body += text(tx, base, "Eduardo", size, font=SERIF, extra=f'letter-spacing="{-size*.02:.1f}"')
        body += text(tx, base+size*.96, "Marinho", size, GOLD, ITALIC, extra=f'letter-spacing="{-size*.02:.1f}"')
        body += text(tx+2, sub, "Computer Science student", subsize, weight=600)
        body += text(tx+2, sub+subsize*1.5, "João Pessoa, Brazil", subsize, MUTED)
        body += f'<image href="data:image/jpeg;base64,{b64("portrait.jpg")}" x="{ax}" y="{ay}" width="{aw}" height="{ah}" clip-path="url(#a)" preserveAspectRatio="xMidYMid slice"/>'
        body += f'<path d="{arch(ax, ay, aw, ah)}Z" fill="none" stroke="{GOLD}" stroke-width="2"/>'
        body += f'<path class="draw" pathLength="1" d="{arch(ax-gap, ay-gap, aw+2*gap, ah+gap)}" fill="none" stroke="{GOLD}" stroke-opacity=".55"/>'
        css = ("@media (prefers-reduced-motion:no-preference){.draw{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.16,1,.3,1) both}}"
               "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}")
        save(name, w, h, "Eduardo Marinho, Computer Science student in João Pessoa, Brazil", body, css)
    draw("header.svg", W, 420, PAD, 168, 96, 616, 61, 208, 312, 320, 22)
    draw("header-m.svg", M, 344, 24, 132, 62, 281, 46, 124, 186, 280, 21)

def link(slug, label, w):
    """The transparent margin inside the image is the gap between buttons."""
    body = f'<rect x="6.5" y="4.5" width="{w-1}" height="43" rx="8" fill="{DEEP}" stroke="{GOLD}"/>' + text(6+w/2, 31.5, label, 16, weight=600, extra='text-anchor="middle"')
    save(f"link-{slug}.svg", w+12, 52, label, body)

def chapter(n, slug, name):
    """No panel or background, so each GitHub theme gets its own colours; the README picks one with <picture>."""
    for suffix, num, title in [("", "#cf9f45", "#e0565a"), ("-light", "#8a5f18", "#a51d2d")]:
        body = text(0, 62, str(n), 40, num, ITALIC) + text(34, 62, name, 40, title, SERIF, extra='letter-spacing="-.6"')
        save(f"chapter-{slug}{suffix}.svg", 340, 76, name, body)

# Abstract cover drawings centred on 0,0 in a 260 x 160 box. They illustrate the subject and carry no data.
def art_tatic():
    s = f'<g fill="none" stroke="{TXT}" stroke-opacity=".32"><path d="M-125-78H125V78H-125ZM0-78V78M-125-40H-88V40H-125M125-40H88V40H125"/><circle r="26"/></g>'
    for d, x, y in [("M-104 56C-60-20-30 70 22-24", 22, -24), ("M-70-54C-20-50 10 44 74 24", 74, 24), ("M34 60C74 54 60-46 108-52", 108, -52)]:
        s += f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="5.5" fill="{GOLD}"/>'
    return s

def art_scouting():
    r, s = random.Random(7), f'<path d="M-120-78V78H125" fill="none" stroke="{TXT}" stroke-opacity=".4"/>'
    for cx, cy, color in [(-72, 42, TXT), (0, 4, EMBER), (74, -40, GOLD)]:
        s += "".join(f'<circle cx="{r.gauss(cx, 19):.0f}" cy="{min(68, max(-74, r.gauss(cy, 14))):.0f}" r="4.5" fill="{color}" fill-opacity=".85"/>' for _ in range(13))
    return s

def art_cs2():
    r = random.Random(4)
    s = "".join(f'<circle r="{q}" fill="none" stroke="{TXT}" stroke-opacity="{o}"/>' for q, o in [(22, .5), (48, .34), (76, .22)])
    s += f'<path d="M0-78V-16M0 16V78M-78 0H-16M16 0H78" stroke="{GOLD}" stroke-width="2"/>'
    return s + "".join(f'<circle cx="{r.gauss(0, 22):.0f}" cy="{r.gauss(0, 20):.0f}" r="4" fill="{EMBER}"/>' for _ in range(12))

def art_web():
    s = "".join(f'<rect x="{-124+i*24}" y="{-46-i*16}" width="200" height="124" rx="8" fill="{DEEP}" stroke="{GOLD if i == 2 else TXT}" stroke-opacity="{[.28, .5, 1][i]}"/>' for i in range(3))
    return s + (f'<path d="M-76-56H124" stroke="{GOLD}"/><path d="M-58-34H30M-58-18H4" stroke="{TXT}" stroke-width="5" stroke-linecap="round" stroke-opacity=".75"/>'
                f'<path d="M-58 28C-16 28 0 2 36 6S84-20 106-28" fill="none" stroke="{EMBER}" stroke-width="2.5"/>')

def balanced(s, width):
    """Wrap in the fewest lines, then narrow the measure so no word is left alone on the last line."""
    wrap = lambda w: textwrap.wrap(s.replace("Strike 2", "Strike\u00a02"), w, break_on_hyphens=False, break_long_words=False)
    lines = len(wrap(width))
    return wrap(next(w for w in range(1, width+1) if len(wrap(w)) == lines and max(map(len, wrap(w))) <= width))

def project(slug, name, status, desc, facts, tags, art):
    title = f"{name} ({status}): {desc} " + ". ".join(facts) + ". Built with " + ", ".join(tags)
    grad = '<linearGradient id="r" x2="1" y2="1"><stop stop-color="#7a1820"/><stop offset="1" stop-color="#2a0c0f"/></linearGradient>'
    def copy(x, right, y, wrap, size, step, rule, fact, fact_step, fact_wrap, fact_gap, small):
        out = text(x, y, name, 34, font=SERIF, extra='letter-spacing="-.4"') + text(right, y-1, status, small+3.5, GOLD, ITALIC, extra='text-anchor="end"')
        y += 34
        for part in balanced(desc, wrap):
            out += text(x, y, part, size); y += step
        y += rule - step
        out += f'<path d="M{x} {y+.5}H{right}" stroke="{LINE}"/>'
        y += 28
        for f in facts:
            for part in balanced(f, fact_wrap):
                out += text(x, y, part, fact, MUTED); y += fact_step
            y += fact_gap
        y += 12 - fact_gap/2
        return out + text(x, y, " · ".join(tags), small, GOLD, weight=600), y
    # Desktop: drawing on the left, copy on the right.
    inner, y = copy(336, W-32, 58, 62, 17, 24, 18, 16, 24, 99, 0, 16)
    h = 304
    assert y <= h-34, f"{slug} overflows: {y}"
    dy = (h - 34 - y) / 2      # centre shorter copy vertically
    body = panel(W, h) + (f'<clipPath id="c"><path d="M304 1H17A16 16 0 0 0 1 17V{h-17}A16 16 0 0 0 17 {h-1}H304Z"/></clipPath>{grad}<g clip-path="url(#c)">'
                          f'<rect width="304" height="{h}" fill="url(#r)"/></g><g transform="translate(152 {h/2})">{art}</g><g transform="translate(0 {dy:.1f})">{inner}</g>')
    save(f"project-{slug}.svg", W, h, title, body)
    # Phone: drawing on top.
    inner, y = copy(24, M-24, 252, 39, 20, 27, 20, 19, 25, 41, 7, 18.5)
    h = y + 28
    body = panel(M, h) + (f'<clipPath id="c"><path d="M1 200V17A16 16 0 0 1 17 1H{M-17}A16 16 0 0 1 {M-1} 17V200Z"/></clipPath>{grad}<g clip-path="url(#c)">'
                          f'<rect width="{M}" height="200" fill="url(#r)"/></g><g transform="translate({M/2} 100)">{art}</g>{inner}')
    save(f"project-{slug}-m.svg", M, h, title, body)

def footer():
    for name, w, h, size, sub, lines in [("footer.svg", W, 190, 56, 20, ["Open to conversations about technology in sport."]),
                                         ("footer-m.svg", M, 194, 48, 20.5, ["Open to conversations", "about technology in sport."])]:
        body = (f'<radialGradient id="g" cx=".5" cy="1.1" r=".8"><stop stop-color="#7a1820"/><stop offset="1" stop-color="{BG}"/></radialGradient>'
                f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="url(#g)" stroke="{LINE}"/>')
        y = h/2 + 4 - 12*(len(lines)-1)
        body += text(w/2, y, "Eduardo Marinho", size, GOLD, ITALIC, extra='text-anchor="middle" letter-spacing="-.8"')
        body += "".join(text(w/2, y+40+i*25, line, sub, extra='text-anchor="middle"') for i, line in enumerate(lines))
        save(name, w, h, "Eduardo Marinho. Open to conversations about technology in sport.", body)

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
    title = "Public activity, last 12 months: " + ", ".join(f"{n} {l}" for n, l in nums)
    def stat(cx, y, i, size=18):
        n, label = nums[i]
        return (text(cx, y, str(n), 56, GOLD if i == 0 else TXT, SERIF, extra='text-anchor="middle"')
                + text(cx, y+34, label, size, MUTED, extra='text-anchor="middle"'))
    body = panel(W, 160) + f'<path d="M220.5 40V120M440.5 40V120M660.5 40V120" stroke="#573c38"/>'
    save("stats.svg", W, 160, title, body + "".join(stat(110+i*220, 84, i) for i in range(4)))
    body = panel(M, 270) + f'<path d="M215.5 28V242M24 135.5H406" stroke="#573c38"/>'
    save("stats-m.svg", M, 270, title, body + "".join(stat(107.5+i%2*215, 72+i//2*134, i, 21) for i in range(4)))

    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    total = sum(langs.values()) or 1
    if len(langs) > 5: top.append(("Other", total - sum(s for _, s in top)))
    shades = [GOLD, RED, TXT, EMBER, "#8a6a35", "#7d625a"]
    title = "Languages in public projects, notebooks excluded: " + ", ".join(f"{n} {s/total:.0%}" for n, s in top)
    def bar(x, y, width):
        out = f'<clipPath id="c"><rect x="{x}" y="{y}" width="{width}" height="14" rx="7"/></clipPath><g clip-path="url(#c)"><rect x="{x}" y="{y}" width="{width}" height="14" fill="{LINE}"/>'
        for (n, s), c in zip(top, shades):
            out += f'<rect x="{x:.1f}" y="{y}" width="{max(2, width*s/total-2):.1f}" height="14" fill="{c}"/>'; x += width*s/total
        return out + '</g>'
    share = {n: int(100*s/total) for n, s in top}                 # largest remainder, so the labels add up to 100
    for n, s in sorted(top, key=lambda kv: -(100*kv[1]/total % 1))[:100 - sum(share.values())]: share[n] += 1
    pct = lambda n: f"{share[n]}%" if share[n] else "<1%"
    body = panel(W, 186) + text(PAD, 56, "Languages in public projects", 24, font=SERIF) + bar(PAD, 80, W-2*PAD)
    for i, ((n, s), c) in enumerate(zip(top, shades)):
        x = PAD + i*138
        body += f'<circle cx="{x+6}" cy="125" r="6" fill="{c}"/>' + text(x+22, 131, n, 18) + text(x+22, 154, pct(n), 16, MUTED)
    save("langs.svg", W, 186, title, body)
    h = 112 + 36*len(top)
    body = panel(M, h) + text(24, 48, "Languages in public projects", 27, font=SERIF) + bar(24, 70, M-48)
    for i, ((n, s), c) in enumerate(zip(top, shades)):
        y = 124 + i*36
        body += f'<circle cx="30" cy="{y-6}" r="6" fill="{c}"/>' + text(48, y, n, 21) + text(M-24, y, pct(n), 20, MUTED, extra='text-anchor="end"')
    save("langs-m.svg", M, h, title, body)

    peak = max(days.values(), default=1)
    def heatmap(name, w, h, weeks, heading, tx, ty, x0, y0, size=24):
        body = panel(w, h) + text(tx, ty, heading, size, font=SERIF)
        cells = sorted((k+d, k, d) for k in range(weeks) for d in range(7) if start + dt.timedelta((53-weeks+k)*7+d) <= today)
        for _, k, d in cells:
            c = days.get(start + dt.timedelta((53-weeks+k)*7+d), 0)
            x, y = x0 + k*14 - d*8, y0 + k*2.2 + d*9
            level = (c/peak)**.5
            hh = 3 + level*58 if c else 2
            col = "#6a4a45" if not c else RED if level < .45 else EMBER if level < .75 else GOLD
            body += (f'<path d="M{x-6} {y-hh:.1f}v{hh:.1f}l6 3v{-hh:.1f}z" fill="{col}" opacity=".6"/><path d="M{x} {y+3-hh:.1f}v{hh:.1f}l6-3v{-hh:.1f}z" fill="{col}" opacity=".35"/>'
                     f'<path d="M{x-6} {y-hh:.1f}l6-3 6 3-6 3z" fill="{col}"/>')
        save(name, w, h, "Public commits, pull requests and issues, day by day in 3D", body)
    heatmap("heatmap-3d.svg", W, 330, 53, "Commits, pull requests and issues, day by day", PAD, 56, 100, 122)
    heatmap("heatmap-3d-m.svg", M, 264, 24, "Day by day, last 24 weeks", 24, 48, 78, 122, 27)

header(); footer()
for slug, label, w in [("linkedin", "LinkedIn", 128), ("instagram", "Instagram", 128), ("demo", "TaticAnalytics demo", 204)]:
    link(slug, label, w)
for n, (slug, name) in enumerate([("about", "About"), ("work", "Selected work"), ("toolkit", "Toolkit"), ("log", "Commit log"), ("connect", "Connect")], 1):
    chapter(n, slug, name)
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
