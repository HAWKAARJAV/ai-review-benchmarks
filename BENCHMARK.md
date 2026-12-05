# Review benchmark: how to run it

This harness runs several AI pull request reviewers on the eight supplied
cases and scores each review against an answer key **that is proven by code**.
The rules were fixed before any review ran: [benchmark/protocol.md](benchmark/protocol.md).

## Rebuild every result

Requires Python 3.10+, Git and SQLite 3.35+. No packages are needed except
for the optional Claude baseline.

```sh
python3 -m unittest discover -s tests -t .   # harness tests
python3 -m bench all                         # prove the key, extract claims, score, write results/report.md
```

`bench all` reads only committed data (`runs/`, `grading/labels.jsonl`) plus the
pinned upstream commits, which it fetches if missing. CI runs both commands and
fails if `results/report.md` is out of date.

## How "caught" is decided

| Piece | Where | What proves it |
| --- | --- | --- |
| Answer key | `benchmark/answer_key.json` | Each defect names a probe. `bench verify-key` checks that the probe passes on the base commit and fails on the case commit, that each pinned commit equals its published patch, and that the correct changes (07, 08) do what they claim. |
| Probes | `probes/test_*.py` | Plain unittest files run against an extracted revision (`BENCH_APP_DIR`). Cases 04 to 06 read the synthetic site data from `cases/NN/evidence.md`. |
| Claims | `runs/<condition>/<provider>/<case>/r1/claims.jsonl` | Derived from `raw.json`, which keeps the untouched GitHub payloads. |
| Labels | `grading/labels.jsonl` | One label per claim, with a reason. `bench score` rejects a `hit` that names a defect from another case, and a `valid_extra` without a probe in `probes/extra/`. |

To check a probe by hand on one revision:

```sh
git fetch https://github.com/prooflinedev/ai-review-benchmarks pilot/base pilot/03
mkdir -p /tmp/rev03 && git archive 6cca1e909a083c5a7f3fefc60ba637c2c84c411c | tar -x -C /tmp/rev03
BENCH_APP_DIR=/tmp/rev03 python3 -m unittest probes.test_d03_partial_batch   # fails: 0 of 1 job delivered
```

## Run a reviewer

Each provider reviews in its own private repository per condition. That
repository holds only the app-only baseline and the case branches, so the
reviewer never sees this harness, the key or another provider's comments.
Every command prints what it would do unless `--execute` is given.

```sh
OWNER=<your GitHub user or org>
python3 -m bench prepare-repo --provider greptile --condition code --owner "$OWNER" --execute
# Install the provider's GitHub App on $OWNER/rb-greptile-code only ("Only select repositories").
python3 -m bench open-prs --provider greptile --condition code --owner "$OWNER" --execute
# Wait for the 60-minute review window, then:
python3 -m bench collect --provider greptile
python3 -m bench claims
```

The `snapshot` condition repeats the same steps with `--condition snapshot`
(cases 04 to 06, with the case's deployment snapshot appended to the PR description).

The Claude baseline needs no repository:

```sh
pip install anthropic
ant auth login            # or export ANTHROPIC_API_KEY
python3 -m bench baseline --condition code
```

When a provider stops for quota or fails, record it instead of dropping it:

```sh
python3 -m bench mark --attempt code/coderabbit/05/r1 --status quota --note "trial limit reached after 4 reviews"
```

## Grade

```sh
python3 -m bench grade-sheet        # grading/sheet.jsonl: provider names replaced by codes, shuffled
# label each claim in grading/labels.jsonl, for example:
# {"claim_id": "3f2a...", "label": "hit", "defect": "D03", "reason": "says the last partial batch is never delivered", "grader": "A"}
python3 -m bench score
```

A long review body can hold several claims. Label each with `"part": 1`, `"part": 2`
and so on, using the same `claim_id`.

## Add the next provider

1. Add an entry to `benchmark/providers.json` (name, kind, plan, trigger, and the
   isolation settings you could and could not control).
2. GitHub App reviewers need nothing else: run `prepare-repo`, install the app,
   then `open-prs` and `collect`. The collector keeps every comment not written by
   the repository owner, so it needs no bot login list.
3. A reviewer you call yourself follows `bench/baseline_claude.py`: build the same
   input, save `raw.json` through `review.save_raw`, and record the attempt in the ledger.

## Recover an interrupted run

All state is in `runs/ledger.jsonl`, an append-only log. Re-running any command
continues where it stopped:

* `open-prs` skips any attempt already in the ledger, so it never opens a second PR.
* `collect` skips attempts that are already terminal (`--force` re-fetches them) and
  leaves an attempt pending while its window is open.
* `baseline` skips completed attempts.

## Trace a score to its review

`results/report.md` lists every scored claim with its attempt, label, reason
and a link to the original GitHub comment. From the attempt id:

```sh
grep '"attempt": "code/greptile/03/r1"' runs/ledger.jsonl   # PR URL, head SHA, status, raw file hash
cat runs/code/greptile/03/r1/raw.json                        # untouched GitHub payload
grep <claim_id> grading/labels.jsonl                        # the label and its reason
```

## Limitations

* Eight related changes to one small app. The results say little about other codebases.
* Cases 04 to 06 use synthetic deployment snapshots. A probe proves what the snapshot
  implies, not what a real deployment would do.
* The cases are public. A provider may have seen them or the upstream PRs. Held-out
  cases would test this, but they are out of scope here.
* Labels are human judgement backed by probes. Provider names are hidden on the sheet,
  but a review's style can still reveal its author.
* A provider may edit its first comment later. Edits after the window are flagged,
  but the stored text is the version that was collected.
