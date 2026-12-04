# AI review benchmark: which reviewer catches what, proven by running code

Proofline, Greptile and CodeRabbit each reviewed the same eight pull requests, each in its own private repository, under scoring rules committed before the first review. Every catch and every miss traces to the reviewer's original comment and to a probe: a small test that passes on the base commit and fails on the case commit.

**Submission by Aarjav Jain ([@HAWKAARJAV](https://github.com/HAWKAARJAV)) for the Software Engineering Intern (Developer Tools) role.**
Everything needed to check the results is in this one repository, including every reviewer's original output: [evidence/](evidence/README.md).
Full write-up: [REPORT.md](REPORT.md) · Operator guide: [BENCHMARK.md](BENCHMARK.md) · Rules: [benchmark/protocol.md](benchmark/protocol.md) · Original brief: [docs/challenge.md](docs/challenge.md)

## Results

| Reviewer | Code only: bugs caught (of 6) | Correct changes left clean (of 2) | With deployment snapshot: caught (of 3) | Unsupported claims | Real bugs found outside the key |
| --- | --- | --- | --- | --- | --- |
| CodeRabbit | 4 | 2 | **3** | 0 | 1 |
| Proofline | 4 | 2 | 0 (2 partial) | 0 | **3** |
| Greptile | 4 | 2 | no response in window\* | 0 | 0 |
| Gemini Code Assist | no response | no response | no response | | |

- **On code alone the three tie.** Each caught cases 01, 02, 03 and 06 with no false alarms. All missed 05, which depends on a receiver limit the code never states.
- **Deployment context separates them.** With the snapshot in the PR description, CodeRabbit named the affected site 3 of 3 times. Proofline described the right mechanism on 04 and 06 but named no site.
- **Proofline found a real bug nobody planted.** Two console processes upgrading the same database can both replay a migration. A probe confirms it fails on cases 04 and 07 and passes on base.

3 providers with completed reviews, 8 cases, 30 scored observations, 0 repeats. \*Greptile's snapshot reviews arrived at 68 to 70 minutes, past the 60-minute window, so they are not scored. Every missing cell and why is in [REPORT.md](REPORT.md#coverage-stops).

## How I approached it

1. **Started from the question, not the tooling.** Collecting review comments is easy. The hard part is saying, without arguing, whether a comment found a real bug. So the first thing I built was the answer key, not the harness.
2. **Made the answer key executable.** I read each of the eight changes and wrote a probe per planted bug: a test that passes on the base commit and fails only on its own case. `bench verify-key` checks that diagonal on every build, so "is this bug real" is never my opinion.
3. **Wrote the rules down before any review.** The protocol fixes the 60-minute window, the two conditions (code only, and code plus the deployment snapshot) and what earns a catch: the comment has to explain how the bug happens. It was committed half an hour before the first review was requested.
4. **Isolated the reviewers.** One private repository per reviewer and condition, holding only the app. The harness creates them, opens the PRs and records every step in an append-only ledger, so an interrupted run resumes instead of double-posting.
5. **Collected everything a reviewer writes, not just comments.** My first collector read only comments and marked four Greptile reviews as no response. The data showed Greptile writes into the PR description, so I fixed the collector, kept both statuses in the ledger and logged the rule change as an amendment.
6. **Checked surprises with code.** When Proofline reported a migration race that was not in the key, I wrote a probe that forces the interleaving before giving credit. It is real.
7. **Graded twice.** A second, blind reader re-labelled the judgement calls. Where we disagreed, the stricter label won, even though it lowered a score.
8. **Put my own code through Proofline.** It found 7 real issues in the harness. I fixed each with a test that fails on the old code.

Coverage was limited by setup, not effort: Gemini needs a Google Cloud project that I did not complete, and Greptile's snapshot repository had to be connected separately, after which it answered past the window. Both are reported as they happened rather than retried until they looked good.

## Check it yourself in two commands

Python 3.10+, Git and SQLite. No packages.

```sh
python3 -m unittest discover -s tests -t .   # 52 harness tests
python3 -m bench all                         # proves the answer key (25/25), extracts claims, scores, rewrites results/report.md and evidence/
```

`bench all` reads only committed data, so it reproduces every number above. CI runs both and fails if the report or the evidence pages are out of date.

## How a catch is decided

1. **The answer key is code.** Each planted bug has a probe in [`probes/`](probes). `bench verify-key` checks that every probe passes on base and fails only on its own case, and that each pinned commit equals its published patch.
2. **Rules before results.** The protocol was committed at 14:27 IST. The first review was requested at 14:59 IST. A catch must explain how the bug happens, not just point at the line.
3. **Isolation.** Each reviewer worked in its own private repository holding only the app code, so none could see the harness, the answer key or another reviewer's comments.
4. **Nothing is lost.** Raw GitHub payloads (reviews, inline comments, PR-description edits, check runs) are stored unchanged in `runs/`, every attempt is a line in the append-only `runs/ledger.jsonl`, and [evidence/](evidence/README.md) renders each attempt with its original text, its claims and their labels.
5. **Labels are checked.** One label per claim in [`grading/labels.jsonl`](grading/labels.jsonl). A second, blind reader re-graded the judgement calls. The one disagreement went to the stricter label, which moved CodeRabbit from 5/6 to 4/6 ([disputes](grading/disputes.md)).

## One result, end to end

Proofline on case 04: commit `420baea`, then the original comment ([evidence page](evidence/code/proofline/04-r1.md)), then [`probes/extra/test_x_concurrent_migrate.py`](probes/extra/test_x_concurrent_migrate.py), which forces the interleaving. Result: OK on base, `no such column: "legacy_format"` on 04. Scored `valid_extra`: a real bug, but not the planted one.

## Proofline reviewed this PR

Proofline reported 7 findings on this harness. I checked each one: all 7 were real, and each is fixed with a test that fails on the old code. The only disagreement was severity on one of them. The table is in the PR description.

## Add the next reviewer

```sh
OWNER=<your GitHub user or org>
python3 -m bench prepare-repo --provider <name> --condition code --owner "$OWNER" --execute
# install the reviewer's GitHub App on $OWNER/rb-<name>-code only
python3 -m bench open-prs --provider <name> --condition code --owner "$OWNER" --execute
python3 -m bench collect --provider <name> && python3 -m bench all
```

Every command is a dry run unless `--execute` is given. Interrupted runs resume from the ledger, and `open-prs --retry` reopens only the failed attempts. Details: [BENCHMARK.md](BENCHMARK.md).

## Limitations that could change the conclusion

- Each reviewer and case ran once. One label change already moved a score by a full case.
- Eight related changes in one small app. The cases are public, so a reviewer may have seen them.
- Grading was AI-assisted. The answer key is code; the labels on borderline comments are judgement.
- Gemini needed a Google Cloud setup that was not completed, and the AWS deployment trace was not run.

## Map

| Path | What it is |
| --- | --- |
| `bench/` | The harness: prepare repos, open PRs, collect, extract claims, verify the key, score, report |
| `probes/`, `probes/extra/` | Answer-key probes, and probes for findings outside the key |
| `benchmark/` | Protocol, answer key, provider settings |
| `runs/` | Ledger and untouched raw reviews per provider, case and condition |
| `evidence/` | One readable page per attempt: original review text, claims, labels and reasons |
| `grading/` | Labels, the blind sheet, the second reader and disputes |
| `results/report.md` | Generated tables |
| `tests/` | Harness tests |

Built with AI coding tools, as Proofline encourages; every number here is checked by code, not taken on trust.
