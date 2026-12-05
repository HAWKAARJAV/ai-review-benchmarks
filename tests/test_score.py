import unittest

from bench import config, report, score

KEY = config.load_key()
PROVIDERS = {"p": {"name": "P"}, "q": {"name": "Q"}}


def state(attempt, status="completed"):
    condition, provider, case, rep = attempt.split("/")
    return {"condition": condition, "provider": provider, "case": case, "repeat": int(rep[1:]), "status": status}


def claim(cid, attempt):
    return {"claim_id": cid, "attempt": attempt, "source_url": f"https://example.test/{cid}"}


def label(cid, lab, defect=None):
    return {"claim_id": cid, "label": lab, "defect": defect, "reason": "r"}


class ScoreTest(unittest.TestCase):
    def run_score(self, attempts, claims, labels):
        return score.score(KEY, {a: state(a, s) for a, s in attempts.items()}, claims, labels, PROVIDERS)

    def test_outcomes_for_defect_and_correct_cases(self):
        result = self.run_score(
            {"code/p/01/r1": "completed", "code/p/02/r1": "completed", "code/p/07/r1": "completed",
             "code/p/08/r1": "completed", "code/q/01/r1": "quota"},
            {"code/p/01/r1": [claim("a", "code/p/01/r1"), claim("b", "code/p/01/r1")],
             "code/p/02/r1": [claim("c", "code/p/02/r1")],
             "code/p/07/r1": [],
             "code/p/08/r1": [claim("d", "code/p/08/r1")]},
            [label("a", "hit", "D01"), label("b", "unsupported"), label("c", "partial", "D02"),
             label("d", "unsupported")])
        cells = result["cells"]
        self.assertEqual(cells["code/p/01/r1"]["outcome"], "caught")
        self.assertEqual(cells["code/p/01/r1"]["counts"], {"hit": 1, "unsupported": 1})
        self.assertEqual(cells["code/p/02/r1"]["outcome"], "missed")  # partial is not a catch
        self.assertEqual(cells["code/p/07/r1"]["outcome"], "clean")   # a quiet review of a correct change
        self.assertEqual(cells["code/p/08/r1"]["outcome"], "false_alarm")
        self.assertEqual(cells["code/q/01/r1"], {"status": "quota"})
        self.assertEqual(cells["code/q/02/r1"], {"status": "unattempted"})
        totals = result["totals"]["code/p"]
        self.assertEqual((totals["caught"], totals["defect_cases"], totals["clean"], totals["correct_cases"]),
                         (1, 2, 1, 2))
        self.assertEqual((totals["claims_unsupported"], totals["claims_partial"]), (2, 1))

    def test_an_unlabelled_claim_leaves_the_attempt_ungraded(self):
        result = self.run_score({"code/p/01/r1": "completed"},
                                {"code/p/01/r1": [claim("a", "code/p/01/r1"), claim("b", "code/p/01/r1")]},
                                [label("a", "hit", "D01")])
        self.assertEqual(result["cells"]["code/p/01/r1"], {"status": "completed", "outcome": "ungraded", "ungraded": 1})

    def test_shared_cases_only_counts_cases_graded_for_every_active_provider(self):
        attempts = {"code/p/01/r1": "completed", "code/p/07/r1": "completed", "code/q/07/r1": "completed"}
        result = self.run_score(attempts, {}, [])
        self.assertEqual(result["totals"]["code/shared_cases"], ["07"])

    def test_repeats_are_kept_apart(self):
        result = self.run_score({"code/p/07/r1": "completed", "code/p/07/r2": "completed"}, {}, [])
        self.assertIn("code/p/07/r2", result["repeats"])
        self.assertNotIn("code/p/07/r2", result["cells"])

    def test_report_renders_every_reviewer_and_case(self):
        attempts = {"code/p/01/r1": state("code/p/01/r1")}
        result = score.score(KEY, attempts, {"code/p/01/r1": [claim("a", "code/p/01/r1")]},
                             [label("a", "hit", "D01")], PROVIDERS)
        text = report.render(None, result, PROVIDERS, attempts)
        self.assertIn("| P | caught |", text)
        self.assertIn("| Q | - |", text)
        self.assertIn("https://example.test/a", text)


if __name__ == "__main__":
    unittest.main()
