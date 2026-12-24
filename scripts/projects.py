"""The two project cards. Each one plays what its app does, in a loop without a seam. Run: python projects.py

Cladx: an account's 5-hour limit fills up, the Claude Code session moves to the next account, the full one resets.
SGlassify: the app's own word animation. The springs and curves below are the ones in its Rust code
(spring_params, Splines and simulate_word in src/lyrics.rs), sampled into keyframes.
"""
import json
import math
import os
import kit

W, H = 414, 330
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
with open(os.path.join(kit.HERE, "art", "projects.json"), encoding="utf-8") as f:
    ART = json.load(f)

CSS = (f"text{{font-family:{SANS}}}.t{{font-size:16.5px;fill:#c5cad1}}.w{{fill:#f0f6fc}}.g{{fill:#8b949e}}"
       ".ln{fill:none;stroke:#e6e9ed;stroke-width:1.35;stroke-linecap:round;stroke-linejoin:round}"
       ".in{animation:in .7s ease-out backwards}@keyframes in{from{opacity:0;transform:translateY(8px)}}"
       ".mk{fill:#fff;fill-opacity:.038;stroke:#fff;stroke-opacity:.1;stroke-width:.5}"
       ".sh{fill:none;stroke:#fff;stroke-opacity:.2;stroke-width:.6;stroke-linecap:round;stroke-dasharray:9 91;animation:sh 9s linear infinite}"
       ".live{animation:live 2.6s ease-in-out infinite}@keyframes live{50%{opacity:.25}}"
       "@keyframes sh{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}")


def frames(name, keys):
    """@keyframes from [(percent, css)]."""
    return f"@keyframes {name}{{" + "".join(f"{p:.4g}%{{{c}}}" for p, c in keys) + "}"


def watermark(paths, x, y, size):
    d = "".join(paths)
    light = "".join(f'<path class="sh" pathLength="100" style="animation-delay:-{i * 2.3:.1f}s" d="{p}"/>'
                    for i, p in enumerate(paths) if len(p) > 200)
    return f'<g transform="translate({x} {y}) scale({size / 100})"><path class="mk" fill-rule="evenodd" d="{d}"/>{light}</g>'


def card(title, desc, copy, tech, mark, scene, css, link=True):
    x, chips = 24, ""
    for t in tech:
        chips += kit.word(t, x, 308, 10.5, "g"); x += kit.word_width(t, 10.5) + 16
    text = "".join(f'<text class="t" x="25" y="{82 + 22 * i}">{line}</text>' for i, line in enumerate(copy))
    left = 390 - kit.word_width("In development", 9.5)
    state = f'<circle class="live" cx="{left - 11:.1f}" cy="303.500" r="3" fill="#fff"/>' + kit.word("In development", left, 308, 9.5, "g")
    body = (f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#020203"/>{mark}</g>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#262a2f"/>'
            + kit.word(title, 24, 51, 25, "w") + ('<path class="ln" d="M375 47l14-14m-13 0h13v13"/>' if link else "") + text
            + f'<g class="in" style="animation-delay:.25s">{scene}</g>'
            + f'<g class="in" style="animation-delay:.5s">{chips}{state}</g>')
    return kit.svg(W, H, title, desc, body, CSS + css)


# Cladx Switcher --------------------------------------------------------------
LOOP = 15.0                      # seconds; each of the three accounts works for a third of it
LOW, STEP = 4, 4                 # percent of the 5-hour limit an account starts from, and one tick of its counter
FULL, RESET, EMPTY = 31.0, 58.0, 63.0   # percent of the loop: limit reached, reset starts, reset done


