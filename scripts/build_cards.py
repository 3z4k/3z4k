#!/usr/bin/env python3
"""Generate repository-owned GitHub cards using the public API and Python standard library."""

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
PALETTE = ('#ed843e', '#e4af64', '#87a4b4', '#a29abb', '#97ab83', '#8a8988')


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


def text(x, y, value, size=14, color='var(--fg)', weight='400', anchor=None):
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ''
    weight_attr = f' font-weight="{weight}"' if weight != '400' else ''
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}"'
        f'{weight_attr}{anchor_attr}>{escape(str(value))}</text>'
    )


def card(title, description, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="408" height="166" viewBox="0 0 408 166" role="img">'
        f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
        '<style>'
        ':root{--fg:#202023;--muted:#56585f;--bg:#fafaf9;--line:#dededc}'
        '@media(prefers-color-scheme:dark){'
        ':root{--fg:#faf8f4;--muted:#b9bcc4;--bg:#15191f;--line:#30363d}}'
        '</style>'
        '<rect x=".5" y=".5" width="407" height="165" rx="12" fill="var(--bg)" stroke="var(--line)"/>'
        '<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif">'
        '<path d="M20 27a7 7 0 0 1 14 0Z" fill="#f3883d"/>'
        '<path d="M19 29h16" stroke="var(--fg)" stroke-width="1.5"/>'
        + text(44, 30, title, 14, weight='600')
        + body
        + '</g></svg>\n'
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
    projects = [repo for repo in original if repo['name'].lower() != USER]
    for repo in projects:
        languages.update(api(f"repos/{USER}/{repo['name']}/languages"))
    updated = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    stats = [
        (user['public_repos'], 'public repos'),
        (user['followers'], 'followers'),
        (sum(r['forks_count'] for r in original), 'project forks'),
    ]

    muted = 'var(--muted)'
    body = text(388, 29, 'Since ' + user['created_at'][:4], 12, muted, anchor='end')
    for x, (value, label) in zip((20, 157, 288), stats):
        body += text(x, 80, value, 32, weight='700')
        body += text(x, 102, label, 13, muted)
    body += '<path d="M20 123H388" stroke="var(--line)"/>'
    body += text(20, 148, 'Updated ' + updated, 12, muted)

    OUT.mkdir(exist_ok=True)
    (OUT / 'github.svg').write_text(card(
        'GitHub', ', '.join(f'{v} {label}' for v, label in stats), body
    ))

    body = text(388, 29, 'By code size', 12, muted, anchor='end')
    total = sum(languages.values())
    if total:
        most = languages.most_common(5)
        remainder = total - sum(count for _, count in most)
        if remainder:
            most.append(('Other', remainder))
        x = 20.0
        labels = []
        for index, (name, count) in enumerate(most):
            fraction = count / total
            width = 368 * fraction
            color = PALETTE[index]
            body += f'<rect x="{x:.2f}" y="48" width="{width:.2f}" height="7" fill="{color}"/>'
            x += width
            px, py = 20 + (index % 2) * 194, 84 + (index // 2) * 30
            body += f'<circle cx="{px + 4}" cy="{py - 4}" r="4" fill="{color}"/>'
            body += text(px + 16, py, name, 13)
            body += text(px + 174, py, f'{fraction:.1%}', 13, muted, anchor='end')
            labels.append(f'{name} {fraction:.1%}')
        description = ', '.join(labels)
    else:
        description = 'No public language data yet.'
        body += text(20, 94, description, 14, muted)
    (OUT / 'languages.svg').write_text(card('Project languages', description, body))
    print('Updated public GitHub profile and language cards.')


if __name__ == '__main__':
    main()
