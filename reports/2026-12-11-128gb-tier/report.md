# 128 GB tier, results, 2026-12-11/12

Pre-registered in [plan.md](plan.md). Raw samples: `bench/frontier-qwen3-coder-next-{4bit,8bit}-base-*.json`, two files per
model. Per-file reports: `qwen3-coder-next-*-results-{1..4}.md` in this directory. Cell numbers come from
`mise run bench-frontier -- summary --glob <file>`; pooled bounds from `_frontier.wilson` (z = 1.2816) on the same samples.
All six files carry `harness_sha` `10ea5a3f1126`, the value the plan fixed.

**Limit.** `harness_sha` does not hash the client. The optiq baseline files record `opencode v2.4.6`; the Coder-Next
files record `opencode v2.5.1` (field `opencode` in each result file). The comparison crosses a client version.

**This tier does not serve the 48/64 GB fleet.** A verdict here is for the upper tier only. No manifest change.

## Verdicts

| Model | create-file k/n | edit-multi-mechanical k/n | Pooled | Pooled LB | Rule |
|---|---|---|---|---|---|
| `qwen3.6-35b-a3b-optiq` (baseline, 2026-12-10) | 17/40 | 40/40 | 57/80 | 0.644 | – |
| `qwen3-coder-next-4bit` | 25/40 | 32/40 | 57/80 | 0.644 | 2: provisional opt-in |
| `qwen3-coder-next-8bit` | 18/40 | 37/40 | 55/80 | 0.618 | 2: provisional opt-in |
| `mistral-small-4-4bit` | – | – | – | – | probe rejected (parser), no samples |

Threshold for rule 2: optiq's pooled LB − 0.10 = 0.544. Both Qwen3-Coder-Next builds clear it.

Per cell, k/n (r1, r2, r3, r4):

| Model | create-file | edit-multi-mechanical |
|---|---|---|
| optiq | 5/10, 4/10, 4/10, 4/10 | 10/10, 10/10, 10/10, 10/10 |
| 4bit | 8/10, 9/10, 7/10, 1/10 | 5/10, 7/10, 10/10, 10/10 |
| 8bit | 8/10, 4/10, 2/10, 4/10 | 9/10, 8/10, 10/10, 10/10 |

- **Rule 1 (inconclusive).** Every cell has n = 10, and both Qwen probes parsed tool calls. Not triggered.
- **Rule 2, cell guard.** The cells where optiq has k ≥ 5 are create-file r1 and edit-multi-mechanical r1–r4. Neither model
  has k ≤ 2 in any of them. 8bit's create-file r3 (2/10) is a cell where optiq has 4/10, so the guard does not apply.
- **Next step** for both, per the plan: capability classes (protocol step 5).

## Denominators

80 samples per model, 0 infra-invalid in all six files. Timeouts count as failures and are inside n.

| Model | File | Samples | Timeouts | Invalid |
|---|---|---|---|---|
| optiq | `…-20261210-035116` | 40 | 3 (all cf-r4-b) | 0 |
| optiq | `…-20261210-053212` | 40 | 0 | 0 |
| 4bit | `…-20261211-214946` | 40 | 8 (cf-r4-a, cf-r4-b) | 0 |
| 4bit | `…-20261211-235129` | 40 | 0 | 0 |
| 8bit | `…-20261212-010716` | 40 | 4 (all cf-r4-b) | 0 |
| 8bit | `…-20261212-031541` | 40 | 0 | 0 |

4bit's create-file r4 (1/10) is mostly those 8 timeouts.

## 8bit against 4bit

The 8bit build did not do better: 55/80 against 57/80, with the same pooled verdict. It is better on edit-multi-mechanical
(37 against 32) and worse on create-file (18 against 25). On disk the weights are 79 GB against 42 GB, and the profiles
wire 96 GB against 64 GB. Peak memory during the runs was not recorded. During the 4bit run the wired limit was
98304 MB (96 GB) for the whole night, per the plan; the preflight warned that the profile declares 64 GB.

## Mistral Small 4

Facts only; no conclusion is drawn here.

- `.bench-logs/128gb.log`: `2026-12-12 01:05:25 mistral-small-4-4bit: rejected: parser`. The launcher moved on to the
  8bit model. At 04:56 it logged `mistral-small-4-4bit not done; no 128gb.done, rearm next night`.
- The probe response (`.bench-logs/128gb-probe-mistral-small-4-4bit.json`, mlx-lm server
  `0.32.3.dev8+g0d4d3d04f`) has `finish_reason` `stop` and the call as plain text in `content`:
  `[TOOL_CALLS]read_file[ARGS]{"path": "build.gradle.kts"}`. The server did not parse it into `tool_calls`.
- `~/tmp/dl-convert.log` ends the Mistral step with `[2026-12-11 12:37:11] mistral download FAILED`, after
  `httpx2.ReadError: [SSL] record layer failure`.
- Even so, `~/models/mistral-small-4-4bit` exists: 62 GB, 14 safetensors shards, files dated 2026-12-11 18:59–19:00.
  `.bench-logs/128gb.log` shows `dl-convert-mistral.sh` running at 17:58 and 18:06 the same day. Where these weights came
  from is established by `~/tmp/dl-convert-mistral.sh` and `~/tmp/dl-convert-mistral.log`: the script downloads
  `mistralai/Mistral-Small-4-119B-2603` at revision `7ecb947` to `~/models/src/mistral-small-4`. The log has retries
  at 2026-12-11 17:45 and 18:05, `mistral downloaded` at 18:59, 4bit conversion (4.500 bits per weight) done at 19:00,
  and the source removed.
- The owner deleted the 4bit build on 2026-12-12. Mistral is parked, see issue #329.
