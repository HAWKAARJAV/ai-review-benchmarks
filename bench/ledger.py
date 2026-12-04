"""Append-only attempt ledger.

Every state change is one JSON line. The current state of an attempt is the
merge of its events in order, so an interrupted run can be resumed by reading
the file again, and a repeated event (a second webhook delivery, a re-run of a
collector) updates the same attempt instead of creating a new one.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

STATUSES = {"requested", "completed", "no_response", "quota", "error", "invalid", "unattempted"}
TERMINAL = {"completed", "no_response", "quota", "error", "invalid"}


def attempt_id(condition, provider, case, repeat=1):
    return f"{condition}/{provider}/{case}/r{repeat}"


def parse_id(value):
    condition, provider, case, repeat = value.split("/")
    return {"condition": condition, "provider": provider, "case": case, "repeat": int(repeat[1:])}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Ledger:
    def __init__(self, path):
        self.path = Path(path)

    def events(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def record(self, attempt, **fields):
        status = fields.get("status")
        if status is not None and status not in STATUSES:
            raise ValueError(f"unknown status {status!r}")
        parse_id(attempt)
        event = {"attempt": attempt, "at": fields.pop("at", None) or now(), **fields}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as handle:
            handle.write(json.dumps(event, sort_keys=True) + "\n")
        return event

    def attempts(self):
        """Current state per attempt: later events override earlier fields."""
        state = {}
        for event in self.events():
            merged = state.setdefault(event["attempt"], {**parse_id(event["attempt"]), "history": []})
            merged["history"].append({"at": event["at"], "status": event.get("status"),
                                     **({"note": event["note"]} if event.get("note") else {})})
            merged.update({k: v for k, v in event.items() if k not in ("attempt",)})
        return state

    def pending(self):
        return {key: value for key, value in self.attempts().items() if value.get("status") == "requested"}
