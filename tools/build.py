"""Generates the profile artwork.  pip install fonttools brotli && python3 tools/build.py"""
import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "assets"
INK = {"light": "#1f2328", "dark": "#f0f6fc"}  # GitHub's own text colours

NAME = "Niranjan Krishnakumar"
STACK = ["python", "postgresql", "mysql", "pandas", "numpy", "plotly", "streamlit", "docker",
         "scikitlearn", "tensorflow", "pytorch", "espressif", "git", "linux"]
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


# Hero: the name above a hairline, with a soft highlight that passes along it.
def hero(ink):
    name, _ = text_path(NAME, 68, -3, 66)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 124" role="img" aria-label="{NAME}">'
            f'<defs><linearGradient id="g"><stop stop-color="{ink}" stop-opacity="0"/><stop offset=".5" stop-color="{ink}"/>'
            f'<stop offset="1" stop-color="{ink}" stop-opacity="0"/></linearGradient></defs>'
            '<style>.name path{stroke-width:14;stroke-dasharray:1;animation:draw 2.2s ease-in-out both}'
            '@keyframes draw{0%{stroke-dashoffset:1;fill-opacity:0}60%{stroke-dashoffset:0;fill-opacity:0;stroke-opacity:1}100%{stroke-dashoffset:0;fill-opacity:1;stroke-opacity:0}}'
            '.light{animation:pass 9s ease-in-out 2.4s infinite both}'
            f'@keyframes pass{{0%{{transform:translateX(-260px)}}55%,100%{{transform:translateX({W}px)}}}}'
            '@media(prefers-reduced-motion:reduce){.name path{animation:none;stroke:none}.light{display:none}}</style>'
            f'<g class="name" fill="{ink}" stroke="{ink}">{name}</g>'
            f'<rect y="112" width="{W}" height="1" fill="{ink}" fill-opacity=".2"/>'
            '<rect class="light" y="112" width="260" height="1" fill="url(#g)"/></svg>')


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
