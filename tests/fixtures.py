"""Synthetic GitHub payloads for harness tests. Not real reviewer output."""

OWNER = "someone"
OPENED = "2026-12-05T10:00:00Z"


def user(login, kind="Bot"):
    return {"login": login, "type": kind}


def pr(head_sha="h" * 40, created=OPENED):
    return {"created_at": created, "head": {"sha": head_sha}, "html_url": "https://github.com/x/y/pull/1",
            "base": {"repo": {"owner": {"login": OWNER}}}}


def review(id_, body, at, login="reviewer[bot]"):
    return {"id": id_, "user": user(login), "submitted_at": at, "body": body, "state": "COMMENTED",
            "html_url": f"https://github.com/x/y/pull/1#pullrequestreview-{id_}"}


def inline(id_, body, at, path="reports.py", line=45, login="reviewer[bot]", updated=None):
    return {"id": id_, "user": user(login), "created_at": at, "updated_at": updated or at, "body": body,
            "path": path, "line": line, "commit_id": "h" * 40,
            "html_url": f"https://github.com/x/y/pull/1#discussion_r{id_}"}


def comment(id_, body, at, login="reviewer[bot]"):
    return {"id": id_, "user": user(login), "created_at": at, "updated_at": at, "body": body,
            "html_url": f"https://github.com/x/y/pull/1#issuecomment-{id_}"}
