#!/usr/bin/env python3
"""Build the animated profile assets. Standard library only.
With GITHUB_TOKEN set it refreshes data/github.json; otherwise it reuses that file."""
import datetime as dt, json, os, re, sys, textwrap, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS, DATA = ROOT / "assets", ROOT / "data" / "github.json"
USER = "kumudkode"
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()  # IST

# Original one-liners; one per day. Add your own here.
QUOTES = """Ship the small thing today; the big thing is made of those.
A bug is a question your code is asking you.
Read the error twice before you change the code once.
Clear names are the cheapest documentation.
Make it work, then make it obvious.
The best animation helps you understand, then gets out of the way.
Every expert has a folder of broken first attempts.
Delete the code you are proud of if the project does not need it.
A test is a note to your future self that still runs.
Consistency beats intensity over a long enough timeline.
Start with the user's next step, not your favourite library.
If you cannot explain the flow, draw it.
Small commits make brave changes possible.
Curiosity is the dependency that never needs an update.
Fix the cause, not the symptom that shouted loudest.
Simple is a feature people feel before they can name it.
Learn the fundamentals once; reuse them in every framework.
A finished project teaches what ten tutorials cannot.
Automate the boring part and spend the time thinking.
Good design answers the question before it is asked.
Your first solution is a draft, so treat it kindly and edit hard.
Logs tell stories; write ones worth reading.
Ask for review early, while changing course is still cheap.
Build for the slow phone and the tired user.
Progress hides inside the days that feel ordinary.
One solved problem is a better portfolio than ten buzzwords.
Refactor with a safety net, not with hope.
The edge case you skip today will find your demo tomorrow.
Write code as if you will return to it on a Monday.
Stay a student, especially after something works.
Done and documented is better than clever and mysterious.""".split("\n")

QUERY = """query($login:String!){user(login:$login){
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{
name url stargazerCount pushedAt description primaryLanguage{name}
languages(first:20){edges{size node{name}}}}}}}"""

def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return json.loads(DATA.read_text())
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + token, "User-Agent": USER})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors"):
        sys.exit(f"GitHub API error: {body['errors']}")
    u = body["data"]["user"]
    repos = [r for r in u["repositories"]["nodes"] if r["name"].lower() != USER]
    langs = {}
    for r in repos:
        for e in r.pop("languages")["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    repos.sort(key=lambda r: (r["stargazerCount"], r["pushedAt"]), reverse=True)
    data = {"languages": langs, "repos": repos[:6],
            "calendar": u["contributionsCollection"]["contributionCalendar"]}
    DATA.write_text(json.dumps(data, indent=1))
    return data

SANS = "font-family:'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif"
MONO = "font-family:ui-monospace,SFMono-Regular,Consolas,monospace"

def text(x, y, s, size=16, fill="#e8ecf8", extra="", weight=400, mono=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'style="{MONO if mono else SANS}" {extra}>{escape(str(s))}</text>')

def svg(name, w, h, label, body, css=""):
    """Dark glass card with a travelling border beam."""
    r = f'x="1" y="1" width="{w-2}" height="{h-2}" rx="18"'
    (ASSETS / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, {'"': '&quot;'})}">
