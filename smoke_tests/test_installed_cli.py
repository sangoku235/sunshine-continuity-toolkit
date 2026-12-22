import json
import subprocess
import tempfile
import unittest
from pathlib import Path

class InstalledCLITests(unittest.TestCase):
    def test_documented_workflow(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def run(args, expected):
                p = subprocess.run(["sct", *map(str,args)], cwd=root, capture_output=True, text=True)
                self.assertEqual(p.returncode, expected, p.stderr)
                return p
            run(["--help"], 0)
            baseline = root / "baseline.json"
            report = root / "report.json"
            run(["--output",baseline,"manifest",examples/"backup"],0)
            run(["integrity",baseline,examples/"backup"],0)
            run(["recovery",baseline,examples/"restored"],0)
            run(["records",examples/"expected.csv",examples/"actual.csv","id"],1)
            run(["--output",report,"dependencies",examples/"required.json",examples/"restored"],0)
            run(["evidence",report],0)
            self.assertTrue(json.loads(report.read_text())["passed"])
            changed = root / "changed"
            changed.mkdir()
            (changed/"order.txt").write_text("modified")
            result = run(["recovery",baseline,changed],1)
            self.assertEqual(json.loads(result.stdout)["findings"]["changed"],["order.txt"])
