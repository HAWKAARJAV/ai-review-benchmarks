"""A plain-LLM baseline: one Claude call with a fixed prompt per attempt.

It sees what a GitHub review app would see on the run repository: the PR
title and description (with the snapshot in the snapshot condition), the diff,
and the app files at the head commit. Nothing from this harness.

Needs `pip install anthropic` and credentials (ANTHROPIC_API_KEY, or a
profile from `ant auth login`). Server-side model fallbacks are deliberately
off: a fallback would change which model wrote the review.
"""

from datetime import datetime, timezone

from bench import gitrefs, review
from bench.config import CONDITIONS, ROOT
from bench.ledger import attempt_id, now
from bench.prepare import pr_body, pr_title

PROVIDER = "claude-baseline"
MODEL = "claude-opus-5-5"
EFFORT = "high"
MAX_TOKENS = 16000
PROMPT = (ROOT / "bench" / "prompts" / "baseline.md").read_text()


def build_input(key, case, condition):
    gitrefs.ensure_commits(key)  # a fresh clone does not have the pinned upstream commits
    head, base = key["cases"][case]["sha"], key["base"]["sha"]
    diff = gitrefs.git("diff", base, head).stdout
    files = [n for n in gitrefs.git("ls-tree", "-r", "-z", "--name-only", head).stdout.split("\0") if n]
    sources = "\n\n".join(
        f"=== {name} ===\n" + gitrefs.git("show", f"{head}:{name}").stdout for name in files)
    return (f"# {pr_title(case)}\n\n{pr_body(case, condition)}\n"
            f"## Diff\n\n```diff\n{diff}```\n\n## Repository at the head commit\n\n{sources}")


def run(key, ledger, condition, cases=None, repeat=1, client=None, echo=print):
    if client is None:
        import anthropic  # optional dependency, only needed for this provider
        client = anthropic.Anthropic()
    done = []
    for case in cases or CONDITIONS[condition]:
        attempt = attempt_id(condition, PROVIDER, case, repeat)
        if ledger.attempts().get(attempt, {}).get("status") == "completed":
            continue
        started = now()
        user = build_input(key, case, condition)
        try:
            response = client.messages.create(
                model=MODEL, max_tokens=MAX_TOKENS, system=PROMPT,
                output_config={"effort": EFFORT},
                messages=[{"role": "user", "content": user}])
        except Exception as error:  # recorded, never hidden
            ledger.record(attempt, status="error", source="api", error=repr(error)[:500])
            echo(f"{attempt}: error {error!r}")
            continue
        text = "".join(b.text for b in response.content if b.type == "text")
        finished = now()
        item = {"kind": "issue_comment", "id": response.id, "author": PROVIDER, "author_type": "Bot",
                "created_at": finished, "updated_at": finished, "body": text, "path": None,
                "line": None, "url": None}
        payload = {"attempt": attempt, "source": "api", "collected_at": finished,
                   "pr": {"created_at": started, "head_sha": key["cases"][case]["sha"],
                          "url": None, "owner_login": "harness"},
                   "items": [item] if text.strip() else [],
                   "api_raw": {"model": response.model, "id": response.id,
                               "stop_reason": response.stop_reason,
                               "usage": response.usage.model_dump() if hasattr(response.usage, "model_dump") else None,
                               "prompt": PROMPT, "input_chars": len(user)}}
        path, digest = review.save_raw(attempt, payload)
        status = "completed" if response.stop_reason == "end_turn" else "error"
        ledger.record(attempt, status=status, source="api", model=response.model, effort=EFFORT,
                      base_sha=key["base"]["sha"], head_sha=key["cases"][case]["sha"],
                      stop_reason=response.stop_reason, raw=str(path.relative_to(ROOT)),
                      raw_sha256=digest, trigger="api_call")
        echo(f"{attempt}: {status}")
        done.append(attempt)
    return done
