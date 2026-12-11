# 128 GB tier, 2026-12-11

Trigger: new models (BENCHMARKING.md, «When we benchmark»). The owner approved the 128 GB-tier candidates from the
2026-12-10 scout for download and local conversion. This is step 3–4 of the new-model protocol for each: tool-call probe,
then the frontier standard set.

**This tier does not serve the 48/64 GB fleet.** None of these models fits a 48 or 64 GB machine with its KV cache.
A good result here informs the upper tier (hardware-tier-backlog.md, «128 GB»), not the nav-pilot default.

| Profile | Weights | Size | Wired |
|---|---|---|---|
| `qwen3-coder-next-4bit` | `~/models/qwen3-coder-next-4bit`, from `Qwen/Qwen3-Coder-Next` @ `a7fbcb5` | ~45 GB | 64 GB |
| `mistral-small-4-4bit` | `~/models/mistral-small-4-4bit`, from `mistralai/Mistral-Small-4-119B-2603` @ `7ecb947` | ~68 GB | 96 GB |
| `qwen3-coder-next-8bit` | `~/models/qwen3-coder-next-8bit`, from `Qwen/Qwen3-Coder-Next` @ `a7fbcb5` | ~85 GB | 96 GB |

## Model sources

- **Source.** Official weights at the pinned revisions, converted locally with `mlx_lm.convert` from the main `.venv`
  (`~/tmp/dl-convert.sh`: safetensors, JSON, Jinja, tokenizer, licence and card only; group size 64). The `mlx-community`
  builds exist but their HF scan was not finished, so the provenance rule sends us to the official weights.
- **Licences.** Both Apache 2.0.
- **Completeness.** The conversions were still running when this plan was written, so there are no shard sha256 values
  here. The launcher checks each directory at start: the index exists and every shard it names is present and non-empty.
  It waits while `dl-convert` or `mlx_lm convert` runs, and skips (and logs) a model whose directory is incomplete.
- **Scan.** Not rechecked in this PR. The probe is the first load.

## Runtime

The main `.venv` mlx-lm, which has `qwen3_next` and `mistral4` (`mistral3` wraps it). No `MLX_LM_BIN`.

- **Qwen3-Coder-Next** is non-thinking only; no template args. mlx-lm infers the `qwen3_coder` parser. Sampling from
  `generation_config.json`: temperature 1.0, top_p 0.95, top_k 40. KV is 24 KiB per token (1.5 GiB at 64k). The 4bit
  weights plus KV plus a 4 GB prompt cache are just over 48 GB, so it gets 64 GB.
- **Mistral Small 4** runs the non-thinking arm. The chat template reads `reasoning_effort` (`none` or `high`, default
  `none`). `.mise/tasks/server` forwards `MLX_CHAT_TEMPLATE_ARGS` to `apply_chat_template`, so the profile passes
  `{"reasoning_effort": "none"}` explicitly. mlx-lm infers the `mistral` parser (`[TOOL_CALLS]`). The card gives a
  temperature of 0.0–0.7 for `none`; we use 0.15. The `high` arm is not in this plan.

## Decision this run gates

Fixed before the first sample. This is the same rule as [the Flint plan](../2026-12-10-flint/plan.md), applied to each
model on its own.

**Baseline.** optiq's frontier files from 2026-12-10, `bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-035116.json`
(create-file) and `…-053212.json` (edit-multi-mechanical), both with `harness_sha` `10ea5a3f1126`. That is also what
`harness_sha()` returns on main at this PR, and this PR changes none of its inputs. So we do not rerun optiq. The launcher
recomputes `harness_sha` before it runs and refuses if the value has moved; then this plan needs an optiq rerun added to
`128gb.queue` first. Each model is compared with those two optiq files only. The runtimes differ, so a result belongs to the
model, quantisation and runtime together.

**Statistic.** Per cell (class × rung, 8 cells per model), k = samples with `verified && valid`, n = valid samples. A timeout
or a crash counts as a failure. An infra-invalid sample is left out of n and reported. Pooled = the sum over the 8 cells.
LB = the one-sided 90 % Wilson lower bound, `_frontier.wilson` (z = 1.2816), as printed by `bench-frontier summary`, which is
the authority for these numbers.

**Rules**, applied in order, per model:
1. **Inconclusive:** either model has a cell with n < 8, or the probe fails for an infra reason. No decision; rerun.
2. **Provisional 128 GB-tier opt-in (alpha, not the default):** the model's pooled LB ≥ optiq's pooled LB − 0.10,
   and no cell where optiq has k ≥ 5 while the model has k ≤ 2. Next step: capability classes (protocol step 5).
3. **Reject:** otherwise.

No manifest change in this PR.

## Night budget

Step times so far: optiq cf 1.7 h, emm 0.6 h (2026-12-10). Flint cf 4.6 h (timeouts), emm 2.5 h (2026-12-11).
The worst case per model is the timeout caps in the queue: 280 + 190 min = 7.8 h.

| Order (by fit) | Expected | Worst | Starts only if |
|---|---|---|---|
| 1. `qwen3-coder-next-4bit` (3B active, 4bit) | 3 h | 7.8 h | ≤ 7 h after start |
| 2. `mistral-small-4-4bit` (6B active, ~2× the decode cost) | 4.5 h | 7.8 h | ≤ 5.5 h after start |
| 3. `qwen3-coder-next-8bit` (3B active, 8bit) | 4 h | 7.8 h | ≤ 6 h after start |

Plus about 10 min of probes. Expected tonight: models 1 and 2, about 7.5 h. **Next night: `qwen3-coder-next-8bit`**,
unless model 1 or 2 ends early (a parser reject, a quarantined pass). The start-by limit (10 h minus the expected hours)
lets the launcher make that call; a skipped model is logged, and rearming the launcher next night runs only models
without a done marker. If model 1 hits its worst case, model 2 also moves to the next night.

One wired limit for the whole night: 96 GB, the highest any model needs. The launcher refuses to start below 98304 MB and
checks each profile's `gpu_wired_limit_gb` again before its model.

## Standard set

`128gb.queue`: create-file r1–r4 and edit-multi-mechanical r1–r4, variant `base`, 5 runs, per model. Local only, $0 cloud.
Workspaces: `workspaces/<profile>/` (gitignored), cloned at the target's pinned ref `b0351ed`. The launcher carries over
the Flint guards: it stops the host opencode service, quarantines a pass that hits TIMEOUT or FAIL or makes no tool calls,
and ends that model there; the next model still runs.

## Arm (after this PR is merged and the conversions are done)

    mise run vram-set 96   # owner: needs sudo
    cp reports/2026-12-11-128gb-tier/128gb-launcher ~/tmp/ && nohup bash ~/tmp/128gb-launcher >/dev/null 2>&1 &
