# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_execute(self):
        r=run(E);self.assertEqual(r["outputs"]["normalize"],"example text");self.assertEqual(r["outputs"]["count"],2)
    def test_digest(self):
        self.assertEqual(len(run(E)["outputs"]["digest"]),64)
    def test_order(self):
        self.assertEqual(run(E)["order"][0],"normalize")
    def test_cycle(self):
        d=copy.deepcopy(E);d["steps"][0]["deps"]=["count"];self.assertRaises(ValueError,run,d)
    def test_budget(self):
        r=run(dict(E,max_output_bytes=1));self.assertEqual(r["status"]["normalize"],"failed");self.assertEqual(r["status"]["count"],"blocked")
    def test_unknown(self):
        d=copy.deepcopy(E);d["steps"][0]["op"]="shell";self.assertRaises(ValueError,run,d)
    def test_join(self):
        d=copy.deepcopy(E);d["steps"].append(dict(id="join",op="join",deps=["normalize","digest"]));self.assertTrue(run(d)["outputs"]["join"].startswith("example text "))
    def test_input_reference(self):
        d=copy.deepcopy(E);d["steps"][1]["deps"]=[];self.assertRaises(ValueError,run,d)
