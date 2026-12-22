import unittest
import tempfile
from pathlib import Path
from sct.__main__ import main, snapshot, compare, record_compare

class ToolkitTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.data=self.root/'data'; self.data.mkdir()
        (self.data/'a').write_text('original')
    def test_integrity_recovery(self):
        m=self.root/'manifest.json'
        self.assertEqual(main(['--output',str(m),'manifest',str(self.data)]),0)
        for cmd in ['integrity','recovery']:
            self.assertEqual(main([cmd,str(m),str(self.data)]),0)
        (self.data/'a').write_text('changed')
        self.assertEqual(main(['recovery',str(m),str(self.data)]),1)
    def test_missing_extra(self):
        old=snapshot(self.data); (self.data/'a').unlink(); (self.data/'b').touch()
        self.assertEqual(compare(old,snapshot(self.data)),{'missing':['a'],'unexpected':['b'],'changed':[]})
    def test_records(self):
        a=self.root/'a.csv'; b=self.root/'b.csv'
        a.write_text('id,value\n1,a\n2,b\n'); b.write_text('id,value\n1,c\n1,c\n3,d\n')
        self.assertEqual(record_compare(a,b,'id'),{'missing':['2'],'unexpected':['3'],'duplicates_expected':[],'duplicates_actual':['1'],'changed':['1']})
    def test_dependencies_evidence(self):
        req=self.root/'req.json'; req.write_text('["a","b"]'); report=self.root/'report.json'
        self.assertEqual(main(['--output',str(report),'dependencies',str(req),str(self.data)]),1)
        self.assertEqual(main(['evidence',str(report)]),1)
        self.assertEqual(main(['--output',str(report),'dependencies',str(req),str(self.data)]),2)
    def test_symlink(self):
        (self.data/'link').symlink_to(self.root)
        with self.assertRaises(ValueError): snapshot(self.data)
    def test_bad_csv(self):
        a=self.root/'a.csv'; a.write_text('id,value\n1\n')
        with self.assertRaises(ValueError): record_compare(a,a,'id')
    def test_bad_manifest(self):
        m=self.root/'m.json'; m.write_text('{}')
        self.assertEqual(main(['integrity',str(m),str(self.data)]),2)
if __name__=='__main__': unittest.main()
