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


def heading(name, word, w, desc, cap=18):
    start = math.ceil(kit.word_width(word, cap) + 18)
    kit.save(name, kit.svg(w, 44, word, desc, kit.word(word, 1, 31, cap)
        + f'<path class="lin" fill="none" d="M{start} 23.5H{w}"/>'))


def chip(name, label, desc, icon=None, cls="mut", bold=False, solid=False):
    h, pad, size, gap, cap = 34, 13, 16, 9, 11.5
    lead = size + gap if icon else 0
    content = lead + kit.word_width(label, cap)
    w = math.ceil(content + 2 * pad); x = (w - content) / 2
    box = 'class="card"' if solid else 'class="lin" fill="none"'
    kit.save(name, kit.svg(w, h, label, desc,
        f'<rect {box} x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8"/>'
        + (logo(icon, x, h / 2, size, cls + " bold" * bold) if icon else "")
        + kit.word(label, x + lead, h / 2 + cap / 2, cap, cls), BOLD if bold else ""), themed=not solid)


if __name__ == "__main__":
    kit.save("h-hi.svg", kit.svg(300, 48, "Hi, I'm Tevad", "Greeting", kit.word("Hi, I'm Tevad", 1, 36, 27)))
    heading("h-about.svg", "About", 490, "Section heading: who I am")
    heading("h-code.svg", "Things I code with", 490, "Section heading: the languages and tools I use")
    heading("h-activity.svg", "Activity", 490, "Section heading: my recent activity on GitHub")

    chip("tool-qt.svg", "Qt", "Qt, a tool I build with", "qt")
    chip("tool-spark.svg", "Spark", "Apache Spark, a tool I build with", "apachespark")
    chip("tool-airflow.svg", "Airflow", "Apache Airflow, a tool I build with", "apacheairflow", bold=True)
    chip("tool-claude.svg", "Claude Code", "Claude Code, a tool I build with")

    chip("link-discord.svg", "Discord", "Button: open my Discord profile", "discord", "ink", solid=True)
    chip("link-instagram.svg", "Instagram", "Button: open my Instagram profile", "instagram", "ink", solid=True)