def cladx():
    ticks = (100 - LOW) // STEP
    row = 14                      # height of one counter line
    turn = lambda p: f"stroke-dashoffset:{100 - p}"
    roll = lambda i: f"transform:translateY({-i * row}px)"
    show = lambda a, b: [(0, f"opacity:{int(a == 0)}"), *([(a, "opacity:0"), (a + .8, "opacity:1")] if a else []),
                         (b, "opacity:1"), (b + .8, "opacity:0"), (100, f"opacity:{int(a == 0)}")]
    css = (frames("ring", [(0, turn(LOW)), (FULL, turn(100)), (RESET, turn(100)), (EMPTY, turn(LOW)), (100, turn(LOW))])
           + frames("roll", [(0, roll(0) + f";animation-timing-function:steps({ticks})"), (FULL, roll(ticks)),
                             (RESET, roll(ticks) + f";animation-timing-function:steps({ticks})"), (EMPTY, roll(0)), (100, roll(0))])
           + frames("dim", [(0, "opacity:1"), (FULL + 2, "opacity:1"), (FULL + 5, "opacity:.5"), (RESET, "opacity:.5"), (EMPTY, "opacity:1"), (100, "opacity:1")])
           + frames("hit", [(0, "opacity:0;transform:scale(1)"), (FULL, "opacity:0;transform:scale(1)"), (FULL + .4, "opacity:.9;transform:scale(1)"), (FULL + 6, "opacity:0;transform:scale(1.55)"), (100, "opacity:0;transform:scale(1.55)")])
           + frames("sa", [(0, "opacity:1"), (FULL, "opacity:1"), (FULL + .5, "opacity:0"), (98.5, "opacity:0"), (100, "opacity:1")])
           + frames("sb", [(0, "opacity:0"), (FULL, "opacity:0"), (FULL + .5, "opacity:1"), (RESET, "opacity:1"), (RESET + 1, "opacity:0"), (100, "opacity:0")])
           + frames("sc", [(0, "opacity:0"), (RESET, "opacity:0"), (RESET + 1, "opacity:1"), (98, "opacity:1"), (99.5, "opacity:0"), (100, "opacity:0")]))
    third = 100 / 3
    at = lambda i: f"transform:translateX({126 * i}px)"
    ease = ";animation-timing-function:cubic-bezier(.6,0,.2,1)"
    css += frames("go", [(0, at(0)), (FULL + .6, at(0) + ease), (third + 1.2, at(1)), (third + FULL + .6, at(1) + ease), (2 * third + 1.2, at(2)),
                         (2 * third + FULL - .4, at(2) + ease), (100, at(0))])
    # Resting styles are one honest frame (Main at 88%), for viewers who turned motion off.
    css += (f".a{{animation:{LOOP}s linear infinite}}.ring{{animation-name:ring}}.roll{{animation-name:roll}}.dim{{animation-name:dim}}"
            ".hit{opacity:0;animation-name:hit;transform-box:fill-box;transform-origin:center}.sa{animation-name:sa}.sb{animation-name:sb}.sc{animation-name:sc}.go{animation-name:go}"
            ".n{font-size:12.5px;font-weight:600}.s{font-size:10.5px}.p{font-size:10.5px;font-weight:600;text-anchor:middle}"
            ".dot{animation:dot 1.2s ease-in-out infinite}@keyframes dot{0%,60%,100%{opacity:.25}30%{opacity:1}}")
    rest = [(88, 1, 0, 0), (4, 0, 0, 1), (100, 0, 1, 0)]
    out = ""
    for i, (name, week) in enumerate((("Main", 61), ("Pro", 38), ("Max", 74))):
        d = f"animation-delay:-{(3 - i) % 3 * LOOP / 3:.2f}s"
        p, a, b, c = rest[i]; tick = round((p - LOW) / STEP)
        nums = "".join(f'<tspan x="28" y="{42 + n * row}">{LOW + n * STEP}%</tspan>' for n in range(ticks + 1))
        out += (f'<g transform="translate({24 + 126 * i} 128)"><rect width="114" height="92" rx="13" fill="#101114" fill-opacity=".8" stroke="#36383d"/>'
                f'<clipPath id="k{i}"><rect x="8" y="31" width="42" height="{row}"/></clipPath>'
                f'<g class="a dim" style="{d}">'
                f'<circle cx="28" cy="38" r="17.5" fill="none" stroke="#2c2f35" stroke-width="2.8"/>'
                f'<circle class="a hit" style="{d}" cx="28" cy="38" r="17.5" fill="none" stroke="#fff" stroke-width="1.6"/>'
                f'<circle class="a ring" cx="28" cy="38" r="17.5" fill="none" stroke="#f5f7fa" stroke-width="2.8" stroke-linecap="round" pathLength="100" '
                f'stroke-dasharray="100 100" transform="rotate(-90 28 38)" style="stroke-dashoffset:{100 - p};{d}"/>'
                f'<g clip-path="url(#k{i})"><text class="a roll p w" style="transform:translateY({-tick * row}px);{d}">{nums}</text></g>'
                f'<text class="n w" x="55" y="35">{name}</text>'
                + "".join(f'<text class="a {k} s g" style="opacity:{o};{d}" x="55" y="50">{s}</text>' for k, s, o in (("sa", "Working", a), ("sb", "Limit hit", b), ("sc", "Ready", c)))
                + f'<text class="s g" x="13" y="79" style="font-size:9.5px">Week</text>'
                f'<path d="M43 75.500H100" stroke="#2c2f35" stroke-width="3" stroke-linecap="round"/><path d="M43 75.500H{43 + 57 * week / 100:.1f}" stroke="#aeb6bf" stroke-width="3" stroke-linecap="round"/></g></g>')
    out += '<path d="M81 255H333" stroke="#fff" stroke-opacity=".2" stroke-width="1.3" stroke-dasharray="1.5 6" stroke-linecap="round"/>'
    dots = "".join(f'<circle class="dot" style="animation-delay:{n * .18:.2f}s" cx="{95 + n * 6}" cy="255" r="1.7" fill="#020203"/>' for n in range(3))
    out += (f'<g class="a go"><rect x="24" y="128" width="114" height="92" rx="13" fill="none" stroke="#e8ecf3" stroke-width="1.2"/>'
            '<path d="M81 220V241" stroke="#e8ecf3" stroke-width="1.2"/><circle cx="81" cy="220" r="3.6" fill="#fff" stroke="#020203" stroke-width="1.2"/>'
            '<rect x="24" y="241" width="114" height="28" rx="14" fill="#f0f3f6"/>'
            f'<g transform="translate(24 0)"><text x="13" y="259" font-size="11.5" font-weight="600" fill="#0a0c10">Your session</text>{dots}</g></g>')
    kit.save("project-cladx.svg", card("Cladx Switcher",
        "Three Claude accounts. When one fills its 5-hour limit, the Claude Code session moves to the next account while the full one resets.",
        ["Every Claude account in one dashboard.", "When one hits its limit, your session moves."], ["Python", "Qt"],
        watermark(ART["cladx"], 62, 44, 252), out, css), themed=False)


