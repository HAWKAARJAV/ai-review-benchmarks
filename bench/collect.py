"""Collect each requested attempt's first response from GitHub.

Safe to re-run: terminal attempts are skipped unless --force is given, and an
attempt whose window is still open is left as requested.
"""

from datetime import datetime, timezone

from bench import review
from bench.config import ROOT
from bench.github import gh_get, gh_graphql, gh_paged
from bench.ledger import TERMINAL, now, parse_id
from bench.prepare import pr_body

BODY_EDITS = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) { pullRequest(number: $number) {
    userContentEdits(first: 50) { nodes { editedAt editor { login } } } } } }"""


def collect_attempt(attempt, state, runner, at=None):
    at = at or datetime.now(timezone.utc)
    repo, number = state["repo"], state["pr_number"]
    pr = gh_get(f"repos/{repo}/pulls/{number}", runner)
    reviews = gh_paged(f"repos/{repo}/pulls/{number}/reviews", runner)
    review_comments = gh_paged(f"repos/{repo}/pulls/{number}/comments", runner)
    issue_comments = gh_paged(f"repos/{repo}/issues/{number}/comments", runner)
    owner, name = repo.split("/")
    edits = gh_graphql(BODY_EDITS, runner, owner=owner, name=name, number=number)
    pull = ((edits.get("data") or {}).get("repository") or {}).get("pullRequest") or {}
    body_edits = (pull.get("userContentEdits") or {}).get("nodes") or []
    check_runs = gh_get(f"repos/{repo}/commits/{pr['head']['sha']}/check-runs", runner).get("check_runs", [])
    meta = parse_id(attempt)
    original = pr_body(meta["case"], meta["condition"])
    normalized = review.normalize_github(pr, reviews, review_comments, issue_comments,
                                         body_edits, check_runs, original)
    payload = {"attempt": attempt, "source": "github", "collected_at": now(), **normalized,
               "github_raw": {"pr": pr, "reviews": reviews, "review_comments": review_comments,
                              "issue_comments": issue_comments, "body_edits": body_edits,
                              "check_runs": check_runs, "posted_body": original}}
    if normalized["pr"]["head_sha"] != state["head_sha"]:
        status = "invalid"
    elif review.in_window(normalized):
        status = "completed" if review.window_closed(normalized, at) else None
    else:
        status = "no_response" if review.window_closed(normalized, at) else None
    return payload, status


def collect(ledger, runner, provider=None, force=False, at=None, echo=print):
    done = []
    for attempt, state in sorted(ledger.attempts().items()):
        if provider and state["provider"] != provider:
            continue
        if state.get("source") == "api" or "repo" not in state:
            continue
        if state.get("status") in TERMINAL and not force:
            continue
        payload, status = collect_attempt(attempt, state, runner, at)
        if status is None:
            echo(f"{attempt}: review window still open, try again later")
            continue
        path, digest = review.save_raw(attempt, payload)
        first = review.in_window(payload)
        ledger.record(attempt, status=status, raw=str(path.relative_to(ROOT)),
                      raw_sha256=digest,
                      first_response_at=first[0]["created_at"] if first else None,
                      authors=sorted({i["author"] for i in first}))
        echo(f"{attempt}: {status}")
        done.append(attempt)
    return done
