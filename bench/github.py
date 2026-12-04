"""A thin wrapper around git and gh so every external call can be dry-run and tested."""

import json
import shlex
import subprocess


class Runner:
    def __init__(self, execute=False, echo=print):
        self.execute = execute
        self.echo = echo
        self.log = []

    def run(self, cmd, input_text=None):
        self.log.append(cmd)
        if not self.execute:
            self.echo("$ " + shlex.join(cmd))
            return ""
        proc = subprocess.run(cmd, input=input_text, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"{shlex.join(cmd)} failed: {proc.stderr.strip()}")
        return proc.stdout


def gh_paged(path, runner):
    """GET a GitHub REST list endpoint, following every page."""
    out = runner.run(["gh", "api", "--paginate", "--slurp", path])
    if not out:
        return []
    pages = json.loads(out)
    return [item for page in pages for item in page]


def gh_get(path, runner):
    out = runner.run(["gh", "api", path])
    return json.loads(out) if out else {}


def gh_graphql(query, runner, **variables):
    cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        cmd += ["-F" if isinstance(value, int) else "-f", f"{key}={value}"]
    out = runner.run(cmd)
    return json.loads(out) if out else {}
