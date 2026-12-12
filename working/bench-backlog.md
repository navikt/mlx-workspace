# Bench backlog

Living document (AGENTS.md rule 11): update the status column in place when an item moves. Purpose: the machine never
runs out of approved work. When a night finishes, the next prepared queue is approved by a PR that moves one file from
`bench/queue/prepared/` to `bench/queue/approved/` and sets its `start_by`.

Prepared queues are inert: `night-dispatch` lists only `bench/queue/approved/*.queue` on `origin/main`
(`list_queues`, and its self-check proves a file in another folder is ignored). A prepared file also carries
`start_by: START_BY`, which the dispatcher refuses ("no start_by date") if a file is ever approved unedited.

Sources: owner decisions rounds 7–9 (bench v3 handoff, `decisions.md`; latest round wins), `manifest/models.json`,
`bench/frontier-summary.json`, `.mise/tasks/night-dispatch` header, the bench v3 portfolio. Hours come from the logs named
per item.

## The full set, per model

Owner round 8: full set = frontier standard set (k/80, harness `10ea5a3f1126` or a mapped equivalent) plus every
capability class with its own k/n. Read-qa, edit-single, edit-multi-mechanical and create-file come from 12 cheap-ops
passes; debug comes only from frontier debug ladders, rung 1 (`_by_class.py`; the Qwen4 capability plan).

