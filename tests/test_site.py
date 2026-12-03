import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from scripts import build_site as b

class SiteTests(unittest.TestCase):
    def test_public_snapshot_contract(self):
        data=b.snapshot(b.ROOT)
        self.assertEqual(data['version'],1)
        self.assertIn(data['profile']['state'],('ready','disabled','unavailable'))
        self.assertEqual(data['public']['state'],'ready')
        self.assertEqual(set(data['public']),{'state','start','end','commits','active_days','repos'})

    def test_invalid_profile_never_publishes_counts(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            (root/'assets/profile-calendar.md').write_text('2025-12-04 through 2026-12-02\n- Contributions: 10\n- Active days: 1\n- Peak daily contributions: 2\nPRIVATE_SENTINEL')
            data=b.snapshot(root)
            self.assertEqual(data['profile'],{'state':'unavailable'})
            self.assertNotIn('PRIVATE_SENTINEL',json.dumps(data))

    def test_disabled_profile_has_no_counts(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            (root/'assets/profile-calendar.md').write_text('Disabled by default. No calendar counts published.')
            self.assertEqual(b.snapshot(root)['profile'],{'state':'disabled'})

    def test_exact_allowlist_and_static_motion_variants(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'site'
            b.build(b.ROOT,out)
            expected={*b.STATIC,'snapshot.json','repositories.json','.nojekyll','assets/craft.svg',*('assets/'+n for n in b.ART),*('assets/'+n.replace('.svg','-static.svg') for n in b.ANIMATED)}
            self.assertEqual({p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()},expected)
            for name in b.ANIMATED:
                p=out/'assets'/name.replace('.svg','-static.svg')
                self.assertFalse(any(el.tag.split('}')[-1] in {'style','animate','animateTransform','animateMotion','set'} for el in ET.parse(p).getroot().iter()))
            self.assertFalse((out/'.git').exists())
            self.assertFalse((out/'scripts').exists())
            with self.assertRaises(ValueError):
                b.build(b.ROOT,out)

    def test_html_local_assets_and_unique_ids(self):
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__();self.ids=[];self.paths=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if 'id' in a:self.ids.append(a['id'])
                if tag in ('script','img','link'):
                    self.paths.append(a.get('src') or a.get('href'))
                    self.assert_no_handlers(a)
            def assert_no_handlers(self,a):
                if any(k.startswith('on') for k in a):
                    raise AssertionError('Inline handler')
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'site';b.build(b.ROOT,out)
            p=Parser();p.feed((out/'index.html').read_text())
            self.assertEqual(len(p.ids),len(set(p.ids)))
            for name in p.paths:
                self.assertTrue((out/name).is_file(),name)

if __name__=='__main__':
    unittest.main()
