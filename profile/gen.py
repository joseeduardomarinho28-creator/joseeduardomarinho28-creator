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
W, M = 880, 430
ROLE, TAGLINE = "Computer Science student", ["Passionate about technology", "and addicted to learning"]
GRAD = '<linearGradient id="r" x2="1" y2="1"><stop stop-color="#7a1820"/><stop offset="1" stop-color="#2a0c0f"/></linearGradient>'

def caps(x, y, s, size, fill=MUTED, anchor="start", weight=600):
    return text(x, y, s.upper(), size, fill, weight=weight, extra=f'letter-spacing="{size*.13:.1f}" text-anchor="{anchor}"')

def header():
    arch = lambda x, y, w, h: f"M{x} {y+h}V{y+w/2}A{w/2} {w/2} 0 0 1 {x+w} {y+w/2}V{y+h}"
    css = ("@media (prefers-reduced-motion:no-preference){.draw{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.16,1,.3,1) both}}"
           "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}")
    def draw(name, w, h, inset, box, gap, copy):
        ax, ay, aw, ah = box
        dots = arch(ax-gap, ay-gap, aw+2*gap, ah+gap)
        body = (f'<defs><radialGradient id="g" cx="{(ax+aw/2)/w:.2f}" cy=".2" r=".72"><stop stop-color="#7d1720"/><stop offset=".5" stop-color="#341014"/><stop offset="1" stop-color="{BG}"/></radialGradient>'
                f'<clipPath id="a"><path d="{arch(*box)}Z"/></clipPath><mask id="m"><path class="draw" pathLength="1" d="{dots}" fill="none" stroke="#fff" stroke-width="6"/></mask></defs>'
                f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="url(#g)" stroke="{LINE}"/>'
                f'<rect x="{inset+.5}" y="{inset+.5}" width="{w-2*inset-1}" height="{h-2*inset-1}" rx="10" fill="none" stroke="{TXT}" stroke-opacity=".1"/>'
                f'<image href="data:image/jpeg;base64,{b64("portrait.jpg")}" x="{ax}" y="{ay}" width="{aw}" height="{ah}" clip-path="url(#a)" preserveAspectRatio="xMidYMid slice"/>'
                f'<path d="{arch(*box)}Z" fill="none" stroke="{GOLD}" stroke-width="2"/>'
                f'<g mask="url(#m)"><path d="{dots}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" stroke-dasharray=".1 9"/></g>')
        save(name, w, h, f"Eduardo Marinho, {ROLE} in João Pessoa, Paraíba. " + " ".join(TAGLINE), body + copy, css)
    draw("header.svg", W, 388, 14, (616, 56, 194, 288), 17,
         caps(52, 78, "Portfolio · João Pessoa, Paraíba", 13) + text(50, 158, "Eduardo", 74, font=SERIF, extra='letter-spacing="-1.4"')
         + text(50, 230, "Marinho", 74, GOLD, ITALIC, extra='letter-spacing="-1.4"') + text(52, 288, ROLE, 19, weight=700)
         + "".join(text(52, 318+i*25, line, 20, MUTED, ITALIC) for i, line in enumerate(TAGLINE)))
    draw("header-m.svg", M, 376, 10, (280, 72, 114, 170), 12,
         caps(28, 48, "Portfolio · João Pessoa, Paraíba", 14.5) + text(27, 148, "Eduardo", 60, font=SERIF, extra='letter-spacing="-1"')
         + text(27, 206, "Marinho", 60, GOLD, ITALIC, extra='letter-spacing="-1"') + text(28, 286, ROLE, 21, weight=700)
         + "".join(text(28, 317+i*27, line, 21.5, MUTED, ITALIC) for i, line in enumerate(TAGLINE)))

def badge(slug, label, value):
    """Two-tone link. The transparent margin inside the image is the gap between badges."""
    a, b = len(label)*9 + 26, len(value)*9 + 26
    body = (f'<clipPath id="c"><rect x="6" y="5" width="{a+b}" height="36" rx="2"/></clipPath><g clip-path="url(#c)"><rect x="6" y="5" width="{a}" height="36" fill="#7a1820"/>'
            f'<rect x="{6+a}" y="5" width="{b}" height="36" fill="{GOLD}"/></g>' + caps(6+a/2, 27.5, label, 12, TXT, "middle") + caps(6+a+b/2, 27.5, value, 12, "#2a0c0f", "middle", 700))
    save(f"link-{slug}.svg", a+b+12, 46, f"{label}: {value}", body)

