"""Portrait card: the picture prints as ASCII, turns into the untouched original, then the name draws."""
import base64
import os
import numpy as np
from PIL import Image
import kit

W, H, R, M = 736, 1090, 56, 56
SRC = os.path.join(kit.HERE, "portrait.jpg")
# The card is always black, so its text colours must not follow the page theme.
WHITE, GREY = 'style="fill:#fff"', 'style="fill:#8b949e"'
RAMP = " .:-=+*#%@"
COLS, ROWS = 116, 70
PRINT, FADE = 2.6, 1.4           # seconds: rows printing, then ASCII -> picture
NAME_AT = PRINT + FADE + .1
TOP = 62                         # top edge of the name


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
    """TEVAD in the drawn lettering, written from left to right by a sliding clip."""
    cap = (W - 2 * M) / kit.LETTERS["TEVAD"]["w"]
    return (f'<clipPath id="n"><rect class="wipe" y="0" width="{W}" height="{TOP + cap * 1.4:.0f}"/></clipPath>'
            f'<g clip-path="url(#n)">{kit.word("TEVAD", M, TOP + cap, cap, extra=WHITE)}</g>')


def build():
    raw = open(SRC, "rb").read()
    iw, ih = Image.open(SRC).size
    ph = ih * W / iw
    # Resting styles are the finished card; every keyframe only describes where things come from.
    css = (".asc{opacity:0;animation:out 1.4s ease-in-out %.1fs backwards}"
           ".asc text{font:10.4px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Courier New',monospace;fill:#aeb6bf;"
           "animation:row .5s ease-out backwards}"
           ".pic{animation:in %.1fs ease-in-out %.1fs backwards}"
           ".wipe{animation:wipe 1.7s cubic-bezier(.5,0,.3,1) %.1fs backwards}"
           ".l1,.l2{animation:in .7s ease-out %.1fs backwards}.l2{animation-delay:%.2fs}"
           "@keyframes in{from{opacity:0}}"
           "@keyframes out{from{opacity:1}to{opacity:0}}"
           "@keyframes row{0%%{opacity:0;fill:#fff}12%%{opacity:1;fill:#fff}}"
           "@keyframes wipe{from{transform:scaleX(0)}}"
           "@media(prefers-reduced-motion:reduce){.asc{display:none}}"
           ) % (PRINT, FADE, PRINT, NAME_AT, NAME_AT + 1.4, NAME_AT + 1.65)
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{W}" height="{H}" fill="#000"/>'
            f'<g class="asc" aria-hidden="true" transform="translate(0 {H - ph:g})">{ascii_rows(W, ph)}</g>'
            f'<image class="pic" y="{H - ph:g}" width="{W}" height="{ph:g}" href="data:image/jpeg;base64,{base64.b64encode(raw).decode()}"/>'
            + name()
            + f'<g class="l1">{kit.word("AI Engineer", M, 268, 34, extra=WHITE)}</g>'
            + f'<g class="l2">{kit.word("Riyadh", M, 322, 27, cls="mut", extra=GREY)}</g>'
            + "</g>")
    return kit.svg(W, H, "Tevad", "Glowing outline of a boy looking up with a butterfly on his nose, under the name Tevad, AI engineer, Riyadh.", body, css)


if __name__ == "__main__":
    kit.save("portrait.svg", build(), themed=False)
