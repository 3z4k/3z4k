#!/usr/bin/env python3
"""Generate repository-owned GitHub cards in the Tertil dot-matrix aesthetic. No dependencies."""

from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets'
USER = '3z4k'
COLORS = {
    'TypeScript': '#4ade80',
    'JavaScript': '#4ade80',
    'Python': '#a1a1aa',
    'Go': '#34d399',
    'Rust': '#e4e4e7',
    'EJS': '#4ade80',
    'HTML': '#d4d4d8',
    'CSS': '#86efac',
    'Java': '#bbf7d0',
    'C++': '#a7f3d0',
    'Shell': '#71717a',
}
FALLBACK_PALETTE = ('#4ade80', '#e4e4e7', '#86efac', '#a1a1aa', '#34d399')


def api(path):
    headers = {
        'Accept': 'application/vnd.github+json',
        'User-Agent': '3z4k-profile',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    token = os.getenv('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    with urlopen(Request('https://api.github.com/' + path, headers=headers), timeout=30) as response:
        return json.load(response)


def text(x, y, value, size=14, color='#f4f4f5', weight='400', anchor=None):
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ''
    weight_attr = f' font-weight="{weight}"' if weight != '400' else ''
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}"'
        f'{weight_attr}{anchor_attr}>{escape(str(value))}</text>'
    )


def card(title, description, body, card_id):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="540" height="196" viewBox="0 0 540 196" role="img">'
        f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
        '<defs>'
        f'<pattern id="dots-{card_id}" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<circle cx="6" cy="6" r="1.05" fill="#ffffff" fill-opacity="0.065"/>'
        '</pattern>'
        f'<linearGradient id="spec-{card_id}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#ffffff" stop-opacity="0.34"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient>'
        f'<clipPath id="clip-{card_id}"><rect x="1" y="1" width="538" height="194" rx="16"/></clipPath>'
        '</defs>'
        '<rect x="1" y="1" width="538" height="194" rx="16" fill="#050505"/>'
        f'<rect x="1" y="1" width="538" height="194" rx="16" fill="url(#dots-{card_id})" clip-path="url(#clip-{card_id})"/>'
        '<rect x="1" y="1" width="538" height="194" rx="16" fill="none" stroke="#ffffff" stroke-opacity="0.12"/>'
        f'<rect x="54" y="1" width="432" height="1" fill="url(#spec-{card_id})"/>'
        '<g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">'
        + body
        + '</g></svg>'
    )


def header(label):
    return (
        '<circle cx="30" cy="30" r="6" fill="#4ade80" fill-opacity="0.18"/>'
        '<circle cx="30" cy="30" r="3" fill="#4ade80"/>'
        + text(44, 34, label, 13, '#a1a1aa')
    )


def main():
    user = api('users/' + USER)
    repos = []
    page = 1
    while True:
        batch = api(f'users/{USER}/repos?per_page=100&type=owner&page={page}')
        repos.extend(r for r in batch if not r['private'])
        if len(batch) < 100:
            break
        page += 1
    original = [r for r in repos if not r['fork']]
    languages = Counter()
    for repo in original:
        # The profile's own artwork generator should not dominate the project mix.
        if repo['name'].lower() != USER:
            languages.update(api(f"repos/{USER}/{repo['name']}/languages"))
    updated = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    stats = [
        (user['public_repos'], 'public repos'),
        (user['followers'], 'followers'),
        (sum(r['forks_count'] for r in original), 'project forks'),
    ]

    # Card 1: GitHub stats
    body = header('github / ' + USER)
    for idx, (x, (value, label)) in enumerate(zip((28, 206, 384), stats)):
        val_color = '#4ade80' if idx == 0 else '#f4f4f5'
        body += text(x, 102, value, 38, val_color, weight='700')
        body += text(x, 126, label, 12, '#71717a')
    body += '<line x1="28" y1="152" x2="512" y2="152" stroke="#ffffff" stroke-opacity="0.07"/>'
    body += text(28, 174, 'here since ' + user['created_at'][:4], 11, '#71717a')
    body += text(512, 174, 'updated ' + updated, 11, '#52525b', anchor='end')

    OUT.mkdir(exist_ok=True)
    (OUT / 'github.svg').write_text(
        card(
            'GitHub profile stats',
            ', '.join(f'{v} {label}' for v, label in stats),
            body,
            'gh',
        )
    )

    # Card 2: Languages
    body = header('languages / public')
    most = languages.most_common(5)
    total = sum(languages.values())
    if total:
        # Track background
        body += '<rect x="28" y="62" width="484" height="8" rx="4" fill="#ffffff" fill-opacity="0.06"/>'
        # Clipped segmented bar
        bar_x = 28.0
        segments = ''
        for idx, (name, count) in enumerate(most):
            width = 484.0 * count / total
            color = FALLBACK_PALETTE[idx % len(FALLBACK_PALETTE)]
            segments += f'<rect x="{bar_x:.2f}" y="62" width="{max(0.0, width - 2):.2f}" height="8" rx="3" fill="{color}"/>'
            bar_x += width
        body += segments

        y = 96
        for index, (name, count) in enumerate(most):
            col = index % 2
            row = index // 2
            px, py = 28 + col * 244, y + row * 21
            color = FALLBACK_PALETTE[index % len(FALLBACK_PALETTE)]
            body += f'<circle cx="{px + 4}" cy="{py - 4}" r="3.5" fill="{color}"/>'
            body += text(px + 16, py, name, 12, '#e4e4e7')
            body += text(px + 216, py, f'{count / total:.1%}', 12, '#71717a', anchor='end')
    else:
        body += text(28, 104, 'new code on the horizon.', 14, '#a1a1aa')

    body += '<line x1="28" y1="154" x2="512" y2="154" stroke="#ffffff" stroke-opacity="0.07"/>'
    body += text(28, 174, 'by code size / original repos', 11, '#71717a')
    body += text(512, 174, f'{len(original)} repos', 11, '#52525b', anchor='end')

    (OUT / 'languages.svg').write_text(
        card(
            'Public project languages',
            ', '.join(f'{name} {count / total:.1%}' for name, count in most),
            body,
            'lang',
        )
    )
    print('Updated public GitHub profile and language cards.')


if __name__ == '__main__':
    main()
