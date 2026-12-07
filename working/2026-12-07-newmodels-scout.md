# New local models since 2026-10-11 (scout, working)

Status: in progress. Started 2026-12-07.
Previous scan: [reports/2026-10-11-newmodels](../reports/2026-10-11-newmodels/report.md).
Current default: qwen3.6-35b-a3b-optiq (see `manifest/models.json`).

## Repo status at start
- main at e66377b (#302); no open PRs. Last report 2026-10-15 (#285 A/B).
- Routine bench runs paused since 9 Oct; a new model is a trigger.

## Log
- 2026-12-07: research dispatched to agy (gemini-4-neon-medium, plan mode).
- 2026-12-07: results in; repos and PR states verified; candidates below.
- 2026-12-07: a colleague asked on Slack to bench Qwen4-35B-A3B on the lokale-modeller tasks. They report it is fast and accurate on an M4 Pro 48 GB, with weak Norwegian. Running it needs mlx-lm PR #2140 (open).

## Candidates
Source: agy (gemini-4-neon-medium) research, 2026-12-07. Checked by the coordinator: every HF repo
exists, and createdAt, license and `model_type` match (HF API). Every mlx-lm PR state matches (`gh pr view`).
Benchmarks are the vendors' own numbers; not checked here.

| Model | HF repo | Created | Total / active | 4-bit | Runs on mlx-lm main? | Vendor coding scores |
|---|---|---|---|---|---|---|
| Flint 1.1 | `RecursiveSI/flint-v1.1` (convert; v1.0 in mlx-community) | 2026-12-02 | 39.8B / ~2.5B MoE | ~23–27 GB est. | yes (arch #1998 merged, `glm47` parser) | SWE-V 76.6, TB2.1 64.5 |
| Qwen4-35B-A3B | `Qwen/Qwen4-35B-A3B`, `mlx-community/Qwen4-35B-A3B-4bit` | 2026-12-03 | 56.8B on disk / 3B | 32.2 GB | no: `qwen4_moe` in open #2140 | numbers only in a PNG; unverified |
| Inkling 2 Mini | `thinkingmachines/Inkling-2-Mini`, `mlx-community/Inkling-2-Mini-4bit` | 2026-11-17 | 26.4B / 3.4B looped | 17.3 GB | no: #2086 arch, #2115 parser open | SWE-V 79.2, TB2.1 71.6 |
| MiniCPM5-15B-A2.5B | `openbmb/MiniCPM5-15B-A2.5B-MLX` (official MLX) | 2026-11-18 | 15B / 2.5B | 9.2 GB | no: arch in open #2124 | SWE-V 68.4, TB2.1 50.2 |
| Nanbeige4.3-33B | `Nanbeige/Nanbeige4.3-33B` (convert) | 2026-10-24 | 33.1B dense | ~19 GB est. | yes (`llama`, `qwen3_coder`) | TB2.1 80.9, SWE-Pro 60.3 |
| Mellum2.1-12B Instruct | `JetBrains/Mellum2.1-12B-A2.5B-Instruct` (convert) | 2026-11-13 | 12.1B / 2.5B | ~7 GB est. | yes | SWE-V 40.4: weak |

All are Apache 2.0. Excluded as too large for 64 GB: DeepSeek-V4.1-Flash, Mistral-Large-4, Inkling-2-Small,
ERNIE-5.5-Flash, Xing4.1, Ling-3.2-air. Granite-switch-4.1-30b excluded: no mlx-lm support.
Full agy output: kept in the session scratchpad only, not committed.

## Proposed next step (needs owner go: download + GPU run)
1. Flint 1.1: runnable today. Convert from official weights (provenance rule), then tool-call probe, then frontier cf/fm r1–r4.
2. Qwen4-35B-A3B and Inkling 2 Mini: the strongest on paper, but blocked on mlx-lm #2140 / #2086+#2115. Re-check when they merge.
3. Nanbeige 33B dense: optional. Expect it to be slow, like the earlier dense 27B models.
4. Drop Mellum2.1 Instruct.
