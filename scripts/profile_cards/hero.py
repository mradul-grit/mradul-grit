"""Hero banner: name, role, typing line, and the Blender-rendered contribution skyline.

The workflow renders the skyline (scripts/render3d/skyline.py) and calls
`build --hero` to embed it here as a data URI: an SVG loaded through <img>
cannot fetch other files. Without a skyline the hero still renders, just
without the 3D image.

The typing effect is pure CSS inside the SVG (clip-path width animated with
steps()), so it works through GitHub's image proxy without any JavaScript.
"""

from __future__ import annotations

import base64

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

PHASE = 5.0  # seconds each phrase stays on screen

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
    char_w = size * 0.61  # monospace advance; padded below so wider fallbacks still fit
    total = PHASE * len(phrases)
    css, groups = [], []
    for i, phrase in enumerate(phrases):
        width = int(len(phrase) * char_w) + 16
        start = i * PHASE / total * 100
        typed = (i * PHASE + 1.6) / total * 100
        hold = (i * PHASE + PHASE - 0.6) / total * 100
        end = (i + 1) * PHASE / total * 100
        if i == 0:
            caret_start = "0% { transform: translateX(0); opacity: 1; } "
        else:  # hidden until its phrase starts, so only one caret is ever visible
            caret_start = (f"0%, {start - 0.01:.2f}% {{ transform: translateX(0); opacity: 0; }} "
                           f"{start:.2f}% {{ transform: translateX(0); opacity: 1; }} ")
        steps = max(len(phrase), 1)
        css.append(
            f"@keyframes type{i} {{ 0%, {start:.2f}% {{ width: 0; }} {typed:.2f}% {{ width: {width}px; }} "
            f"{hold:.2f}% {{ width: {width}px; }} {end:.2f}%, 100% {{ width: 0; }} }}\n"
            f"@keyframes caret{i} {{ {caret_start}"
            f"{typed:.2f}% {{ transform: translateX({width - 12}px); }} {hold:.2f}% {{ transform: translateX({width - 12}px); opacity: 1; }} "
            f"{end:.2f}% {{ transform: translateX(0); opacity: 0; }} 100% {{ opacity: 0; }} }}\n"
            f"#clip{i} rect {{ animation: type{i} {total}s steps({steps}, end) infinite; }}\n"
            f"#caret{i} {{ animation: caret{i} {total}s steps({steps}, end) infinite, blink 1s step-end infinite; }}\n"
        )
        groups.append(
            f'<clipPath id="clip{i}"><rect x="{x}" y="{y - size}" width="0" height="{size + 10}"/></clipPath>'
            f'<text x="{x}" y="{y}" clip-path="url(#clip{i})" font-family="{MONO}" font-size="{size}" fill="{TEXT}">{esc(phrase)}</text>'
            f'<g id="caret{i}"><rect x="{x + 2}" y="{y - size + 3}" width="{max(6, size // 2 - 1)}" height="{size}" fill="{CYAN}" opacity="0.85"/></g>'
        )
    css.append("@keyframes blink { 50% { fill-opacity: 0; } }\n")
    # Static fallback: with reduced motion only the first phrase is shown, fully typed.
    first = int(len(phrases[0]) * char_w) + 16
    css.append(
        "@media (prefers-reduced-motion: reduce) { "
        + " ".join(f"#clip{i} rect, #caret{i} {{ animation: none; }}" for i in range(len(phrases)))
        + f" #clip0 rect {{ width: {first}px; }}"
        + " ".join(f" #caret{i} {{ opacity: 0; }}" for i in range(len(phrases)))
        + " }\n"
    )
    return "".join(css), "".join(groups)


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
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="5" fill="{color}"/>')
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
    if skyline:
        sx, sy, sw = L["sky"]
        sh = sw * 640 / 1400
        data = base64.b64encode(skyline).decode()
        art = f'<image x="{sx}" y="{sy}" width="{sw}" height="{sh:.0f}" href="data:image/webp;base64,{data}" mask="url(#skymask)"/>'
    rangoli = _pixel_rangoli(layout)
    cap = ""
    if skyline and caption:
        cx, cy, anchor, csize = L["caption"]
        cap = f'<text x="{cx}" y="{cy}" text-anchor="{anchor}" font-family="{SANS}" font-size="{csize}" fill="{FAINT}">{esc(caption)}</text>'
    # Wide: the text column sits left, so the image fades in from the left.
    # Compact: the image sits under the text, so it fades in from the top.
    fade = ('x1="0" y1="0" x2="1" y2="0"><stop offset="0.5" stop-color="#000"/><stop offset="0.7" stop-color="#fff"/>'
            if layout == "wide" else
            'x1="0" y1="0" x2="0" y2="1"><stop offset="0.36" stop-color="#000"/><stop offset="0.56" stop-color="#fff"/>')
    body = f"""<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g stroke="{GRID}" stroke-width="1" opacity="0.5">{grid}</g>
  {art}
  <g class="rangoli-pulse" shape-rendering="crispEdges">{rangoli}</g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{BORDER}"/>
<text x="{x}" y="{L["prompt"][0]}" font-family="{MONO}" font-size="{L["prompt"][1]}" fill="{MUTED}"><tspan fill="{CYAN}">~/</tspan>{esc(login)} <tspan fill="{FAINT}">$</tspan> whoami</text>
<text x="{x - 3}" y="{L["name"][0]}" font-family="{DISPLAY}" font-size="{L["name"][1]}" font-weight="700" fill="{TEXT}">{esc(name)}</text>
<text x="{x}" y="{L["role"][0]}" font-family="{SANS}" font-size="{L["role"][1]}" fill="{MUTED}">{esc(role)}</text>
<text x="{x}" y="{ty}" font-family="{MONO}" font-size="{tsize}" fill="{VIOLET}">›</text>
{type_svg}
<rect x="{x}" y="{L["rule"]}" width="48" height="3" fill="{CYAN}"/>
{cap}"""
    sky_desc = f" {caption}" if skyline and caption else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">{esc(name)}</title>
<desc id="desc">{esc(name)}, {esc(role)}. {esc(' / '.join(phrases))}.{esc(sky_desc)}</desc>
{style_block(body + 'class="m "')}
<style>
{type_css}
@keyframes rangoliPulse {{ 0%, 100% {{ opacity: .78; }} 50% {{ opacity: 1; }} }}
.rangoli-pulse {{ animation: rangoliPulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
@media (prefers-reduced-motion: reduce) {{ .rangoli-pulse {{ animation: none; }} }}
</style>
<defs>
  <linearGradient id="skyfade" {fade}</linearGradient>
  <mask id="skymask"><rect width="{W}" height="{H}" fill="url(#skyfade)"/></mask>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
{body}
</svg>
"""
