"""Portrait card: the picture prints as ASCII, then turns into the drawing, and the butterfly on his nose
flutters, flies off over his hair and comes back. The banner carries the name."""
import base64
import io
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import kit

W, H, R = 736, 1078, 56
SRC = os.path.join(kit.HERE, "portrait.jpg")
RAMP = " .:-=+*#%@"
COLS, ROWS = 116, 70
PRINT, FADE = 2.6, 1.4           # seconds: rows printing, then ASCII -> picture
# The wing in the picture's own pixels, and the point it turns on.
WING = [(222, 234), (232, 223), (246, 226), (266, 237), (285, 256), (301, 279), (303, 300), (303, 334), (299, 341), (291, 348), (281, 358), (271, 364), (256, 369), (243, 365),
        (229, 346), (227, 336), (224, 322), (232, 304), (238, 298), (232, 275), (225, 256)]
HINGE = (303, 326)
# Its head, body and feet, which sit on the nose; under them only a faint line of the nose shows, so that line is drawn in.
BODY = [(301, 319), (302, 311), (308, 305), (316, 306), (323, 306), (328, 312), (327, 318), (331, 321), (331, 336), (319, 336), (311, 334), (303, 336), (301, 332), (305, 325)]
SLIM = [(301, 319), (302, 311), (308, 305), (316, 305), (322, 307), (326, 312), (327, 318), (326, 324), (321, 330), (314, 334), (303, 336), (301, 332), (305, 325)]   # the part that flies: a rounded end
NOSE = [(302.5, 340), (304.5, 337.4), (308, 336.6), (315, 336.4), (322, 336.8), (327, 338), (331, 340.3)]
TRIP = 17                        # seconds from one take-off to the next
# Where the butterfly is, from its place on the nose: (percent of the trip, x, y, lean in degrees, size).
AWAY = [(27, 0, 0, 0, 1), (30, -9, -26, -6, 1), (34, 4, -78, 4, .97), (39, 58, -136, 16, .93), (44, 138, -168, 20, .9), (49, 222, -222, 17, .86), (54, 290, -390, 12, .82)]
BACK = [(64, -130, -400, 10, .82), (69, -84, -262, 12, .88), (74, -6, -168, 14, .93), (79, 24, -92, 2, .97), (83, -10, -36, -5, 1), (86, 0, 0, 0, 1)]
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


def trip():
    """The flight and the wing beats that go with it, as two @keyframes on one clock."""
    def curve(way):
        out = []
        for i in range(len(way) - 1):
            a, b, c, d = (way[max(0, min(len(way) - 1, i + n))] for n in (-1, 0, 1, 2))
            for u in (0, .25, .5, .75):
                out.append([.5 * (2 * q + (r - p) * u + (2 * p - 5 * q + 4 * r - s) * u * u + (3 * q - p - 3 * r + s) * u ** 3) for p, q, r, s in zip(a, b, c, d)])
        return out + [list(way[-1])]
    pose = lambda v: f"{v[0]:.2f}%{{transform:translate({v[1]:.1f}px,{v[2]:.1f}px) rotate({v[3]:.1f}deg) scale({v[4]:.3f})}}"
    fly = "@keyframes trip{0%{transform:none}" + "".join(map(pose, curve(AWAY))) + "".join(map(pose, curve(BACK))) + "100%{transform:none}}"
    # At rest it opens and closes slowly; before the take-off it shivers, in the air it beats fast.
    beats = [(0, 1), (4, .94), (8, 1), (10.5, .5), (13, 1.02), (15.5, .62), (18, 1), (21, .97)]
    t, shut = 22.5, True
    while t < 88:
        beats.append((t, .34 if shut else 1.02)); shut = not shut; t += 1.05 if t < 27 or t > 84 else .82
    beats += [(90, .7), (93, 1), (97, .95), (100, 1)]
    wing = "@keyframes wing{" + "".join(f"{p:.2f}%{{transform:scaleX({v}) skewY({(1 - v) * 8:.1f}deg)}}" for p, v in beats) + "}"
    return fly + wing + "@keyframes feel{0%,25%,87%,100%{opacity:0}29%,83%{opacity:1}}"


def build():
    img = Image.open(SRC).convert("L")
    iw, ih = img.size
    still, wing, (wx, wy, ww, wh) = kit.lift(img, WING, patch=(-105, 0))
    _, bug, (bx, by, bw, bh) = kit.lift(still, SLIM, 0, 1.3)
    still = kit.lift(still, BODY, 1, .8, patch=(-150, 0))[0]
    line = Image.new("L", (iw * 4, ih * 4)); ImageDraw.Draw(line).line([(x * 4, y * 4) for x, y in NOSE], fill=226, width=9, joint="curve")
    line = line.resize((iw, ih), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.55))
    still = Image.fromarray(np.maximum(np.asarray(still), np.asarray(line)))
    raw = io.BytesIO(); still.save(raw, "JPEG", quality=93)
    k = W / iw
    ph = ih * W / iw
    zoom = H / 734                               # the picture fills the card from top to bottom
    x, y = W / 2 - FACE * zoom, H - ph * zoom
    # Resting styles are the finished card; every keyframe only describes where things come from.
    css = (".asc{opacity:0;animation:out %.1fs ease-in-out %.1fs backwards}"
           ".asc text{font:10.4px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Courier New',monospace;fill:#aeb6bf;"
           "animation:row .5s ease-out backwards}"
           ".pic{animation:in %.1fs ease-in-out %.1fs backwards}"
           ".trip,.wing{transform-origin:%.1fpx %.1fpx}.trip{animation:trip %ds linear 4.4s infinite}.wing{animation:wing %ds ease-in-out 4.4s infinite}"
           ".feel{opacity:0;fill:none;stroke:#a8a8a8;stroke-width:1.1;stroke-linecap:round;animation:feel %ds linear 4.4s infinite}"
           "@keyframes in{from{opacity:0}}"
           "@keyframes out{from{opacity:1}to{opacity:0}}"
           "@keyframes row{0%%{opacity:0;fill:#fff}12%%{opacity:1;fill:#fff}}"
           "@media(prefers-reduced-motion:reduce){.asc{display:none}}") % (FADE, PRINT, FADE, PRINT, HINGE[0] * k, HINGE[1] * k, TRIP, TRIP, TRIP) + trip()
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{W}" height="{H}" fill="#000"/><g transform="translate({x:.1f} {y:.1f}) scale({zoom:.4f})">'
            f'<g class="asc" aria-hidden="true">{ascii_rows(W, ph)}</g>'
            f'<g class="pic"><image width="{W}" height="{ph:g}" href="data:image/jpeg;base64,{base64.b64encode(raw.getvalue()).decode()}"/>'
            f'<g class="trip"><image x="{bx * k:.2f}" y="{by * k:.2f}" width="{bw * k:.2f}" height="{bh * k:.2f}" href="{bug}"/><path class="feel" d="M319 308Q325 299 333 296M322 310Q330 304 338 304"/>'
            f'<image class="wing" x="{wx * k:.2f}" y="{wy * k:.2f}" width="{ww * k:.2f}" height="{wh * k:.2f}" href="{wing}"/></g></g></g></g>')
    return kit.svg(W, H, "Portrait", "Glowing outline of a boy looking up with a butterfly on his nose.", body, css)


if __name__ == "__main__":
    kit.save("boy-and-butterfly.svg", build(), themed=False)
