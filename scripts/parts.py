"""Section headings, tool chips and link buttons in the drawn lettering. Run: python parts.py"""
import math
import os
import re
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
import kit

ICONS = os.path.join(kit.HERE, "icons")
# Airflow's logo is hairlines only: at 16px it needs an outline to weigh as much as the others.
BOLD = ".bold{stroke:#737c86;stroke-width:.95;stroke-linejoin:round}"


def logo(name, x, mid, size, cls="ink"):
    """An icon in a size x size box from x, its drawing (not its viewBox) centred in it."""
    with open(os.path.join(ICONS, name + ".svg"), encoding="utf-8") as f:
        d = re.search(r'<path d="([^"]+)"', f.read()).group(1)
    pen = BoundsPen(None); parse_path(d, pen); x0, y0, x1, y1 = pen.bounds
    k = size / 24
    tx, ty = x + size / 2 - (x0 + x1) / 2 * k, mid - (y0 + y1) / 2 * k
    return f'<path class="{cls}" transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})" d="{d}"/>'


def heading(name, word, w, desc, at, cap=18):
    start = math.ceil(kit.word_width(word, cap) + 18)
    kit.save(name, kit.svg(w, 44, word, desc, kit.written(word, 1, 31, cap, at, .7)
        + f'<path class="lin rule" pathLength="1" fill="none" d="M{start} 23.5H{w}"/>',
        kit.WRITE + f".rule{{animation:rule .9s cubic-bezier(.3,0,.1,1) {at + .45:.2f}s backwards}}"
        "@keyframes rule{from{stroke-dasharray:1 1;stroke-dashoffset:1}to{stroke-dasharray:1 1;stroke-dashoffset:0}}"))


def chip(name, label, desc, at, icon=None, cls="mut", bold=False, solid=False):
    h, pad, size, gap, cap = 34, 13, 16, 9, 11.5
    lead = size + gap if icon else 0
    content = lead + kit.word_width(label, cap)
    w = math.ceil(content + 2 * pad); x = (w - content) / 2
    box = 'class="card"' if solid else 'class="lin" fill="none"'
    kit.save(name, kit.svg(w, h, label, desc,
        f'<g class="rise"><rect {box} x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8"/>'
        + (logo(icon, x, h / 2, size, cls + " bold" * bold) if icon else "")
        + kit.word(label, x + lead, h / 2 + cap / 2, cap, cls) + "</g>", (BOLD if bold else "") + kit.rise(at, 6)), themed=not solid)


if __name__ == "__main__":
    kit.save("h-hi.svg", kit.svg(300, 48, "Hi, I'm Tevad", "Greeting", kit.written("Hi, I'm Tevad", 1, 36, 27, .1, 1.1), kit.WRITE))
    heading("h-about.svg", "About", 490, "Section heading: who I am", .9)
    heading("h-projects.svg", "Projects", 490, "Section heading: apps I am building", 1.1)
    heading("h-code.svg", "Things I code with", 490, "Section heading: the languages and tools I use", 1.3)
    heading("h-activity.svg", "Activity", 490, "Section heading: my recent activity on GitHub", .1)

    chip("tool-qt.svg", "Qt", "Qt, a tool I build with", 1.7, "qt")
    chip("tool-spark.svg", "Spark", "Apache Spark, a tool I build with", 1.8, "apachespark")
    chip("tool-airflow.svg", "Airflow", "Apache Airflow, a tool I build with", 1.9, "apacheairflow", bold=True)
    chip("tool-claude.svg", "Claude Code", "Claude Code, a tool I build with", 1.6)

    chip("link-discord.svg", "Discord", "Button: open my Discord profile", .2, "discord", "ink", solid=True)
    chip("link-instagram.svg", "Instagram", "Button: open my Instagram profile", .3, "instagram", "ink", solid=True)
