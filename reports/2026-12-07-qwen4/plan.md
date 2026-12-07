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
serves from its own venv, `~/.local/share/mlx-lm-pr2140` (mlx-lm `0.32.3.dev27+g7b35ab571`, mlx 0.32.5),
through the new `MLX_LM_BIN` and `MLX_LM_VERSION` params. The server task refuses to start on a
version mismatch. Every other profile is unchanged: the default `MLX_LM_BIN` is `mlx_lm.server` from `.venv`.

So this run differs from optiq in two ways at once: the model and the runtime (0.32.3.dev with mlx 0.32.5,
against 0.31.x). A result here belongs to that pair.

Smoke test before the run (working log): the tool-call probe passed 5/5, and warm decode ran at 53 tok/s.

## Decision this run gates

Fixed before the first sample, with the rules from the
[2026-10-11 plan](../2026-10-11-newmodels/plan.md): compare cf and fm r1–r4 against optiq base, per cell,
as k/n with the one-sided 90 % Wilson lower bound (`bench/analyse.py`).
- **Provisional opt-in in nav-pilot (alpha, not the default):** the probe parses, and the pooled cf+fm
  LB is at least optiq's pooled LB minus 0.10, with no cell at 0/10 that optiq passes.
- **Replace optiq as the default:** not decided by this run. That needs an mlx-lm release, and the
  capability gates in `manifest/capabilities.json`.
- **Reject:** otherwise.
No manifest change in this PR.

## Standard set

`qwen4.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs. About 4 h,
local only, $0 cloud.

## Arm (after this PR is merged)
    cp reports/2026-12-07-qwen4/qwen4-launcher ~/tmp/ && nohup bash ~/tmp/qwen4-launcher >/dev/null 2>&1 &
