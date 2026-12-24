"""Portrait card: the picture prints as ASCII, then turns into the untouched original. The banner carries the name."""
import base64
import os
import numpy as np
from PIL import Image
import kit

W, H, R = 736, 1078, 56
SRC = os.path.join(kit.HERE, "portrait.jpg")
RAMP = " .:-=+*#%@"
COLS, ROWS = 116, 70
PRINT, FADE = 2.6, 1.4           # seconds: rows printing, then ASCII -> picture
FACE = 432                       # the x in the picture, at card width, that sits in the card's middle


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


def build():
    raw = open(SRC, "rb").read()
    iw, ih = Image.open(SRC).size
    ph = ih * W / iw
    zoom = H / 734                               # the picture fills the card from top to bottom
    x, y = W / 2 - FACE * zoom, H - ph * zoom
    # Resting styles are the finished card; every keyframe only describes where things come from.
    css = (".asc{opacity:0;animation:out %.1fs ease-in-out %.1fs backwards}"
           ".asc text{font:10.4px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Courier New',monospace;fill:#aeb6bf;"
           "animation:row .5s ease-out backwards}"
           ".pic{animation:in %.1fs ease-in-out %.1fs backwards}"
           "@keyframes in{from{opacity:0}}"
           "@keyframes out{from{opacity:1}to{opacity:0}}"
           "@keyframes row{0%%{opacity:0;fill:#fff}12%%{opacity:1;fill:#fff}}"
           "@media(prefers-reduced-motion:reduce){.asc{display:none}}") % (FADE, PRINT, FADE, PRINT)
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{W}" height="{H}" fill="#000"/><g transform="translate({x:.1f} {y:.1f}) scale({zoom:.4f})">'
            f'<g class="asc" aria-hidden="true">{ascii_rows(W, ph)}</g>'
            f'<image class="pic" width="{W}" height="{ph:g}" href="data:image/jpeg;base64,{base64.b64encode(raw).decode()}"/></g></g>')
    return kit.svg(W, H, "Portrait", "Glowing outline of a boy looking up with a butterfly on his nose.", body, css)


if __name__ == "__main__":
    kit.save("portrait.svg", build(), themed=False)
