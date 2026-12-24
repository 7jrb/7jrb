"""The footer, built on the artwork in scripts/art. It is always black, like the portrait.

A rainy night at the desk: rain behind the glass, steam over the cup, the cat asleep, and the boy typing by the light of his screen.
"""
import base64, io, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import kit

W, H = 846, 317
# Everything below is in the artwork's own pixels (2048 x 768).
PANES = ["975 0 1080 0 1080 160 978 160 1020 100 1060 0", "1100 0 1395 0 1395 163 1100 163", "985 184 1078 184 1078 500 842 500 842 400 900 340 950 260",
         "1100 182 1395 182 1395 500 1212 500 1180 440 1142 400 1132 500 1100 500", "1435 0 1805 0 1805 60 1890 130 1890 440 1830 480 1804 465 1792 415 1772 398 1768 374 1793 369 1815 329 1832 325 1824 276 1846 260 1824 242 1819 203 1766 167 1709 159 1632 164 1598 192 1574 211 1543 211 1545 220 1567 225 1552 263 1554 298 1574 312 1592 312 1591 325 1603 361 1616 403 1664 402 1662 422 1634 454 1612 500 1435 500"]
CAT = [(668, 656), (668, 600), (690, 570), (740, 542), (830, 540), (880, 560), (925, 540), (938, 580), (982, 605), (968, 625), (970, 656)]
HAND = [(1280, 628), (1280, 600), (1318, 562), (1360, 560), (1420, 578), (1500, 598), (1496, 622), (1430, 622), (1380, 616), (1330, 632), (1300, 632)]
CURTAIN = [(140, 565), (160, 622), (400, 632), (500, 655), (650, 625), (650, 420), (560, 465), (420, 515), (380, 560)]
STEAM = [(1010, 570), (1000, 520), (1010, 500), (1050, 485), (1070, 470), (1012, 440), (1015, 405), (1045, 380), (1066, 390), (1062, 430), (1112, 470), (1112, 510), (1062, 545), (1068, 570)]


def uri(img, fmt, q):
    b = io.BytesIO(); img.save(b, fmt, quality=q, method=6)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()

def tag(piece, cls):
    href, (x, y, w, h) = piece
    return f'<image class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" href="{href}"/>'

def rain():
    """Quick thin rain outside, and a few heavy drops that crawl down the glass."""
    r, out = random.Random(4), ""
    for _ in range(46):
        x, n = r.uniform(850, 1890), r.uniform(26, 70)
        out += f'<path class="rain" d="M{x:.0f} -80l-5 {n:.0f}" opacity="{r.uniform(.12, .42):.2f}" style="animation-duration:{r.uniform(.75, 1.3):.2f}s;animation-delay:-{r.uniform(0, 2):.2f}s"/>'
    for _ in range(11):
        x, d = r.uniform(990, 1860), r.uniform(6, 12)
        out += f'<g class="drop" style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"><path d="M{x:.0f} -78v56" stroke-width="1.5" opacity=".28"/><path d="M{x:.0f} -30q3.6 9 0 12q-3.6 -3 0 -12z" fill="#fff" stroke="none" opacity=".8"/></g>'
    return out

