"""Shared look for every graphic on the profile: colours, lettering and SVG helpers."""
import json
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
# Two files per graphic: GitHub's <picture> picks one from the viewer's own GitHub theme.
# (A media query inside the SVG would follow the operating system instead.)
DARK = ".ink{fill:#f0f6fc}.mut{fill:#8b949e}.lin{stroke:#30363d}.sink{stroke:#f0f6fc}.card{fill:#010409;stroke:#30363d}"
LIGHT = ".ink{fill:#1f2328}.mut{fill:#59636e}.lin{stroke:#d1d9e0}.sink{stroke:#1f2328}.card{fill:#f6f8fa;stroke:#d1d9e0}"
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
_fonts = {}

def _font(weight):
    if weight not in _fonts:
        _fonts[weight] = instantiateVariableFont(TTFont(os.path.join(HERE, "fonts", "CascadiaMono.ttf")), {"wght": weight})
    return _fonts[weight]

def width(s, size):
    """Advance of a string: every glyph in the face is the same width."""
    f = _font(400)
    return len(s) * f["hmtx"]["zero"][0] * size / f["head"].unitsPerEm

def text(s, x, y, size, cls="ink", weight=400, anchor="start", extra=""):
    """Text as outlines, so it looks the same on every machine."""
    f = _font(weight); glyphs = f.getGlyphSet(); cmap = f.getBestCmap()
    k = size / f["head"].unitsPerEm; step = width("0", size)
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * step * len(s)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        glyphs[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += step
    return f'<path class="{cls}" d="{pen.getCommands()}" {extra}/>'

with open(os.path.join(HERE, "art", "letters.json"), encoding="utf-8") as f:
    LETTERS = json.load(f)   # hand lettering as outlines: 1 unit = a capital's height, y 0 = baseline

def word_width(s, cap):
    return LETTERS[s]["w"] * cap

def word(s, x, y, cap, cls="ink", anchor="start", extra=""):
    """A drawn word; only the words in letters.json exist."""
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * word_width(s, cap)
    return f'<path class="{cls}" fill-rule="evenodd" transform="translate({x:.2f} {y:.2f}) scale({cap})" d="{LETTERS[s]["d"]}" {extra}/>'

def number(n, x, y, cap, cls="ink"):
    """Any whole number, set from the ten drawn digits (a thin space splits thousands)."""
    out = []
    for c in f"{n:,}":
        if c == ",":
            x += .16 * cap; continue
        out.append(word(c, x, y, cap, cls)); x += word_width(c, cap) + .13 * cap
    return "".join(out)

def svg(w, h, title, desc, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{title}</title><desc>{desc}</desc><style>{DARK}{css}{CALM}</style>{body}</svg>")

def save(name, s, themed=True):
    """Write name.svg (light) and name-dark.svg, or a single file when it brings its own background."""
    os.makedirs(ASSETS, exist_ok=True)
    out = {name.replace(".svg", "-dark.svg"): s, name: s.replace(DARK, LIGHT)} if themed else {name: s}
    for n, body in out.items():
        with open(os.path.join(ASSETS, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
