"""Draw the project animations in projects/. Standard library only."""
from pathlib import Path

T, W, H = 11.0, 602, 262
RED, GREEN, TEXT, DIM, PURPLE = "#ff7b9c", "#94fa36", "#c5c8c6", "#9a9684", "#b9b6fc"
STARTS = [0.6, 2.5, 4.4]
DRAW = 1.3
css, body = "", ""


def pct(t):
    return f"{100 * t / T:.2f}%"


def show(name, t):
    global css
    css += f"@keyframes {name}{{0%,{pct(t)}{{opacity:0}}{pct(t + .15)},96%{{opacity:1}}100%{{opacity:0}}}}"
    return f'style="animation:{name} {T}s linear infinite"'


def trace(name, d, color, t):
    global css
    css += (f"@keyframes {name}{{0%,{pct(t)}{{stroke-dashoffset:1;opacity:0}}{pct(t + .05)}{{stroke-dashoffset:1;opacity:1}}{pct(t + DRAW)},96%"
            f"{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}")
    return (f'<path d="{d}" pathLength="1" stroke-dasharray="1" fill="none" stroke="{color}" stroke-width="2.5" '
            f'stroke-linecap="round" style="animation:{name} {T}s ease-in-out infinite"/>')


def label(x, y, s, color, extra="", anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" {extra}>{s}</text>'


def panel(ox, key, title, wall, runs, caption, cap_color):
    s = f'<g transform="translate({ox} 0)">' + label(0, 34, title, PURPLE)
    s += wall
    for i, (d, color, mx, my, mark) in enumerate(runs):
        s += trace(f"{key}{i}", d, color, STARTS[i])
        s += label(mx, my, mark, color, show(f"{key}m{i}", STARTS[i] + DRAW))
    s += (f'<rect x="0" y="114" width="58" height="30" rx="6" fill="#24262b" stroke="#5b5e66"/>'
          + label(29, 133, "agent", TEXT, anchor="middle")
          + f'<rect x="188" y="114" width="82" height="30" rx="6" fill="#24262b" stroke="#5b5e66"/>'
          + label(229, 133, "test data", TEXT, anchor="middle"))
    if key == "a":
        s += (f'<rect x="188" y="114" width="82" height="30" rx="6" fill="none" stroke="{RED}" stroke-width="2.5" '
              + show("leak", STARTS[2] + DRAW) + "/>")
    s += label(0, 236, caption, cap_color, show(f"{key}cap", STARTS[2] + DRAW + .4))
    return s + "</g>"


soft = f'<path d="M150 62V204" stroke="{DIM}" stroke-width="2" stroke-dasharray="3 7"/>'
hard = f'<path d="M150 62V204" stroke="{PURPLE}" stroke-width="6" stroke-linecap="round"/>'
prompt_runs = [
    ("M58 120C78 112 84 78 108 84S142 96 136 76S112 62 104 62", GREEN, 42, 66, "run 1 ✓"),
    ("M58 138C80 144 82 176 104 172S140 160 138 182S116 200 108 200", GREEN, 44, 204, "run 2 ✓"),
    ("M58 129C82 129 88 106 108 116S128 146 146 136S166 122 186 129", RED, 190, 106, "run 3 ✗")]
code_runs = [
    ("M58 120C74 100 92 104 104 86S126 66 143 76", PURPLE, 160, 80, "run 1 blocked"),
    ("M58 138C78 160 90 140 104 164S126 190 143 178", PURPLE, 160, 182, "run 2 blocked"),
    ("M58 129C82 129 88 106 108 116S128 146 143 129", PURPLE, 160, 106, "run 3 blocked")]

body = (panel(24, "a", "The rule in a prompt", soft, prompt_runs, "Run 3 slips through. No error.", RED)
        + panel(320, "b", "The rule in code", hard, code_runs, "Same answer every run.", GREEN))


def save(name, h, title, style, content):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" role="img">
<title>{title}</title>
<style>text{{font:12px 'DejaVu Sans Mono',Menlo,Consolas,monospace}}{style}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="{W}" height="{h}" rx="8" fill="#161719"/>
{content}
</svg>
"""
    (Path(__file__).parent / "projects" / f"{name}.svg").write_text(svg)


# 1. agent-guardrails: the same rule as a prompt and as code, over three runs
save("agent-guardrails", H, "agent-guardrails: with a rule in a prompt, the third run reaches the held-out test data. "
     "With the rule in code, every run is blocked.", css, '<path d="M301 24V238" stroke="#33363d"/>' + body)

YELLOW = "#f4bf75"


def pill(x, y, w, s, stroke="#5b5e66", extra=""):
    return (f'<g {extra}><rect x="{x}" y="{y}" width="{w}" height="30" rx="6" fill="#24262b" stroke="{stroke}"/>'
            + label(x + w / 2, y + 19, s, TEXT, anchor="middle") + "</g>")


# 2. agent-start-here: one pile of mixed items sorts itself by project, decisions on top
css, body, T = "", "", 9.0
ITEMS = [("api", ["decide: page style", "do: fix search", "run: import test"]),
         ("web", ["decide: dark mode", "do: signup copy", "run: layout check"]),
         ("mobile", ["decide: push tool", "do: offline list", "run: beta build"])]
PILE = [(-34, 66, -7), (52, 118, 5), (8, 92, -3), (-58, 134, 8), (70, 72, -9), (-12, 150, 4),
        (38, 150, -5), (-48, 98, 3), (20, 60, 6)]
ORDER = [4, 7, 1, 8, 0, 5, 2, 6, 3]
cells = [(c, r) for c in range(3) for r in range(3)]
for k in ORDER:
    c, r = cells[k]
    x, y = 24 + c * 191, 72 + r * 40
    px, py, rot = PILE[k]
    t = 2.6 + r * .25 + c * .12
    css += (f"@keyframes p{k}{{0%,{pct(t)}{{transform:translate({216 + px - x}px,{py - y}px) rotate({rot}deg)}}"
            f"{pct(t + 1.1)},95%{{transform:none}}100%{{transform:translate({216 + px - x}px,{py - y}px) rotate({rot}deg)}}}}")
    body += pill(x, y, 172, ITEMS[c][1][r], extra=f'class="p" style="animation:p{k} {T}s ease-in-out infinite"')


def between(name, a, b):
    global css
    css += f"@keyframes {name}{{0%,{pct(a)}{{opacity:0}}{pct(a + .2)},{pct(b)}{{opacity:1}}{pct(b + .2)},100%{{opacity:0}}}}"
    return f'style="animation:{name} {T}s linear infinite"'


for c, (name, _) in enumerate(ITEMS):
    body += label(24 + c * 191, 56, name, PURPLE, between(f"h{c}", 4.2, 8.3))
    body += f'<rect x="{24 + c * 191}" y="72" width="172" height="30" rx="6" fill="none" stroke="{YELLOW}" stroke-width="2.5" {between(f"d{c}", 4.6, 8.3)}/>'
css += ".p{transform-box:fill-box;transform-origin:center}.pre{opacity:0}"
body += f'<g class="pre" style="animation:pre {T}s linear infinite">' + label(24, 226, "Every project's open items in one pile.", DIM) + "</g>"
css += f"@keyframes pre{{0%,{pct(2.6)}{{opacity:1}}{pct(2.8)},{pct(8.7)}{{opacity:0}}100%{{opacity:1}}}}"
body += label(24, 226, "Sorted by project, with your decisions on top.", YELLOW, between("post", 4.6, 8.3))
save("agent-start-here", 250, "agent-start-here: a pile of mixed decisions, tasks and runs sorts itself into three "
     "projects, with the decisions on top", css, body)

# 3. raveneye: camera, stripes found by computer vision, live shape. Public facts only; keep methods out.
css, T = "", 10.0
STRIPES = [(105, 228), (140, 251), (175, 269)]  # height, back edge of the sail
SAIL = "M184 56C222 96 268 158 280 206L184 206Z"
body = (label(24, 34, "camera", PURPLE) + label(232, 34, "computer vision", PURPLE, anchor="middle")
        + label(578, 34, "live sail shape", PURPLE, anchor="end"))
body += (f'<path d="M72 131L184 56V206Z" fill="{YELLOW}" fill-opacity=".13" {show("cone", .5)}/>'
         f'<path d="{SAIL}" fill="#e8edf0"/><path d="M181 50V214" stroke="{DIM}" stroke-width="4" stroke-linecap="round"/>'
         f'<rect x="24" y="116" width="40" height="30" rx="6" fill="#24262b" stroke="#5b5e66"/>'
         f'<path d="M64 125L74 119V143L64 137Z" fill="#5b5e66"/><circle cx="44" cy="131" r="8" fill="none" stroke="{YELLOW}" stroke-width="2.5"/>'
         f'<rect x="424" y="54" width="154" height="154" rx="12" fill="#0e0f10" stroke="#5b5e66" stroke-width="3"/>'
         f'<path d="M300 131H408" stroke="#5b5e66" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>')
for i, (y, x) in enumerate(STRIPES):
    t, d = 1.4 + i * 1.3, f"M186 {y}Q{186 + (x - 186) * .42:.0f} {y + 17} {x} {y}"
    dy = 88 + i * 42
    body += f'<path d="{d}" fill="none" stroke="#9aa3a8" stroke-width="2.5"/>'
    body += trace(f"s{i}", d, "#e0307a", t).replace('stroke-width="2.5"', 'stroke-width="5"')
    body += f'<path d="M442 {dy}H560" stroke="#33363d" stroke-dasharray="3 5"/>'
    body += trace(f"o{i}", f"M442 {dy}Q488 {dy + 34} 560 {dy}", GREEN, t + .6)
body += label(24, 240, "See your sail's shape while there's still time to adjust it.", TEXT, show("cap", 5.8))
save("raveneye", 262, "RavenEye: a camera watches a sail, computer vision finds the stripes on it, and the sail's shape "
     "appears live on a screen", css, body)
