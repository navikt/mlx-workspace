# Sunday 2026-12-13: Qwen3.6 8bit capability passes, debug ladders for Qwen3.6 8bit, Qwen4 4bit and optiq

Pre-registered before the first sample. Merging the PR that adds this plan and its four queues is the approval (#350 later added `b2`, Nemotron debug, after its rule-2 pass). They
run on the night dispatcher after `2026-12-13-d1-qwen36-8bit.queue` (#343), in name order:

| Queue (`bench/queue/approved/`) | Lines | est_hours | Basis |
|---|---|---|---|
| `2026-12-13-d2-qwen36-8bit-ops.queue` | 12 `ops` passes, timeout 70, expect 12 min | 3 | optiq's 12 passes took 7–9 min each (`.bench-logs/optiq-cap.log`, 2026-12-10/11); this model's cheap-ops tasks took 4.7–9.2 min a pass on 2026-10-12 (`-64g` profile) against optiq's 5.8–6.7. 12 × 12 min = 2.4 h, plus probe and margin. |
| `2026-12-13-d3-qwen36-8bit-debug.queue` | 1 `base` step, debug, rungs 1–4, 5 runs, timeout 420, expect 150 | 4 | 40 samples. Earlier debug rung-1 samples: 1.2 min mean (`qwen3.6-35b-a3b-8bit-64g`), 0.5–1.6 min (optiq). Higher rungs took 3.6–9.9 min mean on 27B models. Cap 900 s an attempt. |
| `2026-12-13-b2-nemotron-debug.queue` | same line, `nemotron-3.5-lightning-30b-a3b-optiq-4bit` (approved 2026-12-13 after its rule-2 pass) | 4 | Same basis; its 10 old debug samples are on an older harness and never pool with these. |
| `2026-12-13-a1-qwen4-4bit-debug.queue` | same line, `qwen4-35b-a3b-4bit` | 4 | Same basis; no earlier debug sample for this model. |
| `2026-12-13-c1-optiq-debug.queue` | same line, `qwen3.6-35b-a3b-optiq` (the default entry) | 4 | Same basis. Its 10 earlier debug samples are rung 1 only, on an older harness. |

Common to all queues: harness `10ea5a3f1126`, `start_by` 2026-12-14, wired from each profile's `gpu_wired_limit_gb`
(48 GB, optiq 36 GB; `iogpu.wired_limit_mb` is 98304). Weights pinned to the `manifest/models.json` revision; in the
local HF cache `refs/main` names it and the snapshot holds every shard its index names, none empty:
`mlx-community/Qwen3.6-35B-A3B-8bit` @ `e06a74e6…` (8 shards), `mlx-community/Qwen4-35B-A3B-4bit` @ `8f55c017…`
(7 shards), `mlx-community/Qwen3.6-35B-A3B-OptiQ-4bit` @ `70a3aa32…` (6 shards). Sunday's window runs all day and ends Monday 07:00; a queue that no longer fits is skipped, not cut short.
User activity stops a step and quarantines its results (`-user-active`) as in #343's plan.

## 1. Capability passes, Qwen3.6 8bit

Twelve `bench-models` cheap-ops passes on `qwen3.6-35b-a3b-8bit`, the lines of
[optiq's queue](../2026-12-10-optiq-v2-capabilities/optiq-cap.queue) with this profile. They feed
`bench-capabilities` for read-qa, edit-single, edit-multi-mechanical and create-file.

**Rule.** `bench-capabilities`, unchanged: one-sided 90 % Wilson LB against `BAR` (`.mise/tasks/bench-capabilities`).
The verdicts from the newest harness generation replace older generations for this model, even where that loses a
trusted class (owner decision 2026-12-13, recorded in the coordinator's decision log). The update to `capabilities.json` and `manifest/models.json` is a separate,
reviewed release PR. Nothing is written to either automatically.

## 2. Debug class

Checked against `main` before queuing:

- **Step kind.** Debug is a frontier class (`bench/frontier/tasks-isoppfolgingstilfelle.json`, `db-r1-b1` to
  `db-r4-b6`), so it runs as night-run-3 kind `base` with classes `debug`. `select()` takes 2 validated tasks a rung;
  `db-r4-b5` fails validation and is not picked.
- **Postgres.** `bench-frontier` starts one Postgres per sample outside the sandbox itself (`PG_CLASSES`,
  `pg_start`/`pg_stop`) from the zonky binaries in the Gradle cache. Nothing is started outside cplt by hand.
- **Result files.** The step writes `frontier-<profile>-base-*.json`, the pattern night-run-3 and night-dispatch's
  pass check accept for `base`. `bench-capabilities` takes debug from these files only (base variant, one condition per
  harness_sha).
- **Qwen4 runtime.** `profiles/qwen4-35b-a3b-4bit.toml` serves through `MLX_LM_BIN`
  (`~/.local/share/mlx-lm-pr2140/bin/mlx_lm.server`, present). The same profile ran create-file through night-run-3 on
  2026-12-10 (`.bench-logs/night3-20261210-002147/steps.jsonl`, status OK).

**Same tests.** The debug arms (Qwen3.6 8bit, Qwen4 4bit, Nemotron, optiq) run identical tasks, rungs and runs on the
same harness, so every model has the same debug evidence.

**Rule.** For each arm, the existing debug verdict rule in `bench-capabilities` `verdict()`: debug is a silent class, so the bar is
`BAR["x_silent"]` (0.95) times the pooled cloud debug pass rate for the harness (or the overall cloud debug rate when
this harness has no cloud arm), on the one-sided 90 % Wilson LB, with at least 5 runs and 2 tasks. No new threshold.
The verdict reaches capabilities only through the same separate release PR as above.

## Inconclusive runs and denominators

- **Gradle.** Neither `workspaces/qwen3.6-35b-a3b-8bit` nor its Gradle check exists in the main checkout (#343's plan,
  «Workspace»). Same rule: any `verified: false` sample whose `build_tail` shows a Gradle offline dependency-resolution
  error makes that run inconclusive. It is reported as inconclusive and rerun on a later night; no sample is excluded
  from k/n by hand.
- **Denominators.** Each report gives n per class (and per rung for debug) and in total, and lists every
  infra-invalid, discarded or quarantined sample and pass with its reason. A quarantined pass (`-user-active`,
  `-no-tool-calls`) is named, not silently dropped.

## Order (owner decision 2026-12-13, before any sample)

Newest models first. The queues were renamed so name order is: `a1` Qwen4 4bit debug, `b*` Nemotron (prepared; approved only on a rule-2 pass), `c1` optiq debug (the default, the baseline), then `d1`–`d3` Qwen3.6-35B-A3B-8bit (frontier, capability passes, debug), which run only if the window has time left. Renaming changes no queue content, rule or threshold.


**Debug verdicts** (owner decision 2026-12-13, #348): not decided until a cloud (Sonnet) debug pass on rungs 1–4 on harness `10ea5a3f1126` exists. No verdict is read from the older rung 1–3 cloud rate.
