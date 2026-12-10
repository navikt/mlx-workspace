# Qwen4 capability classes, 2026-12-10

Qwen4 35B A3B (`qwen4-35b-a3b-4bit`) came out of [the 2026-12-07 run](../2026-12-07-qwen4/plan.md) as a
provisional nav-pilot opt-in. An opt-in manifest entry needs a capabilities block, and
`manifest/capabilities.json` has no Qwen4 row. This night measures what `mise run bench-capabilities`
needs to give one. Fixed before the first sample (AGENTS.md rules 2 and 3).

## Which bench feeds which class

Read from the code on `main` at c57bc61:

- `bench-capabilities` scores five classes (`CLASSES`) against one bar (`BAR`: one-sided 90 % Wilson LB,
  at least 5 runs and 2 distinct tasks under one condition). The comparison is the pooled **cloud** pass
  rate (`p_clouds`), not optiq. Today that is 1.0 for read-qa, edit-single, edit-multi-mechanical and
  create-file, and 0.958 for debug.
- `_by_class.rows()` takes read-qa, edit-single, edit-multi-mechanical and create-file for a local
  model **only from cheap-ops** (`bench/results-<profile>-<tag>.json`, the newest harness generation per
  model). From `bench-frontier` it takes **debug only** (comment: "Other classes still come from
  cheap-ops"). The frontier create-file and edit-multi-mechanical rows from 2026-12-07 never reach the bar.
- cheap-ops (`bench/tasks.json`, `bench/task-classes.json`) has 3 scored read-qa tasks (R2, R3, D1; R1 is
  `exclude_from_bar`), 4 edit-single (E1, E3b, O1, O2), 2 edit-multi-mechanical (M1, M2; D2 is retired)
  and 3 create-file (G2, D3, T1). It has no debug task.

So the queue is cheap-ops passes (`night-run-3` kind `ops`, one `bench-models` pass each). #307 changed
`bench-cheap-ops`, so its `harness_sha` starts a new generation; Qwen4 has no cheap-ops file at all.

**Out of scope: debug.** It comes only from frontier debug ladders, a separate and longer run. Qwen4's
debug verdict stays `cloud` (no data), the fail-closed default.

**No optiq arm.** The bar does not compare with optiq, so `bench-capabilities` needs no optiq rows. An
optiq run on the new harness would also replace optiq's shipped evidence at the next
`bench-capabilities` write (`newest_generation` is per model), which is a manifest decision for the
owner, not for this plan. With one model there is nothing to interleave, so the time confound in #304
does not arise.

## Size

12 passes. The floor (5 runs) is not the binding limit; the Wilson LB is. With 12 runs and p_cloud as
today, the most failures a class can have and still be `trusted`:

| Class | Tasks | n | Bar | Max failures for `trusted` |
|---|---|---|---|---|
| read-qa (silent) | 3 | 36 | 0.95 | 0 |
| edit-single | 4 | 48 | 0.90 | 2 |
| edit-multi-mechanical | 2 | 24 | 0.90 | 0 |
| create-file | 3 | 36 | 0.90 | 1 |

At 5 runs read-qa (n = 15) could not reach 0.95 even with no failure. 12 is the fewest runs at which
every class can still be trusted.

Expected time: 12 × 25 min = 5 h (optiq took about 20 min a pass in the 64 GB tier nights; 25 allows
for Qwen4 being unmeasured on this suite), plus the probe and waits. Timeout 45 min a pass, 9 h worst case.

## Statistic

Per class, one condition (`cheap-ops profile=qwen4-35b-a3b-4bit temp=… harness=<new sha>`):
k = records with `verified: true`, n = judged records (`_outcome` not None: a timeout is a failure).
Exactly as `mise run bench-capabilities` computes it; it is the authority for the numbers, not this
file. The verdict is its `verdict()`: `trusted`, `not-yet` or `cloud`, local mode only (no hybrid run,
so delegate stays `cloud`).

**Denominator.** The report states, per class, records run, records judged (n) and unjudged records
dropped (`_outcome` None), plus passes that did not finish. A pass that fails, or in which no record made
a tool call, stops the launcher with no done marker; its file goes to `bench/quarantine/` with a suffix
naming the cause (AGENTS.md rule 6).

## What each outcome means for the manifest entry

- **trusted:** the class may be listed as trusted in Qwen4's opt-in block.
- **not-yet:** the point estimate clears the bar, the evidence does not. The entry ships with the class
  not trusted; more passes on the same harness can move it.
- **cloud:** Qwen4 does not do the class locally. The entry keeps it in the cloud.
- **Inconclusive:** fewer than 12 finished passes, or a harness fault. No verdict; rerun.

Writing `manifest/capabilities.json` and the manifest entry is the owner's decision after the run. This
plan changes neither.

## Running it

`qwen4-cap-launcher` here, derived from `../2026-12-07-qwen4/qwen4-launcher`: same free-GPU wait, venv
check, weight pin (`Qwen4-35B-A3B-4bit` @ `8f55c01`), `HF_HUB_OFFLINE=1`, tool-call probe and zero-tool-call
guard (on the cheap-ops `tool_calls` field). Own names: `qwen4-cap.log`, `.pid`, `.done`, so it cannot
collide with `qwen4.done`. Not armed by the repo; arm it as its header says, after this PR is on `main`.
