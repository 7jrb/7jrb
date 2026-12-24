"""The intro in motion: the code types itself, then the paragraph arrives word by word. Run: python intro.py

GitHub never animates README text, so both are pictures; the README repeats their words as alt text.
"""
from html import escape
import re
import kit

W = 490
CODE = '''tevad = {
    "role":  "AI engineer",
    "code":  "Python, C++, Rust",
    "ui":    "Qt, React",
    "ships": "GitHub Actions",
}'''
ABOUT = ["I build the tools I wish I had. If something slows me down",
         "every day, I automate it or turn it into an app. I work on",
         "AI agents, desktop apps, game systems, web stores and",
         "Discord bots, end to end: UI/UX, code, motion and release."]
CODE_AT, PER_CHAR, LINE_PAUSE = .4, .011, .02      # seconds
# Every picture starts with the page load, seen or not, so the waits below the first screen stay short.
ABOUT_AT, PER_WORD = 1.3, .05
# GitHub's own code colours, dark then light.
DARK = ".box{fill:#151b23}.str{fill:#a5d6ff}.op{fill:#79c0ff}"
LIGHT = ".box{fill:#f6f8fa}.str{fill:#0a3069}.op{fill:#0550ae}"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def code():
    size, pad, lead = 13.6, 16, 19.8
    cw = size * .6
    lines = CODE.split("\n"); h = round(2 * pad + lead * len(lines))
    out, at = f'<rect class="box" width="{W}" height="{h}" rx="6"/>', CODE_AT
    for i, line in enumerate(lines):
        ink = line.lstrip(); n = len(ink); x = pad + (len(line) - n) * cw; y = pad + lead * i
        words = ""
        for m in re.finditer(r'"[^"]*"|[^"\s]+(?: [^"\s]+)*', ink):
            for t in ([m[0]] if m[0][0] == '"' else re.findall(r"=|[^=\s]+", m[0])):
                cls = "str" if t[0] == '"' else "op" if t == "=" else "ink"
                tx = x + (m.start() + (0 if t == m[0] else m[0].index(t))) * cw
                # A fixed length keeps every machine's code font on the same grid.
                words += f'<text class="{cls}" x="{tx:.1f}" y="{y + 14.4:.1f}" textLength="{len(t) * cw:.1f}">{escape(t, quote=False)}</text>'
        t = n * PER_CHAR; w = n * cw
        time = f"animation-duration:{t:.2f}s;animation-delay:{at:.2f}s;animation-timing-function:steps({n})"
        out += (f'<clipPath id="k{i}"><rect class="type" x="0" y="{y:.1f}" width="{w + 2:.1f}" height="{lead}" '
                f'style="transform:translateX({x:.1f}px);--x:{x:.1f}px;{time}"/></clipPath><g clip-path="url(#k{i})">{words}</g>'
                f'<rect class="caret" x="{x + w + 1:.1f}" y="{y + 2:.1f}" width="7" height="16" style="--w:-{w:.1f}px;{time}"/>')
        at += t + LINE_PAUSE
    out += f'<rect class="caret idle" x="{x + w + 1:.1f}" y="{y + 2:.1f}" width="7" height="16" style="animation-delay:{at:.2f}s"/>'
    css = (f"text{{font:{size}px {MONO}}}"
           ".box{animation:in .5s ease-out .1s backwards}"
           ".type{animation:type 1s backwards}.caret{fill:#8b949e;opacity:0;animation:caret 1s}"
           ".idle{animation:blink .9s steps(1) 4}"
           "@keyframes in{from{opacity:0}}"
           "@keyframes type{from{transform:translateX(var(--x)) scaleX(0)}}"
           "@keyframes caret{from{opacity:1;transform:translateX(var(--w))}to{opacity:1}}"
           "@keyframes blink{0%{opacity:1}50%{opacity:0}}")
    save("intro-code", h, "tevad", "A short Python dictionary about me, typing itself", out, css)


def about():
    size, lead = 16, 24
    h = lead * len(ABOUT) + 4; n = 0; out = ""
    for i, line in enumerate(ABOUT):
        spans = []
        for word in line.split():
            spans.append(f'<tspan style="animation-delay:{ABOUT_AT + n * PER_WORD:.2f}s">{escape(word)}</tspan>'); n += 1
        out += f'<text class="ink" x="0" y="{17 + i * lead}">{" ".join(spans)}</text>'
    css = (f"text{{font:{size}px {SANS}}}tspan{{animation:word .55s ease-out backwards}}"
           "@keyframes word{from{fill-opacity:0}}")
    save("intro-about", h, "About me", " ".join(ABOUT), out, css)


def save(name, h, title, desc, body, css):
    dark = kit.svg(W, h, title, desc, body, DARK + css)
    kit.save(name + "-dark.svg", dark, themed=False)
    kit.save(name + ".svg", dark.replace(kit.DARK, kit.LIGHT).replace(DARK, LIGHT), themed=False)


if __name__ == "__main__":
    code()
    about()
