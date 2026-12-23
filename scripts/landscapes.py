"""Procedural night skies and mountain illustrations for the project cards."""

from math import exp, sin
from random import Random


def sky(eclipse):
    rng = Random(72 if eclipse else 36)
    stars = []
    for _ in range(116):
        x, y = rng.randrange(416), rng.randrange(194)
        alpha = rng.uniform(.18, .94) * (1 if x > 215 else .19)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{rng.uniform(.25,.95):.2f}" opacity="{alpha:.2f}"/>')
    for x, y, r in [(235, 31, 4), (394, 75, 3), (274, 60, 2), (357, 14, 2)]:
        stars.append(f'<path transform="translate({x} {y}) scale({r})" d="M0-1Q0 0 1 0Q0 0 0 1Q0 0-1 0Q0 0 0-1"/>')
    disc = (
        '<circle cx="328" cy="80" r="47" fill="#171317" stroke="#ffb868" stroke-width="2"/>'
        '<circle cx="328" cy="80" r="46" fill="url(#rim)"/>'
        '<path d="M368 39Q368 55 383 55Q368 55 368 71Q368 55 352 55Q368 55 368 39" fill="white"/>'
        if eclipse else
        '<circle cx="328" cy="80" r="48" fill="url(#sun)"/>'
        '<path d="M281 69H375M280 75H376M280 82H376M281 90H375M284 99H372" stroke="#bd4719" opacity=".46"/>'
    )
    return f'''<defs>
      <radialGradient id="glow">
        <stop stop-color="#ffba60"/><stop offset=".4" stop-color="#ff6524" stop-opacity=".68"/>
        <stop offset=".57" stop-color="#e95611" stop-opacity=".28"/><stop offset="1" stop-color="#db430f" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="sun" x2="0" y2="1">
        <stop stop-color="#fff6c4"/><stop offset=".3" stop-color="#ffac43"/><stop offset=".8" stop-color="#f44510"/>
      </linearGradient>
      <radialGradient id="rim">
        <stop offset=".7" stop-color="#f63" stop-opacity="0"/><stop offset=".94" stop-color="#f63" stop-opacity=".18"/>
        <stop offset="1" stop-color="#f63" stop-opacity=".6"/>
      </radialGradient>
      <linearGradient id="shade">
        <stop offset=".4" stop-color="#0d0e12"/><stop offset=".7" stop-color="#0d0e12" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="base" x2="0" y2="1">
        <stop offset=".58" stop-color="#0d0e12" stop-opacity="0"/><stop offset="1" stop-color="#0d0e12" stop-opacity=".93"/>
      </linearGradient>
    </defs>
    <g fill="#ffedda">{''.join(stars)}</g>
    <circle cx="328" cy="80" r="121" fill="url(#glow)"/>
    <g fill="none" stroke="#ffac6c" stroke-width=".6" opacity=".38">
      <circle cx="328" cy="80" r="62" stroke-dasharray="1 4"/>
      <circle cx="328" cy="80" r="72"/>
      <path d="M206 120Q331 181 448 6" stroke-dasharray="4 4"/>
    </g>{disc}'''


def wireframe():
    # Draw back to front so each row hides the mesh behind its ridge.
    def sample(i, j):
        x = 175 + i * 7 + j * 1.7
        h = 88 * exp(-((x - 326) / 36) ** 2 - ((j - 5) / 6) ** 2)
        shoulder = 32 * exp(-((x - 258) / 30) ** 2 - ((j - 11) / 5) ** 2)
        y = 126 + j * 3.3 - h - shoulder + 10 * sin(x / 21 + j / 4) + 3 * sin(x / 8 - j / 2)
        return f'{x:.1f} {y:.1f}'

    rows = []
    for j in range(28):
        line = [sample(i, j) for i in range(37)]
        grid = ''.join(f'M{p}L{sample(i, j + 1)}' for i, p in enumerate(line))
        rows.append(f'<path d="M{"L".join(line)}V220H170Z" fill="#111015"/>')
        rows.append(f'<path d="{grid}"/>')
    return '''<defs><linearGradient id="grid" gradientUnits="userSpaceOnUse" x2="0" y1="56" y2="202">
      <stop stop-color="#fff9d3"/><stop offset=".29" stop-color="#ffbe64"/><stop offset=".65" stop-color="#f5631e"/>
      <stop offset="1" stop-color="#612f1f"/></linearGradient></defs>
      <g stroke="url(#grid)" stroke-width=".66" fill="none">''' + ''.join(rows) + '</g>'


def blocks():
    rng = Random(82)
    cubes = []
    # Isometric columns on a square grid. The highest blocks catch the sun.
    for depth in range(-10, 13):
        for i in range(-6, 7):
            j = depth - i
            if abs(j) > 6:
                continue
            height = max(1, round(2 + 9 * exp(-.09 * (i*i + j*j)) + rng.uniform(-1.65, 1.65)))
            x, y = 327 + (i-j)*10, 172 + depth*5 - height*10
            top = ('#ffdf9f' if height >= 9 else '#ff9940' if height >= 6 else
                   rng.choice(['#ef6a21', '#b64c22', '#6d3827']))
            left = '#b44718' if height >= 8 else '#54271c' if height >= 5 else '#302020'
            cubes.append(f'<g transform="translate({x} {y})">'
                         f'<path d="M-10 0 0 5V135L-10 130Z" fill="{left}"/>'
                         '<path d="M10 0 0 5V135L10 130Z" fill="#151318"/>'
                         f'<path d="M0 -5 10 0 0 5 -10 0Z" fill="{top}"/></g>')
    return '<g stroke="#150f10" stroke-width=".55">' + ''.join(cubes) + '</g>'


def scene(is_fractal):
    return (sky(is_fractal) + (blocks() if is_fractal else wireframe())
            + '<rect width="416" height="206" fill="url(#shade)"/>'
              '<rect width="416" height="206" fill="url(#base)"/>')
