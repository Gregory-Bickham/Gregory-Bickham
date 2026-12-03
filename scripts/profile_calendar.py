"""Opt-in aggregate contribution calendar using GitHub's documented GraphQL API.

The production source uses the ephemeral read-only profile repository installation
token; no personal token, private repository access, raw response storage, or
third-party telemetry services. Retired HTML parsing is diagnostic-only.
"""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
import os
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from scripts.dashboard import panel, txt

OWNER = 'Gregory-Bickham'
ROOT = Path(__file__).resolve().parents[1]
DAYS = 364
MAX_BYTES = 2_000_000
OPT_IN = 'FIRST_CONTACT_PUBLIC_CALENDAR'
COUNT_VALUE = r'(?:No|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)'
COUNT_LABEL = re.compile(r'\b('+COUNT_VALUE+r')\s+(?:(?:public|visible|recorded|total)\s+)?contributions?\b', re.I)
REVERSE_LABEL = re.compile(r'\bcontributions?\s*[:=]\s*('+COUNT_VALUE+r')\b', re.I)

class CalendarError(ValueError):
    pass

def tooltip_shape(value):
    # Fixed vocabulary and redacted tokens only; no raw counts, dates,
    # identifiers, response fragments, or arbitrary words in diagnostics.
    tokens=re.findall(r'[0-9][0-9,]*|[A-Za-z]+|[^\w\s]',value[:512])
    safe={'contribution','contributions','on','at','in','for','count','total','public','visible','recorded','private','restricted','anonymous','anonymized','github','activity','matching','qualifying','eligible','calendar','profile','coding','code','counted','known','shared','unrestricted','available','displayed','hidden'}
    return ' '.join(t.lower() if t.lower() in safe else
                    '[value]' if t[0].isdigit() or t.lower()=='no' else
                    t if t in (':','(',')','.',',','-',';') else '[redacted]'
                    for t in tokens[:20]) or '[empty]'

class TooltipFormatError(CalendarError):
    def __init__(self, shape):
        super().__init__('Unrecognized daily tooltip count')
        self.shape=shape

def label_count(label):
    label=' '.join(label.split())
    matches=COUNT_LABEL.findall(label)+REVERSE_LABEL.findall(label)
    if not matches:
        return None
    counts={0 if v.lower()=='no' else int(v.replace(',','')) for v in matches}
    if any(not 0 <= n <= 1_000_000 for n in counts):
        raise CalendarError('Contribution count outside accepted bounds')
    if len(counts)!=1:
        raise CalendarError('Conflicting explicit daily count')
    return counts.pop()

def tooltip_count(label):
    # A tooltip linked to a dated cell may consist solely of the exact count.
    label=' '.join(label.split())
    if re.fullmatch(COUNT_VALUE,label,re.I):
        return label_count(label+' contributions')
    return label_count(label)

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = {}
        self.ids = set()
        self.tips = {}
        self.tip = None
        self.tip_text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('td','div','rect') and 'ContributionCalendar-day' in (a.get('class') or '').split():
            # Legend swatches and layout padding may share the day-cell class.
            # An undated element is never a contribution record. Completeness
            # validation below rejects any missing date in the requested window.
            if not a.get('data-date'):
                return
            try:
                day = date.fromisoformat(a['data-date'])
            except ValueError:
                raise CalendarError('Invalid calendar date') from None
            key = a.get('id')
            if day in self.cells or (key is not None and key in self.ids):
                raise CalendarError('Duplicate calendar cell')
            if a.get('data-level') not in ('0','1','2','3','4'):
                raise CalendarError('Invalid calendar intensity')
            labels = [a[k] for k in ('data-label','aria-label','title','data-tooltip-text') if a.get(k)]
            # Older calendar markup can expose the exact count directly.
            if 'data-count' in a:
                raw=a['data-count']
                if not raw or not re.fullmatch(r'[0-9]{1,7}',raw):
                    raise CalendarError('Invalid explicit count attribute')
                labels.append(raw+' contributions')
            self.cells[day] = (key, int(a['data-level']), labels)
            if key is not None:
                self.ids.add(key)
        elif tag == 'tool-tip' and a.get('for'):
            if self.tip is not None:
                raise CalendarError('Nested calendar tooltip')
            self.tip = a['for']
            self.tip_text = []

    def handle_data(self, data):
        if self.tip is not None:
            self.tip_text.append(data)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.tip is not None:
            if self.tip in self.tips:
                raise CalendarError('Duplicate tooltip identity')
            self.tips[self.tip] = ' '.join(self.tip_text)
            self.tip = None
            self.tip_text = []

