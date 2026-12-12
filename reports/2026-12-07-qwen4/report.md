---
models: ["qwen4-35b-a3b-4bit", "qwen3.6-35b-a3b-optiq"]
headline: "57/80"
verdict: "pass"
---

# Qwen4 35B A3B against optiq on the quality frontier, 2026-12-10

## Question
Is Qwen4-35B-A3B at least as good as the optiq default on create-file (cf) and edit-multi-mechanical (emm),
rungs r1–r4, so that nav-pilot can offer it as a provisional opt-in? The rule was fixed in [plan.md](plan.md)
before the first sample.

## What shipped
Nothing yet. No manifest change. The nav-pilot opt-in (a Qwen4-only mlx-lm pin in `navikt/copilot`) is the next step
and is held for the owner.

## Method
Variant base, 2 tasks per rung, 5 runs: 10 samples per cell, 8 cells per model. Both models ran in one
launcher on the same harness (`10ea5a3f1126`) and the same client (opencode v2.4.6), with Qwen4 first and optiq
second. Qwen4 was served by mlx-lm `0.32.3.dev27+g7b35ab571` (ml-explore/mlx-lm#2140) with mlx 0.32.5. Optiq ran on the
repo's `.venv`. Weights were pinned: Qwen4 `8f55c01`, optiq `70a3aa3`, with `HF_HUB_OFFLINE=1`. Success means
`verified && valid`. LB is the one-sided 90 % Wilson lower bound (z = 1.2816) of the pooled 8 cells. `mise run bench-frontier -- summary` prints the pooled k/n and LB per model, variant and condition (`_frontier.wilson` on the summed cells); run it with `--glob 'frontier-qwen4-*.json'` for the Qwen4 line.

## Results
k/n per cell. No sample was invalid (0 of 160).

| Model | cf r1 | cf r2 | cf r3 | cf r4 | emm r1 | emm r2 | emm r3 | emm r4 | Pooled | LB |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4 35B A3B 4bit | 4/10 | 4/10 | 4/10 | 5/10 | 10/10 | 10/10 | 10/10 | 10/10 | 57/80 | 0.644 |
| optiq (rerun) | 5/10 | 4/10 | 4/10 | 4/10 | 10/10 | 10/10 | 10/10 | 10/10 | 57/80 | 0.644 |

## Verdict
**Provisional opt-in** (plan rule 2). Every cell has n = 10, so rule 1 (inconclusive) does not apply. Qwen4's pooled
LB of 0.644 is at least optiq's LB minus 0.10, and no cell has optiq at 5 or more with Qwen4 at 2 or below.

The two models are level, not one ahead. Both are perfect on emm and weak on cf (about 40 %), where optiq's cf
was lower than on earlier harnesses.

## Limits
- Two tasks per rung.
- Qwen4 ran entirely before optiq, so time of night and thermal state are confounded with the model (#304).
- Qwen4 runs on an unreleased mlx-lm. The result belongs to that runtime pair.
- opencode v2 results are not comparable with v1 history. The two arms here are comparable with each other.
- This is a text-only port: no MTP and no vision.
- Not measured: speed under load, long context, read-qa or debug.

## Decision
Routing is unchanged. Next comes the nav-pilot opt-in: alpha, not the default, with a Qwen4-only runtime pin.
Making Qwen4 the default needs an mlx-lm release and the capability gates.

## Sources
`bench/frontier-qwen4-35b-a3b-4bit-base-20261210-002230.json`, `bench/frontier-qwen4-35b-a3b-4bit-base-20261210-025814.json`,
`bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-035116.json`, `bench/frontier-qwen3.6-35b-a3b-optiq-base-20261210-053212.json`,
[results 1](qwen4-35b-a3b-4bit-results-1.md), [results 2](qwen4-35b-a3b-4bit-results-2.md),
[results 3](qwen3.6-35b-a3b-optiq-results-3.md), [results 4](qwen3.6-35b-a3b-optiq-results-4.md), [plan](plan.md).
Invalid runs on 2026-12-09: `bench/quarantine/*-cplt-gh-guard.json`.
