"""Original SVG intelligence panels, from the existing public-only snapshot."""
from collections import Counter
from datetime import timedelta
from html import escape
from math import cos, sin, pi
from pathlib import Path
import xml.etree.ElementTree as ET

def txt(x,y,value,size=16,anchor='start',fill='#b6efda'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="monospace">{escape(str(value))}</text>'

def panel(title, label, height, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title><defs><radialGradient id="bg"><stop stop-color="#14392f"/><stop offset="1" stop-color="#050d13"/></radialGradient><linearGradient id="tower" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#9fffd1"/><stop offset="1" stop-color="#1d5e53"/></linearGradient><style>@media(prefers-reduced-motion:no-preference){{.scanner{{animation:scan 4s ease-in-out 3}}.beacon{{animation:beacon 3s ease-in-out 3}}.language-bar{{transform-box:fill-box;transform-origin:left;animation:decode 1.8s ease-out 1}}}}@keyframes decode{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}@keyframes scan{{50%{{transform:translateY(18px);opacity:.35}}}}@keyframes beacon{{50%{{opacity:.3}}}}</style></defs>
<rect width="1000" height="{height}" rx="16" fill="url(#bg)"/><path d="M20 55V20H55M945 20H980V55M20 {height-55}V{height-20}H55M945 {height-20}H980V{height-55}" stroke="#4ab39a" fill="none"/>
{txt(35,42,label,20,fill='#8dffce')}{content}</svg>'''

def city(today, counts):
    start=today-timedelta(days=363)
    tiles=[]
    for i in range(364):
        week, day=divmod(i,7)
        x=65+week*15+day*12
        y=238+day*12-week*1.05
        date=start+timedelta(days=i)
        n=counts[date]
        h=min(n,40)*2.0
        # Every tile stays on the terrain. Only genuine activity raises a tower.
        d=f'M{x:.1f} {y:.1f}l12 -1 10 7 -12 1Z'
        art=f'<path d="{d}" fill="#14372f" stroke="#32715f" stroke-width=".65"/>'
        if n:
            top=y-h
            art+=f'<path d="M{x:.1f} {top:.1f}l12 -1v{h:.1f}l-12 1Z" fill="url(#tower)"/><path d="M{x+12:.1f} {top-1:.1f}l10 7v{h:.1f}l-10 -7Z" fill="#24695d"/><path d="M{x:.1f} {top:.1f}l12 -1 10 7 -12 1Z" fill="#b1ffdf"/>'
        tiles.append((y,f'<g class="terrain-cell"><title>{date}: {n} public authored commits</title>{art}</g>'))
    scene=''.join(v for _,v in sorted(tiles))
    msg='NO RECENT PUBLIC ACTIVITY // TERRAIN AT BASELINE' if not sum(counts.values()) else 'TOWER HEIGHT: COMMITS PER DAY // VISUAL CAP 40'
    return panel('Isometric public authored commit terrain','01 / DEVELOPMENT TERRAIN SCAN',390,
        txt(35,77,f'{sum(counts.values())} AUTHORED COMMITS  /  {sum(n>0 for n in counts.values())} ACTIVE DAYS',18)
        +'<g opacity=".45" stroke="#408f78" fill="none"><ellipse cx="500" cy="209" rx="440" ry="109"/><ellipse cx="500" cy="209" rx="420" ry="92" stroke-dasharray="4 10"/></g>'
        +scene+'<g class="scanner" opacity=".7"><path d="M77 165L920 112" stroke="#9affcf" stroke-width="1.5" stroke-dasharray="7 9"/><circle cx="920" cy="112" r="5" fill="#9affcf"/></g>'
        +txt(35,344,msg,15)+txt(35,369,f'{start} — {today} UTC',13))

def constellation(repos):
    names=sorted((r['name'] for r in repos),key=str.casefold)
    visible=names[:20]
    # Nodes arranged on two orbits, with a numbered legend rather than overlapping names.
    nodes=[]
    for i,name in enumerate(visible):
        ring=i%2
        index=i//2
        slots=(len(visible)+1-ring)//2
        angle=-pi/2+2*pi*index/max(slots,1)+ring*.22
        rx,ry=(175,100) if ring==0 else (112,63)
        x=240+rx*cos(angle); y=185+ry*sin(angle)
        nodes.append((x,y,name))
    art='<g fill="none" stroke="#347c68"><ellipse cx="240" cy="185" rx="175" ry="100"/><ellipse cx="240" cy="185" rx="112" ry="63" stroke-dasharray="3 7"/></g>'
    for i,(x,y,name) in enumerate(nodes):
        art+=f'<path d="M240 185L{x:.1f} {y:.1f}" stroke="#285449" stroke-dasharray="4 5"/><g class="repo-node"><title>{escape(name)}</title><circle class="beacon" cx="{x:.1f}" cy="{y:.1f}" r="11" fill="#53ffb2" opacity=".25"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#beffdf"/></g>'+txt(round(x),round(y-14),f'{i+1:02}',13,'middle')
    art+='<circle cx="240" cy="185" r="16" fill="#102921" stroke="#8fffc6"/>'+txt(240,190,'FC',13,'middle')
    for i,name in enumerate(visible):
        col=i//10; row=i%10
        art+=txt(450+col*260,94+row*25,f'{i+1:02}  {name[:22]}'+('…' if len(name)>22 else ''),13)
    if not visible:
        art+=txt(450,110,'NO PUBLIC REPOSITORIES DETECTED',15)
    return panel('Constellation of owned public repositories','02 / REPOSITORY CONSTELLATION',385,
        art+txt(35,335,f'{len(names)} PUBLIC NON-FORK REPOSITORIES  /  {len(visible)} DISPLAYED',15)
        +txt(35,360,'ORBITAL POSITIONS ARE ARTISTIC, NOT MEASURED DISTANCES',13))

def signatures(repos):
    langs=Counter(r.get('language') or 'Unspecified' for r in repos)
    entries=sorted(langs.items(),key=lambda p:(-p[1],p[0].casefold()))
    if len(entries)>8:
        entries=entries[:7]+[('Other',sum(n for _,n in entries[7:]))]
    art=''
    for i,(name,n) in enumerate(entries):
        y=88+i*31
        width=420*n/max(len(repos),1)
        art+=txt(35,y+15,name[:26],16)+f'<rect x="365" y="{y}" width="420" height="20" rx="4" fill="#19372f"/><rect class="language-bar" x="365" y="{y}" width="{width:.2f}" height="20" rx="4" fill="#69dfae"><title>{escape(name)}: {n} repositories</title></rect>'+txt(815,y+15,f'{n} / {len(repos)}',15)
    if not entries:
        art=txt(35,110,'NO PUBLIC TECHNOLOGY SIGNATURES DETECTED',15)
    height=max(205,150+len(entries)*31)
    return panel('Primary repository language distribution','03 / TECHNOLOGY SIGNATURE SCANNER',height,
        art+txt(35,height-30,'PRIMARY LANGUAGE PER REPOSITORY // NOT CODE-BYTE PERCENTAGES',13))

def write_dashboard(root,today,counts,repos):
    # Called only after the public-only collector has finished successfully.
    outputs={'terrain.svg':city(today,counts),'constellation.svg':constellation(repos),'signatures.svg':signatures(repos)}
    for value in outputs.values():
        ET.fromstring(value)
    for name,value in outputs.items():
        (root/'assets'/name).write_text(value,encoding='utf-8')
    lines=['# Extraterrestrial intelligence — public signals','',f'UTC snapshot: {today}.','',
           f'- Authored commits: {sum(counts.values())}',f'- Active days: {sum(n>0 for n in counts.values())}',f'- Owned public non-fork repositories: {len(repos)}','',
           '## Public repository constellation','']
    for r in sorted(repos,key=lambda r:r['name'].casefold()):
        # Names from GitHub are limited to safe repository characters; language is plain text.
        lines.append(f"- {r['name']} — {r.get('language') or 'Unspecified'}")
    lines+=['','Primary language counts are per repository, not code bytes. Terrain uses the existing public authored-commit window. No private activity is collected.','']
    (root/'assets'/'intelligence.md').write_text('\n'.join(lines),encoding='utf-8')
