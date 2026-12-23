"""Portrait card: the picture prints as ASCII, turns into the untouched original, then the name draws."""
import base64
import json
import os
import numpy as np
from PIL import Image
import kit

W, H, R = 736, 1090, 56
SRC = os.path.join(kit.HERE, "portrait.jpg")
# The card is always black, so its text colours must not follow the page theme.
WHITE = 'style="fill:#fff"'
RAMP = " .:-=+*#%@"
COLS, ROWS = 116, 70
PRINT, FADE = 2.6, 1.4           # seconds: rows printing, then ASCII -> picture
NAME_AT = PRINT + FADE + .1
WRITE = 2.9                      # seconds the pen needs for the whole name
ROLE_RIGHT, ROLE_Y = 636, 322     # right end and baseline of the second line
SIG_K, SIG_X, SIG_Y = 1.24, -159, -42   # the signature's place on the card


def ascii_rows(img_w, img_h):
    """One <text> per row, trimmed to its ink and placed on the picture's own grid."""
    # The file itself is embedded as is; this copy is only read for its brightness.
    lum = np.asarray(Image.open(SRC).convert("L"), dtype=float)
    cw, ch = img_w / COLS, img_h / ROWS
    out = []
    for r in range(ROWS):
        band = lum[round(r * ch):round((r + 1) * ch)]
        row = ""
        for c in range(COLS):
            cell = band[:, round(c * cw):round((c + 1) * cw)]
            # The picture is thin light lines on black, so the brightest pixels carry the drawing.
            v = max(0, np.percentile(cell, 88) - 14)
            row += RAMP[min(9, int((min(v, 170) / 170) ** .75 * 9.4))]
        ink = row.strip()
        if not ink:
            continue
        x = (len(row) - len(row.lstrip())) * cw
        out.append(f'<text xml:space="preserve" x="{x:g}" y="{(r + .78) * ch:.1f}" textLength="{len(ink) * cw:g}" '
                   f'style="animation-delay:{r * PRINT / ROWS:.2f}s">{ink}</text>')
    return "".join(out)


def name():
    """Tevad as signed on the logo: the pen strokes uncover the outlines, then the smoke spreads."""
    with open(os.path.join(kit.HERE, "art", "signature.json"), encoding="utf-8") as f:
        sig = json.load(f)
    with open(os.path.join(kit.HERE, "art", "smoke.webp"), "rb") as f:
        smoke = base64.b64encode(f.read()).decode()
    sw, sh = Image.open(os.path.join(kit.HERE, "art", "smoke.webp")).size
    lift = .07                                   # pause between two strokes
    pace = (WRITE - lift * (len(sig["strokes"]) - 1)) / sum(p["len"] for s in sig["strokes"] for p in s)
    at, pen = NAME_AT, ""
    for stroke in sig["strokes"]:
        for p in stroke:                         # short passes, so a wide one never uncovers the next letter
            t = p["len"] * pace
            pen += (f'<path class="pen" pathLength="1" stroke-width="{p["w"]:g}" '
                    f'style="animation-duration:{t:.3f}s;animation-delay:{at:.3f}s" d="{p["d"]}"/>')
            at += t
        at += lift
    # The smoke runs past the card, so it thins out before the edges.
    left, right = -SIG_X / SIG_K, (W - SIG_X) / SIG_K
    return (f'<linearGradient id="e" gradientUnits="userSpaceOnUse" x1="{left:.0f}" x2="{right:.0f}" y1="0" y2="0">'
            '<stop stop-color="#000"/><stop offset=".1" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="f" maskUnits="userSpaceOnUse" x="0" y="0" width="{sw}" height="{sh}"><rect width="{sw}" height="{sh}" fill="url(#e)"/></mask>'
            f'<mask id="n" maskUnits="userSpaceOnUse" x="0" y="0" width="{sw}" height="{sh}">{pen}</mask>'
            f'<g transform="translate({SIG_X} {SIG_Y}) scale({SIG_K})">'
            f'<g mask="url(#f)"><image class="smoke" width="{sw}" height="{sh}" href="data:image/webp;base64,{smoke}"/></g>'
            f'<path mask="url(#n)" fill-rule="evenodd" {WHITE} d="{sig["d"]}"/></g>')


def role():
    """AI Engineer in the same hand, tucked under the name between the tail of the T and the smoke."""
    with open(os.path.join(kit.HERE, "art", "signature.json"), encoding="utf-8") as f:
        r = json.load(f)["role"]
    return (f'<clipPath id="r"><rect class="l1" x="-4" y="-90" width="{r["w"] + 8:g}" height="130"/></clipPath>'
            f'<g transform="translate({ROLE_RIGHT - r["w"]:g} {ROLE_Y})"><path clip-path="url(#r)" d="{r["d"]}" '
            'style="fill:#dfe3e8;stroke:#dfe3e8;stroke-width:1.8;stroke-linejoin:round"/></g>')


def build():
    raw = open(SRC, "rb").read()
    iw, ih = Image.open(SRC).size
    ph = ih * W / iw
    # Resting styles are the finished card; every keyframe only describes where things come from.
    css = (".asc{opacity:0;animation:out 1.4s ease-in-out %.1fs backwards}"
           ".asc text{font:10.4px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Courier New',monospace;fill:#aeb6bf;"
           "animation:row .5s ease-out backwards}"
           ".pic{animation:in %.1fs ease-in-out %.1fs backwards}"
           ".pen{fill:none;stroke:#fff;stroke-linejoin:round;stroke-dasharray:1 2;animation:pen 1s linear backwards}"
           ".smoke{animation:smoke 2.4s ease-out %.1fs backwards}"
           ".l1{animation:wipe 1.3s cubic-bezier(.4,0,.4,1) %.1fs backwards}"
           "@keyframes in{from{opacity:0}}"
           "@keyframes out{from{opacity:1}to{opacity:0}}"
           "@keyframes row{0%%{opacity:0;fill:#fff}12%%{opacity:1;fill:#fff}}"
           "@keyframes wipe{from{transform:scaleX(0)}}"
           "@keyframes pen{from{stroke-dashoffset:1}}"
           "@keyframes smoke{from{opacity:0;transform:translateX(-26px)}}"
           "@media(prefers-reduced-motion:reduce){.asc{display:none}}"
           ) % (PRINT, FADE, PRINT, NAME_AT + 1.2, NAME_AT + WRITE + .1)
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{W}" height="{H}" fill="#000"/>'
            f'<g class="asc" aria-hidden="true" transform="translate(0 {H - ph:g})">{ascii_rows(W, ph)}</g>'
            f'<image class="pic" y="{H - ph:g}" width="{W}" height="{ph:g}" href="data:image/jpeg;base64,{base64.b64encode(raw).decode()}"/>'
            + name()
            + role()
            + "</g>")
    return kit.svg(W, H, "Tevad", "Glowing outline of a boy looking up with a butterfly on his nose, under the signature Tevad, AI engineer.", body, css)


if __name__ == "__main__":
    kit.save("portrait.svg", build(), themed=False)
