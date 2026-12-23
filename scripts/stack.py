"""Ten stack tiles: each real logo as glowing outlines, with a light that runs along them forever. Run: python stack.py"""
import os, re
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
import kit

LOGOS = os.path.join(kit.HERE, "logos")           # shapes from Simple Icons (CC0); the marks belong to their owners
STACK = [("python", "python", "Python"), ("cpp", "cplusplus", "C++"), ("rust", "rust", "Rust"),
         ("js", "javascript", "JavaScript"), ("html", "html5", "HTML"), ("react", "react", "React"),
         ("mongodb", "mongodb", "MongoDB"), ("docker", "docker", "Docker"), ("git", "git", "Git"),
         ("actions", "githubactions", "GitHub Actions")]
# Which outlines of a logo move, and how: {class: [outline numbers]}. The rest stay still.
MOVES = {"python": {"up": [0, 1], "down": [2, 3]}, "cpp": {"p1": [2], "p2": [3]}, "rust": {"spin": [0]},
         "js": {"beat": [1, 2]}, "html": {"beat": [1]}, "react": {"turn": "all"}, "mongodb": {"sway": "all"},
         "docker": {"bob": "all"}, "git": {"rock": "all"},
         "actions": {"n1": [2, 3, 6], "n2": [7, 0], "n3": [8, 1], "n4": [5, 9, 10], "n5": [11, 12]}}
S, CX, CY = 88, 80, 66                             # logo size and centre on the 160 x 166 tile

CSS = """.o{fill:none;stroke-linejoin:round;stroke-linecap:round}
.g1{stroke:#fff;stroke-width:1.9;opacity:.07}.g2{stroke:#fff;stroke-width:.9;opacity:.17}.l{stroke:#aab0b6;stroke-width:.35}
.c{stroke:#fff;stroke-width:.55;stroke-dasharray:16 84;animation:run 5s linear infinite}
.h{stroke:#fff;stroke-width:1.7;opacity:.3;stroke-dasharray:16 84;animation:run 5s linear infinite}
@keyframes run{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
.m{transform-box:view-box;transform-origin:12px 12px}
.turn{animation:turn 16s linear infinite}.spin{animation:turn 24s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}
.up{animation:up 4s ease-in-out infinite}@keyframes up{50%{transform:translate(-.45px,-.45px)}}
.down{animation:down 4s ease-in-out infinite}@keyframes down{50%{transform:translate(.45px,.45px)}}
.bob{animation:bob 4s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(.6px) rotate(-1.6deg)}50%{transform:translateY(-.8px) rotate(1.6deg)}}
.sway{transform-origin:12px 24px;animation:sway 5s ease-in-out infinite}@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}
.rock{animation:rock 5s ease-in-out infinite}@keyframes rock{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}
.beat{animation:beat 3s ease-in-out infinite}@keyframes beat{0%,100%{opacity:.7}50%{opacity:1}}
.p1,.p2,.n1,.n2,.n3,.n4,.n5{animation:pop 3.6s ease-in-out infinite}@keyframes pop{0%,45%,100%{opacity:.6}18%{opacity:1}}
.p2,.n2{animation-delay:.5s}.n3{animation-delay:1s}.n4{animation-delay:1.5s}.n5{animation-delay:2s}"""


def outlines(name):
    with open(os.path.join(LOGOS, name + ".svg"), encoding="utf-8") as f:
        d = re.search(r'<path d="([^"]+)"', f.read()).group(1)
    rec = RecordingPen(); parse_path(d, rec); parts = []
    for op, args in rec.value:
        if op == "moveTo":
            parts.append(SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")))
        getattr(parts[-1], op)(*args)
    return [p.getCommands() for p in parts]


def size(d):
    pen = BoundsPen(None); parse_path(d, pen); x0, y0, x1, y1 = pen.bounds
    return max(x1 - x0, y1 - y0)


def draw(ds, delay):
    """Soft glow, steady line, then the running light on top."""
    still = "".join(ds)
    out = "".join(f'<path class="o {c}" d="{still}"/>' for c in ("g1", "g2", "l"))
    for d in ds:
        if size(d) < 7:                             # a running light on tiny shapes only flickers
            continue
        out += "".join(f'<path class="o {c}" pathLength="100" style="animation-delay:-{delay:.1f}s" d="{d}"/>' for c in ("h", "c"))
    return out


def tile(key, icon, label, n):
    ds = outlines(icon); moves = MOVES[key]; body = ""; used = set()
    for cls, idx in moves.items():
        idx = range(len(ds)) if idx == "all" else idx
        used |= set(idx); body += f'<g class="m {cls}">{draw([ds[i] for i in idx], n * .7)}</g>'
    rest = [d for i, d in enumerate(ds) if i not in used]
    if rest:
        body = draw(rest, n * .7) + body
    kit.save(f"stack-{key}.svg", kit.svg(160, 166, label, f"{label} logo in glowing outlines",
        '<g class="rise"><rect width="160" height="166" rx="18" fill="#000"/>'
        f'<svg x="{CX - S / 2}" y="{CY - S / 2}" width="{S}" height="{S}" viewBox="0 0 24 24" overflow="visible">{body}</svg>'
        + kit.word(label, 80, 150, 12.5, anchor="middle") + "</g>",
        CSS.replace("\n", "") + kit.rise(.3 + n * .09, 14, .8)), themed=False)


if __name__ == "__main__":
    for n, (key, icon, label) in enumerate(STACK):
        tile(key, icon, label, n)
