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

def written(s, x, y, cap, at, dur, cls="ink"):
    """word(), uncovered from left to right as if it were being written. Needs WRITE in the css."""
    w = word_width(s, cap) + 6
    return (f'<clipPath id="w"><rect class="wr" y="0" width="{w:.1f}" height="{y + cap:.0f}" '
            f'style="transform:translateX({x - 3}px);--x:{x - 3}px;animation-duration:{dur}s;animation-delay:{at}s"/></clipPath>'
            f'<g clip-path="url(#w)">{word(s, x, y, cap, cls)}</g>')

WRITE = (".wr{animation:wr 1s cubic-bezier(.4,0,.3,1) backwards}"
         "@keyframes wr{from{transform:translateX(var(--x)) scaleX(0)}}")

def rise(at, dy=8, dur=.6):
    """Css for a graphic whose whole body sits in <g class="rise">: it fades in while moving up into place."""
    return (f".rise{{animation:rise {dur}s cubic-bezier(.2,.7,.2,1) {at:.2f}s backwards}}"
            f"@keyframes rise{{from{{opacity:0;transform:translateY({dy}px)}}}}")

def lift(img, points, grow=2, soft=1.4, halo=0, patch=None):
    """Take a drawing off a dark picture: (picture without it, the drawing as a data URI, its box). Points outline it.
    halo: how much further its glow is wiped off the picture. patch: (dx, dy) to clean background to fill the gap with."""
    import base64, io
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    shape = Image.new("L", img.size); ImageDraw.Draw(shape).polygon(points, fill=255); m = shape
    m = m.filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(soft))
    x0, y0, x1, y1 = m.getbbox(); a = np.asarray(img, float); k = np.asarray(m, float) / 255
    dark = np.percentile(a[y0:y1, x0:x1], 12)            # the black it was drawn on
    if halo:
        wide = shape.filter(ImageFilter.MaxFilter(2 * (grow + halo) + 1)).filter(ImageFilter.GaussianBlur(halo / 3))
        k = np.asarray(wide, float) / 255
    fill = np.roll(a, (-patch[1], -patch[0]), (0, 1)) if patch else dark
    rest = Image.fromarray((a * (1 - k) + fill * k).round().astype("uint8"))
    piece = Image.merge("LA", (img, m)).convert("RGBA").crop((x0, y0, x1, y1)); b = io.BytesIO(); piece.save(b, "WEBP", quality=90, method=6)
    return rest, "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(), (x0, y0, x1 - x0, y1 - y0)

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
