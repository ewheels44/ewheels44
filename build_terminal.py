"""Build terminal.svg from profile.json. Standard library only.

python3 build_terminal.py            use the numbers saved in stats.json
python3 build_terminal.py --refresh  fetch public numbers from GitHub first
"""
import datetime, json, os, sys, urllib.request
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
CW, LH, X0, Y0 = 8.4, 19, 24, 66
COLORS = {"text": "#c5c8c6", "blue": "#85befd", "dim": "#8f8b78", "pink": "#fd5ff1",
          "purple": "#b9b6fc", "green": "#94fa36", "yellow": "#f5ffa8"}


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def refresh(cfg):
    user = get(f"https://api.github.com/users/{cfg['user']}")
    commits = get(f"https://api.github.com/search/commits?q=author:{cfg['user']}&per_page=1")
    stats = {"Commits": commits["total_count"], "Public repos": user["public_repos"]}
    (HERE / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")


def table(head, rows, widths):
    line = lambda a, m, b, f: a + m.join(f * w for w in widths) + b
    row = lambda r: [("purple", "║ "), ("yellow", r[0].ljust(widths[0] - 1)), ("purple", "│ "),
                     ("text", r[1].ljust(widths[1] - 1)), ("purple", "║")]
    h = [("purple", "║ "), ("green", head[0].ljust(widths[0] - 1)), ("purple", "│ "),
         ("green", head[1].ljust(widths[1] - 1)), ("purple", "║")]
    return ([[("purple", line("╔", "╤", "╗", "═"))], h, [("purple", line("╟", "┼", "╢", "─"))]]
            + [row(r) for r in rows] + [[("purple", line("╚", "╧", "╝", "═"))]])


def output(b, cfg, stats):
    if "out" in b:
        return [[tuple(s)] for s in b["out"]]
    if "table" in b:
        return table(b["table"]["head"], b["table"]["rows"], b["table"]["widths"])
    if "pairs" in b:
        w = max(len(p[0]) for p in b["pairs"]) + 2
        return [[("blue", p[0].ljust(w)), ("text", p[1])] for p in b["pairs"]]
    if b.get("stats"):
        return table(["Title", "Count"], [[k, str(v)] for k, v in stats.items()], [16, 12])
    days = (datetime.date.today() - datetime.date.fromisoformat(cfg["joined"])).days
    return [[("text", f"{days:,} days on GitHub")]]


def spans(parts, y):
    s, x = "", X0
    for color, t in parts:
        if t.strip():
            t2 = t.rstrip()
            s += (f'<text x="{x:.1f}" y="{y}" fill="{COLORS[color]}" '
                  f'textLength="{len(t2) * CW:.1f}">{escape(t2)}</text>')
        x += len(t) * CW
    return s


def build():
    cfg = json.loads((HERE / "profile.json").read_text())
    if "--refresh" in sys.argv:
        refresh(cfg)
    stats = json.loads((HERE / "stats.json").read_text())
    pre = [("pink", cfg["prompt"]), ("text", ":~$ ")]
    px = X0 + sum(len(t) for _, t in pre) * CW
    body, y, t = "", Y0, 0.4
    for b in cfg["blocks"]:
        n, dur = len(b["cmd"]), len(b["cmd"]) * 0.05
        body += f'<g class="s" style="animation-delay:{t:.2f}s">{spans(pre, y)}</g>'
        t += 0.35
        # A background-coloured cover slides off the command, one character per step.
        body += spans([("text", " " * 17), ("text", b["cmd"])], y)
        body += (f'<g class="c" style="animation-duration:{t + dur:.2f}s">'
                 f'<g class="k" style="--w:{n * CW:.1f}px;animation:k {dur:.2f}s steps({n},end) {t:.2f}s both">'
                 f'<rect x="{px:.1f}" y="{y - 14}" width="{n * CW + 2:.1f}" height="19" fill="#161719"/>'
                 f'<rect class="s" style="animation-delay:{t - 0.35:.2f}s" x="{px:.1f}" y="{y - 13}" '
                 f'width="8" height="16" fill="#c5c8c6"/></g></g>')
        t += dur + 0.25
        y += LH
        for ln in output(b, cfg, stats):
            body += f'<g class="s" style="animation-delay:{t:.2f}s">{spans(ln, y)}</g>'
            t += 0.05
            y += LH
        t += 0.45
        y += 7
    body += (f'<g class="s" style="animation-delay:{t:.2f}s">{spans(pre, y)}'
             f'<rect class="b" x="{px:.1f}" y="{y - 13}" width="8" height="16" fill="#c5c8c6"/></g>')
    w, h = round(X0 * 2 + 66 * CW), y + 22
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" role="img">
<title>Terminal introducing Ethan Wheeler</title>
<style>
text{{font:14px 'DejaVu Sans Mono',Menlo,Consolas,monospace;white-space:pre}}
.s{{animation:s .01s linear both}}
.c{{opacity:0;animation:c 1s linear}}
.b{{animation:b 1.1s steps(1) infinite}}
@keyframes s{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes c{{from,to{{opacity:1}}}}
@keyframes k{{to{{transform:translateX(var(--w))}}}}
@keyframes b{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.s,.c,.k,.b{{animation:none!important}}}}
</style>
<rect width="{w}" height="{h}" rx="8" fill="#161719"/>
<circle cx="24" cy="23" r="7" fill="#f92672"/><circle cx="44" cy="23" r="7" fill="#f4bf75"/><circle cx="64" cy="23" r="7" fill="#a6e22e"/>
{body}
</svg>
'''
    (HERE / "terminal.svg").write_text(svg)
    print(f"{w}x{h}, {len(svg)} bytes, finishes at {t:.1f}s")


build()