def footer():
    img = Image.open(os.path.join(kit.HERE, "art", "ending.webp")).convert("L"); k = W / img.width
    cat, hand, curtain = (kit.lift(img, shape, grow, soft)[1:] for shape, grow, soft in ((CAT, 6, 3), (HAND, 5, 2.5), (CURTAIN, 7, 3)))
    still = kit.lift(img, CURTAIN, 1, 1)[0]                       # the curtain's end moves, so nothing may stay behind it
    m = Image.new("L", img.size); ImageDraw.Draw(m).polygon(STEAM, fill=255); m = np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)), float) / 255
    a = np.asarray(still, float); box = (985, 350, 1135, 585)
    light = np.clip((np.asarray(img, float) - 14) * 1.05, 0, 255) * m   # the steam alone: white, as see-through as it is dark
    smoke = Image.merge("LA", (Image.new("L", img.size, 255), Image.fromarray(light.astype("uint8")))).convert("RGBA").crop(box)
    steam = (uri(smoke, "WEBP", 88), (box[0], box[1], box[2] - box[0], box[3] - box[1]))
    still = Image.fromarray((a * (1 - .82 * m)).astype("uint8"))
    panes = lambda ps: "".join(f'<path d="M{p}Z"/>' for p in ps)
    glow = lambda cls, x, y, rx, ry: f'<ellipse class="{cls}" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#g)"/>'
    css = (".rain{animation:rain 1s linear infinite}@keyframes rain{to{transform:translate(-44px,640px)}}"
           ".drop{animation:drop 9s linear infinite}@keyframes drop{0%{transform:translateY(0)}22%{transform:translateY(130px)}34%{transform:translateY(146px)}52%{transform:translateY(330px)}66%{transform:translateY(350px)}100%{transform:translateY(640px)}}"
           ".far{opacity:0;animation:far 17s ease-in-out 5s infinite}@keyframes far{0%,100%{opacity:0}3%{opacity:.26}6%{opacity:.1}9%{opacity:.2}20%{opacity:0}}"
           ".cat{transform-origin:820px 657px;animation:cat 4.6s ease-in-out infinite}@keyframes cat{0%,12%,100%{transform:none}52%{transform:scale(1.006,1.035)}}"
           ".hand{transform-origin:1500px 612px;animation:hand 5.4s linear infinite}@keyframes hand{0%,6%,12%,18%,27%,33%,39%,62%,68%,74%,83%,100%{transform:none}3%,15%,30%,65%,80%{transform:rotate(1.1deg)}9%,36%,71%{transform:rotate(.6deg)}}"
           ".cur{transform-origin:650px 520px;animation:cur 7s ease-in-out infinite alternate}@keyframes cur{from{transform:skewY(1.1deg)}to{transform:skewY(-1.9deg)}}"
           ".st1{transform-origin:1040px 572px;animation:st1 5.2s ease-in-out infinite alternate}@keyframes st1{from{transform:skewX(-2.4deg);opacity:.95}to{transform:skewX(3deg) scaleY(1.05);opacity:.6}}"
           ".st2{opacity:0;transform-origin:1040px 572px;animation:st2 5.6s ease-out infinite}@keyframes st2{0%{opacity:0;transform:scale(.9,.55)}35%{opacity:.5}100%{opacity:0;transform:translateY(-46px) scale(1.12,1.12)}}"
           ".lit{opacity:.2;animation:lit 6.2s ease-in-out infinite}@keyframes lit{0%,100%{opacity:.16}14%{opacity:.4}22%{opacity:.27}41%{opacity:.46}58%{opacity:.2}76%{opacity:.38}}"
           + kit.WRITE + ".pic{animation:pic 1.6s ease-out .1s backwards}@keyframes pic{from{opacity:0}}")
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="26"/></clipPath><radialGradient id="g"><stop stop-color="#fff"/><stop offset=".4" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="p">{panes(PANES)}</clipPath><clipPath id="q">{panes(PANES[:4])}</clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#000"/><g class="pic" transform="scale({k:.5f})">'
            f'<image width="{img.width}" height="{img.height}" href="{uri(still, "WEBP", 84)}"/>'
            f'<g clip-path="url(#q)">{glow("far", 1220, 150, 420, 260)}</g><g clip-path="url(#p)"><g fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round">{rain()}</g></g>'
            + tag(curtain, "cur") + tag(cat, "cat") + tag(steam, "st1") + tag(steam, "st2") + tag(hand, "hand") + glow("lit", 1235, 555, 210, 170) + "</g></g>"
            + kit.written("Thanks for reading", 40, 118, 22, .9, 1.3))
    kit.save("rainy-night.svg", kit.svg(W, H, "Thanks for reading", "A rainy night: a boy types by the light of his laptop while a cat sleeps next to a steaming cup.", body, css), themed=False)

if __name__ == "__main__":
    footer()