# SGlassify --------------------------------------------------------------------
class Curve:
    """The app's natural cubic spline."""
    def __init__(self, xs, ys):
        n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]
        al = [0] + [3 / h[i] * (ys[i + 1] - ys[i]) - 3 / h[i - 1] * (ys[i] - ys[i - 1]) for i in range(1, n - 1)]
        l, mu, z = [1.0] + [0.0] * (n - 1), [0.0] * n, [0.0] * n
        for i in range(1, n - 1):
            l[i] = 2 * (xs[i + 1] - xs[i - 1]) - h[i - 1] * mu[i - 1]; mu[i] = h[i] / l[i]; z[i] = (al[i] - h[i - 1] * z[i - 1]) / l[i]
        c, b, d = [0.0] * n, [0.0] * n, [0.0] * n
        for j in range(n - 2, -1, -1):
            c[j] = z[j] - mu[j] * c[j + 1]
            b[j] = (ys[j + 1] - ys[j]) / h[j] - h[j] * (c[j + 1] + 2 * c[j]) / 3; d[j] = (c[j + 1] - c[j]) / (3 * h[j])
        self.v = xs, ys, b, c, d

    def __call__(self, x):
        xs, ys, b, c, d = self.v
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(k for k in range(len(xs) - 1) if x >= xs[k]); t = x - xs[i]
        return ys[i] + b[i] * t + c[i] * t * t + d[i] * t ** 3


class Spring:
    """The app's damped spring; every one used here is underdamped."""
    def __init__(self, start, freq, damp):
        self.p, self.v, self.f, self.d = start, 0.0, freq * math.tau, damp

    def step(self, goal, dt):
        d, f = self.d, self.f; q = math.exp(-d * f * dt); c = math.sqrt(1 - d * d)
        i, j = math.cos(dt * f * c), math.sin(dt * f * c); z, y, o = j / c, j / (f * c), self.p - goal
        self.p, self.v = (o * (i + z * d) + self.v * y) * q + goal, (self.v * (i - z * d) - o * z * f) * q
        return self.p


