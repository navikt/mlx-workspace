# Flint 1.1, 2026-12-10

Trigger: a new model (BENCHMARKING.md, «When we benchmark»). On 2026-12-10 the owner approved downloading and
converting Flint 1.1 and said: "Run other models as well if we have any new models we have not benchmarked yet".
This is step 3–4 of the new-model protocol: tool-call probe, then the frontier standard set.

| Profile | Weights | Size |
|---|---|---|
| `flint-v1.1-4bit` | `~/models/flint-v1.1-4bit`, converted from `RecursiveSI/flint-v1.1` @ `db1fdc0fbffecf3b1df4fa2b0d44b75e5237e469` | 21 GB, 4.507 bpw |

## Model sources

- **Source.** No official or `mlx-community` MLX build exists, so we converted the official weights (Apache 2.0, 39.8B MoE,
  2.5B active) with `mlx_lm.convert` from the pr2140 venv, at 4 bits with group size 64.
- **Files.** The converted directory holds only safetensors, JSON, the Jinja template and the card. No configuration file
  contains `auto_map`, `model_file` or `trust_remote_code`. `config.json`: `model_type` `flint`, `FlintForCausalLM`.
- **Chat template.** The conversion copied the template. We could not diff it against the source again here,
  because the source download is no longer on disk. It uses GLM-style tool calls
  (`<tool_call>name<arg_key>…</arg_key><arg_value>…</arg_value></tool_call>`) and replays `reasoning_content` as `<think>`.
- **Scan.** Not rechecked in this PR.

Shard sha256 values. `flint-launcher` refuses to run unless the index's shards are exactly these files and each one matches:

```
7293a752fca569d87c4bbbf6c8c537a90354fdfa4a67be8aa105ca3bc27a9729  model-00001-of-00005.safetensors
edefaf181b8e24c50c31ba101db7a54cbcce4a42c37671f2d43be7a712ca7413  model-00002-of-00005.safetensors
eee7290c450ca185680f722d7bb320fd05c9cae6f9db8fdb3b1551dba78a8948  model-00003-of-00005.safetensors
bdbb0a50890e45b623b9fa27ce030a25270bafd9647828915e4a1dfccbf3aebc  model-00004-of-00005.safetensors
9ef25f89a12e10e238952e8e56fce5175acdbe3cb5afc89520d08031980003dc  model-00005-of-00005.safetensors
```

## Runtime

This profile uses the same venv as Qwen4: `~/.local/share/mlx-lm-pr2140` (mlx-lm `0.32.3.dev27+g7b35ab571`, mlx 0.32.5,
built by `mise run qwen4-venv`), served through `MLX_LM_BIN`. That venv loads `model_type: flint`. We checked this by
importing it only; the probe is the first real load. mlx-lm reads `tool_parser_type: glm47` from `tokenizer_config.json`,
and its template inference gives the same answer (`<arg_key>`). Our server task needs no parser parameter (`MLX_TOOL_PARSER` is
only for `ifm`). The glm47 parser has not been tested on this model, so the probe decides.

Sampling follows `generation_config.json`: temperature 1.0, top_p 0.95, top_k 20. The template has no `enable_thinking`
switch, and its generation prompt is a bare `<|assistant|>`, so `MLX_CHAT_TEMPLATE_ARGS` is not set. If the model
thinks at length, the 420 s chunk timeout shows up as TIMEOUT, and the launcher quarantines that pass.

## Decision this run gates

Fixed before the first sample. This is the same rule as [the Qwen4 plan](../2026-12-07-qwen4/plan.md).

**Baseline.** optiq's frontier files from 2026-12-10, `bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-035116.json`
(create-file) and `…-053212.json` (edit-multi-mechanical), both have `harness_sha` `10ea5a3f1126`. That is also what
`harness_sha()` returns on main at this PR, and this PR changes none of its inputs. So we do not rerun optiq. The launcher
recomputes `harness_sha` before it runs and refuses if the value has moved. In that case this plan needs an optiq rerun
added to `flint.queue` first. The comparison uses only those two optiq files and the two Flint files from this run.
The models also differ in runtime (pr2140 venv against optiq's mlx-lm), so a result belongs to the model and runtime together.

**Statistic.** Per cell (class × rung, 8 cells per model), k = samples with `verified && valid`, n = valid samples. A timeout
or a crash counts as a failure. An infra-invalid sample is left out of n and reported. Pooled = the sum over the 8 cells.
LB = the one-sided 90 % Wilson lower bound, `_frontier.wilson` (z = 1.2816), as printed by `bench-frontier summary`, which is
the authority for these numbers.

**Rules**, applied in order:
1. **Inconclusive:** either model has a cell with n < 8, or the probe fails for an infra reason. No decision; rerun.
2. **Provisional nav-pilot opt-in (alpha, not the default):** Flint's pooled LB ≥ optiq's pooled LB − 0.10,
   and no cell where optiq has k ≥ 5 while Flint has k ≤ 2. Next step: capability classes (protocol step 5).
3. **Reject:** otherwise.

No manifest change in this PR.

## Standard set

`flint.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs, Flint only. About 4 h
(8 h worst case), local only, $0 cloud. Workspace: `workspaces/flint-v1.1-4bit/` (gitignored), cloned at the target's
pinned ref `b0351ed`. The launcher carries over the guards from `../2026-12-10-qwen4-capabilities/qwen4-cap-launcher`:
it stops the host opencode service, quarantines a pass that hits TIMEOUT or FAIL, and stops on a pass with no tool calls.

## Arm (after this PR is merged, and after the optiq queue)
    cp reports/2026-12-10-flint/flint-launcher ~/tmp/ && nohup bash ~/tmp/flint-launcher >/dev/null 2>&1 &
