import unittest
from datetime import date
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import xml.etree.ElementTree as ET
from scripts import dashboard as d
from scripts import telemetry as t

NS={'s':'http://www.w3.org/2000/svg'}
TODAY=date(2026,12,3)

class DashboardTests(unittest.TestCase):
    def test_terrain_exact_cells_and_real_towers(self):
        root=ET.fromstring(d.city(TODAY,Counter({TODAY:5})))
        cells=[x for x in root.iter() if x.get('class')=='terrain-cell']
        self.assertEqual(len(cells),364)
        self.assertEqual(sum(len(x.findall('s:path',NS))>1 for x in cells),1)
        self.assertIn('5 AUTHORED COMMITS',''.join(root.itertext()))
        self.assertIn('prefers-reduced-motion:no-preference',''.join(root.itertext()))

    def test_zero_signal_is_explicit(self):
        root=ET.fromstring(d.city(TODAY,Counter()))
        self.assertIn('NO RECENT PUBLIC ACTIVITY',''.join(root.itertext()))
        self.assertEqual(len([x for x in root.iter() if x.get('class')=='terrain-cell']),364)

    def test_constellation_count_and_cap(self):
        repos=[dict(name=f'public-{i}',language='Python') for i in range(25)]
        root=ET.fromstring(d.constellation(repos))
        self.assertEqual(len([x for x in root.iter() if x.get('class')=='repo-node']),20)
        self.assertIn('25 PUBLIC NON-FORK REPOSITORIES  /  20 DISPLAYED',''.join(root.itertext()))

    def test_languages_are_repo_counts_and_escape(self):
        root=ET.fromstring(d.signatures([{'language':'Python'},{'language':'Python'},{'language':'A&B <script>'},{'language':None}]))
        labels=''.join(root.itertext())
        self.assertIn('Python: 2 repositories',labels)
        self.assertIn('A&B <script>',labels)
        self.assertIn('Unspecified: 1 repositories',labels)
        self.assertFalse(any(x.tag.split('}')[-1]=='script' for x in root.iter()))
        self.assertIn('animation:decode',labels)
        self.assertIn('prefers-reduced-motion:no-preference',labels)

    def test_collection_and_generation_exclude_private_and_profile(self):
        base=dict(private=False,visibility='public',fork=False,owner={'login':t.OWNER},size=0,default_branch='main',language='Python')
        records=[dict(base,name='public-one'),dict(base,name='secret-repo',private=True,visibility='private'),dict(base,name=t.OWNER),dict(base,name='fork',fork=True),dict(base,name='unknown',visibility=None),dict(base,name='other',owner={'login':'other'})]
        def fake(path,params):
            self.assertEqual(path,'/users/'+t.OWNER+'/repos')
            return iter(records)
        with patch.object(t,'api',side_effect=fake):
            counts,repos=t.collect_snapshot(TODAY)
        self.assertEqual([r['name'] for r in repos],['public-one'])
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            d.write_dashboard(root,TODAY,counts,repos)
            for p in (root/'assets').iterdir():
                output=p.read_text()
                self.assertNotIn('secret-repo',output)
                self.assertNotIn(t.OWNER,output)
                if p.suffix=='.svg':
                    ET.fromstring(output)
            self.assertIn('public-one',(root/'assets/intelligence.md').read_text())

    def test_main_writes_all_six_generated_assets(self):
        repos=[dict(name='public-one',language='Python')]
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            with patch.object(t,'ROOT',root), patch.object(t,'collect_snapshot',return_value=(Counter(),repos)):
                t.main()
            self.assertEqual({p.name for p in (root/'assets').iterdir()},
                {'telemetry.svg','telemetry.md','terrain.svg','constellation.svg','signatures.svg','intelligence.md'})
            for p in (root/'assets').glob('*.svg'):
                ET.parse(p)
            self.assertIn('public-one',(root/'assets/intelligence.md').read_text())

if __name__=='__main__':
    unittest.main()
