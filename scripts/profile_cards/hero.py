"""Hero banner with large animated type, pixel skyline, and rangoli artwork.

The masthead stays vector-native so GitHub's SVG proxy can render it crisply.
The optional Blender render remains available to the workflow for other outputs.
"""

from __future__ import annotations

from .theme import BLUE, CYAN, DISPLAY, FAINT, MONO, SANS, esc, style_block

# The hero is a night-time pixel bazaar, distinct from the light data cards below.
BG = "#080D18"
BORDER = "#26364B"
GRID = "#162235"
TEXT = "#FFF4D6"
MUTED = "#B8C7DA"
FAINT = "#91A5BE"
PANEL_HI = "#142238"
CYAN = "#39D7D0"
VIOLET = "#FF6F91"
BLUE = "#79D9A5"
SAFFRON = "#FFC857"

# Two layouts: the wide banner, and a taller compact one served to narrow screens
# through <picture media="(max-width: ...)"> so text stays legible on phones.
LAYOUTS = {
    # sky = (x, y, width) of the skyline image; its aspect ratio is fixed by the render (1400x640).
    "wide": dict(w=1200, h=400, x=64, prompt=(100, 17), name=(176, 84), role=(220, 25), typing=(267, 23), rule=310,
                 caption=(64, 352, "start", 13), sky=(540, 0, 700)),
    "compact": dict(w=640, h=560, x=36, prompt=(64, 16), name=(128, 60), role=(169, 22), typing=(207, 20), rule=238,
                    caption=(36, 538, "start", 12), sky=(0, 232, 640)),
}


def _typing(phrases: list[str], x: int, y: int, size: int) -> tuple[str, str]:
    # Keep the line static and fully visible: GitHub's SVG sanitizer strips some
    # clip-path animation rules, which otherwise caused all phrases to overlap.
    phrase = phrases[0]
    char_w = size * 0.61  # monospace advance; padded below for wider fallbacks
    cursor_x = x + int(len(phrase) * char_w) + 7
    css = "@keyframes blink { 50% { opacity: 0.15; } } .typing-cursor { animation: blink 1s step-end infinite; }\n"
    svg = (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{TEXT}">{esc(phrase)}</text>'
        f'<rect class="typing-cursor" x="{cursor_x}" y="{y - size + 3}" width="{max(6, size // 2 - 1)}" height="{size}" fill="{CYAN}"/>'
    )
    return css, svg


def _pixel_rangoli(layout: str) -> str:
    """Large stepped rangoli medallion, drawn as crisp colored pixels."""
    W = LAYOUTS[layout]["w"]
    if layout == "wide":
        x, y, cell = W - 282, 30, 12
    else:
        x, y, cell = W - 242, 244, 10
    rings = (SAFFRON, VIOLET, CYAN, BLUE, SAFFRON, CYAN, VIOLET)
    cx, cy = x + 7.5 * cell, y + 7.5 * cell
    out = [f'<circle cx="{cx}" cy="{cy}" r="{cell * 8.2}" fill="{PANEL_HI}" opacity="0.72"/>']
    for row in range(-7, 8):
        for col in range(-7, 8):
            radius = abs(row) + abs(col)
            color = rings[radius] if radius < len(rings) else None
            if radius == 8 and (row == 0 or col == 0):
                color = SAFFRON
            if radius == 9 and abs(row) == abs(col):
                color = VIOLET
            if color:
                out.append(
                    f'<rect x="{x + (col + 7) * cell + 1}" y="{y + (row + 7) * cell + 1}" '
                    f'width="{cell - 2}" height="{cell - 2}" fill="{color}" shape-rendering="crispEdges"/>'
                )
    return "".join(out)