def chapter(n, slug, name, line):
    for file, w, h, nx, ny, ns, x, ty, ts, ly, ls, ry in [("", W, 112, 38, 77, 62, 142, 52, 32, 78, 19, 94), ("-m", M, 124, 22, 82, 60, 114, 56, 35, 86, 22, 105)]:
        body = panel(w, h) + text(nx, ny, f"{n:02d}", ns, "none", ITALIC, extra=f'stroke="{GOLD}" stroke-width="1.3"')
        body += text(x, ty, name, ts, font=SERIF, extra='letter-spacing="-.3"') + text(x, ly, line, ls, MUTED, ITALIC)
        body += f'<path d="M{x} {ry}.5H{w-(38 if w == W else 22)}" stroke="{LINE}"/>'
        save(f"chapter-{slug}{file}.svg", w, h, f"{n:02d} {name}. {line}", body)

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

def chips(x, y, tags, size):
    out = ""
    for t in tags:
        w = len(t)*size*.56 + size*1.7
        out += f'<rect x="{x+.5:.1f}" y="{y+.5}" width="{w:.1f}" height="{size*2:.0f}" rx="{size:.0f}" fill="{DEEP}" fill-opacity=".55" stroke="#6b2a2c"/>' + text(f"{x+w/2:.1f}", y+size*1.36, t, size, weight=600, extra='text-anchor="middle"')
        x += w + size*.6
    return out

def facts(items, x, y, col, num, lab, gap):
    """Numbers over small caps labels, centred in equal columns split by hairlines."""
    out = ""
    for i, (n, label) in enumerate(items):
        cx = x + col*(i+.5)
        out += text(cx, y, str(n), num, font=SERIF, extra='text-anchor="middle"') + caps(cx, y+gap, label, lab, anchor="middle")
        if i: out += f'<path d="M{x+col*i+.5} {y-num*.85:.0f}V{y+gap+4}" stroke="#573c38"/>'
    return out

def project(n, slug, name, status, desc, tags, art, stats):
    title = f"Project {n:02d}, {name} ({status}): {desc} Built with {', '.join(tags)}. " + ", ".join(f"{v} {k}" for v, k in stats)
    kicker = f"Project {n:02d}" + (f" · {status}" if status != "Public" else "")
    cover = lambda x, y, w, h, k: f'{GRAD}<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#r)"/><g transform="translate({x+w/2} {y+h/2}) scale({k})">{art}</g>'
    body = panel(W, 262) + caps(40, 54, kicker, 13, GOLD, weight=700) + text(39, 93, name, 33, font=SERIF, extra='letter-spacing="-.5"')
    for i, part in enumerate(balanced(desc, 54)):
        body += text(40, 124+i*24, part, 16, MUTED)
    body += chips(40, 206, tags, 13.5) + cover(566, 24, 290, 136, .74) + facts(stats, 566, 202, 290/3, 24, 11, 24)
    save(f"project-{slug}.svg", W, 262, title, body)
    body = panel(M, 494) + cover(20, 20, M-40, 162, .88) + caps(24, 222, kicker, 15.5, GOLD, weight=700) + text(23, 264, name, 38, font=SERIF, extra='letter-spacing="-.5"')
    for i, part in enumerate(balanced(desc, 40)):
        body += text(24, 296+i*26, part, 19.5, MUTED)
    body += chips(24, 368, tags, 15.8) + facts(stats, 14, 446, 134, 27, 14.5, 26)
    save(f"project-{slug}-m.svg", M, 494, title, body)

