"""Draws the profile panels. Setup: pip install fonttools. Run: python3 assets/src/build.py

Text becomes outlines, so it looks the same on every device.
If you change text here, change the text version in README.md too.
"""
import math
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent
THEMES = {
    "dark": ("#ffffff", "#c4c4c4", "#969696", "#2a2a2a", "#000000"),
    "light": ("#111111", "#3d3d3d", "#666666", "#d9d9d9", "#ffffff"),
}

TAGLINE = ["Full-stack products", "and the machine learning inside them."]
SCHOOL = "CS and AI at Northeastern, graduating May 2028"
NOTE = "Most of this code is private because it belongs to the organizations I built it for. I'm happy to talk through any of it."
WORK = [
    ("MedLink", "Envision MedTech, Aug – Dec 2026",
     "Matches donated medical equipment with hospitals. Embedding search narrows the inventory, then an LLM ranks and explains each match.",
     "React / TypeScript / PostgreSQL", "~60", "health organizations in 18 countries"),
    ("Shipment delay ranking", "MPS – Multi Parts, summer 2026",
     "Ranks 180 active shipments by delay risk, inside the page the supply chain team uses.",
     "Python / XGBoost / React", "0.84", "Spearman in transit, 0.59 before departure"),
    ("Finance AI assistant", "MPS – Multi Parts, summer 2026",
     "Answers finance questions about company data in plain English. The model never does its own math.",
     "React / Python / SQLAlchemy / Azure", "Sandboxed", "SQL and Python"),
    ("Tire pressure app", "MPS – Multi Parts, Dec 2026 – present",
     "A native iOS app that shows live Bluetooth sensor readings and sends low-pressure alerts.",
     "Swift / SwiftUI / Core Bluetooth", "Up to 6", "sensors read at once"),
    ("RNA binding prediction", "Florida Atlantic University, summer 2024",
     "Neural networks that predict how strongly small molecules bind to RNA.",
     "Python / PyTorch", "40,000+", "molecular interactions"),
]
SKILLS = [
    ("Languages", ["Python, TypeScript,", "JavaScript, SQL,", "Swift, Java, C"]),
    ("Web, mobile and cloud", ["React, Node.js,", "PostgreSQL, SwiftUI,", "Azure, GitHub Actions"]),
    ("ML and data", ["PyTorch, XGBoost, scikit-learn,", "pandas, NumPy,", "LLM agents, embeddings"]),
]


class Face:
    def __init__(self, file, weight):
        self.font = instantiateVariableFont(TTFont(HERE / file), {"wght": weight})
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, s, size, track=0):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm + track * size * len(s)

    def draw(self, s, x, y, size, fill, track=0):
        k, pen = size / self.upm, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k + track * size
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

    def wrap(self, s, size, width):
        lines = [""]
        for word in s.split():
            trial = f"{lines[-1]} {word}".strip()
            if self.width(trial, size) > width and lines[-1]:
                lines.append(word)
            else:
                lines[-1] = trial
        return lines


LIGHT, REG, MONO = Face("MonaSans.ttf", 300), Face("MonaSans.ttf", 400), Face("GeistMono.ttf", 400)


def save(name, w, h, body, style=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:.0f}">{style}'
           f'<rect width="{w}" height="{h:.0f}" fill="{BG}"/>{"".join(body)}</svg>\n')
    (OUT / name).write_text(svg)


def rule(x1, x2, y):
    return f'<path d="M{x1} {y:.0f}H{x2}" stroke="{LINE}" stroke-width="1.5"/>'


def surface(cx, horizon, spread, depth):
    """A field of dots seen in perspective, rolling like a loss surface."""
    rows, n = [], 26
    for r in range(n):
        z = 1 + (n - 1 - r) * 0.13
        dots = []
        for c in range(-34, 35):
            u, v = c / 9, r / 5
            height = math.sin(u * 1.25 + v * 0.7) * 0.55 + math.cos(v * 1.3 - u * 0.6) * 0.45
            x, y = cx + c * spread / z, horizon + (depth - height * depth * 0.42) / z
            o = (0.22 + 0.95 * ((height + 1) / 2) ** 2) * min(1, 2.4 / z) * max(0, 1 - abs(c) / 36)
            if o > 0.03:
                dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.1 / z ** .6:.1f}" opacity="{min(o, 1):.2f}"/>')
        rows.append(f'<g class="r" style="animation-delay:-{r * .28:.2f}s">{"".join(dots)}</g>')
    return f'<g fill="{INK}">{"".join(rows)}</g>'