def parse_range(html, start, end):
    parser = CalendarParser()
    parser.feed(html)
    parser.close()
    if parser.tip is not None:
        raise CalendarError('Incomplete tooltip')
    result = {}
    for offset in range((end-start).days+1):
        day = start + timedelta(days=offset)
        if day not in parser.cells:
            raise CalendarError('Incomplete public calendar')
        key, level, labels = parser.cells[day]
        candidates = [label_count(v) for v in labels]
        if key is not None and key in parser.tips:
            candidates.append(tooltip_count(parser.tips[key]))
        values = {v for v in candidates if v is not None}
        if not values:
            if key is not None and key in parser.tips:
                raise TooltipFormatError(tooltip_shape(parser.tips[key]))
            if labels:
                raise CalendarError('Unrecognized daily count label')
            raise CalendarError('Missing explicit daily count')
        if len(values) != 1:
            raise CalendarError('Conflicting explicit daily count')
        count = values.pop()
        if (count == 0) != (level == 0):
            raise CalendarError('Count and intensity disagree')
        result[day] = count
    return result

def parse_calendar(html, end):
    return parse_range(html,end-timedelta(days=DAYS-1),end)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise CalendarError('Unexpected calendar redirect')

def fetch_html(start=None, end=None):
    url = 'https://github.com/users/' + OWNER + '/contributions'
    if start is not None:
        url += '?' + urllib.parse.urlencode({'from':start.isoformat(),'to':end.isoformat()})
    request = urllib.request.Request(url, headers={
        'User-Agent':'FirstContactPublicCalendar/1.0',
        'Accept':'text/html',
        'Accept-Language':'en-US,en;q=0.9',
        'Cache-Control':'no-cache'})
    opener = urllib.request.build_opener(NoRedirect())
    with opener.open(request, timeout=20) as response:
        if response.status != 200 or response.headers.get_content_type() != 'text/html':
            raise CalendarError('Unexpected public calendar response')
        body = response.read(MAX_BYTES+1)
    if len(body) > MAX_BYTES:
        raise CalendarError('Public calendar exceeds size limit')
    return body.decode('utf-8')

def fetch_html_calendar(end):
    start=end-timedelta(days=DAYS-1)
    # GitHub's undocumented fragment can interpret cross-year bounds differently.
    # Each alternate request must independently pass strict date/count validation.
    try:
        return parse_range(fetch_html(start,end),start,end)
    except CalendarError as exc:
        if str(exc) != 'Incomplete public calendar':
            raise
    try:
        return parse_range(fetch_html(),start,end)
    except CalendarError as exc:
        if str(exc) != 'Incomplete public calendar':
            raise
    if start.year == end.year:
        raise CalendarError('Incomplete public calendar')
    boundary=date(start.year,12,31)
    first=parse_range(fetch_html(start,boundary),start,boundary)
    second=parse_range(fetch_html(boundary+timedelta(days=1),end),boundary+timedelta(days=1),end)
    return {**first,**second}