<defs><linearGradient id="g" x1="0" x2="1"><stop stop-color="#22d3ee"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#8b5cf6" stop-opacity=".45"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect {r}/></clipPath></defs>
<style>.beam{{stroke-dasharray:14 86;animation:beam 6s linear infinite}}@keyframes beam{{to{{stroke-dashoffset:-100}}}}
.drift{{animation:drift 9s ease-in-out infinite alternate}}@keyframes drift{{to{{transform:translate({w*0.6:.0f}px,0)}}}}
{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect {r} fill="#08080d"/>
<g clip-path="url(#c)"><ellipse class="drift" cx="{w*0.2:.0f}" cy="0" rx="{w*0.3:.0f}" ry="{h*0.8:.0f}" fill="url(#glow)"/>{body}</g>
<rect {r} fill="none" stroke="#ffffff" stroke-opacity=".1"/>
<rect class="beam" {r} fill="none" stroke="url(#g)" stroke-width="2" pathLength="100"/>
</svg>''')

def hero():
    rays = "".join(f'<path d="M600 -60 L{x-45} 460 L{x+45} 460Z" fill="url(#g)" class="ray" style="animation-delay:-{i*0.7:.1f}s"/>'
                   for i, x in enumerate(range(0, 1300, 150)))
    roles = ["Full-stack developer", "Next.js + React builder", "Learning Spring Boot", "Turning messy input into clear steps"]
    flips = "".join(f'<g class="flip" style="animation-delay:{i*3}s;opacity:{1 if i == 0 else 0}">'
                    + text(600, 262, r, 28, "#c4b5fd", 'text-anchor="middle"', 600) + "</g>" for i, r in enumerate(roles))
    body = (rays + text(600, 105, "ASSOCIATE ANALYST @ GLOBALLOGIC", 14, "#67e8f9", 'text-anchor="middle" letter-spacing="5"', mono=True)
            + text(600, 200, "Kumud Ranjan", 92, "url(#shine)", 'text-anchor="middle" letter-spacing="-2"', 800) + flips
            + text(600, 325, "github.com/kumudkode", 14, "#8b93a7", 'text-anchor="middle"', mono=True))
    body = ('<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" x2="600" spreadMethod="reflect"><stop stop-color="#fff"/><stop offset=".5" stop-color="#a5b4fc"/><stop offset="1" stop-color="#67e8f9"/>'
            '<animate attributeName="x1" values="0;1200" dur="7s" repeatCount="indefinite"/><animate attributeName="x2" values="600;1800" dur="7s" repeatCount="indefinite"/></linearGradient>') + body
    svg("hero.svg", 1200, 370, "Kumud Ranjan, full-stack developer", body,
        ".ray{opacity:.05;animation:ray 6s ease-in-out infinite alternate}@keyframes ray{to{opacity:.16}}"
        ".flip{transform-box:fill-box;transform-origin:center;animation:flip 12s infinite both}"
        "@keyframes flip{0%{opacity:0;transform:translateY(22px) scaleY(.2)}4%,22%{opacity:1;transform:none}26%,100%{opacity:0;transform:translateY(-22px) scaleY(.2)}}")

def quote():
    q = QUOTES[TODAY.toordinal() % len(QUOTES)]
    lines = textwrap.wrap(q, 62)
    body = text(40, 48, f"QUOTE OF THE DAY · {TODAY:%d %b %Y}".upper(), 13, "#67e8f9", 'letter-spacing="4"', mono=True)
    for i, l in enumerate(lines):
        body += f'<g class="in" style="animation-delay:{i*0.35:.2f}s">' + text(600, 100 + i*40, l, 30, "#f5f3ff", 'text-anchor="middle"', 600) + "</g>"
    svg("quote.svg", 1200, 120 + 40*len(lines), "Quote of the day: " + q, body,
        ".in{animation:in 1.2s ease-out both}@keyframes in{from{opacity:0;filter:blur(10px);transform:translateY(14px)}}")

def skills(langs):
    rows = [["Next.js", "React", "TypeScript", "JavaScript", "Tailwind CSS", "Framer Motion", "Firebase", "Recharts", "Gemini", "Groq", "GSAP"],
            ["Node.js", "Express", "MongoDB", "MySQL", "Django", "Python", "Java", "Spring Boot", "Shell", "AWS", "GitHub Actions"]]
    body = ""
    for n, row in enumerate(rows):
        chips, x = "", 0
        for s in row:
            w = len(s)*9 + 34
            chips += (f'<rect x="{x}" y="{24+n*52}" width="{w}" height="36" rx="18" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".14"/>'
                      + text(x + w/2, 47+n*52, s, 15, extra='text-anchor="middle"'))
            x += w + 14
        body += (f'<g class="m{n}">{chips}<g transform="translate({x},0)">{chips}</g></g>'
                 f'<style>.m{n}{{animation:m{n} 32s linear infinite {"reverse" if n else ""}}}@keyframes m{n}{{to{{transform:translateX(-{x}px)}}}}</style>')
    body += text(40, 165, "CODE FOOTPRINT · share of bytes in public repos (not a skill score)", 13, "#8b93a7", mono=True)
    total = sum(langs.values()) or 1
    for i, (k, v) in enumerate(sorted(langs.items(), key=lambda kv: -kv[1])[:6]):
        y, p = 195 + i*34, v*100/total
        body += (text(40, y+10, k, 15) + f'<rect x="190" y="{y}" width="900" height="10" rx="5" fill="#fff" fill-opacity=".07"/>'
                 f'<rect class="bar" style="animation-delay:{i*.15:.2f}s" x="190" y="{y}" width="{max(8, p*9):.0f}" height="10" rx="5" fill="url(#g)"/>'
                 + text(1160, y+10, f"{p:.1f}%", 14, "#c4b5fd", 'text-anchor="end"', mono=True))
    svg("skills.svg", 1200, 195 + min(6, len(langs))*34 + 20, "Tech stack and language share", body,
        ".bar{transform-box:fill-box;transform-origin:left;animation:grow 1.6s cubic-bezier(.2,.8,.2,1) both}@keyframes grow{from{transform:scaleX(0)}}")

PROJECTS = [
    ("careconnect", "01 · FLAGSHIP", "CareConnect", "Prescription photo to medicine inventory, reminders and health dashboard.", "Next.js · TypeScript · Firebase · Gemini · Groq"),
    ("maze", "02 · ALGORITHMS", "Maze Runner", "Generates mazes and visualises A* pathfinding, live in the browser.", "JavaScript · HTML · CSS · no libraries"),
    ("toolkit", "03 · DEVOPS", "Shell Utility Toolkit", "Linux scripts for monitoring, backups and logs, with automated tests.", "Bash · GitHub Actions"),
    ("portfolio", "04 · MOTION", "Portfolio", "Editorial portfolio with custom cursor, magnetic buttons and smooth scroll.", "HTML · Tailwind · GSAP · Lenis"),
]

def projects():
    for i, (slug, tag, title, desc, stack) in enumerate(PROJECTS):
        body = (f'<rect class="sweep" style="animation-delay:{i*1.2}s" x="-200" y="-60" width="90" height="380" fill="#fff" opacity=".05" transform="skewX(-18)"/>'
                + text(32, 46, tag, 13, "#67e8f9", 'letter-spacing="3"', mono=True) + text(32, 94, title, 34, "#fff", weight=800)
                + "".join(text(32, 132 + j*26, l, 17, "#aab2c8") for j, l in enumerate(textwrap.wrap(desc, 58)))
                + text(32, 212, stack, 13, "#c4b5fd", mono=True) + text(560, 50, "↗", 26, "#f472b6", 'text-anchor="end"'))
        svg(f"card-{slug}.svg", 590, 240, f"{title}: {desc}", body,
            ".sweep{animation:sweep 7s ease-in-out infinite}@keyframes sweep{0%,55%{translate:0 0}90%,100%{translate:1000px 0}}")

def activity(cal):
    if not cal:
        svg("activity.svg", 1200, 200, "Contribution data appears after the first workflow run",
            text(600, 108, "Contribution data appears after the first workflow run", 20, "#aab2c8", 'text-anchor="middle"'))
        return
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur = 0
    past = days[:-1] if days and not days[-1]["contributionCount"] else days  # today may still be empty
    for d in reversed(past):
        if not d["contributionCount"]:
            break
        cur += 1
    body = ""
    for x, (label, val) in enumerate([("contributions, last year", cal["totalContributions"]), ("current streak, days", cur),
                                      ("longest streak, days", best), ("active days", sum(1 for d in days if d["contributionCount"]))]):
        body += text(60 + x*285, 65, val, 40, "url(#g)", weight=800) + text(60 + x*285, 90, label, 13, "#8b93a7", mono=True)
    peak = max([d["contributionCount"] for d in days] + [1])
    for i, w in enumerate(cal["weeks"]):
        cells = ""
        for d in w["contributionDays"]:
            dow = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            n = d["contributionCount"]
            fill, op = ("#ffffff", .06) if not n else ("#a78bfa", round(.35 + .65*min(1, n/peak*2), 2))
            cells += f'<rect x="{68+i*20.2:.1f}" y="{118+dow*20}" width="15" height="15" rx="4" fill="{fill}" fill-opacity="{op}"/>'
        body += f'<g class="wave" style="animation-delay:{i*.06:.2f}s">{cells}</g>'
    svg("activity.svg", 1200, 280, f"{cal['totalContributions']} contributions in the last year", body,
        ".wave{animation:wave 4s ease-in-out infinite}@keyframes wave{10%{transform:translateY(-5px);filter:brightness(1.7)}20%{transform:none}}")

def repo_table(repos):
    if not repos:
        return "_Top repositories appear here after the first workflow run._"
    clean = lambda s: escape(" ".join((s or "—").split())).replace("|", "\\|")[:100]
    rows = ["| Repository | About | Language | ★ |", "| --- | --- | --- | --- |"]
    rows += [f"| [**{r['name']}**]({r['url']}) | {clean(r['description'])} | {(r['primaryLanguage'] or {}).get('name', '—')} | {r['stargazerCount']} |" for r in repos]
    return "\n".join(rows)

def main():
    ASSETS.mkdir(exist_ok=True)
    data = fetch()
    hero(); quote(); skills(data["languages"]); projects(); activity(data["calendar"])
    readme = ROOT / "README.md"
    new = re.sub(r"(<!-- REPOS:START -->).*?(<!-- REPOS:END -->)",
                 lambda m: f"{m[1]}\n{repo_table(data['repos'])}\n{m[2]}", readme.read_text(), flags=re.S)
    readme.write_text(new)

if __name__ == "__main__":
    main()