MOTION = ("<style>.r{animation:s 7s ease-in-out infinite}@keyframes s{50%{opacity:.45}}"
          "@media(prefers-reduced-motion:reduce){.r{animation:none}}</style>")


def header(phone):
    """Returns the header shapes and its height."""
    if phone:
        b, x, y, name, tag, h = [surface(430, 222, 20, 84)], 36, 80, 52, 25, 350
    else:
        b, x, y, name, tag, h = [surface(1010, 68, 20, 118)], 56, 100, 60, 24, 282
    b += [LIGHT.draw("Tan Matalon", x - 2, y, name, INK, -0.04)]
    b += [REG.draw(t, x, y + 46 + k * 33, tag, SOFT, -0.01) for k, t in enumerate(TAGLINE)]
    b += [REG.draw(SCHOOL, x, y + 122, 23 if phone else 20, GREY)]
    return b, h


def fit(s, size, width):
    return min(size, size * width / LIGHT.width(s, size, -0.03))


def profile(theme):
    b, y = header(phone=False)
    for name, meta, desc, stack, fig, label in WORK:
        b += [rule(56, 1144, y + 1), REG.draw(name, 55, y + 62, 34, INK, -0.02)]
        b += [REG.draw(meta, 56, y + 98, 20, GREY)]
        lines = REG.wrap(desc, 22, 370)
        b += [REG.draw(t, 500, y + 57 + i * 31, 22, SOFT) for i, t in enumerate(lines)]
        b += [LIGHT.draw(fig, 918, y + 74, fit(fig, 58, 222), INK, -0.03)]
        labels = REG.wrap(label, 20, 224)
        b += [REG.draw(t, 920, y + 108 + i * 27, 20, GREY) for i, t in enumerate(labels)]
        bottom = max(y + 57 + len(lines) * 31, y + 108 + len(labels) * 27, y + 140)
        b += [MONO.draw(stack, 56, y + 146, 17, GREY)]
        y = max(bottom, y + 146) + 34
    b += [rule(56, 1144, y + 1)]
    for (title, lines), x in zip(SKILLS, (56, 420, 812)):
        b += [REG.draw(title, x, y + 58, 20, GREY)]
        b += [REG.draw(t, x, y + 98 + i * 33, 23, INK) for i, t in enumerate(lines)]
    y += 206
    b += [rule(56, 1144, y), REG.draw(NOTE, 56, y + 46, 19, GREY)]
    save(f"profile-{theme}.svg", 1200, y + 80, b, MOTION)

    b, y = header(phone=True)
    for name, meta, desc, stack, fig, label in WORK:
        b += [rule(36, 564, y + 1), REG.draw(name, 35, y + 64, 38, INK, -0.02)]
        b += [REG.draw(meta, 36, y + 102, 23, GREY)]
        lines = REG.wrap(desc, 26, 528)
        b += [REG.draw(t, 36, y + 154 + i * 36, 26, SOFT) for i, t in enumerate(lines)]
        y += 154 + len(lines) * 36 + 44
        b += [LIGHT.draw(fig, 34, y, 64, INK, -0.03), REG.draw(label, 36, y + 38, 23, GREY)]
        b += [MONO.draw(stack, 36, y + 84, 20, GREY)]
        y += 128
    for title, lines in SKILLS:
        b += [rule(36, 564, y + 1), REG.draw(title, 36, y + 52, 23, GREY)]
        body = REG.wrap(" ".join(lines), 27, 528)
        b += [REG.draw(t, 36, y + 94 + i * 37, 27, INK) for i, t in enumerate(body)]
        y += 94 + len(body) * 37 + 8
    b += [rule(36, 564, y + 1)]
    note = REG.wrap(NOTE, 23, 528)
    b += [REG.draw(t, 36, y + 50 + i * 32, 23, GREY) for i, t in enumerate(note)]
    save(f"profile-{theme}-phone.svg", 600, y + 50 + len(note) * 32 + 10, b, MOTION)


for theme, colors in THEMES.items():
    INK, SOFT, GREY, LINE, BG = colors
    profile(theme)
