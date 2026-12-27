"""Render the Pages tree with Quarto and the standard library. Run from this directory."""
import csv
from html import escape
import json
from pathlib import Path
import shutil
import subprocess

SITE = "https://snaildev99.github.io/oot/"
REPO = "https://github.com/snaildev99/oot"
OUT = Path("docs")
TOPICS = [
    ("roll-hop", "Roll hops", "Tap X 13 frames after the landing roll begins. On flat ground, repeat every 43 frames.", "Gym + emulator", "roll-hop/"),
    ("bhop", "Boomerang hops", "Cancel landing recovery with ZR, Y and a fresh hop. Chain every 29 frames at 6.4 m/s.", "Gym + emulator", "bhop/"),
    ("rolls", "Faster rolls", "Time ZL between rolls for a small gain. See when a slash or a side hop helps with turns.", "Gym", "rolls.md"),
    ("backfill", "The backfill algorithm", "Change the finish distance and find out when delaying a hop saves frames.", "Interactive", "roll-hop/"),
    ("slopes", "Slopes and banks", "The 13-frame input window holds on inclines. Flight time changes with the slope.", "Gym", "slopes.md"),
    ("jsc", "JSC++", "Swap items twice during one pause. Compare the Nut and Slingshot jump-slash cancels.", "Gym + emulator", "jsc.md"),
    ("actor-jump", "Actor Jump", "Use the Ocarina to launch off a chest, a crate or a boulder. Find out which surfaces work.", "Gym", "actor-jump.md")
]
LOGO = '<svg aria-hidden="true" viewBox="0 0 55 26" fill="none" stroke-width="2.7"><path d="M1 23 Q17 -18 33 23" stroke="#305599"/><path d="M19 23 Q35 -18 51 23" stroke="#b34428"/><path d="M0 23H54" stroke="currentColor"/></svg>'
NAV = f'<a href="{REPO}/tree/main/research">Research ↗</a><a href="{REPO}">GitHub ↗</a>'


def write(slug, name, description, content):
    root = "../" if slug else "./"
    folder = OUT / slug
    folder.mkdir(exist_ok=True)
    title = (name + " · " if slug else "") + "Movement Theory · Ocarina of Time (2026)"
    page = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}">
<meta name="author" content="Snail"><meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}"><link rel="canonical" href="{SITE}{slug+'/' if slug else ''}">
<link rel="stylesheet" href="{root}assets/site.css"><link rel="icon" href="{root}assets/arc.svg"></head>
<body><header><a class="brand" href="{root}">{LOGO}Movement Theory</a>
<nav><a href="{root}#techniques">Techniques</a>{NAV}</nav></header>
<main>{content}</main>
<footer><span>By <a href="https://github.com/snaildev99">Snail</a> · Unofficial community research</span>
<a href="{REPO}/issues">Report a correction ↗</a></footer>
</body></html>"""
    (folder / "index.html").write_bytes(page.encode("utf8"))


def chart():
    runs = {key: [] for key in ["cruise", "backfill"]}
    with open("research/roll-hop/verification/observed.csv", encoding="utf8") as data:
        for r in csv.DictReader(data):
            if r["run"] in runs and int(r["read"]) >= 244:
                runs[r["run"]].append([float(r["distance_m"]),float(r["height_m"])])
    assert [len(a) for a in runs.values()] == [46, 40]
    def project(d,h):
        return [round(34+(d-24)*108,2),round(193-h*263,2)]
    tracks = {k:[project(*p) for p in a] for k,a in runs.items()}
    marks = ''
    for i in range(24,29):
        x = project(i,0)[0]
        marks += f'<path d="M{x} 37V194"/><text x="{x}" y="216">{i} m</text>'
    for k,a in tracks.items():
        pairs = " ".join(f"{x},{y}" for x,y in a)
        x,y = a[39]
        marks += f'<polyline class="{k}" points="{pairs}"/><circle class="{k}" id="{k}" cx="{x}" cy="{y}" r="6"/>'
    return f"""<figure>
