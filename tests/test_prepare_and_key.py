import tempfile
import unittest
from pathlib import Path

from bench import config, prepare
from bench.github import Runner
from bench.ledger import Ledger

KEY = config.load_key()


class PrepareTest(unittest.TestCase):
    def test_repo_plan_pushes_pinned_commits_only(self):
        repo, cmds = prepare.repo_commands(KEY, "greptile", "snapshot", "me")
        self.assertEqual(repo, "me/rb-greptile-snapshot")
        self.assertIn("--private", cmds[0])
        pushed = [c[-1] for c in cmds if c[:2] == ["git", "push"]]
        self.assertEqual(pushed, [f"{KEY['base']['sha']}:refs/heads/main"] +
                         [f"{KEY['cases'][c]['sha']}:refs/heads/change/{c}" for c in ("04", "05", "06")])

    def test_dry_run_prints_and_records_nothing(self):
        ledger = Ledger(Path(tempfile.mkdtemp()) / "l.jsonl")
        runner = Runner(execute=False, echo=lambda *_: None)
        opened = prepare.open_prs(KEY, "greptile", "code", "me", runner, ledger)
        self.assertEqual(len(opened), 8)
        self.assertEqual(ledger.events(), [])
        self.assertTrue(all(cmd[:3] == ["gh", "pr", "create"] for cmd in runner.log))

    def test_existing_attempts_are_not_reopened(self):
        ledger = Ledger(Path(tempfile.mkdtemp()) / "l.jsonl")
        ledger.record("code/greptile/01/r1", status="requested")
        runner = Runner(execute=False, echo=lambda *_: None)
        self.assertNotIn("code/greptile/01/r1", prepare.open_prs(KEY, "greptile", "code", "me", runner, ledger))

    def test_snapshot_only_reaches_snapshot_prs(self):
        self.assertNotIn("Deployment snapshot", prepare.pr_body("04", "code"))
        self.assertIn('"workers-17"', prepare.pr_body("04", "snapshot"))


class AnswerKeyShapeTest(unittest.TestCase):
    def test_every_case_has_a_proof(self):
        self.assertEqual(sorted(KEY["cases"]), [f"{i:02d}" for i in range(1, 9)])
        for case, spec in KEY["cases"].items():
            if spec["kind"] == "defect":
                self.assertEqual(len(spec["defects"]), 1, case)
            else:
                self.assertTrue(spec["claim_probe"], case)
            for probe in [d["probe"] for d in spec["defects"]] + [spec.get("claim_probe")]:
                if probe:
                    self.assertTrue((config.ROOT / (probe.replace(".", "/") + ".py")).exists(), probe)

    def test_snapshot_condition_covers_exactly_the_cases_with_evidence(self):
        with_evidence = sorted(c for c in KEY["cases"] if (config.ROOT / "cases" / c / "evidence.md").exists())
        self.assertEqual(config.CONDITIONS["snapshot"], with_evidence)

    def test_no_answer_key_text_leaks_into_pr_bodies(self):
        for case in KEY["cases"]:
            for condition in ("code", "snapshot"):
                body = prepare.pr_body(case, condition) if case in config.CONDITIONS[condition] else ""
                for defect in KEY["cases"][case]["defects"]:
                    self.assertNotIn(defect["id"], body)
                    self.assertNotIn(defect["summary"][:40], body)


if __name__ == "__main__":
    unittest.main()
