import unittest
from unittest.mock import patch
from datetime import date
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET
from scripts import telemetry as t

class TelemetryTests(unittest.TestCase):
    def test_public_filter_and_dedup(self):
        base = dict(private=False, visibility='public', fork=False, owner={'login':t.OWNER}, size=1, default_branch='main')
        repositories = [dict(base,name='public-one'),dict(base,name='public-two'),dict(base,name=t.OWNER),dict(base,name='private',private=True,visibility='private'),dict(base,name='fork',fork=True),dict(base,name='other',owner={'login':'other'}),dict(base,name='unknown',visibility=None)]
        hit = dict(author={'login':t.OWNER},sha='a',commit={'author':{'date':'2026-12-01T00:00:00Z'}})
        ignored = dict(hit,sha='b',author={'login':'other'})
        stale = dict(hit,sha='c',commit={'author':{'date':'2020-01-01T00:00:00Z'}})
        def fake(path, params):
            if path.startswith('/users/'):
                return iter(repositories)
            self.assertIn(path, ['/repos/'+t.OWNER+'/public-one/commits','/repos/'+t.OWNER+'/public-two/commits'])
            return iter([hit,ignored,stale])
        with patch.object(t,'api',side_effect=fake):
            counts, repos=t.collect(date(2026,12,3))
        self.assertEqual(counts,Counter({date(2026,12,1):1}))
        self.assertEqual(repos,2)

    def test_render_matrix(self):
        today=date(2026,12,3)
        root=ET.fromstring(t.render(today,Counter({today:3}),9))
        ns={'s':'http://www.w3.org/2000/svg'}
        cells=[x for x in root.findall('s:rect',ns) if x.find('s:title',ns) is not None]
        self.assertEqual(len(cells),364)
        self.assertEqual(len([x for x in root.findall('s:rect',ns) if x.get('class')=='particle']),1)
        self.assertIn('3 AUTHORED COMMITS', ''.join(root.itertext()))
        self.assertIn('prefers-reduced-motion:no-preference', ''.join(root.itertext()))

    def test_empty_signal(self):
        root=ET.fromstring(t.render(date(2026,12,3),Counter(),0))
        self.assertIn('0 AUTHORED COMMITS',''.join(root.itertext()))

    def test_assets_safe(self):
        for path in (t.ROOT/'assets').glob('*.svg'):
            root=ET.parse(path).getroot()
            for el in root.iter():
                self.assertNotIn(el.tag.split('}')[-1], {'script','foreignObject'})
                for k,v in el.attrib.items():
                    self.assertFalse(k.lower().startswith('on'))
                    if k.split('}')[-1]=='href':
                        self.assertTrue(v.startswith('#'))
        import re
        readme=(t.ROOT/'README.md').read_text()
        for link in re.findall(r'(?:src="|\]\()(assets/[^"\)]+)',readme):
            self.assertTrue((t.ROOT/link).is_file(),link)

if __name__ == '__main__':
    unittest.main()
