"""Generates the profile artwork.  pip install fonttools brotli && python3 tools/build.py"""
import json
from math import pi, sin
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "assets"
INK = {"light": "#1f2328", "dark": "#f0f6fc"}  # GitHub's own text colours

NAME = "Niranjan Krishnakumar"
STACK = ["python", "cplusplus", "pytorch", "tensorflow", "scikitlearn", "opencv", "numpy", "pandas",
         "postgresql", "docker", "espressif", "stmicroelectronics", "raspberrypi", "linux"]
W = 850


def text_path(text, size, x, y):
    """Outline text so it renders identically everywhere, with no font loading."""
    font = TTFont(TOOLS / "fonts/HostGrotesk-SemiBold.woff2")
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    out, pos = "", 0
    for ch in text:
        glyph, pen = glyphs[cmap[ord(ch)]], SVGPathPen(glyphs, lambda v: f"{v:.0f}")
        glyph.draw(pen)
        if pen.getCommands():
            out += f'<path pathLength="1" style="animation-delay:{len(out) and pos * scale / 700:.2f}s" transform="translate({pos:.0f})" d="{pen.getCommands()}"/>'
        pos += glyph.width - 0.025 * font["head"].unitsPerEm
    return f'<g transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{out}</g>', pos * scale


# Hero: a distorted waveform that resolves into a clean sine from left to right.
LINES, FRAMES, POINTS, LOOP = 16, 12, 44, 14
MID, AMP = 206, 40


def wave(i, frame):
    t, u = 2 * pi * frame / FRAMES, i / (LINES - 1) - 0.5

    def y(x):
        p = x / W
        noise = max(0, 1 - p / 0.80) ** 1.7
        a = 2 * pi * p
        clean = AMP * sin(2.5 * a - t)
        harmonics = (26 * sin(5.5 * a + t + 5 * u) + 19 * sin(8.5 * a - t + 11 * u)
                     + 11 * sin(12.5 * a + t - 17 * u) + 58 * u)
        return MID + clean * (1 - 0.35 * noise) + noise * harmonics

    step = W / POINTS
    d = f"M0 {y(0):.1f}"
    for k in range(1, POINTS + 1):
        x = k * step
        slope = (y(x + 1) - y(x - 1)) / 2
        d += f"S{x - step / 3:.0f} {y(x) - slope * step / 3:.1f} {x:.0f} {y(x):.1f}"
    return d


def hero(ink):
    name, _ = text_path(NAME, 68, -3, 66)
    still = moving = ""
    for i in range(LINES):
        frames = [wave(i, f) for f in range(FRAMES)]
        still += f'<path d="{frames[0]}"/>'
        moving += (f'<path d="{frames[0]}"><animate attributeName="d" dur="{LOOP}s" repeatCount="indefinite" '
                   f'values="{";".join(frames + frames[:1])}"/></path>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 310" role="img" aria-label="{NAME}">'
            '<style>.still{display:none}'
            '.name path{stroke-width:14;stroke-dasharray:1;animation:draw 2.2s ease-in-out both}'
            '@keyframes draw{0%{stroke-dashoffset:1;fill-opacity:0}60%{stroke-dashoffset:0;fill-opacity:0;stroke-opacity:1}100%{stroke-dashoffset:0;fill-opacity:1;stroke-opacity:0}}'
            '@media(prefers-reduced-motion:reduce){.still{display:inline}.moving{display:none}.name path{animation:none;stroke:none}}</style>'
            f'<g class="name" fill="{ink}" stroke="{ink}">{name}</g>'
            f'<g fill="none" stroke="{ink}" stroke-opacity=".3" stroke-width="1"><g class="still">{still}</g><g class="moving">{moving}</g></g></svg>')


def stack(ink):
    icons, size = json.loads((TOOLS / "icons.json").read_text()), 30
    gap = (W - size) / (len(STACK) - 1)
    body = "".join(f'<g transform="translate({i * gap:.1f} 9) scale({size / 24})"><path style="animation-delay:{i * .16:.2f}s" d="{icons[k]}"/></g>'
                   for i, k in enumerate(STACK))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 48" fill="{ink}">'
            '<style>path{opacity:.5;animation:pass 7s ease-in-out infinite}@keyframes pass{0%,22%,100%{opacity:.5}9%{opacity:1}}'
            f'@media(prefers-reduced-motion:reduce){{path{{animation:none;opacity:.8}}}}</style>{body}</svg>')


ASSETS.mkdir(exist_ok=True)
for theme, ink in INK.items():
    (ASSETS / f"hero-{theme}.svg").write_text(hero(ink))
    (ASSETS / f"stack-{theme}.svg").write_text(stack(ink))