SCALE, RISE = Curve([0, .7, 1], [.95, 1.0505, 1]), Curve([0, .9, 1], [1 / 100, -1 / 60, 0])
GLOW = Curve([0, .15, .6, 1], [0, 1, 1, 0])
L_SCALE, L_RISE = Curve([0, .7, 1], [.95, 1.175, 1]), Curve([0, .9, 1], [1 / 100, -1 / 56, 0])
DIM, HELD = .45, 950             # an unsung word's opacity; from this many ms a word is sung letter by letter


def springs(dur, letter):
    if dur < 360:
        k = min(360 / max(dur, 80), 2.4)
        return (min(.88 * k, 2.2), .88), (min(1.45 * k, 2.4), .82), (min(1.18 * k, 2.4), .84)
    return (1.02 if letter else .88, .64), (1.45, .54), (1.18, .56)


def simulate(start, end, until, letters=0):
    """[(scale, rise, glow, fill %)] at 60 Hz for the word, or for each letter of a held one."""
    dt, dur = 1000 / 60, end - start
    curves = (L_SCALE, L_RISE, GLOW) if letters else (SCALE, RISE, GLOW)
    n = letters or 1; part = min(dur / n, 750) if letters else dur
    s = [[Spring(c(0), *p) for c, p in zip(curves, springs(part, bool(letters)))] for _ in range(n)]
    out = [[] for _ in range(n)]
    for k in range(round(until / dt) + 1):
        t = k * dt; singing, past = start <= t < end, t >= end
        active = min(int((t - start) / part), n - 1) if singing else 0
        pct = min((t - start - active * part) / part, 1) if singing else 0
        for u in range(n):
            rest = [c(0) for c in curves]
            if past: goal, fill = [1, 0, 0], 100
            elif not singing: goal, fill = [rest[0], rest[1], 0], -20
            else:
                dist = abs(u - active); near, soft = 1 / (1 + dist ** 2.8), 1 / (1 + dist * .9)
                goal = [r + (c(pct) - r) * w for r, c, w in zip(rest, curves, (near, near, soft))]
                sweep = math.sin(pct * math.pi / 2) if letters else pct
                fill = 100 if u < active else -20 + 120 * sweep if u == active else -20
            v = [q.step(g, dt / 1000) for q, g in zip(s[u], goal)]
            out[u].append((v[0], v[1] * (2 if letters else 1), 0 if past and letters else max(v[2], 0), fill))
    return out


def thin(points, tol):
    """Fewest samples that keep the curve within tol (Douglas-Peucker on time)."""
    keep, todo = {0, len(points) - 1}, [(0, len(points) - 1)]
    while todo:
        a, b = todo.pop(); worst, at = 0, None
        for i in range(a + 1, b):
            f = (i - a) / (b - a); e = max(abs(p + (q - p) * f - x) / t for p, q, x, t in zip(points[a], points[b], points[i], tol))
            if e > worst: worst, at = e, i
        if worst > 1: keep.add(at); todo += [(a, at), (at, b)]
    return sorted(keep)


SONG = 8600                      # ms of one loop
SIZE = 21
SPACE = .275
# (text, start, end, width in em, letter widths); own words, sung at a song's pace
LINES = [(238, 0, 3050, [("Every", 550, 1000, 2.4355, None), ("word", 1000, 1420, 2.3248, None), ("lights", 1420, 1900, 2.495, None), ("up", 1900, 2750, 1.19, None)]),
         (268, 3050, 7900, [("the", 3150, 3400, 1.47, None), ("moment", 3400, 4000, 3.84, None), ("you", 4000, 4300, 1.69, None),
                            ("hear", 4300, 5900, 2.0, [.58, .53, .52, .37]), ("it", 5900, 6500, .62, None)])]


