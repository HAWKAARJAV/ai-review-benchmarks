# Which reviewer catches what, proven by running code

Three hosted AI reviewers each reviewed the eight supplied cases, in separate
private repositories, under rules fixed before the first review. Every catch
or miss in the table traces to the original comment and to a probe that
passes on the base commit and fails on the case commit.

Rebuild everything from committed data: `python3 -m bench all`. Operator guide: [BENCHMARK.md](BENCHMARK.md). Every review, claim and label can be read in [evidence/](evidence/README.md) without access to the reviewer repositories.

## Results

`code`: each reviewer saw the PR title, description and diff of the app-only
repository. `snapshot`: the same for cases 04 to 06, plus the case's deployment
snapshot appended to the PR description.

| Reviewer | `code`: defects caught (of 6) | `code`: correct changes left clean (of 2) | `snapshot`: caught (of 3) | Unsupported claims | Valid findings outside the key |
| --- | --- | --- | --- | --- | --- |
| CodeRabbit | 4 (1 partial) | 2 | **3** | 0 | 1 |
| Proofline | 4 | 2 | 0 (2 partial) | 0 | **3** |
| Greptile | 4 | 2 | no response in window† | 0 | 0 |
| Gemini Code Assist | no response | no response | no response | - | - |
| Claude baseline | not run | not run | not run | - | - |

Per case (`code`):

| Reviewer | 01 ties | 02 CSV | 03 batch | 04 column | 05 batch size | 06 queue | 07 index | 08 total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CodeRabbit | caught | caught | caught | partial* | missed | caught | clean | clean |
| Proofline | caught | caught | caught | missed | missed | caught | clean | clean |
| Greptile | caught | caught | caught | missed | missed | caught | clean | clean |

† Greptile reviewed all three `snapshot` PRs 68 to 70 minutes after they opened, outside the 60-minute window, so they are not scored. Read afterwards, each named the affected site (elm `workers-17`, cedar's 40-row limit, elm's missing `report-dispatch` worker). Scored, they would have been 3/3. The likely cause is first-time indexing of a newly connected repository.

\* CodeRabbit said to "confirm that no outside reports or services read the column", but never said those readers would fail, and rated the risk low. The first pass scored it a catch, and the second reader called it partial. The stricter reading was kept (see the disputes). A partial counts as a miss.

Denominators: 3 distinct providers with completed reviews, 8 distinct cases,
30 completed provider-case-condition observations, 0 repeats. 14 attempts got
no response in the window after a retry (3 of them, Greptile `snapshot`, after a second retry), and 11 baseline attempts were not run. Full table:
[results/report.md](results/report.md).

## What stands out

* **The three providers tie in `code`: each caught the four code-visible bugs (01, 02, 03, 06), and none raised a false alarm.** None
  of them flagged case 05 from the code alone. Nothing in the repository states a receiver limit, so
  that miss is expected.
* **Context changed the outcome for one provider inside the window.** With the snapshot in the PR description,
  CodeRabbit named the affected site every time (elm `workers-17`, cedar's 40-row limit, elm's
  missing `report-dispatch` worker). Proofline described the right mechanism for 04 and 06 but
  reasoned from the README, never named a site, and missed 05.
* **Proofline found real bugs outside the answer key.** On cases 04 and 07 it reported that two
  console processes upgrading the same database can both replay the migration, so one crashes. On
  07 it also reported that a read-only command can fail with "database is locked" when it has to
  commit a migration while an archive holds a read lock. I wrote a probe for each claim before
  accepting it. Both probes pass on the base commit and fail on 04 and 07. The race lives in
  `migrate()` and every new migration exposes it, so the "correct" case 07 carries it too.
  CodeRabbit reported the race once, rated trivial.

## One result, end to end

Proofline, case 04, concurrent-upgrade race:

