import unittest
import json
import os
from datetime import date,timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import xml.etree.ElementTree as ET
from scripts import profile_calendar as c

END=date(2026,12,2)
START=END-timedelta(days=363)

def fixture(omit=None, duplicate=False, conflict=False, bad_level=False, missing=False):
    parts=['<html>']
    for i in range(364):
        day=START+timedelta(days=i)
        if day==omit:
            continue
        count=1234 if i==1 else (1 if i==2 else 0)
        label='No contributions on December 1st.' if count==0 else f'{count:,} contribution'+('s' if count!=1 else '')+' on December 1st.'
        level=0 if count==0 else 3
        if bad_level and i==1:
            level=0
        attr=' aria-label="1 contribution on December 1st."' if conflict and i==1 else ''
        cell=f'<td class="ContributionCalendar-day" id="d{i}" data-date="{day}" data-level="{level}"{attr}></td>'
        parts.append(cell)
        if duplicate and i==1:
            parts.append(cell)
        if not (missing and i==1):
            parts.append(f'<tool-tip for="d{i}">{label}</tool-tip>')
    parts.append('<div>PRIVATE_SENTINEL never stored</div></html>')
    return ''.join(parts)

class ProfileCalendarTests(unittest.TestCase):
    def test_exact_calendar_and_explicit_counts(self):
        days=c.parse_calendar(fixture(),END)
        self.assertEqual(len(days),364)
        self.assertEqual(sum(days.values()),1235)
        self.assertEqual(days[START+timedelta(days=1)],1234)

    def test_blank_padding_does_not_count_as_activity(self):
        html=fixture().replace('<html>','<html><td class="ContributionCalendar-day"></td><td class="ContributionCalendar-day" id="padding"></td>')
        self.assertEqual(c.parse_calendar(html,END),c.parse_calendar(fixture(),END))

    def test_undated_legend_cannot_supply_activity_or_missing_date(self):
        legend='<div class="ContributionCalendar-day" data-level="4"></div><td class="ContributionCalendar-day" data-level="0"></td>'
        html=fixture().replace('<html>','<html>'+legend)
        self.assertEqual(c.parse_calendar(html,END),c.parse_calendar(fixture(),END))
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(omit=START).replace('<html>','<html>'+legend),END)

    def test_idless_cell_requires_explicit_count(self):
        html=fixture().replace('id="d0"','aria-label="No contributions on December 1st."')
        self.assertEqual(c.parse_calendar(html,END)[START],0)
        html=fixture().replace('id="d0"','')
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(html,END)

    def test_explicit_numeric_attribute_without_tooltip(self):
        html=fixture(missing=True).replace('id="d1"','id="d1" data-count="1234"')
        self.assertEqual(c.parse_calendar(html,END)[START+timedelta(days=1)],1234)

    def test_conflicting_numeric_attribute_fails(self):
        html=fixture().replace('id="d1"','id="d1" data-count="2"')
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(html,END)

    def test_malformed_numeric_attribute_fails(self):
        html=fixture().replace('id="d1"','id="d1" data-count="invalid"')
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(html,END)

    def test_alternate_tooltip_count_formats(self):
        for label in ('December 1st: 1,234 contributions','Contributions: 1,234','1,234','1,234 contributions (December 1st)'):
            with self.subTest(label=label):
                self.assertEqual(c.tooltip_count(label),1234)

    def test_multiple_conflicting_phrases_rejected(self):
        with self.assertRaises(c.CalendarError):
            c.tooltip_count('2 contributions; 3 contributions')

    def test_split_tooltip_nodes(self):
        html=fixture().replace('1,234 contributions on December 1st.','<span>1,234</span><span>contributions</span><span>on December 1st.</span>')
        self.assertEqual(c.parse_calendar(html,END)[START+timedelta(days=1)],1234)

    def test_diagnostic_only_reports_redacted_structure(self):
        shape=c.tooltip_shape('1234 contributions on December 1st SECRET')
        self.assertEqual(shape,'[value] contributions on [redacted] [value] [redacted] [redacted]')
        self.assertNotIn('1234',shape)
        self.assertNotIn('SECRET',shape)

    def test_public_qualified_tooltip_counts(self):
        html=fixture().replace('No contributions on','No public contributions on').replace('1,234 contributions on','1,234 public contributions on').replace('1 contribution on','1 public contribution on')
        self.assertEqual(c.parse_calendar(html,END),c.parse_calendar(fixture(),END))
        self.assertIsNone(c.tooltip_count('123 private contributions on December 1st.'))

    def test_visible_calendar_qualifiers(self):
        for word in ('visible','recorded','total'):
            self.assertEqual(c.tooltip_count('2 '+word+' contributions on December 1st.'),2)
        for word in ('private','restricted','hidden'):
            self.assertIsNone(c.tooltip_count('2 '+word+' contributions on December 1st.'))

    def test_missing_date_fails(self):
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(omit=START),END)

    def test_duplicate_date_fails(self):
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(duplicate=True),END)

    def test_missing_explicit_count_does_not_infer_from_color(self):
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(missing=True),END)

    def test_conflicting_labels_fail(self):
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(conflict=True),END)

    def test_inconsistent_intensity_fails(self):
        with self.assertRaises(c.CalendarError):
            c.parse_calendar(fixture(bad_level=True),END)

    def test_render_and_reduced_motion(self):
        days=c.parse_calendar(fixture(),END)
        root=ET.fromstring(c.render_calendar(days))
        self.assertEqual(len([x for x in root.iter() if x.get('class')=='calendar-cell']),364)
        self.assertIn('1,235 CONTRIBUTIONS',''.join(root.itertext()))
        self.assertIn('prefers-reduced-motion:no-preference',''.join(root.itertext()))
        self.assertNotIn('PRIVATE_SENTINEL',''.join(root.itertext()))

    def test_disabled_never_reads_source_and_replaces_old_data(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            (root/'assets/profile-calendar.md').write_text('OLD COUNT')
            with patch.object(c,'fetch_calendar',side_effect=AssertionError('network prohibited')) as f:
                self.assertEqual(c.write_calendar(root,False,END),'disabled')
                f.assert_not_called()
            self.assertNotIn('OLD COUNT',(root/'assets/profile-calendar.md').read_text())
            ET.parse(root/'assets/profile-calendar.svg')

    def test_unavailable_clears_stale_counts(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            (root/'assets/profile-calendar.md').write_text('OLD COUNT')
            with patch.object(c,'fetch_calendar',side_effect=ValueError('SECRET_RESPONSE')):
                self.assertEqual(c.write_calendar(root,True,END),'unavailable')
            for path in (root/'assets').iterdir():
                self.assertNotIn('OLD COUNT',path.read_text())
                self.assertNotIn('SECRET_RESPONSE',path.read_text())

    def test_ready_writes_only_derived_assets(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            with patch.object(c,'fetch_calendar',return_value=c.parse_calendar(fixture(),END)):
                self.assertEqual(c.write_calendar(root,True,END),'ready')
            self.assertEqual({p.name for p in (root/'assets').iterdir()},
                {'profile-calendar.svg','profile-calendar.md'})
            self.assertIn('Contributions: 1235',(root/'assets/profile-calendar.md').read_text())
            self.assertNotIn('PRIVATE_SENTINEL',(root/'assets/profile-calendar.svg').read_text())

    def test_default_view_fallback_requires_complete_calendar(self):
        with patch.object(c,'fetch_html',side_effect=['<html></html>',fixture()]) as fetch:
            days=c.fetch_html_calendar(END)
            self.assertEqual(len(days),364)
            self.assertEqual(fetch.call_count,2)

    def test_split_year_fallback_validates_each_range(self):
        with patch.object(c,'fetch_html',side_effect=['<html></html>','<html></html>',fixture(),fixture()]) as fetch:
            days=c.fetch_html_calendar(END)
            self.assertEqual(len(days),364)
            self.assertEqual(sum(days.values()),1235)
            self.assertEqual(fetch.call_count,4)

    def test_no_fallback_for_conflicting_counts(self):
        with patch.object(c,'fetch_html',return_value=fixture(conflict=True)) as fetch:
            with self.assertRaises(c.CalendarError):
                c.fetch_html_calendar(END)
            self.assertEqual(fetch.call_count,1)

    def test_fetch_uses_fixed_anonymous_github_endpoint(self):
        class Headers:
            def get_content_type(self): return 'text/html'
        class Response:
            status=200
            headers=Headers()
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self,n): return fixture().encode()
        with patch.object(c.urllib.request,'build_opener') as make:
            make.return_value.open.return_value=Response()
            days=c.fetch_html_calendar(END)
            req=make.return_value.open.call_args.args[0]
            self.assertTrue(req.full_url.startswith('https://github.com/users/Gregory-Bickham/contributions?'))
            self.assertNotIn('Authorization',req.headers)
            self.assertNotIn('Cookie',req.headers)
            self.assertEqual(len(days),364)

def graphql_fixture():
    rows=[{'date':(START+timedelta(days=i)).isoformat(),'contributionCount':1234 if i==1 else (1 if i==2 else 0)} for i in range(364)]
    return {'data':{'user':{'contributionsCollection':{'contributionCalendar':{
        'totalContributions':1235,'weeks':[{'contributionDays':rows[i:i+7]} for i in range(0,364,7)]
    }}}}}

class GraphQLCalendarTests(unittest.TestCase):
    def test_graphql_exact_counts_and_window(self):
        days=c.parse_graphql_calendar(graphql_fixture(),END)
        self.assertEqual(len(days),364)
        self.assertEqual(sum(days.values()),1235)

    def test_graphql_rejects_errors_and_missing_structure(self):
        for payload in ({'errors':[{'message':'SENSITIVE'}]}, {'data':{'user':None}}, []):
            with self.subTest(payload_type=type(payload)):
                with self.assertRaises(c.CalendarError):
                    c.parse_graphql_calendar(payload,END)

    def test_graphql_rejects_duplicate_missing_outside_and_bad_count(self):
        for problem in ('duplicate','missing','outside','boolean','negative','string'):
            with self.subTest(problem=problem):
                payload=graphql_fixture()
                rows=payload['data']['user']['contributionsCollection']['contributionCalendar']['weeks'][0]['contributionDays']
                if problem=='duplicate': rows[0]['date']=rows[1]['date']
                elif problem=='missing': rows.pop()
                elif problem=='outside': rows[0]['date']='2020-01-01'
                elif problem=='boolean': rows[0]['contributionCount']=True
                elif problem=='negative': rows[0]['contributionCount']=-1
                else: rows[0]['contributionCount']='0'
                with self.assertRaises(c.CalendarError):
                    c.parse_graphql_calendar(payload,END)

    def test_graphql_total_must_match_daily_counts(self):
        payload=graphql_fixture()
        payload['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']=42
        with self.assertRaises(c.CalendarError):
            c.parse_graphql_calendar(payload,END)

    def test_graphql_requires_repository_installation_token(self):
        with patch.object(c.urllib.request,'build_opener') as opener:
            for token in ('','ghp_test','github_pat_test'):
                with self.assertRaises(c.CalendarError):
                    c.fetch_graphql_calendar(END,token)
            opener.assert_not_called()

    def test_graphql_fixed_endpoint_and_aggregate_query_only(self):
        class Headers:
            def get_content_type(self): return 'application/json'
        class Response:
            status=200
            headers=Headers()
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self,n): return json.dumps(graphql_fixture()).encode()
        with patch.object(c.urllib.request,'build_opener') as make:
            make.return_value.open.return_value=Response()
            days=c.fetch_graphql_calendar(END,'ghs_fixture')
            req=make.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,'https://api.github.com/graphql')
            self.assertEqual(req.get_header('Authorization'),'Bearer ghs_fixture')
            body=json.loads(req.data)
            self.assertEqual(body['variables']['login'],c.OWNER)
            self.assertEqual(body['variables']['from'],START.isoformat()+'T00:00:00Z')
            self.assertEqual(body['variables']['to'],END.isoformat()+'T23:59:59Z')
            self.assertNotIn('repositories',body['query'])
            self.assertNotIn('commitContributions',body['query'])
            self.assertNotIn('restrictedContributionsCount',body['query'])
            self.assertEqual(len(days),364)

    def test_production_uses_graphql_and_never_html(self):
        with patch.dict(os.environ,{'FIRST_CONTACT_CALENDAR_TOKEN':'ghs_fixture'}), patch.object(c,'fetch_graphql_calendar',return_value=c.parse_graphql_calendar(graphql_fixture(),END)) as api, patch.object(c,'fetch_html_calendar',side_effect=AssertionError('retired source')) as html:
            self.assertEqual(len(c.fetch_calendar(END)),364)
            api.assert_called_once_with(END,'ghs_fixture')
            html.assert_not_called()

    def test_graphql_failure_does_not_fallback_to_html(self):
        with patch.dict(os.environ,{'FIRST_CONTACT_CALENDAR_TOKEN':'ghs_fixture'}), patch.object(c,'fetch_graphql_calendar',side_effect=c.CalendarError('GraphQL calendar unavailable')), patch.object(c,'fetch_html_calendar') as html:
            with self.assertRaises(c.CalendarError):
                c.fetch_calendar(END)
            html.assert_not_called()

if __name__=='__main__':
    unittest.main()