<div class="legend"><span>Cruise</span><span>Backfill</span><span>27.80 m finish</span></div>
<svg class="plot" viewBox="0 0 560 230" role="img" aria-label="Height against distance on the last hop. At frame 283 the backfilled route is grounded beyond the line while cruise is airborne.">
<rect x="444.4" width="100" y="34" height="159" fill="#e9e6d9"/>
<path d="M444.4 32V193" class="finish"/><path d="M34 193H544" class="base"/>
{marks}</svg>
<div class="scrub"><button id="play" type="button">Play</button>
<input type="range" aria-label="Replay frame" min="244" max="289" value="283" id="frame">
<label for="frame">Frame <output id="read">283</output></label></div>
<figcaption>Height exaggerated · <span id="note">Backfill finishes. Cruise is still airborne.</span></figcaption>
<script type="application/json" id="tracks">{json.dumps(tracks)}</script>
<script src="assets/plot.js" defer></script></figure>"""


def build():
    (OUT / "assets").mkdir(parents=True,exist_ok=True)
    (OUT / ".nojekyll").touch()
    (OUT / "assets/arc.svg").write_text(LOGO.replace("aria-hidden", 'xmlns="http://www.w3.org/2000/svg" aria-hidden'),encoding="utf8")
    subprocess.run(["quarto","render","chapter","--to","html"],check=True)
    (OUT / "backfill").mkdir(exist_ok=True)
    html = Path("chapter/_book/index.html").read_text(encoding="utf8")
    html = html.replace(SITE+"bhop/", "../bhop/").replace("<title>Movement Theory</title>",
                        '<title>Backfill · Movement Theory</title><link rel="icon" href="../assets/arc.svg">'
                        f'<link rel="canonical" href="{SITE}backfill/">')
    (OUT / "backfill/index.html").write_bytes(html.encode("utf8"))
    rows = ""
    for i,(key,title,desc,evidence,ref) in enumerate(TOPICS):
        rows += f"""<a class="row" href="{key}/"><span class="number">{i+1:02}</span>
<strong>{title}</strong><span class="desc">{desc}</span><small>{evidence}</small><span class="arrow" aria-hidden="true">↗</span></a>"""
        if key == "backfill":
            continue
        body = subprocess.check_output(["quarto","pandoc",f"guides/{key}.md","-f","gfm","-t","html5","--wrap=none"]).decode().replace("\r\n", "\n")
        body = body.replace(SITE, "../")
        after = TOPICS[(i+1) % len(TOPICS)]
        write(key,title,desc,f"""<article><a class="return" href="../#techniques">← All techniques</a>
<p class="kicker">{i+1:02} &nbsp; / &nbsp; {evidence}</p><h1>{title}</h1>{body}
<div class="end"><a href="{REPO}/{'tree' if ref.endswith('/') else 'blob'}/main/research/{ref}">Read the research ↗</a>
<a href="../{after[0]}/">Next · {after[1]} →</a></div></article>""")
    intro = "Frame-by-frame guides to movement in Ocarina of Time (2026), with tested inputs, interactive graphs and research notes."
    write("", "", intro, f"""<section class="hero"><div>
<p class="kicker">Ocarina of Time &nbsp; / &nbsp; 2026</p>
<h1>Movement<br><em>Theory</em></h1>
<p>How Link moves, one frame at a time. Tested inputs, speed comparisons and the physics behind the tricks.</p>
<a class="feature" href="backfill/">How a later jump saves six frames →</a>
</div>{chart()}</section>
<section id="techniques"><div class="heading"><h2>Techniques</h2><span>Input timing at 60 Hz</span></div>
{rows}</section>
<aside id="methods"><h2>About the tests</h2><p>The Gym replays inputs in the PC game. Emulator checks cover specific runs described in each guide. Hardware timing remains open. The <a href="{REPO}/tree/main/research">research notebook</a> includes test conditions, measurements and open questions.</p></aside>""")


if __name__ == "__main__":
    build()
