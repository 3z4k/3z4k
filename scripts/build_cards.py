#!/usr/bin/env python3
"""Generate repository-owned GitHub cards using the public API and Python standard library."""

from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from landscapes import scene


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'cards'
USER = '3z4k'
PALETTE = ("#ff8d38", "#ffe4ac", "#a8bbc9", "#ddd6fa", "#ef7676", "#88858c")
WHITE = '#faf8f4'
MUTED = '#b5b5bc'
AMBER = '#ffa453'
STAR = 'M0-8 2.3-2.9 7.8-2.3 3.8 1.5 4.8 7 0 4.3-4.8 7-3.8 1.5-7.8-2.3-2.3-2.9Z'
FORK = 'M-5-3V-1Q-5 1 0 1T5-1V-3M0 1V4M-5-7a2 2 0 1 0 .01 0M5-7a2 2 0 1 0 .01 0M0 4a2 2 0 1 0 .01 0'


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


def text(x, y, value, size=14, color=WHITE, weight=400, anchor='start', spacing=0):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(value))}</text>')


def icon(x, y, path, color=AMBER, scale=1):
    return (f'<path transform="translate({x} {y}) scale({scale})" d="{path}" fill="none" '
            f'stroke="{color}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>')


def card(title, description, body, height=206):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="416" height="{height+8}" viewBox="-3 -4 422 {height+8}" role="img">
  <title>{escape(title)}</title><desc>{escape(description)}</desc>
  <defs><clipPath id="frame"><rect width="416" height="{height}" rx="17"/></clipPath></defs>
  <g clip-path="url(#frame)" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif">
    <rect width="416" height="{height}" fill="#0d0e12"/>
    {body}
  </g>
  <rect x=".5" y=".5" width="415" height="{height-1}" rx="16.5" fill="none" stroke="#ffefe1" stroke-opacity=".18"/>
</svg>
'''


def project(repo):
    name = repo['name']
    is_fractal = name == 'FractalDash'
    topic, tagline, tools = (('Minecraft', 'Server subdomain manager', 'JavaScript  /  Cloudflare DNS')
                             if is_fractal else
                             ('Machine learning', 'Language model training', 'Rust  /  CUDA  /  Python'))
    stars, forks = repo['stargazers_count'], repo['forks_count']
    body = scene(is_fractal)
    body += text(23, 34, topic.upper(), 11, AMBER, 650, spacing=1.6)
    body += text(21, 80, name, 37, WHITE, 750, spacing=-1.65)
    body += text(23, 111, tagline, 15, '#efedf0', 500)
    body += text(23, 133, tools, 14, MUTED)
    body += icon(32, 175, STAR) + text(47, 180, stars, 15, WHITE, 600)
    body += icon(101, 174, FORK, MUTED) + text(115, 180, forks, 15, WHITE, 600)
    body += icon(380, 175, 'M-7 7 7-7M-5-7H7V5', WHITE)
    return card(name, f'{tagline}. {tools}. {stars} stars, {forks} forks.', body)


def profile(user, projects, updated):
    stats = [(user['public_repos'], 'Repos'), (user['followers'], 'Followers'),
             (sum(r['stargazers_count'] for r in projects), 'Stars'),
             (sum(r['forks_count'] for r in projects), 'Forks')]
    body = '''<defs><linearGradient id="dawn" x2="0" y2="1">
      <stop stop-color="#ffb34b"/><stop offset="1" stop-color="#fc5423"/></linearGradient></defs>
      <circle cx="32" cy="30" r="10" fill="url(#dawn)"/>
      <path d="m19 38 9-8 3 2 5-6 10 12Z" fill="#0d0e12"/>
      <path d="M20 39 28 31 31 33 36 27 45 39" fill="none" stroke="#fff" stroke-width="1.5"/>'''
    body += text(54, 36, 'GitHub', 18, WHITE, 650, spacing=-.4)
    body += text(392, 35, 'Since ' + user['created_at'][:4], 13, MUTED, anchor='end')
    for x, (count, label) in zip((22, 118, 228, 326), stats):
        body += text(x, 85, count, 32, WHITE, 650, spacing=-1)
        body += text(x+1, 107, label, 14, MUTED)
    body += '<path d="M23 125H393" stroke="#303034"/>'
    body += text(23, 149, '@' + USER, 13, AMBER, 600)
    body += text(392, 149, 'Updated ' + updated, 12, MUTED, anchor='end')
    return card('GitHub', ', '.join(f'{n} {label}' for n, label in stats), body, 168)


def language_card(languages):
    total = sum(languages.values())
    most = languages.most_common(5)
    remainder = total - sum(count for _, count in most)
    if remainder:
        most.append(('Other', remainder))
    body = text(22, 36, 'Languages', 18, WHITE, 650, spacing=-.4)
    body += text(392, 35, 'By code size', 13, MUTED, anchor='end')
    if not total:
        msg = 'No public language data yet.'
        return card('Languages', msg, body + text(22, 98, msg), 168)

    # Keep each arc proportional, including small segments.
    offset = 0
    labels = []
    for index, (name, count) in enumerate(most):
        if name == 'Cuda':
            name = 'CUDA'
        ratio = count / total
        color = PALETTE[index]
        body += (f'<circle cx="76" cy="103" r="41" fill="none" stroke="{color}" stroke-width="10" '
                 f'pathLength="100" stroke-dasharray="{ratio*100:.4f} 100" stroke-dashoffset="{-offset:.4f}" '
                 'transform="rotate(-90 76 103)"/>')
        offset += ratio*100
        x, y = 147 + (index % 2)*133, 76 + (index//2)*30
        body += f'<circle cx="{x}" cy="{y-4}" r="3.5" fill="{color}"/>'
        body += text(x+10, y, name, 13, WHITE, 500)
        body += text(x+113, y, f'{ratio:.1%}', 12, MUTED, anchor='end')
        labels.append(f'{name} {ratio:.1%}')
    body += icon(76, 103, 'M-8-7-15 0-8 7M8-7 15 0 8 7M3-11-3 11', WHITE, 1.15)
    return card('Languages', ', '.join(labels), body, 168)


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
    updated = datetime.now(timezone.utc).strftime("%d %b %Y")
    cards = {'github': profile(user, projects, updated), 'languages': language_card(languages)}
    for repo in projects:
        if repo['name'] in ('T4', 'FractalDash'):
            cards[repo['name'].lower()] = project(repo)
    if not {'t4', 'fractaldash'} <= cards.keys():
        raise RuntimeError('A featured project is missing from the public repository list.')
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in cards.items():
        (OUT / f'{name}.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    main()
