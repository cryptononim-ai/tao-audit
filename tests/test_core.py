import unittest
from tao_audit.core import audit, cosine, hhi, weight_copy_pairs, collusion_clusters, drift
from tao_audit.sample import make_sample
from tao_audit.cli import main
import json, os, tempfile

class TestMath(unittest.TestCase):
    def test_hhi_equal_split(self): self.assertAlmostEqual(hhi([1,1,1,1]), 0.25)
    def test_hhi_monopoly(self): self.assertEqual(hhi([10,0,0]), 1.0)
    def test_hhi_empty(self): self.assertEqual(hhi([]), 0.0)
    def test_cosine_identical(self): self.assertAlmostEqual(cosine({"1":.5,"2":.5},{"1":.5,"2":.5}), 1.0)
    def test_cosine_orthogonal(self): self.assertEqual(cosine({"1":1},{"2":1}), 0.0)
    def test_cosine_scale_invariant(self): self.assertAlmostEqual(cosine({"1":2},{"1":5}), 1.0)

class TestSampleAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prev, cls.curr = make_sample()
        cls.report = audit(cls.curr, cls.prev)
    def test_copy_cluster_detected(self):
        self.assertIn([2,3,4], self.report["collusion_clusters"])
    def test_hotkey_replacement_detected(self):
        self.assertEqual(self.report["drift"]["hotkey_replacements"], [40])
    def test_findings_and_score(self):
        codes = {f["code"] for f in self.report["findings"]}
        self.assertIn("WEIGHT_COPY_CLUSTER", codes)
        self.assertIn("HOTKEY_REPLACEMENT", codes)
        self.assertIn("INACTIVE_VALIDATORS", codes)
        self.assertLess(self.report["health_score"], 100)
        self.assertGreaterEqual(self.report["health_score"], 0)
    def test_dereg_risk_sorted(self):
        inc = [r["incentive"] for r in self.report["deregistration_risk"]]
        self.assertEqual(inc, sorted(inc))
    def test_clean_snapshot_no_critical(self):
        clean = {"netuid":1,"block":1,"neurons":[
            {"uid":i,"hotkey":f"h{i}","stake":100,"emission":1,"incentive":0.1,
             "trust":0.9,"active":True,"is_validator":i<3,
             **({"weights":{str(10+i):1.0}} if i<3 else {})} for i in range(30)]}
        r = audit(clean)
        self.assertEqual([f for f in r["findings"] if f["severity"] in ("high","critical")], [])
    def test_drift_churn(self):
        a={"neurons":[{"uid":1,"hotkey":"a","emission":1}]}
        b={"neurons":[{"uid":2,"hotkey":"b","emission":1}]}
        d=drift(a,b); self.assertEqual(d["joined_uids"],[2]); self.assertEqual(d["left_uids"],[1])

class TestCLI(unittest.TestCase):
    def test_sample_and_audit_gate(self):
        with tempfile.TemporaryDirectory() as td:
            cur, prv = os.path.join(td,"c.json"), os.path.join(td,"p.json")
            self.assertEqual(main(["sample","--out",cur,"--prev-out",prv]), 0)
            self.assertTrue(json.load(open(cur))["synthetic"])
            # planted cluster is high severity -> CI gate must trip with exit 2
            self.assertEqual(main(["audit",cur,"--prev",prv,"--format","json","--fail-on","high"]), 2)
            self.assertEqual(main(["audit",cur,"--prev",prv]), 0)

if __name__ == "__main__":
    unittest.main()