1. **Commit.** `420baea` (upstream `pilot/04`), pinned in `benchmark/answer_key.json`. `bench verify-key` checks that it equals `cases/04/change.patch`.
2. **Attempt.** `code/proofline/04/r1` in `runs/ledger.jsonl`: PR opened 10:11:00Z, collected 11:14:26Z, raw file hash `f0bb0611…`.
3. **Original comment.** [rb-proofline-code#4, discussion_r4798406028](https://github.com/HAWKAARJAV/rb-proofline-code/pull/4#discussion_r4798406028), stored unchanged in `runs/code/proofline/04/r1/raw.json`.
4. **Behaviour checked.** `probes/extra/test_x_concurrent_migrate.py` forces the interleaving: connection A reads `user_version`, then connection B migrates, then A continues. Result: pass on base, `no such column: "legacy_format"` on 04.
5. **Score.** Claim `59d0cf13a297` is labelled `valid_extra`, not a catch of D04: it is a real bug, but not the answer-key defect (old workers still reading the column).

## How the harness itself was checked

* **The answer key is code.** 25 checks run on every build: each pinned commit equals its patch, each
  defect probe passes on base and fails only on its own case, and the claim probes for 07 and 08 pass.
* **58 unit tests** cover the ledger, the collector, claim extraction, label validation and scoring.
  I broke the scoring rule and the time-window rule on purpose, and the tests caught both.
* **A fresh clone found a real bug:** the baseline read pinned commits that a fresh clone does not
  have yet. It is fixed and tested.
* **The first collector was wrong, and the data showed it.** Greptile and CodeRabbit write part of
  their review into the PR description, and every provider posts a check run. My first collector read
  only comments, so four Greptile reviews showed as `no_response`. I traced this to GitHub's edit
  history (editor `greptile-apps`) and fixed the collector. The ledger keeps both statuses, and the
  rule change is recorded under "Amendments" in [benchmark/protocol.md](benchmark/protocol.md),
  before any grading.
* **Rules before results.** The protocol was committed at 14:27 IST. The first review was requested
  at 14:59 IST.
* **Second reader.** I made the first-pass labels with Claude's help. That pass was not blind,
  because I ran the experiments. A second, independent Claude agent saw only the redacted sheet,
  the protocol, the answer key, the cases and the probes. It labelled the 12 judgement calls plus
  10 random claims, and agreed on 21 of 23 label rows. The one real disagreement (CodeRabbit,
  `code` 04) was resolved to the stricter label, which moved CodeRabbit from 5/6 to 4/6. See
  [grading/disputes.md](grading/disputes.md).

## Coverage stops

| Provider | What happened |
| --- | --- |
| CodeRabbit | Trial plan: 10 included reviews per hour. The 11th used usage-based billing ($0.25, waived). |
| Gemini Code Assist | No activity of any kind on 11 PRs, or on 11 fresh PRs after the install was confirmed. The GitHub installation lists both run repositories, and an explicit `/gemini review` comment on one PR got no reply within 4 minutes (diagnostic only, not scored). Its install page says the app needs Google Cloud setup, which was not completed. Recorded as `error`, then `no_response`. |
| Greptile `snapshot` | Same as Gemini on its first 6 PRs, while the same account reviewed the `code` repository within two minutes. Greptile's dashboard listed only `rb-greptile-code`: the `snapshot` repository was never connected on Greptile's side. After connecting it, a second retry got reviews at 68 to 70 minutes, past the window. Recorded as `no_response`; the late reviews stay on the PRs ([#7](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/7), [#8](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/8), [#9](https://github.com/HAWKAARJAV/rb-greptile-snapshot/pull/9)). |
| Claude baseline | Implemented and unit-tested, not run: no Console credits. Recorded as `unattempted`. |

## Limitations that could change the conclusion

* **The case-05 result depends on the condition.** In `code` every provider missed it; in `snapshot`
  one caught it. A "who is best" ranking on `code` alone would hide that difference.
* **Small, public sample.** Eight related changes in one small app. The cases and their upstream PRs
  are public, so a provider may have seen them.
* **One review per pair, no repeats.** A second run could flip the borderline calls (CodeRabbit on
  `code` 04, Proofline's partials in `snapshot`). One label change already moved a score by one case.
* **Grading is AI-assisted.** The first pass was not blind, and the redacted sheet still shows each
  provider's formatting.
* **No AWS deployment trace.** CI runs on this PR and the local Lambda smoke check passes. Deploying
  needs an AWS account I have not connected; the commands are in `docs/github-aws.md`.
