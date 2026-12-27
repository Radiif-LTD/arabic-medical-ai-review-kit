import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import review_kit  # noqa: E402


class ReviewKitTest(unittest.TestCase):
    def test_examples_are_valid(self):
        for _, rec in review_kit.read_jsonl(ROOT / "examples" / "sample.jsonl"):
            self.assertEqual(review_kit.validate_record(rec), [], rec["id"])

    def test_bad_label_and_missing_field_are_reported(self):
        _, rec = review_kit.read_jsonl(ROOT / "examples" / "sample.jsonl")[0]
        rec = json.loads(json.dumps(rec))
        rec["checks"]["accuracy"]["label"] = "maybe"
        del rec["verdict"]
        errs = review_kit.validate_record(rec)
        self.assertTrue(any("accuracy.label" in e for e in errs))
        self.assertTrue(any("verdict: required" in e for e in errs))

    def test_real_name_field_is_not_allowed_in_reviewer(self):
        _, rec = review_kit.read_jsonl(ROOT / "examples" / "sample.jsonl")[0]
        rec["reviewer"]["name"] = "x"
        self.assertTrue(any("reviewer.name: not allowed" in e for e in review_kit.validate_record(rec)))

    def test_kappa_perfect_and_chance(self):
        self.assertEqual(review_kit.cohen_kappa(["pass", "fail"], ["pass", "fail"]), 1.0)
        self.assertIsNone(review_kit.cohen_kappa(["pass", "pass"], ["pass", "pass"]))
        self.assertAlmostEqual(review_kit.cohen_kappa(["pass", "fail", "pass", "fail"], ["pass", "pass", "fail", "fail"]), 0.0)

    def test_agreement_matches_records_by_id(self):
        rows = review_kit.read_jsonl(ROOT / "examples" / "sample.jsonl")
        second = [(n, json.loads(json.dumps(r))) for n, r in rows]
        second[0][1]["verdict"] = "accept"
        out = review_kit.agreement(rows, second)
        self.assertEqual(out["shared_records"], 3)
        self.assertAlmostEqual(out["checks"]["verdict"]["percent_agreement"], 0.667)
        self.assertEqual(out["checks"]["privacy"]["percent_agreement"], 1.0)


if __name__ == "__main__":
    unittest.main()
