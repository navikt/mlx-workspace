# Nemotron 3.5 Lightning OptiQ 4bit capability classes (plan stub)

Prepared, not approved. Queue: `nemotron-cap.queue` in this folder. The approval PR moves both files: the queue to
`bench/queue/approved/`, this plan to `reports/<date>-nemotron-capabilities/plan.md`, and sets `start_by`.

## Condition

Runs only if Nemotron passes rule 2 of [the 2026-12-12 plan](../2026-12-12-qwen4-8bit/plan.md) on its
frontier standard set on harness `10ea5a3f1126` (owner decisions 2026-12-12 and 2026-12-13), read from that plan's own command (only the
2026-12 files count; the older 62/80 is another harness generation):

    python3 .mise/tasks/bench-frontier summary --glob 'frontier-nemotron-3.5-lightning-30b-a3b-optiq-4bit-base-202612*.json'

On a fail, or an inconclusive run under rule 1, nothing is queued and the owner gets the report.

## What runs, statistic, stopping rule

Unchanged from [the Qwen4 capability plan](../2026-12-10-qwen4-capabilities/plan.md): 12 cheap-ops
passes, per-class k/n and verdict exactly as `mise run bench-capabilities` computes them, the same denominator
reporting, and the same stopping rule (top up only to 12 clean passes). Debug is out of scope here, as it was there;
it is a separate prepared queue that still needs its own plan.

- Profile `profiles/nemotron-3.5-lightning-30b-a3b-optiq-4bit.toml`, wired 48 GB.
- Weights `mlx-community/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-OptiQ-4bit` @
  `8ec4fb1863e3d8878914178a3b53e7842f3c372e` (the profile's pin; Nemotron is not in `manifest/models.json`).

## Use

Owner decision 2026-12-12: opt-in only at `trusted` in at least one class. Any `manifest/models.json` or `capabilities.json`
change is a separate reviewed release PR; a new default needs its own plan and the owner's go (owner decision 2026-12-12).
