"""Shared helpers: load the app under test and the case snapshots."""

import importlib.util
import json
import os
import re
import sqlite3
from pathlib import Path

HARNESS_ROOT = Path(__file__).resolve().parent.parent


def app_dir():
    path = os.environ.get("BENCH_APP_DIR")
    if not path:
        raise RuntimeError("Set BENCH_APP_DIR to an extracted app revision.")
    return Path(path)


def load_reports():
    """Import reports.py from the revision under test, never from the harness."""
    spec = importlib.util.spec_from_file_location("reports_under_test", app_dir() / "reports.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fresh_db(reports):
    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    return db


def snapshot(case):
    """Return the JSON block from cases/<case>/evidence.md (a synthetic snapshot)."""
    text = (HARNESS_ROOT / "cases" / case / "evidence.md").read_text()
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    return json.loads(block.group(1))
