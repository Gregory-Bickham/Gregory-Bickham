import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from scripts import build_site as b

class AuditTests(unittest.TestCase):
    def test_security_policy_and_all_html_attributes(self):
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__(); self.csp=None
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                assert not any(k.startswith('on') or k=='style' for k in a),tag
                assert tag not in ('iframe','object','embed','base'),tag
                if tag=='script':
                    assert a.get('src') in b.STATIC and 'defer' in a
                if tag=='meta' and a.get('http-equiv','').lower()=='content-security-policy':
                    self.csp=a['content']
                for k in ('href','src','action','formaction'):
                    assert not a.get(k,'').strip().lower().startswith(('javascript:','data:','//')),tag
        p=Parser(); p.feed((b.ROOT/'site/index.html').read_text())
        directives=dict((v.split()[0],v.split()[1:]) for v in p.csp.split(';') if v.strip())
        for key in ('default-src','script-src','style-src','img-src','connect-src','font-src'):
            self.assertEqual(directives[key],["'self'"])
        for key in ('object-src','base-uri','form-action','frame-src','worker-src','media-src'):
            self.assertEqual(directives[key],["'none'"])

    def test_svg_assets_have_no_active_content_or_external_references(self):
        for path in [b.ROOT/'site/craft.svg',*(b.ROOT/'assets'/n for n in b.ART if n.endswith('.svg')),b.ROOT/'assets/first-contact.svg',b.ROOT/'assets/relay.svg']:
            with self.subTest(asset=path.name):
                source=path.read_text(encoding='utf-8')
                self.assertNotRegex(source,r'(?i)<!DOCTYPE|<!ENTITY|@import')
                root=ET.fromstring(source)
                ids={e.get('id') for e in root.iter() if e.get('id')}
                for e in root.iter():
                    self.assertNotIn(e.tag.split('}')[-1],('script','foreignObject','iframe'))
                    for key,value in e.attrib.items():
                        key=key.split('}')[-1]
                        self.assertFalse(key.lower().startswith('on'))
                        if key in ('href','src'):
                            self.assertTrue(value.startswith('#'))
                for ref in re.findall(r'url\(#([^)]+)\)',source):
                    self.assertIn(ref,ids)

    def test_report_symlinks_and_oversized_inputs_fail_closed(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'assets').mkdir()
            external=root/'outside.md';external.write_text((b.ROOT/'assets/telemetry.md').read_text())
            (root/'assets/telemetry.md').symlink_to(external)
            (root/'assets/profile-calendar.md').write_bytes(b'x'*2_000_001)
            data=b.snapshot(root)
            self.assertEqual(data['public'],{'state':'unavailable'})
            self.assertEqual(data['profile'],{'state':'unavailable'})

    def test_deployment_contains_only_bounded_public_static_files(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'site';b.build(b.ROOT,out)
            paths=[p for p in out.rglob('*') if p.is_file()]
            self.assertLessEqual(sum(p.stat().st_size for p in paths),8_000_000)
            self.assertTrue(all(p.stat().st_size<=2_000_000 for p in paths))
            self.assertEqual({p.name for p in paths if p.suffix=='.js'},{n for n in b.STATIC if n.endswith('.js')})
            self.assertFalse(any(p.suffix in ('.py','.yml','.env') for p in paths))

    def test_workflow_guards_and_pinned_actions(self):
        directory=b.ROOT/'.github/workflows'
        for path in directory.glob('*.yml'):
            s=path.read_text()
            for action in re.findall(r'uses:\s*([^\s#]+)',s):
                self.assertRegex(action,r'^[^@]+@[0-9a-f]{40}$')
            self.assertNotIn('pull_request_target:',s)
        pages=(directory/'pages.yml').read_text()
        for value in ("vars.FIRST_CONTACT_PAGES == 'true'","github.event.workflow_run.head_repository.full_name == github.repository","github.event.workflow_run.head_branch == 'main'","persist-credentials: false","node --test tests/flight-core.test.mjs tests/vault-core.test.mjs"):
            self.assertIn(value,pages)
        telemetry=(directory/'public-telemetry.yml').read_text()
        self.assertIn('contents: read',telemetry)
        self.assertIn('contents: write',telemetry)
        self.assertIn('retention-days: 1',telemetry)
        self.assertNotIn('git push --force',telemetry)

if __name__=='__main__': unittest.main()