def _pixel_horizon(layout: str) -> str:
    """Decorative pixel skyline used when the optional 3D render is unavailable."""
    W, H = LAYOUTS[layout]["w"], LAYOUTS[layout]["h"]
    heights = (42, 70, 54, 88, 62, 112, 76, 98, 52, 126, 68, 104, 58)
    palette = (CYAN, BLUE, SAFFRON, VIOLET)
    if layout == "wide":
        x0, base, bw, gap, scale = 568, H - 30, 24, 16, 1
    else:
        x0, base, bw, gap, scale = 36, H - 28, 17, 10, 0.68
    out = [f'<line x1="{x0 - 8}" y1="{base + 2}" x2="{W - 36}" y2="{base + 2}" stroke="{BORDER}" stroke-width="2"/>']
    for i, height in enumerate(heights):
        h = height * scale
        x = x0 + i * (bw + gap)
        y = base - h
        color = palette[i % len(palette)]
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{h}" fill="{PANEL_HI}" stroke="{BORDER}"/>')
        out.append(f'<rect class="tower-cap" x="{x}" y="{y}" width="{bw}" height="5" fill="{color}"/>')
        if i % 3 == 1:
            out.append(f'<rect x="{x + bw / 2 - 2}" y="{y - 7}" width="4" height="4" fill="{SAFFRON}" shape-rendering="crispEdges"/>')
    return "".join(out)


def render(name: str, login: str, role: str, phrases: list[str], layout: str = "wide",
           skyline: bytes | None = None, caption: str | None = None) -> str:
    L = LAYOUTS[layout]
    W, H, x = L["w"], L["h"], L["x"]
    ty, tsize = L["typing"]
    type_css, type_svg = _typing(phrases, x + int(tsize * 1.1), ty, tsize)
    # A subtle tile grid gives the banner a pixel-art texture.
    grid = "".join(f'<path d="M{gx} 0V{H}"/>' for gx in range(0, W + 1, 16))
    grid += "".join(f'<path d="M0 {gy}H{W}"/>' for gy in range(0, H + 1, 16))
    art = _pixel_horizon(layout)
    # Keep the skyline native to SVG; GitHub drops embedded WebP images.
    rangoli = _pixel_rangoli(layout)
    body = f"""<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g stroke="{GRID}" stroke-width="1" opacity="0.5">{grid}</g>
  {art}
  <g class="rangoli-pulse" shape-rendering="crispEdges">{rangoli}</g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{BORDER}"/>
<text x="{x}" y="{L["prompt"][0]}" font-family="{MONO}" font-size="{L["prompt"][1]}" fill="{MUTED}"><tspan fill="{CYAN}">~/</tspan>{esc(login)} <tspan fill="{FAINT}">$</tspan> whoami</text>
<text class="hero-name" x="{x - 3}" y="{L["name"][0]}" font-family="{DISPLAY}" font-size="{L["name"][1]}" font-weight="700" fill="{TEXT}">{esc(name)}</text>
<text x="{x}" y="{L["role"][0]}" font-family="{SANS}" font-size="{L["role"][1]}" fill="{MUTED}">{esc(role)}</text>
<text x="{x}" y="{ty}" font-family="{MONO}" font-size="{tsize}" fill="{VIOLET}">›</text>
{type_svg}
<rect x="{x}" y="{L["rule"]}" width="48" height="3" fill="{CYAN}"/>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">{esc(name)}</title>
<desc id="desc">{esc(name)}, {esc(role)}. {esc(' / '.join(phrases))}. Pixel skyline and rangoli artwork.</desc>
{style_block(body + 'class="m "')}
<style>
{type_css}
@keyframes headlineGlow {{ 0%, 100% {{ fill: {TEXT}; }} 50% {{ fill: #FFD166; }} }}
.hero-name {{ animation: headlineGlow 6s ease-in-out infinite; }}
@keyframes towerPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .55; }} }}
.tower-cap {{ animation: towerPulse 2.4s ease-in-out infinite; }}
@keyframes rangoliPulse {{ 0%, 100% {{ opacity: .78; }} 50% {{ opacity: 1; }} }}
.rangoli-pulse {{ animation: rangoliPulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
@media (prefers-reduced-motion: reduce) {{ .hero-name, .tower-cap, .rangoli-pulse, .typing-cursor {{ animation: none; }} }}
</style>
<defs>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
{body}
</svg>
"""
