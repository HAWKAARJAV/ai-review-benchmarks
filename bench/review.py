"""One review as stored on disk, the first-response window, and claim extraction.

raw.json holds the untouched provider payloads under "github_raw" (or
"api_raw" for the baseline) plus a normalized "items" list. Claims are derived
from items only, so a score can always be traced back to the original comment.
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from bench.config import RUNS, WINDOW_MINUTES


def ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def raw_path(attempt):
    return RUNS / attempt / "raw.json"


def claims_path(attempt):
    return RUNS / attempt / "claims.jsonl"


def added_text(original, final):
    """The part of the PR description a reviewer added to what we posted."""
    original, final = (original or "").strip(), (final or "").strip()
    return final[len(original):].strip() if final.startswith(original) else final


def normalize_github(pr, reviews, review_comments, issue_comments,
                     body_edits=(), check_runs=(), original_body=None):
    items = []
    # Some reviewers (e.g. Greptile) write their summary into the PR description.
    # GitHub keeps who edited it; anything added by someone other than the owner counts.
    edits = sorted((e for e in body_edits if e and e.get("editor")), key=lambda e: e["editedAt"])
    owner = pr["base"]["repo"]["owner"]["login"]
    reviewer_edits = [e for e in edits if e["editor"]["login"] != owner]
    if reviewer_edits and original_body is not None:
        text = added_text(original_body, pr.get("body"))
        if text:
            items.append({"kind": "pr_body_edit", "id": f"body-{pr.get('number')}",
                          "author": reviewer_edits[-1]["editor"]["login"], "author_type": "Bot",
                          "created_at": reviewer_edits[0]["editedAt"], "updated_at": reviewer_edits[-1]["editedAt"],
                          "body": text, "path": None, "line": None, "url": pr["html_url"]})
    for run in check_runs:
        output = run.get("output") or {}
        text = "\n\n".join(t for t in (output.get("title"), output.get("summary"), output.get("text")) if t)
        items.append({"kind": "check_run", "id": run["id"], "author": (run.get("app") or {}).get("slug", "?"),
                      "author_type": "App", "created_at": run.get("completed_at") or run.get("started_at"),
                      "updated_at": run.get("completed_at"), "body": text, "path": None, "line": None,
                      "url": run.get("html_url")})
    for r in reviews:
        items.append({"kind": "review", "id": r["id"], "author": r["user"]["login"],
                      "author_type": r["user"].get("type"), "created_at": r.get("submitted_at"),
                      "updated_at": r.get("submitted_at"), "body": r.get("body") or "",
                      "state": r.get("state"), "path": None, "line": None, "url": r.get("html_url")})
    for c in review_comments:
        items.append({"kind": "review_comment", "id": c["id"], "author": c["user"]["login"],
                      "author_type": c["user"].get("type"), "created_at": c["created_at"],
                      "updated_at": c.get("updated_at"), "body": c.get("body") or "",
                      "path": c.get("path"), "line": c.get("line") or c.get("original_line"),
                      "commit": c.get("commit_id"), "url": c.get("html_url")})
    for c in issue_comments:
        items.append({"kind": "issue_comment", "id": c["id"], "author": c["user"]["login"],
                      "author_type": c["user"].get("type"), "created_at": c["created_at"],
                      "updated_at": c.get("updated_at"), "body": c.get("body") or "",
                      "path": None, "line": None, "url": c.get("html_url")})
    return {"pr": {"created_at": pr["created_at"], "head_sha": pr["head"]["sha"],
                   "url": pr["html_url"], "owner_login": pr["base"]["repo"]["owner"]["login"]},
            "items": sorted(items, key=lambda i: (i["created_at"] or "", str(i["id"])))}


def in_window(review, window_minutes=WINDOW_MINUTES):
    """Items by anyone but the repository owner, created inside the review window."""
    opened = ts(review["pr"]["created_at"])
    end = opened + timedelta(minutes=window_minutes)
    owner = review["pr"]["owner_login"]
    kept = []
    for item in review["items"]:
        if item["author"] == owner or not item["created_at"]:
            continue
        if ts(item["created_at"]) <= end:
            edited = bool(item.get("updated_at")) and ts(item["updated_at"]) > end
            kept.append({**item, "edited_after_window": edited})
    return kept


def window_closed(review, at, window_minutes=WINDOW_MINUTES):
    return at >= ts(review["pr"]["created_at"]) + timedelta(minutes=window_minutes)


def claim_id(attempt, item):
    return hashlib.sha1(f"{attempt}|{item['kind']}|{item['id']}".encode()).hexdigest()[:12]


def extract_claims(attempt, review, window_minutes=WINDOW_MINUTES):
    """One candidate claim per non-empty in-window item. A grader may split a
    long body into several claims by labelling it with part numbers."""
    claims = []
    for item in in_window(review, window_minutes):
        if not item["body"].strip():
            continue  # an empty APPROVE/COMMENT shell asserts nothing
        claims.append({"claim_id": claim_id(attempt, item), "attempt": attempt,
                       "source_kind": item["kind"], "source_id": item["id"],
                       "source_url": item.get("url"), "author": item["author"],
                       "path": item.get("path"), "line": item.get("line"),
                       "edited_after_window": item["edited_after_window"],
                       "body": item["body"]})
    return claims


def write_claims(attempt, claims):
    path = claims_path(attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(c, sort_keys=True) + "\n" for c in claims))
    return path


def load_claims(attempt):
    path = claims_path(attempt)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def save_raw(attempt, payload):
    path = raw_path(attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    path.write_text(text)
    return path, hashlib.sha256(text.encode()).hexdigest()


def load_raw(attempt):
    path = raw_path(attempt)
    return json.loads(path.read_text()) if path.exists() else None
