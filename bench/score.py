"""Turn labelled claims into case outcomes and per-provider counts."""

from collections import Counter, defaultdict

from bench.config import CONDITIONS


def attempt_outcome(spec, state, claims, labels_by_claim):
    status = state.get("status", "unattempted") if state else "unattempted"
    if status != "completed":
        return {"status": status}
    labels = []
    for claim in claims:
        rows = labels_by_claim.get(claim["claim_id"])
        if not rows:
            return {"status": "completed", "outcome": "ungraded",
                    "ungraded": sum(1 for c in claims if c["claim_id"] not in labels_by_claim)}
        labels += [{**row, "source_url": claim.get("source_url")} for row in rows]
    counts = Counter(row["label"] for row in labels)
    hits = [row for row in labels if row["label"] == "hit"]
    if spec["kind"] == "defect":
        outcome = "caught" if hits else "missed"
    else:
        outcome = "false_alarm" if counts["unsupported"] else "clean"
    return {"status": "completed", "outcome": outcome, "counts": dict(counts),
            "evidence": [{"claim_id": r["claim_id"], "label": r["label"], "defect": r.get("defect"),
                          "reason": r["reason"], "source_url": r.get("source_url")}
                         for r in labels if r["label"] in ("hit", "partial", "unsupported", "valid_extra")]}


def score(key, attempts, claims_by_attempt, labels, providers):
    labels_by_claim = defaultdict(list)
    for row in labels:
        labels_by_claim[row["claim_id"]].append(row)
    cells = {}
    for condition, cases in CONDITIONS.items():
        for provider in providers:
            for case in cases:
                attempt = f"{condition}/{provider}/{case}/r1"
                cells[attempt] = attempt_outcome(key["cases"][case], attempts.get(attempt),
                                                 claims_by_attempt.get(attempt, []), labels_by_claim)
    repeats = {a: attempt_outcome(key["cases"][s["case"]], s, claims_by_attempt.get(a, []), labels_by_claim)
               for a, s in attempts.items() if s["repeat"] > 1}
    return {"cells": cells, "repeats": repeats, "totals": totals(key, cells, providers)}


def totals(key, cells, providers):
    out = {}
    for condition, cases in CONDITIONS.items():
        graded = {p: {c for c in cases if cells[f"{condition}/{p}/{c}/r1"].get("outcome") not in (None, "ungraded")}
                  for p in providers}
        active = [p for p in providers if graded[p]]
        shared = sorted(set.intersection(*(graded[p] for p in active))) if active else []
        for provider in providers:
            row = Counter()
            for case in cases:
                cell = cells[f"{condition}/{provider}/{case}/r1"]
                row[f"status_{cell['status']}"] += 1
                outcome = cell.get("outcome")
                if outcome in (None, "ungraded"):
                    row["ungraded"] += outcome == "ungraded"
                    continue
                row[outcome] += 1
                row["defect_cases" if key["cases"][case]["kind"] == "defect" else "correct_cases"] += 1
                for label, n in cell["counts"].items():
                    row[f"claims_{label}"] += n
            out[f"{condition}/{provider}"] = dict(row)
        out[f"{condition}/shared_cases"] = shared
    return out
