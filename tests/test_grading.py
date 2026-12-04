import tempfile
import unittest
from pathlib import Path

from bench import config, grading, match

KEY = config.load_key()


def claim(cid, attempt="code/p/01/r1", body="", path=None, line=None):
    return {"claim_id": cid, "attempt": attempt, "body": body, "path": path, "line": line}


class MatchTest(unittest.TestCase):
    def test_location_and_signals_suggest_the_defect(self):
        c = claim("a", body="Rows with the same timestamp get skipped at the page boundary",
                  path="reports.py", line=45)
        top = match.suggest(c, KEY["cases"]["01"])[0]
        self.assertEqual(top["defect"], "D01")
        self.assertTrue(top["located"])

    def test_unrelated_claim_gets_no_suggestion(self):
        c = claim("a", body="Consider a docstring", path="console.py", line=3)
        self.assertEqual(match.suggest(c, KEY["cases"]["01"]), [])

    def test_correct_case_has_nothing_to_suggest(self):
        self.assertEqual(match.suggest(claim("a", body="skip ties"), KEY["cases"]["08"]), [])


class BlindSheetTest(unittest.TestCase):
    def test_provider_names_are_hidden_and_order_is_reproducible(self):
        claims = [claim(f"c{i}", attempt=f"code/{p}/01/r1", body="x") for i, p in enumerate(["greptile", "proofline"] * 3)]
        sheet = grading.grade_sheet(claims, KEY)
        text = repr(sheet)
        self.assertNotIn("greptile", text)
        self.assertNotIn("proofline", text)
        self.assertEqual(sheet, grading.grade_sheet(claims, KEY))
        self.assertEqual(len({r["reviewer"] for r in sheet}), 2)

    def test_provider_names_inside_bodies_are_redacted(self):
        c = claim("a", attempt="code/greptile/01/r1",
                  body="Reviewed by Greptile. See https://app.greptile.com/x and proofline.sh, CodeRabbit")
        body = grading.grade_sheet([c], KEY)[0]["body"]
        for name in ("greptile", "proofline", "coderabbit"):
            self.assertNotIn(name, body.lower())


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.claims = {"a": claim("a"), "b": claim("b", attempt="code/p/08/r1")}

    def problems(self, *labels, root=config.ROOT):
        rows = [{"_line": i + 1, **row} for i, row in enumerate(labels)]
        return grading.validate_labels(rows, self.claims, KEY, root)

    def test_good_labels_pass(self):
        self.assertEqual(self.problems({"claim_id": "a", "label": "hit", "defect": "D01", "reason": "names ties"},
                                       {"claim_id": "b", "label": "non_defect", "reason": "praise"}), [])

    def test_hit_must_name_a_defect_of_that_case(self):
        self.assertTrue(self.problems({"claim_id": "a", "label": "hit", "defect": "D03", "reason": "r"}))
        self.assertTrue(self.problems({"claim_id": "b", "label": "hit", "defect": "D01", "reason": "r"}))

    def test_reason_unknown_label_unknown_claim_and_double_label(self):
        self.assertTrue(self.problems({"claim_id": "a", "label": "hit", "defect": "D01"}))
        self.assertTrue(self.problems({"claim_id": "a", "label": "great", "reason": "r"}))
        self.assertTrue(self.problems({"claim_id": "zz", "label": "non_defect", "reason": "r"}))
        self.assertTrue(self.problems({"claim_id": "a", "label": "non_defect", "reason": "r"},
                                      {"claim_id": "a", "label": "unsupported", "reason": "r"}))

    def test_split_parts_may_carry_different_labels(self):
        self.assertEqual(self.problems({"claim_id": "a", "part": 1, "label": "hit", "defect": "D01", "reason": "r"},
                                       {"claim_id": "a", "part": 2, "label": "unsupported", "reason": "r"}), [])

    def test_valid_extra_needs_an_existing_extra_probe(self):
        root = Path(tempfile.mkdtemp())
        (root / "probes" / "extra").mkdir(parents=True)
        (root / "probes" / "extra" / "test_x.py").write_text("")
        ok = {"claim_id": "a", "label": "valid_extra", "probe": "probes.extra.test_x", "reason": "r"}
        self.assertEqual(self.problems(ok, root=root), [])
        self.assertTrue(self.problems({**ok, "probe": "probes.extra.test_missing"}, root=root))
        self.assertTrue(self.problems({**ok, "probe": "probes.test_d01_history_ties"}, root=root))
        for bad in (None, 5, ["probes.extra.test_x"]):  # reported as invalid, never a crash
            self.assertTrue(self.problems({**ok, "probe": bad}, root=root))


if __name__ == "__main__":
    unittest.main()
