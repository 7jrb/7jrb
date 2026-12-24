"""The banner, breathing: the still artwork is taken apart into layers and each one moves on its own clock.
Needs opencv-python and scipy besides requirements.txt; the daily refresh does not run it. Run: python banner.py

Lettering, ring and sword never move, only the light on them does. Points below are in a 2000-wide copy of the art.
"""
import base64
import io
import math
import os
import random
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import kit

OW, OH = 846, 282                 # size on the page
PX = 2                            # raster pixels per page pixel
W, H = OW * PX, OH * PX
K = W / 2000
art = np.asarray(Image.open(os.path.join(kit.HERE, "art", "banner.webp")).convert("L").resize((W, H), Image.LANCZOS)).astype(float)

KEYS = {"code": [(160, 137), (282, 169), (284, 188), (251, 285), (131, 252), (131, 230)],
        "bag": [(1736, 186), (1846, 155), (1859, 162), (1878, 264), (1768, 301), (1755, 291)],
        "term": [(1714, 368), (1839, 387), (1843, 406), (1801, 516), (1682, 489), (1675, 469)]}
# The artwork has a butterfly here. The page already has one on the boy, over the calendar and in the footer, so it is painted out.
WING = [(319, 175), (335, 164), (356, 167), (389, 189), (430, 239), (448, 290), (446, 309), (433, 318), (420, 338), (401, 352), (398, 362), (372, 373), (354, 365),
        (344, 350), (328, 316), (326, 302), (334, 268), (320, 210)]
BODY = [(424, 284), (464, 281), (474, 292), (484, 306), (485, 324), (470, 376), (424, 378)]   # its body and legs
BLADE = [(248, 470), (330, 428), (1392, 186), (1400, 224), (560, 416)]
RING = (1010, 326, 196, 326)      # centre, inner and outer radius
CLOUDS = [(0, 440), (120, 460), (330, 500), (560, 540), (690, 520), (1290, 545), (1420, 520), (1680, 500), (2000, 430), (2000, 667), (0, 667)]
SMOKE = [[(20, 170), (140, 175), (140, 275), (250, 290), (370, 370), (360, 400), (230, 395), (120, 320), (20, 290)], [(265, 80), (440, 85), (690, 105), (720, 160), (520, 185), (420, 160), (265, 140)],
         [(1880, 200), (1985, 210), (1980, 320), (1830, 365), (1690, 350), (1600, 420), (1560, 440), (1600, 330), (1700, 300), (1870, 320), (1900, 270)], [(320, 480), (450, 440), (560, 430), (600, 500), (480, 545), (330, 530)]]


def region(points, grow=0, soft=0):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(points) * K).astype(np.int32)], 255)
    if grow: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1,) * 2))
    m = m / 255.0
    return nd.gaussian_filter(m, soft) if soft else m


