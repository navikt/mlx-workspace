# Qwen4 35B A3B 8bit, 2026-12-12

Trigger: a new model (BENCHMARKING.md, «When we benchmark»). The owner approved the download of the 8bit build of
Qwen4 35B A3B. This is step 3–4 of the new-model protocol: tool-call probe, then the frontier standard set.

| Profile | Weights | Size | Wired |
|---|---|---|---|
| `qwen4-35b-a3b-8bit` | `mlx-community/Qwen4-35B-A3B-8bit` @ `b53e4e4ca4baad8b669c019e3d84f5235bbc3f91` | 59.9 GB | 80 GB |

## Model sources

- **Source.** `mlx-community`, allowed by the provenance rule (BENCHMARKING.md, «Model sources»). Downloaded into the HF
  cache at the pinned revision; log `~/tmp/qwen4-8bit-dl.log`.
- **Completeness.** The download was still running when this plan was written, so there are no shard sha256 values
  here. The launcher waits until the log shows `exit 0` and the snapshot has its index and every shard it names,
  present and non-empty. It refuses to run unless `refs/main` is the pinned revision, and keeps the hub offline.
- **Scan.** Not rechecked in this PR. The probe is the first load.

## Runtime and profile

Identical to `qwen4-35b-a3b-4bit` except the weights: the mlx-lm PR #2140 venv (`~/.local/share/mlx-lm-pr2140`, through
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
`qwen4-8bit.queue` first. The model is compared with those two optiq files only.

**Statistic.** Per cell (class × rung, 8 cells), k = samples with `verified && valid`, n = valid samples. A timeout
or a crash counts as a failure. An infra-invalid sample is left out of n and reported. Pooled = the sum over the 8 cells.
LB = the one-sided 90 % Wilson lower bound, `_frontier.wilson` (z = 1.2816), as printed by `bench-frontier summary`, which is
the authority for these numbers.

**Rules**, applied in order:
1. **Inconclusive:** either model has a cell with n < 8, or the probe fails for an infra reason. No decision; rerun.
2. **Provisional opt-in (alpha, not the default):** the model's pooled LB ≥ optiq's pooled LB − 0.10,
   and no cell where optiq has k ≥ 5 while the model has k ≤ 2. Next step: capability classes (protocol step 5).
3. **Reject:** otherwise.

**Comparison with the 4bit (descriptive only, decides nothing).** The report also puts the 8bit's per-cell k/n, pooled
and LB next to the Qwen4 4bit frontier result (`bench/frontier-qwen4-35b-a3b-4bit-base-20261210-002230.json` and
`…-025814.json`; 57/80, LB 0.644, [report](../2026-12-07-qwen4/report.md)). No test, no threshold.

No manifest change in this PR.

## Night budget

The 4bit's expected step times were 140 + 95 min (../2026-12-07-qwen4). 8bit doubles the weight reads per token, so
expected 160 + 110 min, about 4.5 h plus a 5-min probe. Worst case: the timeout caps, 280 + 190 min = 7.8 h. The
launcher starts the standard set only if at most 6 h have passed since it began.

## Standard set

`qwen4-8bit.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs. Local only, $0 cloud.
Workspace: `workspaces/qwen4-35b-a3b-8bit/` (gitignored). The launcher carries over the 128 GB-tier guards: it stops the
host opencode service, quarantines a pass that hits TIMEOUT or FAIL or makes no tool calls, and stops there.

## Arm (after this PR is merged and the download is done)

    mise run vram-set 80   # owner: needs sudo
    cp reports/2026-12-12-qwen4-8bit/qwen4-8bit-launcher ~/tmp/ && nohup bash ~/tmp/qwen4-8bit-launcher >/dev/null 2>&1 &
