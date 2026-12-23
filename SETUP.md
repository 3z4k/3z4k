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

## Public GitHub stats

Run the generator from the repository root with Python 3.10 or later.
It uses the standard library and the GitHub API. A token is optional for
local runs.

```sh
python3 scripts/build_cards.py
```

The Refresh GitHub cards workflow runs on a daily schedule and supports
manual runs. It commits changes to `assets/github.svg` and
`assets/languages.svg`. If a run fails, the profile keeps the last
snapshot. The first card shows its UTC date.

Language percentages use code bytes from original public projects. Forks
and this profile repository are excluded. Languages beyond the top five
are grouped under Other.
