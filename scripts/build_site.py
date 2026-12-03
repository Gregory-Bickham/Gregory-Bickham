"""Build an allowlisted static Pages site from already-public profile artifacts."""
import json
import re
import shutil
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
STATIC=('index.html','os.css','os.js','navigation.js','flight-core.js','flight.js','vault-core.js','vault.js')
ART=('insignia.svg','profile-calendar.svg','profile-calendar.md','telemetry.svg','telemetry.md','terrain.svg','constellation.svg','signatures.svg','intelligence.md','engineering.svg')
ANIMATED=('craft.svg','profile-calendar.svg','telemetry.svg','terrain.svg','constellation.svg','signatures.svg')

def exact_number(text,label,max_value):
    matches=re.findall(r'^- '+re.escape(label)+r': ([0-9]+)$',text,re.M)
    if len(matches)!=1:
        raise ValueError('Missing or ambiguous metric')
    n=int(matches[0])
    if n>max_value:
        raise ValueError('Metric outside bounds')
    return n

def window(text):
    matches=re.findall(r'(\d{4}-\d{2}-\d{2}) through (\d{4}-\d{2}-\d{2})',text)
    if len(matches)!=1:
        raise ValueError('Missing or ambiguous date window')
    start,end=map(date.fromisoformat,matches[0])
    if (end-start).days!=363:
        raise ValueError('Incorrect date window')
    return start.isoformat(),end.isoformat()

def read_public_report(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size>2_000_000:
        raise ValueError("Invalid public report")
    return path.read_text(encoding="utf-8")

def snapshot(root):
    profile={'state':'unavailable'}
    public={'state':'unavailable'}
    try:
        text=read_public_report(root/'assets/profile-calendar.md')
        if 'Disabled by default. No calendar counts published.' in text:
            profile={'state':'disabled'}
        else:
            start,end=window(text)
            n=exact_number(text,'Contributions',364_000_000)
            active=exact_number(text,'Active days',364)
            peak=exact_number(text,'Peak daily contributions',1_000_000)
            if not (active<=n and peak<=n and n<=active*peak and (n==0)==(active==0)):
                raise ValueError('Inconsistent calendar aggregates')
            profile={'state':'ready','start':start,'end':end,'contributions':n,'active_days':active,'peak':peak}
    except (OSError,UnicodeError,ValueError):
        pass
    try:
        text=read_public_report(root/'assets/telemetry.md')
        start,end=window(text)
        n=exact_number(text,'Authored commits',364_000_000)
        days=exact_number(text,'Active days',364)
        repos=exact_number(text,'Owned public non-fork repositories',1_000_000)
        if days>n:
            raise ValueError('Inconsistent public aggregates')
        public={'state':'ready','start':start,'end':end,'commits':n,'active_days':days,'repos':repos}
    except (OSError,ValueError):
        pass
    return {'version':1,'profile':profile,'public':public}

def repository_snapshot(root):
    # Consume only the explicitly published public-repository report, never
    # enumerate repositories from the build environment or call an API.
    unavailable={'version':1,'state':'unavailable','repositories':[]}
    try:
        path=root/'assets/intelligence.md'
        if not path.is_file() or path.is_symlink() or path.stat().st_size>2_000_000:
            return unavailable
        text=path.read_text(encoding='utf-8')
        count=exact_number(text,'Owned public non-fork repositories',1000)
        headings=text.split('## Public repository constellation\n')
        if len(headings)!=2:
            return unavailable
        records=headings[1].strip().splitlines()
        repos=[]
        seen=set()
        ended=False
        for line in records:
            if not line.strip():
                if repos:
                    ended=True
                continue
            if ended:
                if line.startswith('- '):
                    return unavailable
                continue
            if line.startswith('Primary language counts'):
                ended=True
                continue
            match=re.fullmatch(r'- ([A-Za-z0-9_.-]{1,100}) — ([A-Za-z0-9 +#_.()/-]{1,60})',line)
            if not match:
                return unavailable
            name,language=match.groups()
            key=name.lower()
            if name in ('.','..') or key=='gregory-bickham' or key in seen:
                return unavailable
            seen.add(key)
            repos.append({'name':name,'language':language})
        if len(repos)!=count:
            return unavailable
        return {'version':1,'state':'ready','repositories':repos}
    except (OSError,UnicodeError,ValueError):
        return unavailable

def safe_copy(source,target):
    if not source.is_file() or source.is_symlink() or source.stat().st_size>2_000_000:
        raise ValueError('Invalid static input')
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)

def static_svg(source,target):
    # Keep all geometry and text; remove animation definitions and class-based
    # CSS. Hidden particle overlays must stay hidden in the static version.
    root=ET.parse(source).getroot()
    for parent in root.iter():
        for child in list(parent):
            tag=child.tag.split('}')[-1]
            if tag in {'style','animate','animateTransform','animateMotion','set'} or child.get('class')=='particle':
                parent.remove(child)
    ET.register_namespace('','http://www.w3.org/2000/svg')
    ET.ElementTree(root).write(target,encoding='utf-8',xml_declaration=True)

def build(root,output):
    output=Path(output)
    if output.exists():
        raise ValueError('Output must be a new directory')
    output.mkdir(parents=True)
    for name in STATIC:
        safe_copy(root/'site'/name,output/name)
    for name in ART:
        safe_copy(root/'assets'/name,output/'assets'/name)
    safe_copy(root/'site/craft.svg',output/'assets/craft.svg')
    for name in ANIMATED:
        static_svg(output/'assets'/name,output/'assets'/name.replace('.svg','-static.svg'))
    (output/'snapshot.json').write_text(json.dumps(snapshot(root),sort_keys=True)+'\n',encoding='utf-8')
    (output/'repositories.json').write_text(json.dumps(repository_snapshot(root),sort_keys=True)+'\n',encoding='utf-8')
    (output/'.nojekyll').touch()

if __name__=='__main__':
    import sys
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python3 -m scripts.build_site OUTPUT_DIRECTORY')
    build(ROOT,Path(sys.argv[1]))
