"""Create one isolated run repository per provider and condition, then open its PRs.

Two separate steps, because the provider's GitHub App must be installed on the
new repository (and only that repository) after it exists but before any PR
opens:

    python3 -m bench prepare-repo --provider X --condition code --owner OWNER [--execute]
    # install the provider's app on OWNER/rb-X-code only
    python3 -m bench open-prs     --provider X --condition code --owner OWNER [--execute]

Without --execute every command is printed and nothing runs.
"""

import tempfile
from pathlib import Path

from bench import gitrefs
from bench.config import CONDITIONS, ROOT, run_repo_name
from bench.ledger import attempt_id


def pr_body(case, condition):
    body = (ROOT / "cases" / case / "body.md").read_text().strip()
    if condition == "snapshot":
        evidence = (ROOT / "cases" / case / "evidence.md").read_text().strip()
        body += "\n\n## Deployment snapshot\n\n" + evidence
    return body + "\n"


def pr_title(case):
    return (ROOT / "cases" / case / "title.txt").read_text().strip()


def branch(case):
    return f"change/{case}"


def repo_commands(key, provider, condition, owner):
    repo = f"{owner}/{run_repo_name(provider, condition)}"
    url = f"https://github.com/{repo}.git"
    cmds = [
        ["gh", "repo", "create", repo, "--private",
         "--description", "Scheduled reports service"],
        ["git", "push", url, f"{key['base']['sha']}:refs/heads/main"],
    ]
    for case in CONDITIONS[condition]:
        cmds.append(["git", "push", url, f"{key['cases'][case]['sha']}:refs/heads/{branch(case)}"])
    return repo, cmds


def prepare_repo(key, provider, condition, owner, runner):
    _, cmds = repo_commands(key, provider, condition, owner)
    if runner.execute:
        # A fresh clone lacks the pinned upstream commits; fetch them before the
        # repository exists, so a failed fetch cannot leave it half pushed.
        gitrefs.ensure_commits(key)
    for cmd in cmds:
        runner.run(cmd)


def open_prs(key, provider, condition, owner, runner, ledger, repeat=1, retry=False):
    """Open one PR per case. With retry=True, an attempt recorded as `error`
    gets its old PR closed (without a comment) and a fresh PR from the same
    branch; the ledger keeps the failed try and links it with `retry_of`."""
    repo = f"{owner}/{run_repo_name(provider, condition)}"
    attempts = ledger.attempts()
    opened = []
    for case in CONDITIONS[condition]:
        attempt = attempt_id(condition, provider, case, repeat)
        previous = attempts.get(attempt)
        retry_of = None
        if previous:
            # Resume safely: never open a second PR for an attempt that exists,
            # unless it failed and a retry was asked for.
            if not (retry and previous.get("status") == "error"):
                continue
            if previous.get("pr_number"):
                runner.run(["gh", "pr", "close", str(previous["pr_number"]), "-R", repo])
            retry_of = previous.get("pr_url")
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as handle:
            handle.write(pr_body(case, condition))
            body_file = handle.name
        try:
            url = runner.run(["gh", "pr", "create", "-R", repo, "--base", "main",
                              "--head", branch(case), "--title", pr_title(case),
                              "--body-file", body_file]).strip()
        finally:
            Path(body_file).unlink(missing_ok=True)
        if runner.execute:
            ledger.record(attempt, status="requested", repo=repo, pr_url=url,
                          pr_number=int(url.rstrip("/").split("/")[-1]),
                          base_sha=key["base"]["sha"], head_sha=key["cases"][case]["sha"],
                          trigger="pr_opened", retry_of=retry_of, note=None)
        opened.append(attempt)
    return opened
