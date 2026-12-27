"""Build the movement guide using Python and Quarto."""
from html import escape
from pathlib import Path
import re
import subprocess

SITE = "https://snaildev99.github.io/oot/"
REPO = "https://github.com/snaildev99/oot"
OUT = Path("docs")

# Slug, link text, quick instructions, research path
GROUPS = {
    "Moving faster": [
        ("roll-hop", "Roll hops", "Hold forward and ZL. Tap X to hop, A on landing, then X 13 frames later.", "roll-hop/"),
        ("bhop", "Boomerang hops", "With a sword and Boomerang, press ZR, Y, then ZL + X on frames 28, 29 and 30.", "bhop/"),
        ("rolls", "Faster rolls", "Tap A on frame 1. Hold ZL on 29, release it on 30 and tap A on 30 and 32.", "rolls.md"),
    ],
    "Gaining height": [
        ("jsc", "JSC++", "Swap off the Deku Stick and back in one pause. Each cycle takes 27 frames with Nuts or 23 with a Slingshot.", "jsc.md"),
        ("actor-jump", "Actor Jump", "On a chest, aim the Ocarina camera down. With the left stick centered, press ZL + B, then ZL + X one frame later.", "actor-jump.md"),
    ],
    "Adjusting your timing": [
        ("slopes", "Slopes and banks", "Tap X 13 frames after the landing roll starts, even on a slope.", "slopes.md"),
        ("backfill", "Timing the last hop", "If you need to land at the finish, try longer rolls. Use the backfill calculator to check the distance.", "roll-hop/"),
    ],
}
LOGO = '<svg aria-hidden="true" viewBox="0 0 55 26" fill="none" stroke-width="2.7"><path d="M1 23 Q17 -18 33 23" stroke="#305599"/><path d="M19 23 Q35 -18 51 23" stroke="#b34428"/><path d="M0 23H54" stroke="currentColor"/></svg>'
BUTTON = re.compile(r"\b(ZL|ZR|[ABXY])\b")


def write(slug, name, description, content):
    root = "../" if slug else "./"
    folder = OUT / slug
    folder.mkdir(exist_ok=True)
    title = (name + " · " if slug else "") + "OoT Movement Guide (2026)"
    page = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}">
<meta name="author" content="Snail"><meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}"><link rel="canonical" href="{SITE}{slug+'/' if slug else ''}">
<link rel="stylesheet" href="{root}assets/site.css?v=2"><link rel="icon" href="{root}assets/arc.svg"></head>
<body><header><a class="brand" href="{root}">{LOGO}OoT (2026)</a>
<nav><a href="{REPO}/tree/main/research">Research notes</a><a href="{REPO}">GitHub</a></nav></header>
<main>{content}</main>
<footer><span>Unofficial guide by <a href="https://github.com/snaildev99">Snail</a></span>
<a href="{REPO}/issues">Suggest a correction</a></footer>
</body></html>"""
    (folder / "index.html").write_bytes(page.encode("utf8"))


def build():
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / ".nojekyll").touch()
    icon = LOGO.replace("aria-hidden", 'xmlns="http://www.w3.org/2000/svg" aria-hidden')
    (OUT / "assets/arc.svg").write_bytes(icon.encode("utf8"))
    subprocess.run(["quarto", "render", "chapter", "--to", "html"], check=True)
    (OUT / "backfill").mkdir(exist_ok=True)
    html = Path("chapter/_book/index.html").read_text(encoding="utf8")
    html = html.replace(SITE+"bhop/", "../bhop/").replace("</head>",
                        '<link rel="icon" href="../assets/arc.svg">'
                        f'<link rel="canonical" href="{SITE}backfill/"></head>')
    (OUT / "backfill/index.html").write_bytes(html.encode("utf8"))

    sections = []
    for heading, topics in GROUPS.items():
        rows = []
        for key, title, desc, ref in topics:
            quick = BUTTON.sub(r"<kbd>\1</kbd>", escape(desc)).replace(" + ", "&nbsp;+&nbsp;")
            rows.append(f"""<a class="row" href="{key}/"><strong>{title}</strong>
<span>{quick}</span><span aria-hidden="true">›</span></a>""")
            if key == "backfill":
                continue
            raw = subprocess.check_output(["quarto", "pandoc", f"guides/{key}.md",
                                           "-f", "gfm", "-t", "html5", "--wrap=none"])
            body = raw.decode().replace("\r\n", "\n").replace(SITE, "../")
            notes = f"{REPO}/{'tree' if ref.endswith('/') else 'blob'}/main/research/{ref}"
            write(key, title, desc, f"""<article><a href="../#techniques">← All techniques</a>
<h1>{title}</h1>{body}<p class="more"><a href="{notes}">Test results and timing notes ↗</a></p></article>""")
        sections.append(f'<section><h2>{heading}</h2>{"".join(rows)}</section>')

    intro = "Ocarina of Time (2026) inputs and timing."
    write("", "", intro, f"""<div id="techniques"><h1>Movement guide</h1>
<p>{intro} One frame is 1/60 of a second.</p></div>
{"".join(sections)}
<p class="about" id="methods">These timings come from scripted inputs in the PC game.
The <a href="{REPO}/tree/main/research">test notes</a> show which runs also matched on emulator.
Console timing is still unverified.</p>""")


if __name__ == "__main__":
    build()
