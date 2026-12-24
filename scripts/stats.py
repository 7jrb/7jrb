"""Draws the live-data graphics: assets/activity.svg, assets/garden.svg and assets/cladx.svg.

Everything is fetched and drawn in memory first; if any request fails the
script exits non-zero before a file is touched, so the last good ones stay.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from html import escape
from math import sqrt

import garden
import kit

USER = os.environ.get("GITHUB_REPOSITORY_OWNER") or "7jrb"
REPO = ("7jrb", "cladx-switcher")
API = "https://api.github.com"
SHOW_PROJECTS = False  # the projects section is hidden for now
QUERY = """query($user:String!,$owner:String!,$name:String!){
  user(login:$user){contributionsCollection{contributionCalendar{
    totalContributions weeks{contributionDays{contributionCount contributionLevel weekday}}}}}
  repository(owner:$owner,name:$name){stargazerCount latestRelease{tagName}}
}"""


class Failed(Exception):
    """A message that is safe to print."""


def request(path, token, body=None):
    req = urllib.request.Request(
        API + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json", "User-Agent": "profile-stats"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise Failed(f"{path.split('?')[0]} answered HTTP {e.code}") from None
    except (OSError, ValueError) as e:
        # The type only: a bad-header error would quote the token.
        raise Failed(f"{path.split('?')[0]} failed ({type(e).__name__})") from None


def fetch(token):
    answer = request("/graphql", token, {
        "query": QUERY, "variables": {"user": USER, "owner": REPO[0], "name": REPO[1]}})
    # GraphQL reports failures inside a 200 answer.
    if answer.get("errors") or not answer.get("data"):
        first = (answer.get("errors") or [{}])[0]
        raise Failed(f"GraphQL: {first.get('message', 'no data')}")
    calendar = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    repo = answer["data"]["repository"]

    downloads, page = 0, 1
    while True:
        releases = request(f"/repos/{REPO[0]}/{REPO[1]}/releases?per_page=100&page={page}", token)
        downloads += sum(a["download_count"] for r in releases if not r["draft"] for a in r["assets"])
        if len(releases) < 100:
            break
        page += 1

    return {
        "total": calendar["totalContributions"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in calendar["weeks"]],
        "calendar": calendar["weeks"],
        "version": (repo["latestRelease"] or {}).get("tagName") or "none yet",
        "downloads": downloads,
        "stars": repo["stargazerCount"],
    }


def activity(total, weeks):
    sums = [sum(w) for w in weeks] or [0]
    active = sum(c > 0 for w in weeks for c in w)
    best = max(sums)

    # One straight-edged point per week. Height is the square root of the count,
    # so a week of 1 is still visible beside a week of 40; zero stays on the floor.
    left, right, top, floor = 0, 842, 112, 200
    step = (right - left) / max(len(sums) - 1, 1)
    points = [(left + i * step, floor - (floor - top) * sqrt(n / best) if best else floor)
              for i, n in enumerate(sums)]
    if len(points) == 1:
        points.append((right, points[0][1]))
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    end_x, end_y = points[-1]

    small = 846 - kit.word_width("Best week", 11)
    days = small - 40 - kit.word_width("Active days", 11)
    body = "".join([
        '<g class="in">',
        kit.number(total, 0, 52, 50),
        kit.word("Contributions in the last year", 1, 82, 12, "mut"),
        "</g>",
        '<g class="in late">',
        kit.number(active, days, 22, 20),
        kit.word("Active days", days, 46, 11, "mut"),
        kit.number(best, small, 22, 20),
        kit.word("Best week", small, 46, 11, "mut"),
        "</g>",
        f'<path class="ink area" d="{line}L{end_x:.1f} {floor}L{left} {floor}Z"/>',
        f'<path class="sink line" pathLength="1" d="{line}"/>',
        f'<circle class="ink dot" cx="{end_x:.1f}" cy="{end_y:.1f}" r="4"/>',
    ])
    # Base styles are the finished picture; the animations only lead up to it.
    css = (".line{fill:none;stroke-width:1.5;stroke-linejoin:round;animation:draw 1.8s cubic-bezier(.45,0,.2,1) .2s backwards}"
           ".area{opacity:.1;animation:show .8s ease-out 1.5s backwards}"
           ".dot{animation:show .3s ease-out 1.9s backwards}"
           ".in{animation:show .6s ease-out backwards}.late{animation-delay:.15s}"
           "@keyframes draw{from{stroke-dasharray:1 1;stroke-dashoffset:1}to{stroke-dasharray:1 1;stroke-dashoffset:0}}"
           "@keyframes show{from{opacity:0}}")
    desc = (f"{active:,} active days, best week {best:,}. "
            "Line: contributions per week, square-root scale.")
    return kit.svg(846, 210, f"{total:,} contributions in the last year", desc, body, css)


def cladx(version, downloads, stars):
    left, right = 24, 466
    figures = [(version, "version"), (f"{downloads:,}", "downloads"), (f"{stars:,}", "stars")]
    # Three columns spread so the gaps between them are equal.
    widths = [max(kit.width(v, 22), kit.width(label, 13)) for v, label in figures]
    gap = (right - left - sum(widths)) / 2
    row, x = [], left
    for (value, label), w in zip(figures, widths):
        row.append(kit.text(value, x, 127, 22, weight=600) + kit.text(label, x, 149, 13, "mut"))
        x += w + gap

    now = "shipping now"
    body = "".join([
        '<rect class="card" x=".5" y=".5" width="489" height="175" rx="14"/>',
        kit.text("Cladx Switcher", left, 41, 22, weight=600),
        kit.text("every Claude account, one window", left, 66, 14, "mut"),
        f'<circle class="ink pulse" cx="{right - kit.width(now, 12) - 11:.1f}" cy="34" r="3"/>',
        kit.text(now, right, 38, 12, "mut", anchor="end"),
        f'<path class="lin rule" pathLength="1" d="M{left} 88.5H{right}"/>',
        f'<g class="in">{"".join(row)}</g>',
    ])
    css = (".rule{fill:none;animation:draw .9s cubic-bezier(.45,0,.2,1) .1s backwards}"
           ".in{animation:show .6s ease-out .4s backwards}"
           ".pulse{animation:pulse 3.2s ease-in-out infinite}"
           "@keyframes draw{from{stroke-dasharray:1 1;stroke-dashoffset:1}to{stroke-dasharray:1 1;stroke-dashoffset:0}}"
           "@keyframes show{from{opacity:0}}"
           "@keyframes pulse{50%{opacity:.35}}")
    desc = escape(f"Every Claude account, one window. Version {version}, "
                  f"{downloads:,} downloads, {stars:,} stars.")
    return kit.svg(490, 176, "Cladx Switcher", desc, body, css)


def main():
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    if not token:
        sys.exit("stats: set GITHUB_TOKEN or GH_TOKEN")
    try:
        d = fetch(token)
        files = {"activity.svg": activity(d["total"], d["weeks"])}
        drawn = garden.files(d["calendar"])
        if SHOW_PROJECTS:
            files["cladx.svg"] = cladx(d["version"], d["downloads"], d["stars"])
    except Failed as e:
        sys.exit(f"stats: {e}; nothing written")
    except (AttributeError, KeyError, TypeError) as e:
        sys.exit(f"stats: unexpected answer from GitHub ({type(e).__name__}); nothing written")
    for name, content in files.items():
        kit.save(name, content)
    for name, content in drawn.items():      # already one file per theme
        kit.save(name, content, themed=False)
    print(f"stats: {d['total']} contributions, {d['version']}, {d['downloads']} downloads, {d['stars']} stars")


if __name__ == "__main__":
    main()
