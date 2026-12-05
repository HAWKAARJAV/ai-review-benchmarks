import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from bench import baseline_claude, config
from bench.ledger import Ledger

KEY = config.load_key()


class FakeMessages:
    def __init__(self, text, stop="end_turn", fail=False):
        self.text, self.stop, self.fail, self.requests = text, stop, fail, []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        if self.fail:
            raise RuntimeError("rate limited")
        return SimpleNamespace(id="msg_test", model=kwargs["model"], stop_reason=self.stop,
                               content=[SimpleNamespace(type="text", text=self.text)],
                               usage=SimpleNamespace(model_dump=lambda: {"input_tokens": 1}))


class BaselineTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        for target, value in (("bench.review.RUNS", self.root / "runs"), ("bench.baseline_claude.ROOT", self.root)):
            p = mock.patch(target, value)
            p.start()
            self.addCleanup(p.stop)
        self.ledger = Ledger(self.root / "runs" / "ledger.jsonl")

    def test_input_matches_condition_and_hides_the_answer_key(self):
        code = baseline_claude.build_input(KEY, "04", "code")
        snap = baseline_claude.build_input(KEY, "04", "snapshot")
        self.assertIn("DROP COLUMN legacy_format", code)
        self.assertNotIn("workers-17", code)
        self.assertIn("workers-17", snap)
        for text in (code, snap):
            self.assertNotIn("D04", text)
            self.assertNotIn("answer_key", text)
            self.assertNotIn("aws/deploy.py", text)  # app-only, like the run repositories

    def test_file_names_with_spaces_stay_whole(self):
        shown = []

        def fake_git(*args, **_):
            if args[0] == "ls-tree":
                self.assertIn("-z", args)
                return SimpleNamespace(stdout="docs/release notes.md\0reports.py\0")
            if args[0] == "show":
                shown.append(args[1].split(":", 1)[1])
            return SimpleNamespace(stdout="")
        with mock.patch("bench.gitrefs.ensure_commits"), mock.patch("bench.gitrefs.git", fake_git):
            baseline_claude.build_input(KEY, "01", "code")
        self.assertEqual(shown, ["docs/release notes.md", "reports.py"])

    def test_review_is_stored_and_resumable(self):
        client = SimpleNamespace(messages=FakeMessages("reports.py:45 skips tied rows"))
        baseline_claude.run(KEY, self.ledger, "code", ["01"], client=client, echo=lambda *_: None)
        state = self.ledger.attempts()["code/claude-baseline/01/r1"]
        self.assertEqual((state["status"], state["model"]), ("completed", "claude-opus-5-5"))
        raw = json.loads((self.root / state["raw"]).read_text())
        self.assertEqual(raw["items"][0]["body"], "reports.py:45 skips tied rows")
        request = client.messages.requests[0]
        self.assertEqual(request["output_config"], {"effort": "high"})
        self.assertNotIn("fallbacks", request)
        baseline_claude.run(KEY, self.ledger, "code", ["01"], client=client, echo=lambda *_: None)
        self.assertEqual(len(client.messages.requests), 1)  # completed attempts are not re-run

    def test_errors_and_truncation_are_recorded_not_hidden(self):
        baseline_claude.run(KEY, self.ledger, "code", ["01"],
                            client=SimpleNamespace(messages=FakeMessages("", fail=True)), echo=lambda *_: None)
        baseline_claude.run(KEY, self.ledger, "code", ["02"],
                            client=SimpleNamespace(messages=FakeMessages("cut", stop="max_tokens")), echo=lambda *_: None)
        states = self.ledger.attempts()
        self.assertEqual(states["code/claude-baseline/01/r1"]["status"], "error")
        self.assertEqual(states["code/claude-baseline/02/r1"]["status"], "error")


if __name__ == "__main__":
    unittest.main()
