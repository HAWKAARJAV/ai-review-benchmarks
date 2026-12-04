import tempfile
import unittest
from pathlib import Path

from unittest import mock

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

    def test_execute_fetches_pinned_commits_before_creating_the_repo(self):
        order = []

        class Recording:
            execute = True

            def run(self, cmd):
                order.append(cmd[:3])
                return ""
        with mock.patch("bench.gitrefs.ensure_commits", lambda key: order.append("fetch")):
            prepare.prepare_repo(KEY, "greptile", "snapshot", "me", Recording())
        self.assertEqual(order[0], "fetch")
        self.assertEqual(order[1], ["gh", "repo", "create"])
        with mock.patch("bench.gitrefs.ensure_commits", side_effect=AssertionError("dry run must not fetch")):
            prepare.prepare_repo(KEY, "greptile", "snapshot", "me", Runner(execute=False, echo=lambda *_: None))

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

    def test_retry_reopens_only_failed_attempts_and_links_the_old_pr(self):
        ledger = Ledger(Path(tempfile.mkdtemp()) / "l.jsonl")
        ledger.record("snapshot/gemini/04/r1", status="requested", pr_number=1, pr_url="https://x/pull/1")
        ledger.record("snapshot/gemini/04/r1", status="error", note="no response, setup incomplete")
        ledger.record("snapshot/gemini/05/r1", status="completed", pr_number=2)
        ledger.record("snapshot/gemini/06/r1", status="requested", pr_number=3)

        class Fake(Runner):
            def run(self, cmd, input_text=None):
                self.log.append(cmd)
                return "https://github.com/me/rb-gemini-snapshot/pull/4\n" if cmd[:3] == ["gh", "pr", "create"] else ""

        runner = Fake(execute=True)
        opened = prepare.open_prs(KEY, "gemini", "snapshot", "me", runner, ledger, retry=True)
        self.assertEqual(opened, ["snapshot/gemini/04/r1"])
        self.assertEqual(runner.log[0], ["gh", "pr", "close", "1", "-R", "me/rb-gemini-snapshot"])
        state = ledger.attempts()["snapshot/gemini/04/r1"]
        self.assertEqual((state["status"], state["pr_number"], state["retry_of"]),
                         ("requested", 4, "https://x/pull/1"))
        self.assertEqual([h["status"] for h in state["history"]], ["requested", "error", "requested"])
        # The failed try's note stays in the history but no longer describes the new PR.
        self.assertIsNone(state.get("note"))
        self.assertEqual(state["history"][1]["note"], "no response, setup incomplete")
        # Without --retry nothing is reopened.
        self.assertEqual(prepare.open_prs(KEY, "gemini", "snapshot", "me", Fake(execute=True), ledger), [])

    def test_snapshot_only_reaches_snapshot_prs(self):
        self.assertNotIn("Deployment snapshot", prepare.pr_body("04", "code"))
        self.assertIn('"workers-17"', prepare.pr_body("04", "snapshot"))


class CiSmokeCleanupTest(unittest.TestCase):
    def test_failed_worktree_add_removes_the_scratch_directory(self):
        from bench import verify_key
        scratch = Path(tempfile.mkdtemp())

        def fake_git(*args, **_):
            if args[:2] == ("worktree", "add"):
                raise RuntimeError("worktree add failed")
        with mock.patch("bench.verify_key.tempfile.mkdtemp", return_value=str(scratch)), \
                mock.patch("bench.gitrefs.git", fake_git):
            with self.assertRaises(RuntimeError):
                verify_key.ci_smoke("01")
        self.assertFalse(scratch.exists())


class ExclusivityTest(unittest.TestCase):
    def test_a_probe_failing_on_another_defect_case_is_reported(self):
        from bench.verify_key import other_failures
        row = {"base": True, "01": False, "02": True, "03": False, "07": True}
        self.assertEqual(other_failures(row, "01"), ["03"])
        self.assertEqual(other_failures({**row, "03": True}, "01"), [])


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
