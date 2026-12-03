import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts import build_site as b

class NavigationTests(unittest.TestCase):
    def report(self,root,records,count=None):
        (root/'assets').mkdir(exist_ok=True)
        (root/'assets/intelligence.md').write_text(
            '# Extraterrestrial intelligence\n\n- Owned public non-fork repositories: '+str(len(records) if count is None else count)+
            '\n\n## Public repository constellation\n\n'+'\n'.join(records)+
            '\n\nPrimary language counts are per repository.\n',encoding='utf-8')

    def test_repository_snapshot_uses_published_records_only(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.report(root,['- public-one — Python','- public-two — C++'])
            (root/'private.txt').write_text('PRIVATE_SENTINEL')
            data=b.repository_snapshot(root)
            self.assertEqual(data,{'version':1,'state':'ready','repositories':[{'name':'public-one','language':'Python'},{'name':'public-two','language':'C++'}]})
            self.assertNotIn('PRIVATE_SENTINEL',json.dumps(data))

    def test_empty_constellation_is_explicit(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);self.report(root,[])
            self.assertEqual(b.repository_snapshot(root),{'version':1,'state':'ready','repositories':[]})

    def test_malformed_duplicate_and_profile_records_fail_closed(self):
        for records,count in [
            (['- public-one — Python'],2),
            (['- public-one — Python','- PUBLIC-ONE — PHP'],2),
            (['- Gregory-Bickham — Python'],1),
            (['- ../private — Python'],1),
            (['- public-one — <script>'],1),
            (['- public-one — Python','unexpected'],2),
        ]:
            with self.subTest(records=records,count=count),TemporaryDirectory() as tmp:
                root=Path(tmp);self.report(root,records,count)
                self.assertEqual(b.repository_snapshot(root),{'version':1,'state':'unavailable','repositories':[]})

    def test_missing_report_is_unavailable(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(b.repository_snapshot(Path(tmp)),{'version':1,'state':'unavailable','repositories':[]})

    def test_build_publishes_exact_derived_constellation(self):
        with TemporaryDirectory() as tmp:
            output=Path(tmp)/'site';b.build(b.ROOT,output)
            data=json.loads((output/'repositories.json').read_text())
            self.assertEqual(data,b.repository_snapshot(b.ROOT))
            self.assertEqual(data['state'],'ready')
            self.assertEqual(len(data['repositories']),b.snapshot(b.ROOT)['public']['repos'])
            self.assertTrue((output/'navigation.js').is_file())

if __name__=='__main__':
    unittest.main()
