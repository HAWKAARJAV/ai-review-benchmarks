"""Paths, pinned constants and loaders shared by every command."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_PATH = ROOT / "benchmark" / "answer_key.json"
PROVIDERS_PATH = ROOT / "benchmark" / "providers.json"
RUNS = ROOT / "runs"
LEDGER_PATH = RUNS / "ledger.jsonl"
GRADING = ROOT / "grading"
LABELS_PATH = GRADING / "labels.jsonl"
RESULTS = ROOT / "results"

# Fixed by benchmark/protocol.md before the first run.
WINDOW_MINUTES = 60
CONDITIONS = {
    "code": ["01", "02", "03", "04", "05", "06", "07", "08"],
    "snapshot": ["04", "05", "06"],
}
LABELS = {"hit", "partial", "valid_extra", "unsupported", "non_defect", "duplicate"}
BLIND_SEED = "frozen-2026-12-04"


def load_json(path):
    return json.loads(Path(path).read_text())


def load_key(path=KEY_PATH):
    return load_json(path)


def load_providers(path=PROVIDERS_PATH):
    return load_json(path)["providers"]


def run_repo_name(provider, condition):
    return f"rb-{provider}-{condition}"
