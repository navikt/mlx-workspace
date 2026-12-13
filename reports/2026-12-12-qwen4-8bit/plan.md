# Qwen4 35B A3B 8bit and Nemotron 3.5 Lightning OptiQ 4bit, 2026-12-12

Trigger: a new model (BENCHMARKING.md, «When we benchmark»). The owner approved the download of the 8bit build of
Qwen4 35B A3B, and added Nemotron 3.5 Lightning OptiQ 4bit to the same night, after Qwen4. This is step 3–4 of the
new-model protocol for each: tool-call probe, then the frontier standard set.

| Profile | Weights | Size | Wired |
|---|---|---|---|
| `qwen4-35b-a3b-8bit` | `mlx-community/Qwen4-35B-A3B-8bit` @ `b53e4e4ca4baad8b669c019e3d84f5235bbc3f91` | 59.9 GB | 80 GB |
| `nemotron-3.5-lightning-30b-a3b-optiq-4bit` | `mlx-community/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-OptiQ-4bit` @ `8ec4fb1863e3d8878914178a3b53e7842f3c372e` | 22.8 GB | 48 GB (existing profile) |

## Model sources

- **Source.** `mlx-community`, allowed by the provenance rule (BENCHMARKING.md, «Model sources»). Downloaded into the HF
  cache at the pinned revisions; logs `~/tmp/qwen4-8bit-dl.log` and `~/tmp/nemotron-dl.log` (queued after Qwen4's).
  Nemotron's HF scan is clean (owner, 2026-12-12).
- **Completeness.** The download was still running when this plan was written, so there are no shard sha256 values
  here. The launcher does not start while any `hf download` runs. Before each model it waits for that model's own
  download log to show an exit, until the model's start-by. A model is skipped (logged) and the next one still runs
  if its log does not show `exit 0`, or its snapshot lacks the index or a shard the index names (or one is empty).
- **Pin.** `hf download --revision <sha>` writes no `refs/`. If `refs/main` is absent and the pinned snapshot is
  complete, the launcher writes `refs/main` = the pinned sha; if `refs/main` names another revision, it skips the model.
  The hub stays offline.
- **Scan.** Not rechecked in this PR. The probe is the first load.

## Runtime and profile

**Nemotron** keeps its existing profile unchanged (main `.venv` mlx-lm, `nemotron_h`; tool parsing unverified, the probe
checks it). Wired 48 GB, below tonight's 80.

**Qwen4 8bit** is identical to `qwen4-35b-a3b-4bit` except the weights: the mlx-lm PR #2140 venv (`~/.local/share/mlx-lm-pr2140`, through
`MLX_LM_BIN`), thinking off, temperature 0.6, top_p 0.95, top_k 20, min_p 0, 64k context, 12 GiB prompt cache.

**Wired limit 80 GB.** Weights 59.9 GB. KV: 10 full-attention layers of 40 (the other 30 are linear attention with a
fixed state), 2 KV heads × 256 dims × K and V × 2 bytes = 20 KiB per token, 1.3 GB at 64k. Prompt cache 12.9 GB
(`MLX_CACHE_BYTES`). Sum 74.1 GB; 80 GB leaves about 6 GB headroom, the same margin rule as the 4bit's 48 GB
(32.2 + 1.3 + 12.9 = 46.4).

## Decision this run gates

Fixed before the first sample. This is the same rule as [the 128 GB tier plan](../2026-12-11-128gb-tier/plan.md).

**Baseline.** optiq's frontier files from 2026-12-10, `bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-035116.json`
(create-file) and `…-053212.json` (edit-multi-mechanical), both with `harness_sha` `10ea5a3f1126`. That is also what
`harness_sha()` returns on main at this PR, and this PR changes none of its inputs. So we do not rerun optiq. The launcher
recomputes `harness_sha` before it runs and refuses if the value has moved; then this plan needs an optiq rerun added to
`qwen4-8bit.queue` first. Each model is compared with those two optiq files only.

**Nemotron's earlier 62/80 is not comparable.** It came from an older harness generation. Tonight is the first
measurement of Nemotron on harness `10ea5a3f1126`, and only tonight's files count for the rule.

