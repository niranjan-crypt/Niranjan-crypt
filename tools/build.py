"""Generates the profile artwork.  pip install fonttools brotli && python3 tools/build.py"""
import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "assets"
INK = {"light": "#1f2328", "dark": "#f0f6fc"}  # GitHub's own text colours

NAME = "Niranjan Krishnakumar"
STACK = ["python", "ollama", "huggingface", "pytorch", "tensorflow", "scikitlearn", "fastapi",
         "postgresql", "pandas", "plotly", "streamlit", "docker", "git", "linux"]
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


# Line icons for the "What I do" grid.
ICONS = {
    "chat": '<path d="M21 12a8 8 0 0 1-8 8H4l1.8-3.2A8 8 0 1 1 21 12zM9 10.5h8M9 14h5"/>',
    "check": '<path d="M12 2.5l8 3v6c0 5-3.4 8.5-8 10-4.6-1.5-8-5-8-10v-6zM8.5 12l2.5 2.5 4.5-5"/>',
    "pipeline": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "chart": '<path d="M3 3v18h18M8 17v-5M13 17V7M18 17v-8"/>',
    "segment": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6.5 7-6.5s7 2.500 7 6.5M16 4.300a4 4 0 0 1 0 7.400M18.500 15c2.200 1 3.500 3 3.500 6"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M10 10h4v4h-4zM9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
}


def icon(ink, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{ink}" stroke-width="1.4" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


ASSETS.mkdir(exist_ok=True)
for theme, ink in INK.items():
    (ASSETS / f"hero-{theme}.svg").write_text(hero(ink))
    (ASSETS / f"stack-{theme}.svg").write_text(stack(ink))
    for key, body in ICONS.items():
        (ASSETS / f"{key}-{theme}.svg").write_text(icon(ink, body))
