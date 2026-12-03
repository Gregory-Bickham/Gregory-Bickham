"""Public-only telemetry. API reads are deliberately unauthenticated."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

OWNER = 'Gregory-Bickham'
ROOT = Path(__file__).resolve().parents[1]

def api(path, params):
    for page in range(1, 11):
        query = urllib.parse.urlencode(dict(params, per_page=100, page=page))
        req = urllib.request.Request('https://api.github.com' + path + '?' + query,
            headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'first-contact-public-telemetry'})
        with urllib.request.urlopen(req, timeout=20) as response:
            rows = json.load(response)
        if not isinstance(rows, list):
            raise ValueError('Unexpected API response')
        yield from rows
        if len(rows) < 100:
            return
    raise RuntimeError('Pagination bound reached; refusing partial statistics')

def collect_snapshot(today):
    start = today - timedelta(days=363)
    repos = [r for r in api('/users/' + OWNER + '/repos', {'type':'owner'})
             if r.get('private') is False and r.get('visibility') == 'public'
             and r.get('fork') is False and r['owner']['login'].lower() == OWNER.lower()
             and r['name'].lower() != OWNER.lower()]
    counts, seen = Counter(), set()
    for repo in repos:
        if not repo['size']:
            continue
        name = urllib.parse.quote(repo['name'], safe='')
        for item in api('/repos/' + OWNER + '/' + name + '/commits', {'author':OWNER,'since':start.isoformat()+'T00:00:00Z','sha':repo['default_branch']}):
            if not item.get('author') or item['author']['login'].lower() != OWNER.lower():
                continue
            day = datetime.fromisoformat(item['commit']['author']['date'].replace('Z','+00:00')).astimezone(timezone.utc).date()
            if start <= day <= today and item['sha'] not in seen:
                counts[day] += 1
                seen.add(item['sha'])
    return counts, repos

def collect(today):
    counts, repos = collect_snapshot(today)
    return counts, len(repos)

def render(today, counts, repos):
    start = today - timedelta(days=363)
    active = sum(n > 0 for n in counts.values())
    colors = ['#152923','#24553c','#308759','#56bf83','#a1ffca']
    cells, particles = [], []
    for i in range(364):
        day = start + timedelta(days=i)
        n = counts[day]
        x, y = 28+i//7*18.2, 112+i%7*15
        cells.append(f'<rect x="{x:.1f}" y="{y}" width="14" height="11" rx="2" fill="{colors[min(n,4)]}"><title>{day}: {n} authored commits</title></rect>')
        if n:
            delay = (i//7)*.46
            particles.append(f'<rect class="particle" x="{x:.1f}" y="{y}" width="10" height="8" rx="2" fill="#b4ffdb" style="animation-delay:{delay:.2f}s;--rise:{95-y}px"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="270" viewBox="0 0 1000 270" role="img" aria-labelledby="t"><title id="t">Public authored commits: {sum(counts.values())}; active days: {active}; public repositories: {repos}; {start} to {today}</title>
<defs><linearGradient id="b" x2="0" y2="1"><stop stop-color="#8dffbf" stop-opacity=".7"/><stop offset="1" stop-color="#8dffbf" stop-opacity="0"/></linearGradient><style>.particle{{opacity:0}}@media(prefers-reduced-motion:no-preference){{.ship{{animation:sweep 24s linear 1}}.beam{{animation:pulse 4s ease-in-out 6}}.particle{{animation:lift 1.2s ease-out 1}}}}@keyframes sweep{{0%{{transform:translateX(0)}}100%{{transform:translateX(910px)}}}}@keyframes pulse{{50%{{opacity:.35}}}}@keyframes lift{{0%{{opacity:0}}20%{{opacity:1}}100%{{transform:translateY(var(--rise));opacity:0}}}}</style></defs><rect width="1000" height="270" rx="12" fill="#071014"/>
<g fill="#a6e8ce" font-family="monospace"><text x="28" y="30" font-size="15">OPERATION: CONTRIBUTION ABDUCTION // PUBLIC SIGNALS ONLY</text><text x="28" y="58" font-size="15">{sum(counts.values())} AUTHORED COMMITS</text><text x="380" y="58" font-size="15">{active} ACTIVE DAYS</text><text x="735" y="58" font-size="15">{repos} PUBLIC REPOS</text></g>{''.join(cells)}{''.join(particles)}
<g class="ship"><path class="beam" d="M30 99L3 218H73L46 99Z" fill="url(#b)"/><ellipse cx="38" cy="86" rx="15" ry="11" fill="#539b84" stroke="#b5ffe0"/><path d="M12 93Q38 82 64 93" fill="none" stroke="#90ffe1"/><ellipse cx="38" cy="95" rx="29" ry="8" fill="#b6e0d3"/><ellipse cx="38" cy="100" rx="12" ry="3" fill="#a1ffca"/><g fill="#b6ffdf"><circle cx="20" cy="95" r="1.8"/><circle cx="29" cy="96" r="1.8"/><circle cx="47" cy="96" r="1.8"/><circle cx="56" cy="95" r="1.8"/></g></g><g fill="#a6e8ce" font-family="monospace" font-size="13"><text x="28" y="241">{start} — {today} UTC // OWNED PUBLIC DEFAULT BRANCHES</text><text x="28" y="259">NOT THE OFFICIAL GITHUB CONTRIBUTION CALENDAR</text></g></svg>'''

def main():
    today = datetime.now(timezone.utc).date()
    if __package__:
        from scripts.dashboard import write_dashboard
    else:
        from dashboard import write_dashboard
    counts, repo_records = collect_snapshot(today)
    repos = len(repo_records)
    svg = render(today, counts, repos)
    ET.fromstring(svg)
    summary = f'# Public activity telemetry\n\nUTC period: {today-timedelta(days=363)} through {today}.\n\n- Authored commits: {sum(counts.values())}\n- Active days: {sum(n > 0 for n in counts.values())}\n- Owned public non-fork repositories: {repos}\n\nDefault branches only; profile repository excluded. Not the official GitHub contribution calendar.\n'
    write_dashboard(ROOT, today, counts, repo_records)
    (ROOT/'assets/telemetry.svg').write_text(svg, encoding='utf-8')
    (ROOT/'assets/telemetry.md').write_text(summary, encoding='utf-8')

if __name__ == '__main__':
    main()
