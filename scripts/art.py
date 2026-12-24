"""The footer, built on the codex artwork in scripts/art. It is always black, like the portrait.

The butterfly climbs out of the meadow, leaves the petals behind it, rests in the sky and flies off; then it starts again.
"""
import base64, io, os
from PIL import Image
import kit

W, H, LOOP = 846, 432, 20        # LOOP: seconds from one climb to the next
# Outlines in the artwork's own pixels: the butterfly, then the petals from the lowest to the highest.
BUG = [(797, 100), (806, 78), (800, 40), (806, 14), (822, 12), (846, 32), (862, 62), (870, 44), (892, 46), (890, 60), (906, 64), (904, 78), (872, 98), (842, 128), (800, 118)]
PETALS = [[(400, 432), (408, 404), (440, 388), (472, 374), (478, 384), (462, 420), (430, 432)], [(534, 320), (552, 316), (584, 340), (582, 350), (556, 346), (538, 334)],
          [(624, 284), (630, 266), (648, 256), (650, 270), (640, 300), (630, 302)], [(692, 210), (704, 194), (742, 190), (742, 202), (722, 216), (700, 216)], [(771, 156), (782, 142), (799, 138), (799, 150), (786, 160)]]
MIDDLE, TILT = (853, 102), -53   # the butterfly's body: where it is and which way it points
# The climb: (percent of the loop, x, y, scale), measured from where the butterfly rests.
PATH = [(0, -330, 262, .34), (5, -300, 214, .42), (10, -236, 196, .52), (15, -196, 140, .6), (20, -134, 128, .7), (25, -96, 70, .8), (30, -42, 52, .9), (36, 0, 0, 1),
        (44, 7, 7, 1), (52, -5, 2, 1), (60, 6, -4, 1), (68, -3, 6, 1), (74, 4, 10, 1), (80, 70, 26, 1.02), (86, 176, -4, 1.06), (92, 320, -70, 1.12), (100, 320, -70, 1.12)]
FALLS = [9, 15, 21, 26, 31]      # when each petal comes loose, in percent


def footer():
    img = Image.open(os.path.join(kit.HERE, "art", "footer.jpg")).convert("L")
    k = W / img.width
    img, bug, (bx, by, bw, bh) = kit.lift(img, BUG, 7, 4, halo=16)
    petals, css = "", ""
    for i, shape in enumerate(PETALS):
        img, uri, (x, y, w, h) = kit.lift(img, shape, 7, 4, halo=14)
        at = FALLS[i]
        css += f"@keyframes p{i}{{0%,{at}%{{opacity:0;transform:translate(5px,-16px) rotate(-26deg)}}{at + 7}%{{opacity:1}}{at + 13}%,86%{{opacity:1;transform:none}}94%,100%{{opacity:0;transform:translate(-9px,20px) rotate(20deg)}}}}"
        petals += (f'<g class="fall" style="animation-name:p{i}"><g class="sway" style="animation-delay:-{i * 1.3:.1f}s;animation-duration:{4.2 + i * .5:.1f}s">'
                   f'<image x="{x * k:.1f}" y="{y * k:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" href="{uri}"/></g></g>')
    b = io.BytesIO(); img.save(b, "JPEG", quality=90)
    mx, my = MIDDLE[0] * k, MIDDLE[1] * k
    show = lambda p: "opacity:0;" if p in (0, 92, 100) else "opacity:1;"
    css += "@keyframes fly{" + "".join(f"{p}%{{{show(p)}transform:translate({x}px,{y}px) scale({s})}}" for p, x, y, s in PATH) + "}"
    css += (f".fly{{transform-origin:{mx:.1f}px {my:.1f}px;animation:fly {LOOP}s cubic-bezier(.45,.05,.55,.95) infinite}}"
            f".fall{{transform-box:fill-box;transform-origin:center;animation:{LOOP}s ease-in-out infinite}}"
            ".sway{transform-box:fill-box;transform-origin:center;animation:sway 5s ease-in-out infinite alternate}@keyframes sway{from{transform:translate(-2.5px,-2px) rotate(-7deg)}to{transform:translate(3px,3px) rotate(8deg)}}"
            ".flap{animation:flap .56s ease-in-out infinite}@keyframes flap{0%,100%{transform:scaleY(1)}45%{transform:scaleY(.3)}}"
            + kit.WRITE + ".pic{animation:pic 1.6s ease-out .1s backwards}@keyframes pic{from{opacity:0}}")
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="26"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#000"/><g class="pic">'
            f'<image width="{W}" height="{H}" href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>{petals}'
            f'<g class="fly"><g transform="translate({mx:.1f} {my:.1f}) rotate({TILT})"><g class="flap"><g transform="rotate({-TILT}) translate({-mx:.1f} {-my:.1f})">'
            f'<image x="{bx * k:.1f}" y="{by * k:.1f}" width="{bw * k:.1f}" height="{bh * k:.1f}" href="{bug}"/></g></g></g></g></g></g>'
            + kit.written("Thanks for reading", 48, 82, 28, .9, 1.3))
    kit.save("meadow.svg", kit.svg(W, H, "Thanks for reading", "A white meadow on black. A butterfly climbs out of the flowers, leaves petals behind it and flies off.", body, css), themed=False)

if __name__ == "__main__":
    footer()
