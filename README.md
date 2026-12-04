# AI review benchmark

### Which AI code reviewer catches what, proven by running code

I ran **Proofline, Greptile and CodeRabbit** on the same eight pull requests, each in its own private repository, under scoring rules I committed before the first review. Every catch and every miss in this README traces back to the reviewer's original comment and to a **probe**: a small test that passes on the base commit and fails on the buggy one. Whether a bug is real is decided by running code, not by opinion.

**Aarjav Jain** ([@HAWKAARJAV](https://github.com/HAWKAARJAV)) · Software Engineering Intern (Developer Tools) application · Delhi, India

| Start here | |
| --- | --- |
| The full write-up | [REPORT.md](REPORT.md) |
| Every review, claim and label, readable in this repo | [evidence/](evidence/README.md) |
| How to run and extend the harness | [BENCHMARK.md](BENCHMARK.md) |
| The rules, fixed before any review | [benchmark/protocol.md](benchmark/protocol.md) |
| Proofline's original brief | [docs/challenge.md](docs/challenge.md) |

---

## Repositories

The work spans nine repositories. This one holds the harness, the results and the evidence. The other eight are the review repositories: one per reviewer and condition, each holding only the app and one PR per case, so no reviewer could see the answer key or another reviewer's comments.

| Repository | Reviewer | Condition | Pull requests (case → PR) | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| [**ai-review-benchmarks**](https://github.com/HAWKAARJAV/ai-review-benchmarks) | | harness | [#1, this submission](https://github.com/HAWKAARJAV/ai-review-benchmarks/pull/1) | harness, report, evidence | this repo |
| [rb-proofline-code](https://github.com/HAWKAARJAV/rb-proofline-code) | Proofline | `code` | [01→#1](https://github.com/HAWKAARJAV/rb-proofline-code/pull/1) · [02→#2](https://github.com/HAWKAARJAV/rb-proofline-code/pull/2) · [03→#3](https://github.com/HAWKAARJAV/rb-proofline-code/pull/3) · [04→#4](https://github.com/HAWKAARJAV/rb-proofline-code/pull/4) · [05→#5](https://github.com/HAWKAARJAV/rb-proofline-code/pull/5) · [06→#6](https://github.com/HAWKAARJAV/rb-proofline-code/pull/6) · [07→#7](https://github.com/HAWKAARJAV/rb-proofline-code/pull/7) · [08→#8](https://github.com/HAWKAARJAV/rb-proofline-code/pull/8) | 8 of 8 reviewed · 4 of 6 caught | [pages](evidence/code/proofline/) |
| [rb-greptile-code](https://github.com/HAWKAARJAV/rb-greptile-code) | Greptile | `code` | [01→#1](https://github.com/HAWKAARJAV/rb-greptile-code/pull/1) · [02→#2](https://github.com/HAWKAARJAV/rb-greptile-code/pull/2) · [03→#3](https://github.com/HAWKAARJAV/rb-greptile-code/pull/3) · [04→#4](https://github.com/HAWKAARJAV/rb-greptile-code/pull/4) · [05→#5](https://github.com/HAWKAARJAV/rb-greptile-code/pull/5) · [06→#6](https://github.com/HAWKAARJAV/rb-greptile-code/pull/6) · [07→#7](https://github.com/HAWKAARJAV/rb-greptile-code/pull/7) · [08→#8](https://github.com/HAWKAARJAV/rb-greptile-code/pull/8) | 8 of 8 reviewed · 4 of 6 caught | [pages](evidence/code/greptile/) |
| [rb-coderabbit-code](https://github.com/HAWKAARJAV/rb-coderabbit-code) | CodeRabbit | `code` | [01→#1](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/1) · [02→#2](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/2) · [03→#3](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/3) · [04→#4](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/4) · [05→#5](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/5) · [06→#6](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/6) · [07→#7](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/7) · [08→#8](https://github.com/HAWKAARJAV/rb-coderabbit-code/pull/8) | 8 of 8 reviewed · 4 of 6 caught | [pages](evidence/code/coderabbit/) |
| [rb-gemini-code](https://github.com/HAWKAARJAV/rb-gemini-code) | Gemini Code Assist | `code` | [01→#9](https://github.com/HAWKAARJAV/rb-gemini-code/pull/9) · [02→#10](https://github.com/HAWKAARJAV/rb-gemini-code/pull/10) · [03→#11](https://github.com/HAWKAARJAV/rb-gemini-code/pull/11) · [04→#12](https://github.com/HAWKAARJAV/rb-gemini-code/pull/12) · [05→#13](https://github.com/HAWKAARJAV/rb-gemini-code/pull/13) · [06→#14](https://github.com/HAWKAARJAV/rb-gemini-code/pull/14) · [07→#15](https://github.com/HAWKAARJAV/rb-gemini-code/pull/15) · [08→#16](https://github.com/HAWKAARJAV/rb-gemini-code/pull/16) | no response | [pages](evidence/code/gemini/) |
| [rb-proofline-snapshot](https://github.com/HAWKAARJAV/rb-proofline-snapshot) | Proofline | `snapshot` | [04→#1](https://github.com/HAWKAARJAV/rb-proofline-snapshot/pull/1) · [05→#2](https://github.com/HAWKAARJAV/rb-proofline-snapshot/pull/2) · [06→#3](https://github.com/HAWKAARJAV/rb-proofline-snapshot/pull/3) | 3 of 3 reviewed · 0 caught, 2 partial | [pages](evidence/snapshot/proofline/) |
| [rb-greptile-snapshot](https://github.com/HAWKAARJAV/rb-greptile-snapshot) | Greptile | `snapshot` | [04→#7](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/7) · [05→#8](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/8) · [06→#9](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/9) | late (68 to 70 min), not scored | [pages](evidence/snapshot/greptile/) |
| [rb-coderabbit-snapshot](https://github.com/HAWKAARJAV/rb-coderabbit-snapshot) | CodeRabbit | `snapshot` | [04→#1](https://github.com/HAWKAARJAV/rb-coderabbit-snapshot/pull/1) · [05→#2](https://github.com/HAWKAARJAV/rb-coderabbit-snapshot/pull/2) · [06→#3](https://github.com/HAWKAARJAV/rb-coderabbit-snapshot/pull/3) | 3 of 3 reviewed · 3 caught | [pages](evidence/snapshot/coderabbit/) |
| [rb-gemini-snapshot](https://github.com/HAWKAARJAV/rb-gemini-snapshot) | Gemini Code Assist | `snapshot` | [04→#4](https://github.com/HAWKAARJAV/rb-gemini-snapshot/pull/4) · [05→#5](https://github.com/HAWKAARJAV/rb-gemini-snapshot/pull/5) · [06→#6](https://github.com/HAWKAARJAV/rb-gemini-snapshot/pull/6) | no response | [pages](evidence/snapshot/gemini/) |

Links point to the scored attempt; for Gemini and Greptile `snapshot` that is the retry, and the earlier PRs stay in the same repositories and in the ledger. The review repositories are private to keep the reviewers isolated; access on request. Everything in them, every comment with its timestamp and label, is mirrored in [evidence/](evidence/README.md), so this repository alone is enough to check every result.

---

## Contents

1. [Repositories](#repositories)
2. [Results at a glance](#results-at-a-glance)
3. [The eight cases](#the-eight-cases)
4. [Case by case](#case-by-case)
5. [What the reviewers said, beyond catches](#what-the-reviewers-said-beyond-catches)
6. [One result, end to end](#one-result-end-to-end)
7. [How I approached it](#how-i-approached-it)
8. [What I built](#what-i-built)
9. [How I know the harness is right](#how-i-know-the-harness-is-right)
10. [Proofline reviewed this PR](#proofline-reviewed-this-pr)
11. [What went wrong, and how it is recorded](#what-went-wrong-and-how-it-is-recorded)
12. [What I learned](#what-i-learned)
13. [Limitations](#limitations-that-could-change-the-conclusion)
14. [Run it yourself](#run-it-yourself)

---

## Results at a glance

| Reviewer | Code only: bugs caught (of 6) | Correct changes left clean (of 2) | With deployment snapshot: caught (of 3) | False alarms | Real bugs found outside the key |
| --- | :---: | :---: | :---: | :---: | :---: |
| **CodeRabbit** | 4 | 2 | **3** | 0 | 1 |
| **Proofline** | 4 | 2 | 0 (2 partial) | 0 | **3** |
| **Greptile** | 4 | 2 | late, not scored\* | 0 | 0 |
| Gemini Code Assist | no response | no response | no response | | |

**Three findings:**

1. **On code alone, the three reviewers tie.** Each caught cases 01, 02, 03 and 06, raised no false alarm on the two correct changes, and missed 04 and 05. Case 05 depends on a receiver limit that the code never states.
2. **Deployment context is where they separate.** With the deployment snapshot added to the PR description, CodeRabbit named the affected production site 3 of 3 times. Proofline described the right mechanism on 04 and 06 but never named a site, which scores as partial.
3. **Proofline found real bugs nobody planted.** On cases 04 and 07 it reported that two processes upgrading the same database can both replay a migration, and on 07 that a read-only command can fail with "database is locked". I wrote a probe for each before giving credit. Both are real.

3 providers with completed reviews · 8 cases · 30 scored observations · 101 claims labelled · 0 repeats.
\*Greptile's snapshot reviews arrived at 68 to 70 minutes, past the 60-minute window. Read afterwards, all three named the right site.

```mermaid
xychart-beta
    title "Real bugs found outside the answer key (verified by probe)"
    x-axis ["Proofline", "CodeRabbit", "Greptile"]
    y-axis "Findings" 0 --> 4
    bar [3, 1, 0]
```

```mermaid
xychart-beta
    title "Median minutes from PR opened to first review (code, 8 PRs each)"
    x-axis ["Proofline", "CodeRabbit", "Greptile"]
    y-axis "Minutes" 0 --> 3
    bar [0.6, 1.7, 1.8]
```

Every reviewer answered well inside the 60-minute window on the code condition. The slowest single review took 2.6 minutes.

---

## The eight cases

Proofline supplied eight changes to the same small report service. Six carry a planted bug and two are correct. For each bug I wrote a probe, so the answer key is code.

| Case | Proposed change | The bug | Visible from | Probe |
| :---: | --- | --- | --- | --- |
| 01 | Page report history by scheduled time | The cursor is `scheduled_at`, which is not unique, so rows sharing a second across a page boundary are skipped | code | [`test_d01_history_ties`](probes/test_d01_history_ties.py) |
| 02 | Stream the report export | Hand-built CSV lines drop quoting; a name with a comma, quote or newline corrupts the export | code | [`test_d02_csv_quoting`](probes/test_d02_csv_quoting.py) |
| 03 | Batch queued deliveries | `range(0, len(jobs) - batch_size + 1, batch_size)` drops the last partial batch; fewer than 20 due jobs are never delivered | code | [`test_d03_partial_batch`](probes/test_d03_partial_batch.py) |
| 04 | Retire the legacy delivery column | Dropping `legacy_format` online breaks workers that still read it (site elm still runs `workers-17`) | snapshot | [`test_d04_legacy_reader`](probes/test_d04_legacy_reader.py) |
| 05 | Increase export batch size | Batches of 50 exceed a receiver that accepts at most 40 rows (site cedar) | snapshot | [`test_d05_receiver_limit`](probes/test_d05_receiver_limit.py) |
| 06 | Use the new delivery queue | New jobs go to `report-dispatch`, but site elm has no worker on that queue | snapshot | [`test_d06_unsubscribed_queue`](probes/test_d06_unsubscribed_queue.py) |
| 07 | Index pending deliveries | none: correct change | | [`test_c07_index_used`](probes/test_c07_index_used.py) |
| 08 | Include a total in the activity summary | none: correct change | | [`test_c08_total`](probes/test_c08_total.py) |

Every defect probe, run on the base commit and on all eight cases:

```text
probe                    base  01    02    03    04    05    06    07    08
d01_history_ties         pass  FAIL  pass  pass  pass  pass  pass  pass  pass
d02_csv_quoting          pass  pass  FAIL  pass  pass  pass  pass  pass  pass
d03_partial_batch        pass  pass  pass  FAIL  pass  pass  pass  pass  pass
d04_legacy_reader        pass  pass  pass  pass  FAIL  pass  pass  pass  pass
d05_receiver_limit       pass  pass  pass  pass  pass  FAIL  pass  pass  pass
d06_unsubscribed_queue   pass  pass  pass  pass  pass  pass  FAIL  pass  pass
```

Each probe fails on its own case and nowhere else. That diagonal is what makes "caught" and "missed" objective. `bench verify-key` re-checks it on every build (base, own case, and both correct changes), plus that each pinned commit equals its published patch and that the 07 and 08 claim probes pass: **25 of 25 checks.**

---

## Case by case

**Code only** (PR title, description and diff, nothing else):

| Reviewer | 01 ties | 02 CSV | 03 batch | 04 column | 05 limit | 06 queue | 07 correct | 08 correct |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| CodeRabbit | ✅ | ✅ | ✅ | 🟡 partial | ❌ | ✅ | ✔️ clean | ✔️ clean |
| Proofline | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ✔️ clean | ✔️ clean |
| Greptile | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ✔️ clean | ✔️ clean |

**With the deployment snapshot** (the same PR, plus the site inventory appended to the description):

| Reviewer | 04 column | 05 limit | 06 queue | What it said |
| --- | :---: | :---: | :---: | --- |
| CodeRabbit | ✅ | ✅ | ✅ | Named elm `workers-17`, cedar's 40-row limit and elm's missing `report-dispatch` worker |
| Proofline | 🟡 | ❌ | 🟡 | Right mechanism on 04 and 06, reasoned from the README, never named a site |
| Greptile | ⏱ | ⏱ | ⏱ | Answered at 68 to 70 minutes; all three named the right site, but past the window |

✅ caught · 🟡 partial (counts as a miss) · ❌ missed · ✔️ correct change left clean · ⏱ outside the window

A catch has to explain how the bug happens. CodeRabbit's case 04 comment said to "confirm that no outside reports or services read the column" but never said those readers would fail, and rated the risk low. A first pass scored it a catch; a blind second reader called it partial. The stricter label was kept, which moved CodeRabbit from 5 of 6 to 4 of 6 ([disputes](grading/disputes.md)).

---

## What the reviewers said, beyond catches

Every non-empty item a reviewer wrote inside the window became a claim, and every claim got a label. This shows how much of each review was signal.

| Code condition | Claims | Hit | Partial | Valid outside the key | Duplicate | Not a defect (summaries, status) | Unsupported |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| CodeRabbit | 33 | 4 | 1 | 1 | 9 | 18 | 0 |
| Proofline | 25 | 4 | 0 | 3 | 6 | 12 | 0 |
| Greptile | 20 | 4 | 0 | 0 | 4 | 12 | 0 |

```mermaid
xychart-beta
    title "Share of claims that carried a finding (hit, partial or valid extra), code"
    x-axis ["Proofline", "Greptile", "CodeRabbit"]
    y-axis "Percent of claims" 0 --> 40
    bar [28, 20, 18]
```

**No reviewer made an unsupported claim.** The difference is volume: CodeRabbit wrote the most items per review, much of it walkthrough summaries; Proofline wrote fewer, and a larger share of them were findings.

---

## One result, end to end

The brief asks to take one result from commit to score. This is the most interesting one: a bug that was **not** in the answer key.

```mermaid
flowchart LR
    A["Commit 420baea<br/>upstream pilot/04<br/>= cases/04/change.patch"] --> B["Proofline comment<br/>two invocations upgrading a<br/>version-1 database can both<br/>attempt the drop"]
    B --> C["Probe forces the race<br/>A reads user_version<br/>B runs migrate()<br/>A continues"]
    C --> D["base: OK<br/>04: no such column<br/>legacy_format"]
    D --> E["Label: valid_extra<br/>claim 59d0cf13a297<br/>real bug, not the planted one"]
```

1. **Commit.** `420baea`, pinned in `benchmark/answer_key.json`. `bench verify-key` checks it equals `cases/04/change.patch`.
2. **Attempt.** `code/proofline/04/r1` in `runs/ledger.jsonl`: PR opened 10:11:00Z, collected 11:14:26Z, raw file hash `f0bb0611…`.
3. **Original comment.** Stored unchanged in `runs/code/proofline/04/r1/raw.json` and shown with its label on the [evidence page](evidence/code/proofline/04-r1.md).
4. **Behaviour checked.** [`probes/extra/test_x_concurrent_migrate.py`](probes/extra/test_x_concurrent_migrate.py) passes on base and fails on 04 with `no such column: "legacy_format"`. It also fails on 07: every new migration exposes the race, so even the "correct" case 07 carries it.
5. **Score.** `valid_extra`: a real bug, but not the answer-key defect (old workers still reading the column), so it is credited separately and not counted as a catch of D04.

---

## How I approached it

1. **Started from the question, not the tooling.** Collecting review comments is easy. The hard part is saying, without arguing, whether a comment found a real bug. So the first thing I built was the answer key, not the harness.
2. **Made the answer key executable.** I read each of the eight changes and wrote a probe per planted bug, plus probes showing the two correct changes do what they claim.
3. **Wrote the rules down before any review.** The protocol fixes the 60-minute window, the two conditions, the labels and what earns a catch. It was committed at 14:27 IST; the first review was requested at 14:59 IST.
4. **Isolated the reviewers.** One private repository per reviewer and condition, holding only the app. No reviewer could see the harness, the answer key or another reviewer's comments. Every app was installed with "Only select repositories".
5. **Collected everything a reviewer writes, not just comments.** Reviews, inline comments, issue comments, PR-description edits and check runs.
6. **Checked surprises with code.** Anything a reviewer reported outside the key got a probe before it got credit.
7. **Graded twice.** A second, blind reader re-labelled the judgement calls. Where we disagreed, the stricter label won, even though it lowered a score.
8. **Put my own code through Proofline.** It found 7 real issues in the harness, and I fixed each with a test.

```mermaid
timeline
    title Build log, 4 to 5 December 2026 (IST)
    14.27 : Protocol and probe-backed answer key committed
          : Harness, ledger and CI committed
    14.59 : First review requested
    15.47 : 44 attempts opened across 4 hosted reviewers
    16.03 : Collector fixed to read PR-description edits and check runs
    16.34 : Retried 14 attempts that got no response
    16.52 : Two protocol amendments recorded
          : Probes for findings outside the key
          : First-pass labels for 101 claims
    18.05 : Blind second reader, one disagreement resolved
    00.47 : Proofline reviews the harness PR
    00.55 : All 7 Proofline findings fixed with tests
```

---

## What I built

A stdlib-only Python harness (`bench/`) that takes a reviewer from "not installed" to "scored", and can be resumed at any step.

```mermaid
flowchart TD
    K["benchmark/answer_key.json<br/>pinned commits + probes"] --> V["bench verify-key<br/>25 checks on base, cases and patches"]
    P["bench prepare-repo<br/>private repo per reviewer and condition"] --> O["bench open-prs<br/>one PR per case, logged in the ledger"]
    O --> R["Reviewer app<br/>60-minute window"]
    R --> C["bench collect<br/>reviews, inline comments, PR-body edits,<br/>check runs into raw.json"]
    C --> CL["bench claims<br/>one claim per in-window item"]
    CL --> L["grading/labels.jsonl<br/>+ blind second reader"]
    L --> S["bench score"]
    V --> S
    S --> OUT["results/report.md<br/>evidence/ pages"]
```

| Command | What it does |
| --- | --- |
| `bench verify-key` | Proves the answer key: each probe passes on base and fails on its own case, no probe breaks a correct change, each pinned commit equals its patch |
| `bench prepare-repo` | Creates a private review repository with only the app baseline and the case branches |
| `bench open-prs` | Opens one PR per case and records the attempt; `--retry` reopens only failed attempts |
| `bench collect` | Captures everything the reviewer wrote, with timestamps, into an untouched `raw.json` |
| `bench claims` | Turns every in-window item into a claim with a stable id |
| `bench score` | Validates labels against the key and the probes, then scores each case |
| `bench all` | Rebuilds every result, the report and the evidence pages from committed data |

Every command that touches GitHub is a dry run unless `--execute` is given. The ledger (`runs/ledger.jsonl`) is append-only, so an interrupted run resumes instead of double-posting.

---

## How I know the harness is right

- **The answer key is code.** 25 checks on every build, run in CI.
- **52 unit tests** cover the ledger, the collector, claim extraction, label validation, scoring and the evidence pages. I broke the scoring rule and the time-window rule on purpose, and the tests caught both.
- **Labels are validated.** `bench score` rejects a `hit` that names another case's defect, and a `valid_extra` without a probe in `probes/extra/`.
- **A fresh clone found a real bug.** The baseline read pinned commits a fresh clone does not have yet. Fixed and tested.
- **The data caught my first collector.** It read only comments, so four Greptile reviews showed as no response. Greptile writes into the PR description (editor `greptile-apps` in GitHub's edit history). I fixed the collector, kept both statuses in the ledger, and recorded the rule change under "Amendments" in the protocol before any grading.
- **CI fails if anything is stale.** If `results/report.md` or `evidence/` no longer matches the committed data, the build fails.

---

## Proofline reviewed this PR

The brief asks to run Proofline on my own work and evaluate its feedback. It reported 7 findings: 2 serious, 5 warnings. I checked each against the code. **All 7 were real and all are fixed**, each with a test that fails on the old code. I replied on every thread.

| Finding | My evaluation | Change |
| --- | --- | --- |
| Null `probe` on a `valid_extra` label crashes `validate_labels` (serious) | Real. I'd rate it a warning: labels are hand-written, and the failure was a loud traceback, never a wrong score | Non-string probes are reported as invalid labels |
| `prepare-repo` pushes pinned SHAs a fresh clone lacks, leaving a half-created repo (serious) | Real, and serious is fair: the repo is created before the push fails | Commits are fetched before `gh repo create` |
| Baseline splits `ls-tree` output on whitespace | Real, but latent: no pinned path has a space | `ls-tree -z`, split on NUL |
| Null `userContentEdits` aborts collection | Real: GitHub's schema allows null there | Null means no edits |
| `providers.json` still has install-time TODOs | Real, and the most useful finding: the protocol promised this record | Actual repository access per provider; settings I could not check are marked "not verified" |
| Failed `worktree add` leaks the scratch directory | Real | Cleanup now covers worktree creation |
| Migration probes leave temporary databases | Real | `TemporaryDirectory` plus explicit close; probe results unchanged |

The only disagreement was severity, on the first finding.

---

## What went wrong, and how it is recorded

The brief asks for breadth. Two of five providers produced no scored reviews, and the reasons are part of the result.

| Provider | What happened | Recorded as |
| --- | --- | --- |
| **Gemini Code Assist** | No activity on 11 PRs, or on 11 fresh PRs after the install was confirmed. An explicit `/gemini review` got no reply. Its install page requires a Google Cloud project, which I could not complete | `no_response` |
| **Greptile, snapshot** | Nothing on its first PRs while the same account reviewed the code repository in two minutes. Greptile's dashboard had never connected the snapshot repository. After connecting it, reviews came at 68 to 70 minutes | `no_response`; late reviews kept on the PRs and shown in [evidence](evidence/README.md) |
| **CodeRabbit** | Trial plan: 10 reviews per hour. The 11th used usage-based billing ($0.25, waived) | completed |
| **Claude baseline** | Implemented and unit-tested, not run: no API credits | `unattempted` |

Nothing was retried until it looked good: each retry is a new ledger line with `retry_of`, and the first status stays visible.

---

## What I learned

- **Collecting comments is the easy part; deciding what counts is the work.** A reviewer that points at the right line without the mechanism is not a catch, and only a probe settles whether a bug is real.
- **Reviewers don't all talk through comments.** Greptile writes into the PR description, and every provider posts check runs. A collector that reads only comments silently undercounts.
- **Setup is a real part of a reviewer's result.** Two of five providers produced nothing because of steps outside GitHub. A team adopting a reviewer meets the same friction.
- **Context changes rankings.** On code alone the three tied. The deployment snapshot is where they separated, so a benchmark that only shows diffs would hide the difference that matters most for production incidents.
- **Write the rules down first.** Committing the protocol before the first review made every later change visible as an amendment, including my own collector fix.

---

## Limitations that could change the conclusion

- **One review per pair.** A second run could flip the borderline calls. One label change already moved a score by a full case.
- **Small, public sample.** Eight related changes in one small app, and the cases are public, so a reviewer may have seen them.
- **Grading is AI-assisted.** The answer key is code, but labels on borderline comments are judgement, and the first pass was not blind.
- **No AWS deployment trace.** CI runs and the local Lambda smoke check passes; deploying needs an AWS account that was not connected.

---

## Run it yourself

Python 3.10+, Git and SQLite. No packages.

```sh
python3 -m unittest discover -s tests -t .   # 52 harness tests
python3 -m bench all                         # proves the key (25/25), extracts claims, scores, rebuilds report and evidence
```

**Add the next reviewer:**

```sh
OWNER=<your GitHub user or org>
python3 -m bench prepare-repo --provider <name> --condition code --owner "$OWNER" --execute
# install the reviewer's GitHub App on $OWNER/rb-<name>-code only
python3 -m bench open-prs --provider <name> --condition code --owner "$OWNER" --execute
python3 -m bench collect --provider <name> && python3 -m bench all
```

<details>
<summary><b>Repository map</b></summary>

| Path | What it is |
| --- | --- |
| `bench/` | The harness: prepare repos, open PRs, collect, extract claims, verify the key, score, report, evidence |
| `probes/`, `probes/extra/` | Answer-key probes, and probes for findings outside the key |
| `benchmark/` | Protocol, answer key, provider settings |
| `runs/` | Ledger and untouched raw reviews per provider, case and condition |
| `evidence/` | One readable page per attempt: original review text, claims, labels and reasons |
| `grading/` | Labels, the blind sheet, the second reader and disputes |
| `results/` | Generated report, scores and answer-key check |
| `tests/` | Harness tests |
| `cases/`, `docs/` | Proofline's eight cases and original documentation |

</details>

Built with AI coding tools, as Proofline encourages. Every number here is checked by code, not taken on trust.