def lyrics():
    css, out, uid = "", "", 0
    for li, (base, on, off, words) in enumerate(LINES):
        x = 207 - SIZE * (sum(w[3] for w in words) + SPACE * (len(words) - 1)) / 2; row = ""
        for text, a, b, em, letters in words:
            parts = list(zip(text, letters)) if letters else [(text, em)]
            tracks = simulate(a, b, SONG - 300, len(letters) if letters else 0)
            for (glyphs, wide), tr in zip(parts, tracks):
                w = wide * SIZE; pct = lambda i: i * (1000 / 60) / SONG * 100
                pose = [(s, y * SIZE) for s, y, _, _ in tr]
                move = lambda p: f"transform:translateY({p[1]:.2f}px) scale({p[0]:.3f})"
                css += frames(f"m{uid}", [(pct(i), move(pose[i])) for i in thin(pose, (.004, .06))] + [(100, move(pose[0]))])
                g = [(q,) for _, _, q, _ in tr]
                css += frames(f"g{uid}", [(pct(i), f"opacity:{min(g[i][0] * .95, 1):.2f}") for i in thin(g, (.03,))] + [(100, "opacity:0")])
                fill = [(f,) for _, _, _, f in tr]; go = lambda f: f"transform:translateX({(110 if f >= 100 else f) / 100 * w:.1f}px)"
                css += frames(f"f{uid}", [(pct(i), go(fill[i][0])) for i in thin(fill, (1.5,))] + [(99, go(110) + ";animation-timing-function:step-end"), (100, go(-20))])
                fit = f'x="0" y="0" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs"'
                row += (f'<g transform="translate({x:.1f} {base})"><g class="v" style="animation-name:m{uid};transform-origin:{w / 2:.1f}px -7px">'
                        f'<text class="v u gl" style="animation-name:g{uid}" {fit} filter="url(#b)">{glyphs}</text>'
                        f'<mask id="q{uid}" maskUnits="userSpaceOnUse" x="-6" y="-26" width="{w + 12:.1f}" height="38"><g class="v" style="animation-name:f{uid};transform:translateX({1.1 * w:.1f}px)">'
                        f'<g transform="scale({w:.1f} 1)"><rect x="-3" y="-26" width="7" height="38" fill="url(#s)"/></g></g></mask>'
                        f'<text class="u" mask="url(#q{uid})" {fit}>{glyphs}</text></g></g>')
                uid += 1; x += w
            x += SPACE * SIZE
        p = lambda ms: ms / SONG * 100
        # The line being sung stands out; the finished one steps back, as in the app's list.
        keys = [(0, "opacity:0"), (4, "opacity:1")] if li == 0 else [(0, "opacity:0"), (4, "opacity:.75"), (p(on), "opacity:.75"), (p(on + 250), "opacity:1")]
        if li == 0: keys += [(p(off), "opacity:1"), (p(off + 350), "opacity:.42")]
        css += frames(f"r{li}", keys + [(95, f"opacity:{'.42' if li == 0 else '1'}"), (98.5, "opacity:0"), (100, "opacity:0")])
        out += f'<g class="v" style="animation-name:r{li}">{row}</g>'
    return css, out


