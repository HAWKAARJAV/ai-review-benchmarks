"""Suggest which answer-key defect a claim might be about.

This is a hint for the grader, never a label: location overlap plus keyword
signals from the answer key. The grader's label in grading/labels.jsonl is the
only thing the score reads.
"""

import re

LINE_SLACK = 3


def location_match(claim, defect):
    if not claim.get("path") or claim["path"] != defect["file"]:
        return False
    if claim.get("line") is None:
        return True
    start, end = defect["lines"]
    return start - LINE_SLACK <= claim["line"] <= end + LINE_SLACK


def signal_hits(text, defect):
    lowered = text.lower()
    return [s for s in defect.get("signals", []) if re.search(s, lowered)]


def suggest(claim, case_spec):
    suggestions = []
    for defect in case_spec.get("defects", []):
        located = location_match(claim, defect)
        hits = signal_hits(claim.get("body", ""), defect)
        score = (1.0 if located else 0.0) + 0.5 * min(len(hits), 4)
        if score > 0:
            suggestions.append({"defect": defect["id"], "score": score,
                                "located": located, "signals": hits})
    return sorted(suggestions, key=lambda s: -s["score"])