GRAPHQL_QUERY = """query PublicCalendar($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

def parse_graphql_calendar(payload, end):
    if not isinstance(payload,dict) or payload.get('errors'):
        raise CalendarError('GraphQL calendar unavailable')
    try:
        calendar=payload['data']['user']['contributionsCollection']['contributionCalendar']
        rows=[day for week in calendar['weeks'] for day in week['contributionDays']]
        total=calendar['totalContributions']
    except (KeyError, TypeError):
        raise CalendarError('Invalid GraphQL calendar structure') from None
    start=end-timedelta(days=DAYS-1)
    result={}
    for row in rows:
        try:
            day=date.fromisoformat(row['date'])
            count=row['contributionCount']
        except (KeyError, TypeError, ValueError):
            raise CalendarError('Invalid GraphQL calendar day') from None
        if day in result or not start <= day <= end:
            raise CalendarError('Invalid GraphQL calendar date coverage')
        if type(count) is not int or not 0 <= count <= 1_000_000:
            raise CalendarError('Invalid GraphQL calendar count')
        result[day]=count
    if len(result)!=DAYS:
        raise CalendarError('Incomplete GraphQL calendar')
    if type(total) is not int or total!=sum(result.values()):
        raise CalendarError('GraphQL calendar total mismatch')
    return result

def fetch_graphql_calendar(end, token):
    if not token or not token.startswith('ghs_'):
        raise CalendarError('Repository installation token unavailable')
    start=end-timedelta(days=DAYS-1)
    body=json.dumps({'query':GRAPHQL_QUERY,'variables':{
        'login':OWNER,'from':start.isoformat()+'T00:00:00Z',
        'to':end.isoformat()+'T23:59:59Z'}}).encode('utf-8')
    request=urllib.request.Request('https://api.github.com/graphql',data=body,headers={
        'Authorization':'Bearer '+token,'Content-Type':'application/json',
        'Accept':'application/json','User-Agent':'FirstContactPublicCalendar/1.0'})
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=20) as response:
        if response.status != 200 or response.headers.get_content_type() != 'application/json':
            raise CalendarError('Unexpected GraphQL calendar response')
        raw=response.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise CalendarError('GraphQL calendar exceeds size limit')
    return parse_graphql_calendar(json.loads(raw),end)

def fetch_calendar(end):
    # Deliberately no fallback to the undocumented HTML source.
    return fetch_graphql_calendar(end,os.getenv('FIRST_CONTACT_CALENDAR_TOKEN',''))

def render_calendar(days):
    dates = sorted(days)
    if len(dates) != DAYS or any(d != dates[0]+timedelta(days=i) for i,d in enumerate(dates)):
        raise CalendarError('Invalid render window')
    if any(type(n) is not int or not 0 <= n <= 1_000_000 for n in days.values()):
        raise CalendarError('Invalid render count')
    total=sum(days.values())
    active=sum(n>0 for n in days.values())
    peak=max(days.values(),default=0)
    tiles=[]
    for i,day in enumerate(dates):
        week,row=divmod(i,7)
        x=48+week*16+row*12
        y=265+row*13-week*.65
        n=days[day]
        height=0 if not n else 12+min(n/max(peak,1),1)*88
        top=y-height
        art=f'<path d="M{x:.1f} {y:.1f}l13 -.5 10 7 -13 .5Z" fill="#163c34" stroke="#3b7e6c" stroke-width=".5"/>'
        if n:
            art+=f'<path d="M{x:.1f} {top:.1f}l13 -.5v{height:.1f}l-13 .5Z" fill="url(#tower)"/><path d="M{x+13:.1f} {top-.5:.1f}l10 7v{height:.1f}l-10 -7Z" fill="#21695a"/><path d="M{x:.1f} {top:.1f}l13 -.5 10 7 -13 .5Z" fill="#c0ffe7"/>'
        tiles.append((y,f'<g class="calendar-cell"><title>{day}: {n} profile contributions</title>{art}</g>'))
    scene=''.join(tile for _,tile in sorted(tiles))
    craft='''<g class="collector"><path d="M105 154L65 242H165L125 154Z" fill="url(#tractor)"/><ellipse cx="115" cy="132" rx="24" ry="15" fill="#528c80" stroke="#b1ffe3"/><ellipse cx="115" cy="145" rx="55" ry="12" fill="#9bbfbb" stroke="#d2fff2"/><ellipse cx="115" cy="154" rx="20" ry="4" fill="#aaffc9"/><g fill="#e0fff2"><circle cx="85" cy="146" r="2"/><circle cx="99" cy="149" r="2"/><circle cx="131" cy="149" r="2"/><circle cx="145" cy="146" r="2"/></g></g>'''
    style='''<defs><linearGradient id="tractor" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8cffcf" stop-opacity=".65"/><stop offset="1" stop-color="#4dffa7" stop-opacity="0"/></linearGradient><style>@media(prefers-reduced-motion:no-preference){.collector{animation:traverse 12s ease-in-out 2}}@keyframes traverse{0%{transform:translateX(0)}50%{transform:translateX(720px) translateY(-20px)}100%{transform:translateX(0)}}</style></defs>'''
    art=style+txt(35,80,f'{total:,} CONTRIBUTIONS',24,fill='#b8ffdc')+txt(465,80,f'{active} ACTIVE DAYS',20)+txt(755,80,f'PEAK {peak:,}',20)+scene+craft
    art+=txt(35,395,f'{dates[0]} — {dates[-1]}  /  364 COMPLETE CALENDAR DAYS',15)
    art+=txt(35,423,'LIMITED-ACCESS PROFILE COUNTS // TOWER HEIGHT RELATIVE TO PEAK',14)
    art+=txt(35,448,'MAY INCLUDE SHARED ANONYMIZED PRIVATE ACTIVITY; NOT A COMMIT COUNT',13)
    return panel('Limited-access profile contribution intelligence','00 / ANOMALOUS SIGNAL INTELLIGENCE',475,art)

def inactive(reason):
    return panel('Profile calendar mirror inactive','00 / ANOMALOUS SIGNAL INTELLIGENCE',172,
        txt(500,90,reason,22,'middle')+txt(500,128,'NO CALENDAR COUNTS PUBLISHED',15,'middle'))

def write_calendar(root, enabled, end):
    if not enabled:
        svg=inactive('PROFILE CALENDAR MIRROR DISABLED')
        summary='# Profile contribution intelligence\n\nDisabled by default. No calendar counts published.\n'
        state='disabled'
    else:
        try:
            days=fetch_calendar(end)
            svg=render_calendar(days)
            summary=('# Profile contribution intelligence\n\n'
                     f'GitHub profile calendar counts from a repository-limited API viewer, {min(days)} through {max(days)} '
                     f'(364 complete calendar days).\n\n- Contributions: {sum(days.values())}\n'
                     f'- Active days: {sum(n>0 for n in days.values())}\n'
                     f'- Peak daily contributions: {max(days.values())}\n\n'
                     'May include shared anonymized private activity. This is not a private-only or commit-only count. '
                     'No private repository metadata is retrieved. No raw response stored.\n')
            state='ready'
        except Exception:
            # Never log response bodies, exception data, tokens, or counts. Do not retain stale aggregates.
            svg=inactive('PUBLIC CALENDAR TEMPORARILY UNAVAILABLE')
            summary='# Profile contribution intelligence\n\nPublic source unavailable or unrecognized. No calendar counts published.\n'
            state='unavailable'
    ET.fromstring(svg)
    (root/'assets'/'profile-calendar.svg').write_text(svg,encoding='utf-8')
    (root/'assets'/'profile-calendar.md').write_text(summary,encoding='utf-8')
    return state

def main():
    end=datetime.now(timezone.utc).date()-timedelta(days=1)
    if sys.argv[1:] == ['--probe-graphql']:
        try:
            ET.fromstring(render_calendar(fetch_calendar(end)))
        except Exception as exc:
            allowed={'GraphQL calendar unavailable','Invalid GraphQL calendar structure','Invalid GraphQL calendar day','Invalid GraphQL calendar date coverage','Invalid GraphQL calendar count','Incomplete GraphQL calendar','GraphQL calendar total mismatch','Repository installation token unavailable','Unexpected GraphQL calendar response','GraphQL calendar exceeds size limit','Unexpected calendar redirect'}
            reason=str(exc) if isinstance(exc,CalendarError) and str(exc) in allowed else ('HTTP status '+str(int(exc.code)) if isinstance(exc,urllib.error.HTTPError) else 'Unrecognized API response')
            print('Limited-access GraphQL calendar compatibility: unavailable — '+reason)
            return 1
        print('Limited-access GraphQL calendar compatibility: passed')
        return 0
    if sys.argv[1:] == ['--probe']:
        # Retired HTML source diagnostic, never part of the production refresh or CI gate.
        try:
            fetch_html_calendar(end)
        except Exception as exc:
            allowed = {'Contribution count outside accepted bounds','Missing calendar cell identity','Invalid calendar date','Duplicate calendar cell','Invalid calendar intensity','Nested calendar tooltip','Duplicate tooltip identity','Incomplete tooltip','Incomplete public calendar','Missing or conflicting explicit daily count','Missing explicit daily count','Conflicting explicit daily count','Unrecognized daily tooltip count','Unrecognized daily count label','Invalid explicit count attribute','Count and intensity disagree','Unexpected calendar redirect','Unexpected public calendar response','Public calendar exceeds size limit'}
            if isinstance(exc, CalendarError) and str(exc) in allowed:
                reason = str(exc)
            elif isinstance(exc, urllib.error.HTTPError):
                reason = 'HTTP status ' + str(int(exc.code))
            elif isinstance(exc, (urllib.error.URLError, TimeoutError)):
                reason = 'Network unavailable'
            else:
                reason = 'Unrecognized source format'
            print('Anonymous public calendar source compatibility: unavailable — '+reason)
            if isinstance(exc, TooltipFormatError):
                print('Redacted tooltip structure: '+exc.shape)
            return 1
        print('Anonymous public calendar source compatibility: passed')
        return 0
    if sys.argv[1:]:
        return 2
    state=write_calendar(ROOT,os.getenv(OPT_IN)=='true',end)
    print('Profile calendar mirror: '+state)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
