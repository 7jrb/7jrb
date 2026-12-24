"""The contribution calendar as a small garden: a snake eats the busy days, and a butterfly follows it and brings them back.

Drawn from the live calendar by stats.py. By hand: python garden.py calendar.json (an answer to stats.QUERY).
"""
import json
import math
import os
import sys
import kit

W, H = 846, 186
CELL, X0, Y0, DX, DY = 12, 2.96, 39.0, 15.93, 16.0
PACE = .115                       # seconds the snake needs for one square
LAG = 5.2                         # seconds the butterfly stays behind the snake
DARK = ":root{--e:#191f26;--l1:#373e47;--l2:#656c76;--l3:#9198a1;--l4:#c9d1d9;--snake:#fff;--eye:#0d1117;--flash:#fff;--wing:#fafcff;--edge:#161a22;--center:#abb8c8;--halo:#0d1117}"
LIGHT = ":root{--e:#ebedf0;--l1:#c8cdd3;--l2:#9aa2ab;--l3:#6b737c;--l4:#3d444d;--snake:#1f2328;--eye:#fff;--flash:#0a0c10;--wing:#161b22;--edge:#fff;--center:#525e69;--halo:#fff}"
with open(os.path.join(kit.HERE, "art", "projects.json"), encoding="utf-8") as f:
    ART = json.load(f)


def centre(c, r):
    return X0 + c * DX + CELL / 2, Y0 + r * DY + CELL / 2


def route(levels):
    """Squares the snake crosses, one per step, as a closed walk that never turns back on itself."""
    cols = len(levels)
    c, r, way = -1, 3, 0          # way: the last vertical direction taken in this column, 0 after a sideways step
    path = [(c, r)]

    def go(to):
        nonlocal r, way
        while r != to:
            way = 1 if to > r else -1; r += way; path.append((c, r))

    for nxt in range(cols):
        rows = [i for i, v in enumerate(levels[nxt]) if v]
        lo, hi = (min(rows), max(rows)) if rows else (r, r)
        if lo < r < hi:           # start the column at one of its ends, going the way it already goes
            go(hi if way > 0 or (way == 0 and hi - r <= r - lo) else lo)
        c, way = nxt, 0; path.append((c, r))
        if rows:
            go(hi if r <= lo else lo)
    c, way = cols, 0; path.append((c, r)); go(-1)
    while c > -1:
        c -= 1; path.append((c, r))
    way = 0; go(3)
    return path[:-1]              # the last square is the first one again