**Statistic.** Per cell (class × rung, 8 cells), k = samples with `verified && valid`, n = valid samples. A timeout
or a crash counts as a failure. An infra-invalid sample is left out of n and reported. Pooled = the sum over the 8 cells.
LB = the one-sided 90 % Wilson lower bound, `_frontier.wilson` (z = 1.2816), as printed by `bench-frontier summary`, which is
the authority for these numbers. Tonight's files only, one call per model (the default glob would pool Nemotron's
old-harness runs):

    python3 .mise/tasks/bench-frontier summary --glob 'frontier-qwen4-35b-a3b-8bit-base-202612*.json'
    python3 .mise/tasks/bench-frontier summary --glob 'frontier-nemotron-3.5-lightning-30b-a3b-optiq-4bit-base-202612*.json'
    python3 .mise/tasks/bench-frontier summary --glob 'frontier-qwen3.6-35b-a3b-optiq-base-20261210-0[35][35][12][16]*.json'


**Rules**, applied in order, per model:
1. **Inconclusive:** either model has a cell with n < 8, or the probe fails for an infra reason. No decision; rerun.
2. **Provisional opt-in (alpha, not the default):** the model's pooled LB ≥ optiq's pooled LB − 0.10,
   and no cell where optiq has k ≥ 5 while the model has k ≤ 2. Next step: capability classes (protocol step 5).
3. **Reject:** otherwise.

**Comparison with the 4bit (descriptive only, decides nothing).** The report also puts the 8bit's per-cell k/n, pooled
and LB next to the Qwen4 4bit frontier result (`bench/frontier-qwen4-35b-a3b-4bit-base-20261210-002230.json` and
`…-025814.json`; 57/80, LB 0.644, [report](../2026-12-07-qwen4/report.md)). No test, no threshold.

No manifest change in this PR.

## Night budget

| Order | Expected | Worst | Starts only if |
|---|---|---|---|
| 1. `qwen4-35b-a3b-8bit` | 4.5 h | 7.8 h | ≤ 5.5 h after start |
| 2. `nemotron-3.5-lightning-30b-a3b-optiq-4bit` (optiq-like: cf 1.7 h, emm 0.6 h) | 2.6 h | 7.8 h | ≤ 7.5 h after start |

Expected tonight: both, about 7.1 h plus two 5-min probes. If Qwen4 runs long, Nemotron moves to the next night;
rearming runs only models without a done marker (`qwen4-8bit-<model>.done`). A failure in one model does not skip the
other.

Qwen4: the 4bit's expected step times were 140 + 95 min (../2026-12-07-qwen4). 8bit doubles the weight reads per token, so
expected 160 + 110 min, about 4.5 h plus a 5-min probe. Worst case: the timeout caps, 280 + 190 min = 7.8 h. The
launcher starts the standard set only if at most 5.5 h have passed since it began.

## Standard set

`qwen4-8bit.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs, per model. Local only,
$0 cloud. Workspaces: `workspaces/<profile>/` (gitignored). The launcher carries over the 128 GB-tier guards: it stops the
host opencode service, quarantines a pass that hits TIMEOUT or FAIL or makes no tool calls, and ends that model there;
the next model still runs.

## Arm (after this PR is merged and the downloads are done, or while they finish: the launcher waits)

    mise run vram-set 80   # owner: needs sudo
    cp reports/2026-12-12-qwen4-8bit/qwen4-8bit-launcher ~/tmp/ && nohup bash ~/tmp/qwen4-8bit-launcher >/dev/null 2>&1 &

## Result (2026-12-13)

From `mise run bench-frontier -- summary`, pooled per model on harness 10ea5a3f1126, tasks cd8780d1d644 (cf + emm, r1–r4, 5 runs; LB = one-sided 90 % Wilson). Rule 2 bar: optiq LB − 0.10 = 0.544.

| Model | Pooled | LB | Rule 2 | Next step |
|---|---|---|---|---|
| qwen3.6-35b-a3b-optiq (baseline) | 57/80 | 0.644 | baseline | none |
| nemotron-3.5-lightning-30b-a3b-optiq-4bit | 51/80 | 0.566 | pass, cell guard holds | capability passes and debug queued (#350) |
| qwen4-35b-a3b-8bit | 52/80 | 0.579 | pass | report only: 128 GB tier deprioritized, not better than the 4-bit (57/80) |

Neither beats optiq, so no default change. Nemotron's 62/80 on harness 855cba4e0fd0 does not carry over to this harness.
