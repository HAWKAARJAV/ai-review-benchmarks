"""Prove the answer key by running code.

For every defect: its probe passes on the base commit and fails on the case
commit. For every correct change: its claim probe passes on the case commit,
and no defect probe newly fails there. The CI smoke check from the starter is
also run on each case patch, because case 08's context fact depends on it.
"""

import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from bench import gitrefs
from bench.config import RESULTS, ROOT


def run_probe(module, app_dir):
    env = {**os.environ, "BENCH_APP_DIR": str(app_dir), "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-q", module],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )
    passed = proc.returncode == 0
    return {"passed": passed, "output": "" if passed else proc.stderr[-600:]}


def ci_smoke(case):
    """Apply the case patch on top of this checkout, commit it in a scratch
    worktree and run the starter's package + smoke commands, as check.yml does."""
    scratch = Path(tempfile.mkdtemp(prefix=f"bench-ci-{case}-"))
    tree = scratch / "tree"
    try:
        gitrefs.git("worktree", "add", "--detach", str(tree), "HEAD")
        def step(*cmd):
            return subprocess.run(cmd, cwd=tree, capture_output=True, text=True)
        steps = [
            step("git", "apply", "-p0", str(ROOT / "cases" / case / "change.patch")),
            step("git", "add", "-A"),
            step("git", "-c", "user.name=bench", "-c", "user.email=bench@localhost",
                 "commit", "-q", "-m", f"case {case}"),
            step(sys.executable, "aws/deploy.py", "package", "--output", str(scratch / "stack.json")),
            step(sys.executable, "aws/deploy.py", "smoke", "--template", str(scratch / "stack.json")),
        ]
        failed = next((s for s in steps if s.returncode != 0), None)
        return {"passed": failed is None,
                "output": "" if failed is None else re.sub(r"\b[0-9a-f]{40}\b", "<scratch-commit>",
                                                  (failed.stderr or failed.stdout)[-400:])}
    finally:
        gitrefs.git("worktree", "remove", "--force", str(tree), check=False)
        shutil.rmtree(scratch, ignore_errors=True)


def other_failures(row, own):
    """Revisions other than base and the probe's own case where a defect probe fails."""
    return [name for name, passed in row.items() if name not in ("base", own) and not passed]


def verify(key, with_ci=True):
    gitrefs.ensure_commits(key)
    checks, matrix = [], {}

    def expect(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    # 1. Each pinned branch is exactly its published patch.
    for case, spec in key["cases"].items():
        patch = (ROOT / "cases" / case / "change.patch").read_text()
        same = gitrefs.changed_lines(key["base"]["sha"], spec["sha"]) == gitrefs.patch_lines(patch)
        expect(f"{case}: pinned commit matches cases/{case}/change.patch", same)

    # 2. Probe matrix: every defect probe on base and every case head.
    revisions = {"base": key["base"]["sha"], **{c: s["sha"] for c, s in key["cases"].items()}}
    dirs = {name: gitrefs.extract(sha) for name, sha in revisions.items()}
    try:
        defect_probes = {d["probe"]: case for case, s in key["cases"].items() for d in s["defects"]}
        for probe in defect_probes:
            matrix[probe] = {name: run_probe(probe, path)["passed"] for name, path in dirs.items()}
        for probe, own in defect_probes.items():
            expect(f"{probe} passes on base", matrix[probe]["base"])
            others = other_failures(matrix[probe], own)
            expect(f"{probe} fails on case {own} and on no other case", not matrix[probe][own] and not others,
                   ", ".join(f"also fails on {name}" for name in others))
        for case, spec in key["cases"].items():
            if spec["kind"] != "correct":
                continue
            result = run_probe(spec["claim_probe"], dirs[case])
            expect(f"{spec['claim_probe']} passes on case {case}", result["passed"], result["output"])
            regressions = [p for p in defect_probes if matrix[p]["base"] and not matrix[p][case]]
            expect(f"no defect probe newly fails on correct case {case}", not regressions, ", ".join(regressions))
    finally:
        for path in dirs.values():
            shutil.rmtree(path, ignore_errors=True)

    # 3. The starter's own CI on each patch (needs aws/ from this checkout).
    ci = {}
    if with_ci:
        ci = {case: ci_smoke(case) for case in key["cases"]}
        for case, spec in key["cases"].items():
            for fact in spec.get("context_facts", []):
                if fact.get("check") == "ci-smoke":
                    expect(f"{fact['id']}: starter CI smoke fails on case {case}",
                           not ci[case]["passed"], ci[case]["output"])

    return {"ok": all(c["ok"] for c in checks), "checks": checks,
            "probe_matrix": matrix, "ci_smoke": {c: r["passed"] for c, r in ci.items()}}


def write(result, path=None):
    path = Path(path or RESULTS / "answer_key_check.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return path