| Model | Frontier on 10ea5a3f1126 | 12 cheap-ops passes | Debug on 10ea5a3f1126 |
|---|---|---|---|
| qwen3.6-35b-a3b-optiq (default) | done, 57/80 | done (#322) | missing: 4/10 is on `3ddd8d4e1be1` |
| qwen3.6-35b-a3b-8bit | approved, Sunday 13 Dec (#343) | missing (sunday-more branch) | missing (sunday-more branch) |
| qwen4-35b-a3b-4bit (runtime) | done, 57/80 | done (2026-12-10) | missing, 0/0 (round 9; sunday-more branch if it fits) |
| Nemotron 3.5 Lightning OptiQ 4bit (candidate) | running from the qwen4-8bit launcher; 62/80 is an older harness | only after a rule-2 pass | only after a rule-2 pass |

Not in scope: Qwen4 8bit (128 GB, report only, round 8), the withdrawn Qwen3.8-27B entries (round 7), Coder-Next
(round 6).

## Ranked list

Order: owner's matrix (rounds 7–9), then the spikes (round 8 moved them after the matrix), then the rest.

| # | Item | Model | Kind | Est GPU h | Wired GB | Condition | Runner | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | Frontier standard set | qwen3.6-35b-a3b-8bit | frontier | 5 | 48 | none | night-dispatch | approved (#343) |
| 2 | 12 cheap-ops passes, debug | qwen3.6-35b-a3b-8bit | ops, debug | see that branch | 48 | round 9 | night-dispatch | owned by `queue/2026-12-13-sunday-more` |
| 3 | Debug | qwen4-35b-a3b-4bit | debug | see that branch | 48 | round 9 | night-dispatch | owned by `queue/2026-12-13-sunday-more` if it fits; else prepare like #6 |
| 4 | Frontier standard set | Nemotron | frontier | running | 48 | none | qwen4-8bit launcher | running; verdict by rule 2 |
| 5 | 12 cheap-ops passes | Nemotron | ops | 3 | 48 | rule-2 pass | night-dispatch | prepared: `nemotron-cap.queue` + plan stub |
| 6 | Debug, rung 1 | Nemotron | debug | 1 | 48 | rule-2 pass; needs plan | night-dispatch | prepared: `nemotron-debug.queue`; needs plan before approval |
| 7 | Debug, rung 1 | qwen3.6-35b-a3b-optiq | debug | 1 | 36 | owner go (round 7 calls optiq done); needs plan | night-dispatch | prepared: `optiq-debug.queue`; needs plan before approval |
| 8 | A-S1 Colima memory confound | optiq | spike | < 1 | 36 | after the matrix (round 8) | coordinator launcher | not preparable: no task (issue draft below) |
| 9 | A-S2 REAL-7 fixtures, quarantined | optiq, Qwen4 4bit | spike | 6–12 | 36, 48 | after A-S1 | coordinator launcher | not preparable: no runner (issue draft below) |
| 10 | Cloud anchor, REAL-7 | cloud | cloud | 0 | – | with A-S2; cap 700 credits (round 8) | coordinator launcher | not preparable: no runner, cost cap (issue draft below) |
| 11 | Track B pilot validation | none (no model) | gold, no-op, wrong-fix | 0 | – | private repo only | private-repo runner | not preparable here (issue draft below) |

Hour bases:

- #1: `reports/2026-12-13-qwen36-8bit/plan.md` («Time»).
- #5: optiq and Qwen4 cheap-ops passes took 8–11 min each (`.bench-logs/optiq-cap.log`, `.bench-logs/qwen4-cap.log`).
  12 × 11 min = 2.2 h, plus a probe and a minute between passes: 3 h.
- #6, #7: rung-1 debug steps took 3–14 min (`.bench-logs/night3-20260929-074434/steps.jsonl`,
  `.bench-logs/night3-20261012-173434`); 1 h covers the 65-min timeout.
- #8, #9: the portfolio's estimates (A-S1 < 1 h; A-S2 70 samples × 5–10 min).

Total for the prepared queues (#5–#7): 5 GPU hours, all conditional. With the spikes: 11–18 h after #1–#4.

## Plans

- #5 has a plan stub (`bench/queue/prepared/nemotron-cap.plan.md`) that reuses existing rules unchanged: rule 2 of
  `reports/2026-12-12-qwen4-8bit/plan.md` as the gate, and the statistic and stopping rule of
  `reports/2026-12-10-qwen4-capabilities/plan.md`.
- #6, #7: **needs plan before approval.** No rule in the repo fixes the debug run count. The prepared line is
  night-run-3's canonical debug step (2 runs, rung 1), but `bench-capabilities` needs at least 5 runs for `trusted`
  (`BAR["min_runs"]`), so 2 runs can only give `not-yet` or `cloud`. The run count is the owner's call.

## Not preparable for night-dispatch

night-dispatch runs only frontier and `ops` steps, local only, cost cap 0 (header; round 8). These need a
coordinator-armed launcher with owner authority. Issue drafts below are not filed.

### A-S1 Colima memory confound

Missing: a task that loads optiq, sends one fixed prompt 5 times with Colima stopped, idle, and running REAL's
evaluator image, and records swap, wired limit, load and tok/s. Nothing in `.mise/tasks/` does this.

> **Title:** A-S1: Colima memory spike task (exploration)
>
> Build `.mise/tasks/spike-colima-memory` with `--self-check`: optiq server up, one fixed prompt × 5 in three
> conditions (Colima stopped, idle, running REAL's evaluator image), recording swap, `iogpu.wired_limit_mb`, 1-min load
> and tok/s. Output goes to `bench/quarantine/` stamped `exploration: true`. Verdict is descriptive (portfolio A-S1).
> Under 1 GPU hour, 0 credits. Runs after the matrix (owner round 8), from a coordinator-armed launcher, not
> night-dispatch. Stops a VM only if it started it.

### A-S2 REAL-7 fixtures and the cloud anchor

Missing: a runner for navikt/copilot's 7 REAL fixtures in this repo. `--exploration` exists only in `bench-frontier`
(#331), which runs this repo's own tasks. Also missing: A-S0 (cplt toolchain smoke, moved to Monday), and for the
anchor a launcher with a hard credit stop. Open: the anchor's priced estimate (350–630 credits for 35 samples) against
the 700 cap (round 8).

> **Title:** A-S2: run the 7 REAL fixtures on optiq and Qwen4 4bit, quarantined, plus a capped cloud anchor
>
> Runner for navikt/copilot's REAL fixtures (4 Kotlin, 3 TypeScript), pinned by SHA, no copilot change. 7 × 2 models ×
> 5 trials = 70 samples, all written with `--exploration` to `bench/quarantine/`. Per sample: seconds, tool calls,
> tokens_in, load, swap. Colima off during agent runs; `check.py` evaluates in a batch. Cap per sample recorded
> (portfolio suggests 1800 s; to be fixed before the first sample). Cloud anchor: one cloud run of the same 7 fixtures,
> about 35 samples, launcher stops at 700 credits (owner round 8). Depends: A-S0 green, A-S1 done. Coordinator-armed
> launcher; night-dispatch stays local-only with cost cap 0.

### Track B pilot validation

Gold, no-op and wrong-fix validation runs for the pilot tasks. Tasks, keys and gold live in the private repo only
(owner round 4); nothing from it goes into this public repo.

> **Title (in the private repo):** Track B pilot: gold / no-op / wrong-fix validation of the 9 pilot tasks
>
> For each pilot task, run the CI-job command at the frozen SHA three ways: with the gold fix (must go green), with no
> change (must stay red), with a known-wrong fix (must stay red). A task that fails any of the three leaves the pilot.
> No model, 0 GPU. Install step may use the read:packages token outside cplt only (owner round 5, D6). Results stay in
> the private repo.

## After the matrix

- Unfreeze the harness inputs (round 8) and land #333's cheap-ops fix; that starts a new cheap-ops generation, so later
  capability passes no longer pool with the matrix.
