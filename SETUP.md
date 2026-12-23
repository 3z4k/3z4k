# Kaze Kylan

[README.md](README.md) appears on [@3z4k](https://github.com/3z4k). The two
featured projects link to their public repositories. All artwork and stats
are served from this repository.

## Artwork

The [name banner](assets/kaze-kylan.svg) and [Kathmandu skyline](assets/valley.svg)
adapt [Crown of the Khumbu](https://commons.wikimedia.org/wiki/File:Crown_of_the_Khumbu.jpg)
by Megaurab09. The panorama was cropped, converted to grayscale, tinted and
masked into the lettering and skyline. The photograph and the adaptations
are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The SVGs include the panorama as embedded WebP data. Their colors follow
the viewer’s color scheme. The banner animates the sun, scarf and birds
when the viewer allows motion. The README selects a [still version](assets/kaze-kylan-still.svg)
for reduced motion. It is a copy of the banner without the motion rules and
keyframes. The older ASCII and dot-matrix designs and their generators
remain available in this repository.

The project illustrations come from [landscapes.py](scripts/landscapes.py).
T4 uses a wireframe surface and FractalDash uses isometric blocks. Both
star fields use a fixed seed so a data refresh keeps the artwork consistent.

## Public GitHub stats

Run the generator from the repository root with Python 3.10 or later.
It uses the standard library and the GitHub API. A token is optional for
local runs.

```sh
python3 scripts/build_cards.py
```

The Refresh GitHub cards workflow runs on a daily schedule and supports
manual runs. The generator updates the T4, FractalDash, GitHub and
language cards in `assets/cards/`. Each project card shows the repository’s
star and fork counts. The GitHub card totals stars and forks across
original public projects and shows the UTC snapshot date. A failed run
leaves the last snapshot in place.

Language percentages use code bytes from original public projects. Forks
and this profile repository are excluded. Languages beyond the top five
are grouped under Other.
