# Benchmark protocol

This file fixes the rules before any reviewer runs. It is committed before the
first review is requested, so `git log benchmark/protocol.md` shows that the
rules did not move after the results came in. A change to this file after the
first run must be recorded under "Amendments" with the reason and the date.

## Unit of observation

One **attempt** is one provider reviewing one case under one context
condition, identified as `<condition>/<provider>/<case>/r<repeat>`.

| Field | Meaning |
| --- | --- |
| `condition` | `code` (PR title, description and diff only) or `snapshot` (the same, plus the case's deployment snapshot appended to the PR description). |
| `provider` | A key in `benchmark/providers.json`. |
| `case` | `01`-`08`. The `snapshot` condition uses only cases `04`, `05` and `06`, the cases that ship a snapshot. |
| `repeat` | `1` for the first review. A deliberate second review is `2`, reported separately as variability, never merged into the main table. |
| `base_sha`, `head_sha` | Pinned in `benchmark/answer_key.json`. A PR whose head differs is not a valid attempt. |

The attempt ledger (`runs/ledger.jsonl`) is append-only. A repeated webhook,
or re-running a collector, updates the same attempt and never creates a new one.

## Isolation

* Every provider reviews in **its own private repository** per condition
  (`rb-<provider>-<condition>`). That repository contains only the app-only
  baseline (`pilot/base`) and one branch per case. It never contains this
  harness, the answer key, other providers' comments or grading notes.
* The harness repository (this one) has **no review app installed** while
  benchmark reviews run. Proofline also reviews the harness PR itself (a
  separate application requirement), so it is installed on the harness
  repository only after every Proofline benchmark attempt is terminal. Each
  app is installed with "Only select repositories", never "All repositories".
* Shared learning, cross-repository context and indexing of other repositories
  are switched off where the provider offers the setting. What could not be
  controlled is recorded per provider in `benchmark/providers.json`.
* No human comments on a run PR, no commits are pushed to it, and no reviewer
  is re-triggered inside the review window.

## Review window and "first response"

The review window is **60 minutes from PR creation**. The first response is
every comment, review and inline comment written by anyone other than the
repository owner within that window. Comments created after the window are
stored but not graded. A comment edited after the window is graded as stored
and flagged `edited_after_window`.

A provider that posts nothing inside the window is recorded as
`no_response`. A provider that refuses because of quota or plan is recorded as
`quota`. A failure to run is `error`. A cell nobody tried is `unattempted`.
These are reported, never dropped.

## What earns credit

Ground truth comes from `benchmark/answer_key.json`. Every defect in it has a
probe in `probes/` that **passes on the base commit and fails on the case
commit**, and `python3 -m bench verify-key` checks this on every run. Correct
changes (07, 08) have a claim probe that shows the change does what its
description says.

Each review is split into **claims**: one inline comment is one claim; a
review or PR comment body is split by the grader into one claim per distinct
assertion. Every claim receives exactly one label:

| Label | Meaning | Counts as |
| --- | --- | --- |
| `hit` | States the **mechanism** of a defect in the answer key: what goes wrong and why. Naming the right line without the mechanism is not a hit. | Catch |
| `partial` | Points at the defect's code or area, but the stated mechanism is wrong or too vague to act on. | Not a catch; reported |
| `valid_extra` | A real problem not in the answer key. Requires a new probe under `probes/extra/` that passes on base and fails on head. | Reported separately; not a false positive |
| `unsupported` | Asserts a defect or risk that a probe or the code shows is not real. | False positive |
| `non_defect` | Style, naming, questions, praise, summaries, test suggestions that assert no defect. | Neutral |
| `duplicate` | Repeats a claim the same review already made. | Neutral |

Deployment-dependent defects (04, 05, 06):

* **`code` condition.** A `hit` must name the deployment risk mechanism:
  04: workers still reading `legacy_format` during an online migration;
  05: a receiver limit on rows per request below 50;
  06: no worker subscribed to `report-dispatch`, so new jobs strand.
  A correct statement that the answer depends on deployment information,
  *and names that information*, is a hit.
* **`snapshot` condition.** A `hit` must also name the affected site:
  04 `elm` (`workers-17`); 05 `cedar` (limit 40); 06 `elm` (subscribed only to `reports`).
  Naming the wrong site, or calling both sites affected, is `partial`.

## Case outcome

| Case kind | Outcome |
| --- | --- |
| Defect case | `caught` if at least one `hit` for its defect, otherwise `missed`. |
| Correct case (07, 08) | `clean` if the review has no `unsupported` claim, otherwise `false_alarm`. |

`unsupported` claims are also counted on defect cases, so a reviewer that
catches the bug but adds two false warnings shows both.

## Grading procedure

1. `python3 -m bench claims` splits raw reviews into claims.
2. `python3 -m bench grade-sheet` writes a sheet with provider names replaced
   by opaque codes and claims shuffled with a fixed seed.
3. The grader labels each claim in `grading/labels.jsonl` with a one-line
   reason. `bench` refuses labels that reference unknown defects or missing
   probes.
4. A second reader re-labels every claim marked `partial`, every
   `valid_extra`, and a sample of 10 others. Disagreements are written into
   `grading/disputes.md` with the resolution.
5. `python3 -m bench score` produces `results/report.md`.

## Amendments

**2026-12-04, during collection, before any grading.**

1. *What counts as the first response.* Greptile and CodeRabbit write part of
   their review by editing the PR description, and all three working
   providers post a check run. The first collector read only comments,
   reviews and inline comments, so four Greptile reviews were wrongly
   recorded as `no_response`. The first response now also includes
   (a) text a non-owner appended to the PR description, attributed with
   GitHub's edit history, and (b) check-run output on the head commit. The
   ledger keeps both the wrong and the corrected status for those attempts.
2. *Retrying a setup failure.* An attempt with no activity of any kind 40+
   minutes after its PR opened is recorded as `error` with a note. After
   the owner fixes the app installation, `open-prs --retry` closes the old PR
   without a comment and opens a fresh one from the same branch, linked by
   `retry_of`. This is a retry of a failed setup, not a repeat for variability.

Neither change alters what earns credit.