def footer():
    tag = " ".join(TAGLINE)
    for name, w, h, size, sub, lines in [("footer.svg", W, 190, 66, 21, [tag]), ("footer-m.svg", M, 206, 64, 22, TAGLINE)]:
        y, c = 88, w/2
        body = panel(w, h) + text(c, y, "Eduardo", size, GOLD, ITALIC, extra='text-anchor="middle" letter-spacing="-.8"')
        body += f'<path d="M{c-136} {y+22}C{c-60} {y+10} {c+20} {y+26} {c+72} {y+20}S{c+122} {y+14} {c+136} {y+13}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round"/>'
        body += "".join(text(c, y+62+i*27, line, sub, MUTED, ITALIC, extra='text-anchor="middle"') for i, line in enumerate(lines))
        save(name, w, h, f"Eduardo. {tag}", body)

def get(path, payload=None):
    req = urllib.request.Request("https://api.github.com/" + path, json.dumps(payload).encode() if payload else None,
                                 {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-gen"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def data_icons():
    """Tiles matching skillicons.dev (48 px, 8 px gap) for data tools it lacks or shows with tiny lettering."""
    bar = lambda x, y, w, h, c, rx=0: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"/>'
    tiles = [
        '<ellipse cx="16" cy="29" rx="7.5" ry="8.5" transform="rotate(-35 16 29)" fill="#3499cd"/><ellipse cx="30" cy="22" rx="11" ry="13" transform="rotate(38 30 22)" fill="#f89939"/>',
        bar(12, 14, 5, 26, "#fff") + bar(31, 8, 5, 26, "#fff") + bar(21.5, 7, 5, 7, "#fff") + bar(21.5, 17, 5, 5, "#ffca00") + bar(21.5, 25, 5, 5, "#e70488") + bar(21.5, 33, 5, 7, "#fff"),
        '<path d="M10 19.5C15 9.5 33 9.5 38 19.5C31 15.5 17 15.5 10 19.5ZM10 28.5C15 38.5 33 38.5 38 28.5C31 32.5 17 32.5 10 28.5Z" fill="#f37726"/><circle cx="36" cy="9" r="2.6" fill="#b8b8b8"/><circle cx="12" cy="39" r="3" fill="#b8b8b8"/><circle cx="11.5" cy="11" r="1.9" fill="#b8b8b8"/>',
        bar(10, 25, 8, 14, "#f7d774", 2) + bar(20, 17, 8, 22, "#f2c811", 2) + bar(30, 9, 8, 30, "#d9a300", 2)]
    save("tools-data.svg", 216, 48, "scikit-learn, pandas, Jupyter and Power BI",
         "".join(f'<g transform="translate({i*56} 0)"><rect width="48" height="48" rx="11" fill="#242938"/>{t}</g>' for i, t in enumerate(tiles)))

def month(iso):
    return dt.date.fromisoformat(iso[:10]).strftime("%b ’%y")

def activity():
    q = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}'
         'repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name pushedAt pullRequests{totalCount}'
         'defaultBranchRef{target{... on Commit{history{totalCount}}}}}}}}' % USER)
    user = get("graphql", {"query": q})["data"]["user"]
    repos = {r["name"]: r for r in user["repositories"]["nodes"] if r["name"] != USER}
    for n, (repo, slug, name, status, desc, tags, art) in enumerate(PROJECTS, 1):
        r = repos[repo]
        stats = [(r["defaultBranchRef"]["target"]["history"]["totalCount"], "commits"), (r["pullRequests"]["totalCount"], "pull reqs"), (month(r["pushedAt"]), "last push")]
        project(n, slug, name, status, desc, tags, art, stats)

    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    total = cal["totalContributions"]
    streak = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        streak = max(streak, run)
    busiest, peak = max(days, key=lambda d: d[1])
    since = dt.date.today() - dt.timedelta(days=365)
    prs = get(f"search/issues?q=author:{USER}+type:pr+is:public+created:>={since}&per_page=1")["total_count"]

    nums = [(total, "contributions this year"), (prs, "pull requests"), (len(repos), "public projects"), (f"{streak}d", "longest streak")]
    title = "Last 12 months: " + ", ".join(f"{n} {l}" for n, l in nums)
    def stat(cx, y, i, size, lab):
        n, label = nums[i]
        return text(cx, y, str(n), size, GOLD if i == 0 else TXT, SERIF, extra='text-anchor="middle"') + caps(cx, y+30, label, lab, anchor="middle")
    body = panel(W, 136) + '<path d="M231.5 32V104M447.5 32V104M649.5 32V104" stroke="#573c38"/>'
    save("stats.svg", W, 136, title, body + "".join(stat(cx, 68, i, 41, 12) for i, cx in enumerate([122, 339, 548, 756])))
    nums[0] = (total, "contributions")
    body = panel(M, 250) + '<path d="M215.5 26V224M24 125.5H406" stroke="#573c38"/>'
    save("stats-m.svg", M, 250, title, body + "".join(stat(107.5+i%2*215, 68+i//2*122, i, 50, 14) for i in range(4)))

    row = [(total, "contributions"), (sum(1 for _, c in days if c), "active days"), (f"{streak} days", "longest streak"), (f"{busiest:%b} {busiest.day} · {peak}", "busiest day")]
    def calendar(name, w, h, shown, x0, y0, pitch, places, num, lab, start, foot, caption=""):
        body = panel(w, h) + (caps(x0, y0-14, caption, lab, GOLD) if caption else "")
        for i, ((n, label), (x, y)) in enumerate(zip(row, places)):
            body += text(x, y, str(n), num, GOLD if i == 0 else TXT, SERIF) + caps(x, y+24, label, lab)
        for k, week in enumerate(weeks[-shown:]):
            for d, c in week:
                level = (c/peak)**.5
                col = "#241919" if not c else "#64161d" if level < .25 else "#a3232c" if level < .5 else EMBER if level < .75 else GOLD
                body += f'<rect x="{x0+k*pitch:.1f}" y="{y0+d.isoweekday()%7*pitch:.1f}" width="{pitch-3:.1f}" height="{pitch-3:.1f}" rx="2.5" fill="{col}"/>'
        y = y0 + 7*pitch + foot
        body += text(x0, y, start, foot*.72, MUTED) + text(x0+len(weeks[-shown:])*pitch-3, y, "Today", foot*.72, MUTED, extra='text-anchor="end"')
        save(name, w, h, "Contribution calendar. " + ", ".join(f"{label}: {n}" for n, label in row), body)
    calendar("commits.svg", W, 280, 53, 40, 116, 15.15, [(40, 58), (252, 58), (442, 58), (652, 58)], 30, 12, "12 months ago", 21)
    calendar("commits-m.svg", M, 380, 26, 24, 218, 14.8, [(24, 56), (228, 56), (24, 134), (228, 134)], 32, 13.5, "26 weeks ago", 25, "Last 26 weeks")

PROJECTS = [  # repository, slug, name, status, description, stack, cover
    ("TaticAnalytics", "tatic", "TaticAnalytics", "Public", "Windows desktop app for football tracking data: distance, top speed, heatmaps and estimated possession.",
     ["Java", "JavaFX", "Spring Boot", "Python"], art_tatic()),
    ("scouting-project", "scouting", "Scouting Série A", "Phase 1 done", "Moneyball for Brazilian football: a position-aware cost-benefit score for the 2024 season.",
     ["Python", "pandas", "Power BI"], art_scouting()),
    ("cs2-metrics-hub", "cs2", "CS2 Analytics Hub", "In progress", "Performance ratings for Counter-Strike 2 players, built from their match history.",
     ["Python", "FastAPI", "SQLite"], art_cs2()),
    ("tech4sports-lp-alpha", "tech4sports", "tech4sports", "Public", "Website for a community about technology applied to sports.",
     ["HTML", "CSS", "JavaScript"], art_web()),
]

header(); footer(); data_icons()
badge("linkedin", "LinkedIn", "Eduardo Marinho"); badge("instagram", "Instagram", "_eeduardosilvaa"); badge("demo", "Demo", "TaticAnalytics")
for n, (slug, name, line) in enumerate([("about", "About", "Hello, I’m Eduardo."), ("work", "Selected work", "Where technology meets sport."), ("toolkit", "Toolkit", "What I build with."),
                                        ("log", "Commit log", "The last twelve months."), ("connect", "Connect", "Let’s talk tech and sport.")], 1):
    chapter(n, slug, name, line)
if os.environ.get("GH_TOKEN"): activity()