def draw(counts, levels):
    path = route(levels); n = len(path); loop = n * PACE
    pct = lambda t: (t % loop) / loop * 100
    pts = [centre(*p) for p in path]

    # Snake: straight runs only need a frame where it turns.
    turns = [i for i in range(n) if (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]) != (path[(i + 1) % n][0] - path[i][0], path[(i + 1) % n][1] - path[i][1])]
    stops = sorted({0, *turns})
    css = "@keyframes sn{" + "".join(f"{i / n * 100:.3f}%{{transform:translate({pts[i][0]:.1f}px,{pts[i][1]:.1f}px)}}" for i in stops) + f"100%{{transform:translate({pts[0][0]:.1f}px,{pts[0][1]:.1f}px)}}}}"

    # Butterfly: the snake's own walk, later and smoothed into a flight.
    per = 5; m = n * per
    fine = [(pts[i][0] + (pts[(i + 1) % n][0] - pts[i][0]) * k / per, pts[i][1] + (pts[(i + 1) % n][1] - pts[i][1]) * k / per) for i in range(n) for k in range(per)]
    sig = 1.0 / PACE * per; reach = int(sig * 2.6)
    ker = [math.exp(-(k / sig) ** 2 / 2) for k in range(-reach, reach + 1)]; tot = sum(ker)
    soft = lambda i, a: sum(w * fine[(i + k - reach) % m][a] for k, w in enumerate(ker)) / tot
    marks = 150; sky = []
    for q in range(marks):
        t = q / marks * loop; i = round((t - LAG) / PACE * per)
        x, y = soft(i, 0), soft(i, 1); x2, y2 = soft(i + per, 0), soft(i + per, 1)
        sky.append((x, max(34, min(150, y)) + 5 * math.sin(q / marks * math.tau * 11), math.degrees(math.atan2(x2 - x, 5)) * .55))
    lean = [sum(sky[(q + d) % marks][2] for d in range(-3, 4)) / 7 for q in range(marks)]
    fly = lambda q: f"transform:translate({sky[q][0]:.1f}px,{sky[q][1]:.1f}px) rotate({lean[q]:.1f}deg)"
    css += "@keyframes fl{" + "".join(f"{q / marks * 100:.2f}%{{{fly(q)}}}" for q in range(marks)) + f"100%{{{fly(0)}}}}}"

    # Days: dark once the snake's head arrives, lit again as the butterfly comes over.
    first = {}
    for i, p in enumerate(path):
        first.setdefault(p, i)
    squares, k = "", 0
    for c, week in enumerate(levels):
        for r, v in enumerate(week):
            x, y = X0 + c * DX, Y0 + r * DY; cls = ""
            if v:
                eat = first[(c, r)] * PACE
                near = min((math.hypot(sky[q][0] - x - 6, sky[q][1] - y - 6) + abs(((q / marks * loop - eat - LAG + loop / 2) % loop) - loop / 2) * 14, q) for q in range(marks))[1]
                back = near / marks * loop + .15
                if (back - eat) % loop < .8: back = eat + LAG
                a, b, z = pct(eat), pct(back), pct(back + .75); e = .02
                full, none, flash = f"fill:var(--l{v})", "fill:var(--e)", "fill:var(--flash)"
                ks = [(a, full), (a + e, none), (b, none), (b + .35, flash), (z, full)]
                start = none if a > b else full
                if a > b and z < b: start = flash
                if a < b and z < b: start = flash
                ks = sorted((p, s) for p, s in ks if 0 < p < 100)
                css += f"@keyframes d{k}{{0%{{{start}}}" + "".join(f"{p:.2f}%{{{s}}}" for p, s in ks) + f"100%{{{start}}}}}"
                cls = f' class="d" style="fill:var(--l{v});animation-name:d{k}"'; k += 1
            squares += f'<rect x="{x:.2f}" y="{y:.0f}" width="{CELL}" height="{CELL}" rx="2.6"{cls}/>'

    css += (f"rect{{fill:var(--e)}}.d{{animation:{loop:.2f}s linear infinite}}.sn{{animation:sn {loop:.2f}s linear infinite}}.fl{{animation:fl {loop:.2f}s linear infinite;{fly(marks * 6 // 10)}}}"
            ".wings{animation:beat .62s cubic-bezier(.46,0,.42,1) infinite}@keyframes beat{0%,100%{transform:scale(1,1)}45%{transform:scale(.29,.89) skewY(-10deg)}85%{transform:scale(.97,.99)}}"
            ".tw{animation:tw 1.1s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}"
            "@media(prefers-reduced-motion:reduce){.sn,.dust{display:none}}")
    snake = ""
    for s, size in reversed(list(enumerate((14, 12.6, 11.2, 9.8, 8.2, 6.4)))):
        eyes = '<g fill="var(--eye)"><circle cx="-2.6" cy="-2" r="1.35"/><circle cx="2.6" cy="-2" r="1.35"/></g>' if s == 0 else ""
        snake += (f'<g class="sn" style="animation-delay:{s * PACE - loop:.3f}s"><rect x="{-size / 2:.1f}" y="{-size / 2:.1f}" width="{size}" height="{size}" rx="{size * .36:.1f}" style="fill:var(--snake)"/>{eyes}</g>')
    dust = ""
    for s in range(1, 13):
        shape = '<use href="#sp" transform="scale({:.1f})"/>'.format(5.6 - s * .28) if s % 4 == 0 else f'<circle r="{3.1 - s * .19:.2f}"/>'
        dust += (f'<g class="fl dust" style="animation-delay:{s * .13 + .1 - loop:.3f}s" opacity="{.72 - s * .05:.2f}" fill="var(--wing)"><g transform="translate(0 {(-6, 4, -1, 2)[s % 4]})"><g class="tw" style="animation-delay:-{s * .21:.2f}s">{shape}</g></g></g>')
    bug = (f'<g class="fl"><circle r="38" fill="url(#ha)"/><g class="wings">{ART["wing"]}<g transform="scale(-1 1)">{ART["wing"]}</g></g>{ART["body"]}</g>')
    defs = ('<defs><radialGradient id="shell" cx=".25" cy=".48" r=".9"><stop stop-color="var(--center)"/><stop offset=".8" stop-color="var(--wing)"/></radialGradient>'
            '<radialGradient id="ha"><stop stop-color="var(--halo)" stop-opacity=".9"/><stop offset=".6" stop-color="var(--halo)" stop-opacity=".5"/><stop offset="1" stop-color="var(--halo)" stop-opacity="0"/></radialGradient>'
            '<path id="sp" d="M-1 0Q0 -.1 0 -1Q.1 0 1 0Q0 .1 0 1Q-.1 0 -1 0Z"/></defs>')
    total = sum(sum(w) for w in counts)
    dark = kit.svg(W, H, f"{total:,} contributions in the last year", "A snake eats the busy days of my contribution calendar; a butterfly follows it and lights them up again.",
                   defs + squares + snake + dust + bug, DARK + css)
    return dark, dark.replace(DARK, LIGHT), loop


def level(day):
    return {"FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}.get(day["contributionLevel"], 0)


def files(weeks):
    """{file name: svg} from the calendar's weeks; short first and last weeks keep their weekdays."""
    counts, levels = [], []
    for w in weeks:
        c, v = [0] * 7, [0] * 7
        for d in w["contributionDays"]:
            c[d["weekday"]], v[d["weekday"]] = d["contributionCount"], level(d)
        counts.append(c); levels.append(v)
    dark, light, _ = draw(counts, levels)
    return {"garden-dark.svg": dark, "garden.svg": light}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        cal = json.load(f)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for name, body in files(cal["weeks"]).items():
        kit.save(name, body, themed=False); print(name, len(body) // 1024, "KB")
