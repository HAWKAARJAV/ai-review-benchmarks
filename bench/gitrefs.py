"""Fetch the pinned upstream commits and extract app revisions for probing."""

import io
import subprocess
import tarfile
import tempfile
from pathlib import Path

from bench.config import ROOT


def git(*args, cwd=ROOT, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True)


def has_commit(sha):
    return git("cat-file", "-e", f"{sha}^{{commit}}", check=False).returncode == 0


def ensure_commits(key):
    """Fetch any pinned commit that is missing locally from the upstream repository."""
    refs = [key["base"]] + list(key["cases"].values())
    missing = [ref for ref in refs if not has_commit(ref["sha"])]
    if missing:
        git("fetch", "--no-tags", key["upstream"], *[ref["ref"] for ref in missing])
    still = [ref["sha"] for ref in refs if not has_commit(ref["sha"])]
    if still:
        raise RuntimeError(f"Pinned commits not available after fetch: {still}")


def extract(sha, dest=None):
    """Write the tree of one commit into a fresh directory and return its path."""
    dest = Path(dest or tempfile.mkdtemp(prefix=f"bench-{sha[:7]}-"))
    archive = subprocess.run(["git", "archive", sha], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(dest, filter="data") if hasattr(tarfile, "data_filter") else tar.extractall(dest)
    return dest


def changed_lines(base, head):
    """The +/- lines of a diff, used to check that a branch matches its case patch."""
    diff = git("diff", base, head).stdout
    return [line for line in diff.splitlines() if line[:1] in "+-" and line[:3] not in ("+++", "---")]


def patch_lines(patch_text):
    return [line for line in patch_text.splitlines() if line[:1] in "+-" and line[:3] not in ("+++", "---")]
