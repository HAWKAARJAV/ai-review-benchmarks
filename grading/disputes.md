# Calls for the second reader

**Result.** Reader B, an independent Claude agent, worked only from the redacted sheet, the protocol, the answer key, the cases and the probes. It never saw the first-pass labels. It labelled all 12 judgement calls and `partial`/`valid_extra` claims plus 10 random others: 23 label rows. It agreed on 21. One was a real disagreement (`6cd35ac60f34`, resolved below to `partial`). The other was `5ee1c9e40128` part 1: Reader B gave `hit`, while the first pass gave `duplicate` because the same review makes the elm claim more specifically in `3f3943939d75`, which was not in Reader B's sample. The outcome is the same. After resolution: 22/23. Reader B's raw labels: `grading/labels_reader_b.jsonl`. Both readers are AI, so a human pass over this table is still the right next step.

The first pass (grader `A-claude-first-pass`) was made by Claude, working with
the harness owner, from `grading/sheet.jsonl`. That grader set up the runs, so it
was **not blind** to which provider wrote what. The redacted sheet is for the
second reader. Each row below is a judgement call where a reasonable reader
could disagree. Write the second reader's label and the resolution in the last
two columns. If the resolution changes a label, edit `grading/labels.jsonl` and
re-run `python3 -m bench score`.

| Claim | Case | First-pass label | Why it is a judgement call | Second reader | Resolution |
| --- | --- | --- | --- | --- | --- |
| `6cd35ac60f34` | code 04 | `hit` D04 | Says to confirm no outside reports or services read the column, but rates the risk low and lists no actionable comment. The protocol credits naming the deployment information in the code condition. A stricter reading would call it `partial`. | `partial` | **Changed to `partial`.** It never says the readers would fail. For a borderline call the stricter reading wins. CodeRabbit `code` drops from 5/6 to 4/6. |
| `805c3796940c` | code 06 | `hit` D06 | Right mechanism, but framed as a non-blocking README fix with "appears safe to merge". | `hit` | Agreed. |
| `7ea1c5c520e7` | snapshot 04 | `partial` D04 | Right mechanism (old polls fail), but does not name elm although the snapshot was in the PR. The snapshot rule requires the site. | `partial` | Agreed. |
| `fca764ae356d` | snapshot 06 | `partial` D06 | Right mechanism from the README, but does not name elm from the snapshot. | `partial` | Agreed. |
| `e275d719a779`, `e1299383d091`, `b00e43187474` | 04, 07 | `non_defect` | True statements that the first command after upgrade waits for a table rewrite or an index build. No wrong output, so neither a defect nor unsupported. | `non_defect` | Agreed. |
| `5ee1c9e40128` part 2 | snapshot 06 | `non_defect` | Rollback advice for a future procedure, not a defect in this change. | `non_defect` | Agreed. |

## Findings outside the answer key, each proven by a probe

| Probe | Claim(s) | Base | 04 | 07 | 08 |
| --- | --- | --- | --- | --- | --- |
| `probes.extra.test_x_concurrent_migrate`: two processes upgrading at once, the second replays the migration and fails | `59d0cf13a297` (code 04), `2a169e969f8a` (code 07), `d17dbf3c74e4` (code 07) | pass | fail | fail | pass |
| `probes.extra.test_x_migrate_blocked_by_reader`: a read-only command must commit a pending migration while another process holds a read lock, and fails with "database is locked" | `7f8cd8efa9f5` (code 07) | pass | fail | fail | pass |

The race is in `migrate()` on the base commit. Any new migration exposes it,
which is why the "correct" case 07 fails the probe. The answer key is unchanged,
as the protocol requires. These claims count as `valid_extra`, never as false alarms.
