# Qwen3.6 35B A3B 8bit frontier, 2026-12-13

Pre-registered before the first sample. Queue: `bench/queue/approved/2026-12-13-qwen36-8bit.queue`, run by the night
dispatcher on Sunday 2026-12-13 (start_by 2026-12-14). Merging the PR that adds this plan and the queue is the approval.

## What runs

The frontier standard set for the 64 GB entry in `manifest/models.json` (`qwen3.6-35b-a3b-8bit`): create-file and
edit-multi-mechanical, rungs 1–4, base variant, 5 runs, the same set and timeouts as
[the Qwen4 8bit queue](../2026-12-12-qwen4-8bit/qwen4-8bit.queue). No capability passes; those are a later queue.

- **Profile** `profiles/qwen3.6-35b-a3b-8bit.toml`. It carries the manifest entry's key and name
  ("Qwen 3.6 35B A3B 8bit, 64 GB machines, 48 GB wired") and the same params (6 GiB prompt cache, 64k context,
  16k reply). The `-64g*` profiles are the bench variants it was chosen from.
- **Weights** `mlx-community/Qwen3.6-35B-A3B-8bit` @ `e06a74e6236a60c8367e1a3214e83d8b61b637b0`, the manifest's
  revision. Provenance: `mlx-community`. In the local HF cache `refs/main` names this revision, and the snapshot holds
  the index and all 8 shards it names, none empty.
- **Harness** `10ea5a3f1126`, the baseline's. Main's `62b80d948153` maps to it (#341).
- **Wired.** The profile needs 48 GB; the machine's `iogpu.wired_limit_mb` is 98304 (96 GB, owner: fine).
- **Time.** Qwen4 8bit took 19:50–21:47 for create-file and 21:48–22:41 for edit-multi-mechanical
  (`.bench-logs/qwen4-8bit.log`), 2.85 h. `est_hours` 4 adds load, probe and margin. Sunday's window runs all day and
  ends Monday 07:00.
- **User activity.** This runs in Sunday daytime. If the user becomes active (HIDIdleTime under 10 min) the dispatcher
  stops the step and quarantines its results (`-user-active`); the queue runs again on a later night.

## Statistic and rule

Fixed before the first sample.

**Statistic.** Pooled frontier k/80 and its Wilson lower bound from the pooled rows of
`bench-frontier summary --json` (#337), over this run's files only:

    python3 .mise/tasks/bench-frontier summary --json --glob 'frontier-qwen3.6-35b-a3b-8bit-base-202612*.json'

**Rule.** Rule 2 of [the 2026-12-12 plan](../2026-12-12-qwen4-8bit/plan.md), unchanged, against optiq's 2026-12-10
frontier files (57/80, LB 0.644, harness `10ea5a3f1126`): pooled LB ≥ optiq's pooled LB − 0.10 (0.544), and no cell
where optiq has k ≥ 5 while this model has k ≤ 2. Rule 1 (a cell with n < 8, or an infra probe failure) makes the run
inconclusive. Passing keeps the model in the comparison as level with optiq.

**Use.** The result feeds the site chart (frontier k/80 per manifest model). It does not by itself change
`manifest/models.json` or capabilities.