def sglassify():
    css, words = lyrics()
    css += (f".v{{animation:{SONG / 1000}s linear infinite}}.u{{font-size:{SIZE}px;font-weight:600;fill:#fff}}.gl{{opacity:0}}"
            ".disc{transform-origin:62px 163px;animation:disc 6s linear infinite}@keyframes disc{to{transform:rotate(360deg)}}"
            ".b{transform-origin:0 157px;animation:beat 1.65s ease-in-out infinite}@keyframes beat{0%,100%{transform:scaleY(.82)}32%{transform:scaleY(1.04)}70%{transform:scaleY(.46)}}"
            f".pr{{stroke-dasharray:100 100;stroke-dashoffset:38;animation:pr {SONG / 1000}s linear infinite}}@keyframes pr{{from{{stroke-dashoffset:78}}94%{{stroke-dashoffset:22;opacity:1}}97%{{stroke-dashoffset:22;opacity:0}}98%{{stroke-dashoffset:78;opacity:0}}to{{stroke-dashoffset:78;opacity:1}}}}")
    bars = ""
    for i in range(43):
        h = 5 + 27 * abs(math.sin(i * .53) * math.sin(i * .19 + .8)) ** .8 * (.62 + .38 * math.sin(i * 2.4) ** 2)
        bars += f'<path class="b" style="animation-delay:-{i * .137 % 1.65:.2f}s" d="M{108 + i * 5.1:.1f} {157 - h / 2:.1f}v{h:.1f}"/>'
    out = ('<defs><linearGradient id="d" x1="0" x2="1" y1="0" y2=".8"><stop stop-color="#070809"/><stop offset=".25" stop-color="#525961"/><stop offset=".4" stop-color="#0b0b0c"/>'
           '<stop offset=".7" stop-color="#1e2024"/><stop offset=".82" stop-color="#585c60"/><stop offset="1" stop-color="#090909"/></linearGradient>'
           '<linearGradient id="gs" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#fff" stop-opacity=".1"/><stop offset=".5" stop-color="#fff" stop-opacity=".035"/><stop offset="1" stop-color="#fff" stop-opacity=".06"/></linearGradient>'
           '<linearGradient id="rim" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#fff" stop-opacity=".75"/><stop offset=".35" stop-color="#fff" stop-opacity=".16"/><stop offset=".7" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".55"/></linearGradient>'
           # the word's fill: sung white up to the front, a soft edge a fifth of a word wide, then the unsung dim
           f'<linearGradient id="s" gradientUnits="userSpaceOnUse" x1="-3" x2="4" y1="0" y2="0"><stop offset="{3 / 7:.4f}" stop-color="#fff"/><stop offset="{3.2 / 7:.4f}" stop-color="#fff" stop-opacity="{DIM}"/></linearGradient>'
           '<filter id="b" x="-60%" y="-90%" width="220%" height="280%"><feGaussianBlur stdDeviation="4.2"/></filter></defs>')
    out += ('<rect x="24" y="126" width="366" height="74" rx="24" fill="url(#gs)" stroke="url(#rim)" stroke-width="1.1"/><path d="M52 127.500H362" stroke="#fff" stroke-opacity=".38" stroke-width="1" stroke-linecap="round"/>'
            '<g class="disc"><circle cx="62" cy="163" r="26" fill="url(#d)" stroke="#8c9297" stroke-width=".9"/><circle cx="62" cy="163" r="21.500" fill="none" stroke="#060709" stroke-width="6" stroke-dasharray="1.1 1.1" opacity=".35"/>'
            '<circle cx="62" cy="163" r="17" fill="none" stroke="#c3cbd1" stroke-width=".6" opacity=".55"/><circle cx="62" cy="163" r="12.500" fill="none" stroke="#a9b0b6" stroke-width=".5"/><circle cx="62" cy="163" r="8" fill="#eef1f5"/><circle cx="62" cy="163" r="2.300" fill="#07080a"/>'
            '<path class="ln" d="M49 143Q61 135 74 142M76 183Q67 190 54 186"/></g>'
            f'<g stroke="#d5d9df" stroke-linecap="round" stroke-width="2.100">{bars}</g>'
            '<path d="M108 184H324" stroke="#fff" stroke-opacity=".16" stroke-width="3" stroke-linecap="round"/><path class="pr" pathLength="100" d="M108 184H324" stroke="#f0f3f6" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="358" cy="163" r="17" fill="#fff" fill-opacity=".07" stroke="url(#rim)" stroke-width="1.1"/><path d="M353.500 156.500V169.500M362.500 156.500V169.500" stroke="#fff" stroke-width="3.200" stroke-linecap="round"/>'
            '<rect x="24" y="208" width="366" height="76" rx="20" fill="url(#gs)" stroke="url(#rim)" stroke-width="1.1"/>' + words)
    kit.save("project-sglassify.svg", card("SGlassify",
        "A glass music player for Windows. Under it, two lines of lyrics are sung word by word: each word fills, rises and glows in time.",
        ["A glass music widget for Windows. Lyrics", "light up word by word as they\u2019re sung."], ["Rust"],
        watermark(ART["sglassify"], 76, 12, 306), out, css, link=False)   # no arrow: the README has no link for it yet
        , themed=False)


if __name__ == "__main__":
    cladx()
    sglassify()
