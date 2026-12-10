# New local models since 2026-10-11 (scout, working)

Status: finished 2026-12-10. Results: [reports/2026-12-07-qwen4/report.md](report.md); tonight: [reports/2026-12-10-qwen4-capabilities/plan.md](../2026-12-10-qwen4-capabilities/plan.md).
Previous scan: [reports/2026-10-11-newmodels](../2026-10-11-newmodels/report.md).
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

## Qwen4-35B-A3B: local test and provisional ship (2026-12-07)

The owner asked for a local test today, and for provisional nav-pilot support this week if the test is good.

Runtime facts (checked):
- mlx-lm main already has the `qwen4_exp` architecture (text only; no MTP, no vision). No release has it:
  v0.32.0–v0.32.2 lack the directory.
- PR #2140 (head `7b35ab5`, +59 −2) only adds the alias `qwen4_moe` → `qwen4_exp`, FP8 block dequant, and a
  mapping from `indexed_attention` to `full_attention`. Read in full: no I/O, network or eval. Not reviewed
  upstream yet, and no CI has run on it.
- The `mlx-community/Qwen4-35B-A3B-4bit` config has `model_type: qwen4_moe`, so main without the PR cannot load it.
- nav-pilot pins one shared runtime for every model: mlx-lm 0.31.3 / mlx 0.32.0 from a hashed requirements.txt
  (`navikt/copilot` `cli/nav-pilot/internal/local/runtime.go`).

Local test: scratch venv with mlx-lm @ `7b35ab5` (0.32.3.dev27) and mlx 0.32.5; weights pinned to an
mlx-community revision. Steps: chat, tool-call probe, then the frontier cf/fm r1–r4 if the owner says go.

Shipping implication: to support Qwen4, nav-pilot must move off 0.31.3 to an unreleased git commit. That changes
the runtime for every local user, including the default optiq. The two safe options are (a) a per-model runtime
pin, opt-in for Qwen4 only, or (b) waiting for an mlx-lm release that includes the alias. Both are `navikt/copilot`
changes and need the owner's go. The manifest is a release, so it also needs a second model's review before merge.

### Smoke test result (2026-12-07, M5 Max, idle machine, load ~4)
Weights: `mlx-community/Qwen4-35B-A3B-4bit` @ `8f55c0174eea7d6ee46ccaefdc1b59b219800209`. Server: mlx-lm @ `7b35ab5`,
`enable_thinking: false`, port 8090.
- Loads and serves. No errors in the server log.
- Chat: correct `is_prime`. Warm decode 53.2 tok/s (490 tokens in 9.2 s). The cold first call ran at 17.5 tok/s.
- Tool-call probe: 5/5. Every call came back as `finish_reason: tool_calls` with `read_file {"path": "src/app.js"}`,
  0.6–0.8 s each.
- Not yet measured: frontier cf/fm r1–r4, long context, multi-turn work. A smoke test is not a quality result.
The server was stopped after the test.

### Bench armed (2026-12-07 11:09)
- #303 merged as `25230ff` after two Fable rounds (round 1: changes needed; round 2: approve on the exact head).
  Residuals are in #304.
- Launcher pid 1866, log `.bench-logs/qwen4.log`. It waits for the wired limit of 48 GB (`mise run vram-set 48`,
  needs sudo, owner) and 5 min of free GPU. Then: probe, Qwen4 cf+emm, optiq cf+emm. About 8 h.
- After the run: apply plan rule 1–3 and write the report. If the rule says opt-in, prepare the nav-pilot PR
  (step 2, `navikt/copilot`, held for the owner).

### 2026-12-09: run invalid; two client breakages
- The run at 19:57–20:44 is invalid: 160/160 samples ended in about 5 s with 0 tool calls. cplt 2026.12.08's gh guard
  refused to start (gh config dir writable through the bench XDG_CONFIG_HOME). Fixed in #305; quarantined;
  follow-ups in #306.
- The second breakage, found by a real smoke session after #305: on 2026-12-08 Homebrew replaced opencode 1.19.6 with
  opencode-v2 2.4.6. `--pure` is gone, and sessions default to a host background service that cplt flags
  as a sandbox escape (`--standalone` avoids it). The owner chose to port the harness to v2 (2026-12-09).
  The port is being done on branch `fix/opencode-v2`. Results after the port are not comparable with v1 history; the
  Qwen4/optiq pair stays comparable because both run on v2.

### 2026-12-10: run valid, verdict provisional opt-in
Qwen4 and optiq are level at 57/80 (LB 0.644) each; 0 invalid samples. See reports/2026-12-07-qwen4/report.md.
Owner, 2026-12-10: no more inference before tonight; analyse and plan only.

## Plan: step 2, nav-pilot opt-in (navikt/copilot; owner go needed before any PR)
1. `cli/nav-pilot/internal/local/runtime.go` pins one mlx-lm (0.31.3) and mlx (0.32.0) for every model.
   Add an optional per-model runtime: a second hashed requirements set (mlx-lm @ 7b35ab5, mlx 0.32.5), installed into
   its own venv only when a user picks a model that declares it. Default users get no change and no download.
2. Manifest: a `runtime` field on the Qwen4 entry, `default: false`, channel alpha. `schema_version` stays 1
   if older clients ignore unknown fields. Check that first: an old client must skip the entry, not crash.
3. Capability block: Qwen4 inherits nothing. It gets its own "unmeasured" block until bench-capabilities has rows.
4. Reviews: Fable on the nav-pilot change (supply chain: unreleased mlx-lm pinned by SHA with hashes) and on the
   manifest entry (it is a release). Språkvask for any Norwegian user text.
5. Exit: when mlx-lm ships a release with the `qwen4_moe` alias, drop the extra runtime and move Qwen4 onto the shared pin.
Open decisions in ~/handoff/claude-hans/USER-TODO.md.
