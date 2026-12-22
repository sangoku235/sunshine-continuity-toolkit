import json
import tempfile
import unittest
from pathlib import Path
from sct.__main__ import main, validate_report, relative_name, load, record_compare

class HardeningTests(unittest.TestCase):
    def test_incomplete_report(self):
        with self.assertRaises(ValueError):
            validate_report({'schema':'sct-report-v1','check':'recovery','passed':True,'findings':{}})
    def test_false_pass(self):
        with self.assertRaises(ValueError):
            validate_report({'schema':'sct-report-v1','check':'dependencies','passed':True,'findings':{'missing':['a']}})
    def test_valid_report(self):
        self.assertEqual(validate_report({'schema':'sct-report-v1','check':'dependencies','passed':True,'findings':{'missing':[]}}),{'missing':[]})
    def test_paths(self):
        for p in ('../a','/a','a//b','a/./b','C:/a','a\\b','a\n'):
            self.assertFalse(relative_name(p),p)
        self.assertTrue(relative_name('a/b.txt'))
    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.json'; p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError): load(p)
    def test_invalid_dependencies(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'req.json'; p.write_text('["../a"]')
            self.assertEqual(main(['dependencies',str(p),d]),2)
    def test_malformed_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv'; p.write_text('id,value\n1,"unterminated')
            import csv
            with self.assertRaises(csv.Error): record_compare(p,p,'id')