def uri(a, alpha=None, q=80, aq=80):
    """A grey layer, or a white one that is only its alpha."""
    a8 = lambda x: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)); b = io.BytesIO()
    if alpha is None: a8(a).convert("RGB").save(b, "WEBP", quality=q, method=6)
    else: Image.merge("RGBA", (a8(a),) * 3 + (a8(alpha * 255),)).save(b, "WEBP", quality=q, alpha_quality=aq, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def cut(points, soft=3.6, grow=8):
    """A moving piece: cropped picture with a feathered edge, placed at its own corner."""
    m = region(points, grow, soft); ys, xs = np.where(m > .004); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return f'<image x="{x0 / PX}" y="{y0 / PX}" width="{(x1 - x0) / PX}" height="{(y1 - y0) / PX}" href="{uri(art[y0:y1, x0:x1], m[y0:y1, x0:x1], 86, 90)}"/>'


def fine(img, size):
    """Detail smaller than `size`, brighter than what surrounds it."""
    return np.clip(img - nd.gaussian_filter(nd.grey_opening(nd.gaussian_filter(img, .6), size=(size, size)), size / 3), 0, None)


def white(light, under):
    return np.clip(light / np.maximum(255 - under, 1), 0, 1)


def build():
    base = art.copy()
    holes = sum(region(p, 16) for p in [*KEYS.values(), WING]) + region(BODY, 2) > 0
    # Sky behind the pieces that move away: filled in small, where the picture is smooth, then blended back.
    s = 4; small = cv2.resize(base.astype(np.uint8), (W // s, H // s), interpolation=cv2.INTER_AREA)
    hole = cv2.dilate(cv2.resize(holes.astype(np.uint8), (W // s, H // s), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
    sky = cv2.resize(nd.gaussian_filter(cv2.inpaint(small, hole, 9, cv2.INPAINT_TELEA).astype(float), 2.2), (W, H), interpolation=cv2.INTER_CUBIC)
    # Where the butterfly was, the lettering's glow would leak in; there the sky takes each row's tone from beside it.
    side = nd.gaussian_filter1d(np.percentile(art[:, round(286 * K):round(318 * K)], 30, axis=1), 9)
    gone = nd.gaussian_filter((region(WING, 22) + region(BODY, 8) > 0).astype(float), 7)
    sky = sky * (1 - gone) + side[:, None] * gone
    blend = nd.gaussian_filter(holes.astype(float), 4.5)
    base = base * (1 - blend) + (sky + np.random.default_rng(3).normal(0, 1.1, sky.shape)) * blend

    yy, xx = np.mgrid[0:H, 0:W]; cx, cy, r0, r1 = (v * K for v in RING); rad = np.hypot(xx - cx, yy - cy)
    ring = nd.gaussian_filter(((rad > r0) & (rad < r1)).astype(float), 3)
    busy = region([(465, 150), (1060, 140), (1060, 230), (1400, 120), (1760, 80), (1760, 190), (1690, 210), (1600, 470), (760, 490), (560, 530), (440, 520), (560, 430), (240, 480), (470, 380)], 0, 4)   # lettering and sword

    clear = (1 - np.clip(ring * 1.0, 0, 1)) * (1 - nd.gaussian_filter(holes.astype(float), 3)).clip(0, 1)
    cloud = fine(base, 41) * region(CLOUDS, 0, 9) * clear * (1 - busy)
    smoke = fine(base, 33) * np.clip(sum(region(p, 4, 6) for p in SMOKE), 0, 1) * (1 - region(CLOUDS, 0, 9)) * clear * (1 - region([(470, 150), (1100, 130), (1100, 240), (760, 480), (590, 500), (520, 440), (600, 380), (470, 330)], 0, 5))
    spark = fine(base, 25) * ring * (1 - region([(465, 165), (850, 160), (1060, 150), (1060, 215), (700, 420), (760, 480), (1600, 470), (1690, 200), (1400, 115), (900, 290), (760, 300), (470, 330)], 0, 2))
    # What gets its own layer is taken out of the picture, so nothing shows twice; the ring keeps half of its light.
    base = base - cloud - smoke - spark * .55
    glow = nd.gaussian_filter(np.where(art > 150, art, 0) * np.clip(busy + region(BLADE, 6), 0, 1), 9)
    glow = np.clip(glow / 255 * 1.5, 0, .85)
    shine = np.clip((art - 26) / 120, 0, 1)
    blade = shine * region(BLADE, 1, 1.5)
    letters = nd.gaussian_filter(np.clip((art - 60) / 150, 0, 1) * busy * (1 - region(BLADE, 2, 2) * .6), 1.2)

    full = f'width="{OW}" height="{OH}"'
    img = lambda a: f'<image {full} href="{uri(np.full((H, W), 255.0), a, 30, 72)}"/>'
    half = lambda a: f'<image {full} href="{uri(np.full((H // 2, W // 2), 255.0), cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA), 30, 70)}"/>'
    P = lambda x, y: (x * K / PX, y * K / PX)
    rx, ry = P(*RING[:2])
    css = ("@keyframes in{from{opacity:0}}.all{animation:in 1.6s ease-out backwards}"
           f".zoom{{transform-origin:{OW / 2}px {OH / 2}px;animation:zoom 9s ease-in-out infinite alternate}}@keyframes zoom{{from{{transform:scale(1.004)}}to{{transform:scale(1.022)}}}}"
           ".breath{animation:breath 4.5s ease-in-out infinite alternate}@keyframes breath{from{opacity:.12}to{opacity:.78}}"
           ".amb{animation:amb 4.5s ease-in-out infinite alternate}@keyframes amb{from{opacity:.3}to{opacity:.75}}"
           f".orb{{transform-origin:{rx:.1f}px {ry:.1f}px;animation:orb 11s linear infinite}}@keyframes orb{{to{{transform:rotate(360deg)}}}}"
           ".c1{animation:c1 17s ease-in-out infinite alternate}@keyframes c1{from{transform:translate(-7px,1px)}to{transform:translate(8px,-2px)}}"
           ".c2{animation:c2 6.5s ease-in-out infinite alternate}@keyframes c2{from{opacity:.7}to{opacity:1}}"
           ".s1{animation:s1 7s ease-in-out infinite alternate}@keyframes s1{from{transform:translate(-2.5px,2px);opacity:.55}to{transform:translate(3px,-2.500px);opacity:1}}"
           ".k{transform-box:fill-box;transform-origin:center;animation:k 6s ease-in-out infinite alternate}@keyframes k{from{transform:translateY(2.600px) rotate(-1.800deg)}to{transform:translateY(-3.200px) rotate(2deg)}}"
           ".gl{animation:gl 9s cubic-bezier(.45,0,.4,1) 1.5s infinite backwards}@keyframes gl{0%{transform:translate(0,0)}26%,100%{transform:translate(560px,-128px)}}"
           ".sw{animation:sw 9s cubic-bezier(.4,0,.5,1) 3.6s infinite backwards}@keyframes sw{0%{transform:translateX(0)}38%,100%{transform:translateX(760px)}}"
           ".m{animation:m 9s linear infinite}@keyframes m{0%{opacity:0;transform:translate(0,0)}18%{opacity:1}70%{opacity:.8}100%{opacity:0;transform:translate(var(--dx),-46px)}}"
           "@media(prefers-reduced-motion:reduce){.gl,.sw,.orb,.m{display:none}.breath{opacity:.4}.amb{opacity:.6}}")
    rnd = random.Random(11); motes = ""
    for i in range(22):
        x, y, r = rnd.uniform(40, 806), rnd.uniform(90, 262), rnd.choice([.6, .7, .8, 1, 1.3])
        motes += f'<circle class="m" style="--dx:{rnd.uniform(-16, 16):.0f}px;animation-duration:{rnd.uniform(7, 13):.1f}s;animation-delay:-{rnd.uniform(0, 13):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff"/>'
    a = math.degrees(math.atan2(-(470 - 205), 1400 - 250))
    bx, by = P(250, 470); mid = (RING[2] + RING[3]) / 2 * K / PX
    keys = "".join(f'<g class="k" style="animation-duration:{d}s;animation-delay:-{o}s">{cut(KEYS[n])}</g>' for n, d, o in (("code", 5.2, 1), ("bag", 6.1, 3.4), ("term", 5.6, 4.9)))
    body = (f'<defs><clipPath id="c"><rect {full} rx="26"/></clipPath>'
            '<linearGradient id="b"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="o"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="r">{img(white(spark, base))}</mask><mask id="bl">{img(blade)}</mask><mask id="lt">{half(letters)}</mask>'
            f'<mask id="cl">{half(np.clip(region(CLOUDS, 6, 12) * (1 - ring) * (1 - busy) * (1 - region(KEYS["term"], 6, 3)), 0, 1))}</mask></defs>'
            f'<g clip-path="url(#c)"><rect {full} fill="#0a0a0a"/><g class="all"><g class="zoom">'
            f'<image {full} href="{uri(base, q=84)}"/>'
            f'<g mask="url(#cl)"><g class="c1"><g class="c2">{img(white(cloud, base))}</g></g></g>'
            f'<g class="s1">{img(white(smoke, base))}</g>'
            f'<g mask="url(#r)"><rect class="amb" {full} fill="#fff"/><g class="orb"><ellipse cx="{rx:.1f}" cy="{ry - mid:.1f}" rx="92" ry="58" fill="url(#o)"/><ellipse cx="{rx:.1f}" cy="{ry + mid:.1f}" rx="58" ry="40" fill="url(#o)" opacity=".75"/></g></g>'
            f'<g class="breath">{half(glow)}</g>'
            f'<g mask="url(#bl)"><g class="gl"><rect x="{bx - 74:.1f}" y="{by - 60:.1f}" width="62" height="120" fill="url(#b)" transform="rotate({a:.1f} {bx:.1f} {by:.1f}) skewX(0)"/></g></g>'
            f'<g mask="url(#lt)"><g class="sw"><rect x="70" y="-40" width="120" height="380" fill="url(#b)" opacity=".85" transform="rotate(16 130 140)"/></g></g>'
            f'{keys}{motes}</g></g></g>')
    kit.save("tevad.svg", kit.svg(OW, OH, "Tevad", "Tevad in glowing script across a katana and an ink ring, over a night of clouds. The light breathes and three keys float.", body, css), themed=False)
    return base, dict(cloud=cloud, smoke=smoke, spark=spark, glow=glow * 255, blade=blade * 255, letters=letters * 255)


if __name__ == "__main__":
    base, parts = build()
    if os.environ.get("SHOW"):
        sheet = [base, *parts.values()]; Image.fromarray(np.vstack([np.clip(p, 0, 255).astype(np.uint8)[::2, ::2] for p in sheet])).save(os.environ["SHOW"])
