---
models: ["flint-v1.1-4bit", "qwen3.6-35b-a3b-optiq"]
headline: "27/80"
verdict: "fail"
---

# Flint 1.1 against optiq on the quality frontier, 2026-12-11

## Question
Is Flint 1.1 (4-bit, converted locally) good enough on create-file (cf) and edit-multi-mechanical (emm), rungs r1–r4,
for a provisional nav-pilot opt-in? The rule was fixed in [plan.md](plan.md) before the first sample.

## What shipped
Nothing. No manifest change. The profile status is now `skipped`.

## Method
Variant base, 2 tasks per rung, 5 runs: 10 samples per cell, 8 cells per model. Flint ran on the pr2140 venv
(mlx-lm `0.32.3.dev27+g7b35ab571`, mlx 0.32.5) with the card's sampling (temperature 1.0, top_p 0.95, top_k 20).
The baseline is optiq's frontier files from 2026-12-10. All four files have `harness_sha` `10ea5a3f1126`, so optiq was
not rerun (plan, «Baseline»). The tool-call probe passed: `finish_reason` `tool_calls`, parsed by glm47.
Success means `verified && valid`. A timeout counts as a failure. LB is the one-sided 90 % Wilson lower bound
(`_frontier.wilson`, z = 1.2816) of the pooled 8 cells.

## Results
k/n per cell, from `mise run bench-frontier -- summary`. No sample was invalid (0 of 160).

| Model | cf r1 | cf r2 | cf r3 | cf r4 | emm r1 | emm r2 | emm r3 | emm r4 | Pooled | LB |
|---|---|---|---|---|---|---|---|---|---|---|
| Flint 1.1 4bit | 0/10 | 1/10 | 2/10 | 0/10 | 9/10 | 3/10 | 6/10 | 6/10 | 27/80 | 0.274 |
| optiq | 5/10 | 4/10 | 4/10 | 4/10 | 10/10 | 10/10 | 10/10 | 10/10 | 57/80 | 0.644 |

Timeouts at the 420 s cap: Flint 46 of 80 (cf 35 of 40, emm 11 of 40), optiq 3 of 80.

## Verdict
**Reject** (plan rule 3). Every cell has n = 10, and the probe passed, so rule 1 (inconclusive) does not apply.
Flint's pooled LB of 0.274 is below optiq's 0.644 minus 0.10 (0.544), so rule 2 fails. The cell guard also fails: create-file r1 has optiq at 5/10
and Flint at 0/10. The verdict is the same either way.

## Likely cause (hypothesis, not tested)
Most failures are timeouts, not wrong code. The template has no `enable_thinking` switch, and the probe response
carries a long `reasoning` field. At temperature 1.0 the model likely thinks past the 420 s cap. A run with thinking
off or a lower temperature would test this. It is not planned.

## Limits
- Two tasks per rung.
- Flint ran a day after optiq, on a different runtime. The result belongs to the model and runtime together.
- opencode v2 results are not comparable with v1 history.
- The chat template was not diffed against the source after conversion (plan, «Model sources»).

## Weights
All Flint weights are deleted except `~/models/flint-v1.1-4bit`.

## Sources
`bench/frontier-flint-v1.1-4bit-base-20261211-013457.json` (cf), `bench/frontier-flint-v1.1-4bit-base-20261211-061114.json` (emm),
`bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-035116.json`, `bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-053212.json`,
[results 1](flint-v1.1-4bit-results-1.md), [results 2](flint-v1.1-4bit-results-2.md), [plan](plan.md).
