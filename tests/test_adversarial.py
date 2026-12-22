import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sct.__main__ import record_compare, snapshot

class AdversarialTests(unittest.TestCase):
    def test_empty_csv_schema_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/'a.csv', Path(d)/'b.csv'
            a.write_text('id,value\n')
            b.write_text('id,other\n')
            with self.assertRaises(ValueError):
                record_compare(a,b,'id')

    def test_walk_error_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            def broken(*args, **kwargs):
                kwargs['onerror'](PermissionError('denied'))
            with patch('sct.__main__.os.walk', side_effect=broken):
                with self.assertRaises(PermissionError):
                    snapshot(d)
