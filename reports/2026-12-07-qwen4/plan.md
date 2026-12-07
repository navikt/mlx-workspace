# Qwen4 35B A3B, 2026-12-07

Trigger: a new model (BENCHMARKING.md, «When we benchmark»). It is the direct successor to the optiq
default, and a colleague asked for it. The owner approved the download and run on 2026-12-07 (32.2 GB).
Scout: [working/2026-12-07-newmodels-scout.md](../../working/2026-12-07-newmodels-scout.md).

| Profile | Weights | Size |
|---|---|---|
| `qwen4-35b-a3b-4bit` | `mlx-community/Qwen4-35B-A3B-4bit` @ `8f55c0174eea7d6ee46ccaefdc1b59b219800209` | 32.2 GB |

## Runtime

No mlx-lm release loads `model_type: qwen4_moe`. Main has the `qwen4_exp` architecture (text only),
and ml-explore/mlx-lm#2140 adds the alias. That PR is unreviewed upstream; we read its whole
diff (+59 −2: the alias, FP8 dequant, a layer-type mapping; no I/O, network or eval). The profile
serves from its own venv, `~/.local/share/mlx-lm-pr2140` (mlx-lm `0.32.3.dev27+g7b35ab571`, mlx 0.32.5, built by `mise run qwen4-venv`), through the new `MLX_LM_BIN`,
`MLX_LM_VERSION` and `MLX_LM_MLX_VERSION` params. The server task refuses to start without an absolute path and
both pins, on a mismatch, or combined with `MLX_TOOL_PARSER=ifm`. Every other profile is unchanged: the default `MLX_LM_BIN` is `mlx_lm.server` from `.venv`.

So this run differs from optiq in two ways at once: the model and the runtime (0.32.3.dev with mlx 0.32.5,
against 0.31.x). A result here belongs to that pair.

Smoke test before the run (working log): the tool-call probe passed 5/5, and warm decode ran at 53 tok/s.

## Decision this run gates

Fixed before the first sample.

**Baseline.** This PR changes inputs of `harness_sha` (`_sandbox.py`, `_profiles.py`, `bench-frontier`),
so no earlier optiq file shares the harness. The queue therefore reruns optiq base after Qwen4, same set,
same harness. The comparison uses only the two runs' JSON files in `bench/frontier-*-base-2026120*.json`.

**Statistic.** Per cell (class × rung, 8 cells per model), k = samples with `verified && valid`, n = valid
samples (a timeout or a crash counts as a failure; an infra-invalid sample is out of n and reported).
Pooled = sum of the 8 cells. LB = one-sided 90 % Wilson lower bound, `_frontier.wilson` (z = 1.2816),
as `bench-frontier summary` prints it. `bench/analyse.py` has no frontier statistic; `bench-frontier summary`
is the authority for these numbers.

**Rules**, applied in order:
1. **Inconclusive:** either model has a cell with n < 8, or the probe fails for an infra reason. No decision; rerun.
2. **Provisional nav-pilot opt-in (alpha, not the default):** Qwen4's pooled LB ≥ optiq's pooled LB − 0.10,
   and no cell where optiq has k ≥ 5 while Qwen4 has k ≤ 2.
3. **Reject:** otherwise.

Making Qwen4 the default is not decided by this run. That needs an mlx-lm release and the capability gates
in `manifest/capabilities.json`. No manifest change in this PR.

## Standard set

`qwen4.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs, for Qwen4 and then
optiq. About 8 h (worst case 16 h), local only, $0 cloud. The venv comes from `mise run qwen4-venv`; the launcher
checks it before waiting. Before running it checks that both models' `refs/main` match the pins (Qwen4
`8f55c01`, optiq `70a3aa3`, the manifest's), and it runs with `HF_HUB_OFFLINE=1`. An online server moves
`refs/main`, which is what moved optiq to a newer template on 2026-12-07 until we put it back.

## Arm (after this PR is merged)
    cp reports/2026-12-07-qwen4/qwen4-launcher ~/tmp/ && nohup bash ~/tmp/qwen4-launcher >/dev/null 2>&1 &
