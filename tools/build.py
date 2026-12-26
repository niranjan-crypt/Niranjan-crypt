"""Generates the profile artwork.  pip install fonttools brotli && python3 tools/build.py"""
import json
from math import exp, log, pi, sin
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "assets"
INK = {"light": "#1f2328", "dark": "#f0f6fc"}  # GitHub's own text colours
PAPER = {"light": "#ffffff", "dark": "#0d1117"}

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


# Paper figures. Left: a solar panel's power curve under changing sunlight, with the tracker holding its peak.
FW, FH = 410, 190


def pv_curve(g):
    """Single-diode power curve at irradiance g, as (path, peak)."""
    a, i0 = 0.075, 2e-6
    voc = a * log(g / i0 + 1)
    pts = []
    for k in range(41):
        v = voc * (1 - (1 - k / 40) ** 1.6)
        pts.append((14 + v * 372, FH - 16 - v * (g - i0 * (exp(v / a) - 1)) * 188))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), min(pts, key=lambda q: q[1])


def mppt(ink):
    levels, hold, ease = [1.0, .62, .8, .35, .9, .5], 2, 6
    g = []
    for a, b in zip(levels, levels[1:] + levels[:1]):
        g += [a] * hold + [a + (b - a) * (k / ease) ** 2 * (3 - 2 * k / ease) for k in range(ease)]
    frames = [pv_curve(v) for v in g + g[:1]]
    anim = lambda attr, vals: f'<animate attributeName="{attr}" dur="15s" repeatCount="indefinite" values="{";".join(vals)}"/>'
    xs, ys = [f"{p[0]:.1f}" for _, p in frames], [f"{p[1]:.1f}" for _, p in frames]
    ghosts = "".join(f'<path d="{pv_curve(v / 10)[0]}"/>' for v in range(2, 11))

    def tracker(move):
        m = (lambda attr, vals: anim(attr, vals)) if move else (lambda attr, vals: "")
        base = FH - 16
        return (f'<path d="{frames[0][0]}" stroke-width="2" stroke-linejoin="round">{m("d", [d for d, _ in frames])}</path>'
                f'<line x1="{xs[0]}" x2="{xs[0]}" y1="{ys[0]}" y2="{base}" stroke-opacity=".5" stroke-dasharray="3 4">{m("x1", xs)}{m("x2", xs)}{m("y1", ys)}</line>'
                f'<circle cx="{xs[0]}" cy="{ys[0]}" r="5" fill="{ink}" stroke="none">{m("cx", xs)}{m("cy", ys)}</circle>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}">'
            '<style>.still{display:none}@media(prefers-reduced-motion:reduce){.still{display:inline}.moving{display:none}}</style>'
            f'<g fill="none" stroke="{ink}"><g stroke-opacity=".16">{ghosts}</g><path stroke-opacity=".35" d="M14 {FH - 16}H396"/>'
            f'<g class="still">{tracker(False)}</g><g class="moving">{tracker(True)}</g></g></svg>')


# Right: the IEEE 14-bus test network. One line overloads, then its power is rerouted over its neighbours.
BUS = {1: (22, 72), 2: (72, 146), 3: (190, 174), 4: (196, 116), 5: (112, 96), 6: (104, 42), 7: (270, 108), 8: (338, 138),
       9: (268, 66), 10: (216, 58), 11: (160, 54), 12: (62, 14), 13: (164, 12), 14: (320, 18)}
LINE = [(1, 2), (1, 5), (2, 3), (2, 4), (2, 5), (3, 4), (4, 5), (4, 7), (4, 9), (5, 6), (6, 11), (6, 12), (6, 13), (7, 8),
        (7, 9), (9, 10), (9, 14), (10, 11), (12, 13), (13, 14)]
OVERLOADED, RELIEF = {(1, 2)}, {(1, 5), (4, 5), (2, 5)}
GENERATORS = {1, 2, 3, 6, 8}


def grid(ink, paper):
    lines = flow = ""
    for a, b in LINE:
        (x1, y1), (x2, y2) = BUS[a], BUS[b]
        # stretch the layout to the panel
        d = f'd="M{x1 * 1.13:.0f} {y1}L{x2 * 1.13:.0f} {y2}"'
        kind = "over" if (a, b) in OVERLOADED else "relief" if (a, b) in RELIEF else ""
        lines += f'<path class="{kind}" {d}/>'
        flow += f'<path {d}/>'
    buses = "".join(f'<circle cx="{x * 1.13:.0f}" cy="{y}" r="{6 if n in GENERATORS else 3.5}" fill="{paper if n in GENERATORS else ink}"/>'
                    for n, (x, y) in BUS.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}"><style>'
            '.over{animation:over 9s ease-in-out infinite}.relief{animation:relief 9s ease-in-out infinite}'
            '@keyframes over{0%,100%{stroke-width:1.5;stroke-opacity:.3}25%,42%{stroke-width:7;stroke-opacity:.9}65%,90%{stroke-width:2.5;stroke-opacity:.45}}'
            '@keyframes relief{0%,42%,100%{stroke-width:1.5;stroke-opacity:.3}65%,90%{stroke-width:3.5;stroke-opacity:.6}}'
            '.flow path{stroke-dasharray:0 26;animation:flow 1.8s linear infinite}@keyframes flow{to{stroke-dashoffset:-26}}'
            '@media(prefers-reduced-motion:reduce){path{animation:none!important}}</style>'
            f'<g fill="none" stroke="{ink}" stroke-linecap="round"><g stroke-width="1.5" stroke-opacity=".3">{lines}</g>'
            f'<g class="flow" stroke-width="3.4">{flow}</g><g stroke-width="2">{buses}</g></g></svg>')


ASSETS.mkdir(exist_ok=True)
for theme, ink in INK.items():
    (ASSETS / f"hero-{theme}.svg").write_text(hero(ink))
    (ASSETS / f"mppt-{theme}.svg").write_text(mppt(ink))
    (ASSETS / f"grid-{theme}.svg").write_text(grid(ink, PAPER[theme]))
    (ASSETS / f"stack-{theme}.svg").write_text(stack(ink))
