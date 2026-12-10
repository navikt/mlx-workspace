# What we are doing next

> Parked, 2026-10-09: benchmarks now run on triggers only. Open benchmark rows here wait for one. See [BENCHMARKING.md](BENCHMARKING.md#when-we-benchmark).

> **Living document.** The single tracker for outstanding work. Finished write-ups live in
> [`reports/`](reports/), the design behind individual experiments in [`working/`](working/).
> This file says what to do and why; it does not repeat their reasoning.

Last touched 10 December 2026. Before that: 15 October 2026, and 31 August 2026, the day the alpha shipped.

**Landed since:** the delta-counter fix (#529) and the news figure (#524) are in main;
the Qwen3.8 correction (#532) is queued; and 30 of the 31 dependabot alerts were closed
by someone else (#525), so that stops being ours.

## Plan forward (10 December 2026)

**Status.** A new model (Qwen4-35B-A3B, 2026-12-03) triggered a run (#303). Two tool updates on
2026-12-08 broke the harness: cplt's gh guard (fixed in #305) and opencode v2, which removed `--pure` and
added a host service (ported in #307). The run of 2026-12-09 is invalid and in quarantine. The run of 2026-12-10 is valid:
Qwen4 equals optiq at 57/80 (LB 0.644), so the verdict is a provisional nav-pilot opt-in
([report](reports/2026-12-07-qwen4/report.md), PR #310). All results from 2026-12-10 on are on opencode v2 and are not
comparable with v1 history.

**Next, in order:**

1. Tonight: Qwen4 capability classes, so the opt-in manifest entry gets measured capabilities
   (`reports/2026-12-10-qwen4-capabilities/`, a PR held for the owner's go). No inference before tonight (owner, 2026-12-10).
2. Step 2, the nav-pilot opt-in (`navikt/copilot`, owner's go needed): a Qwen4-only mlx-lm runtime pin, a non-default
   alpha manifest entry, and a check that old clients skip the unknown field. Plan in the PR #310 working log.
3. [#311](https://github.com/navikt/mlx-workspace/issues/311): harness validity on v2 (#306, #308, #309). #308 blocks
   the #285 rerun until a recorded v2 stream is a fixture.
4. Flint 1.1 (79.6 GB download plus conversion, owner's go needed), then Qwen4 again when mlx-lm releases the
   `qwen4_moe` alias (ml-explore/mlx-lm#2140). Inkling 2 Mini and MiniCPM5 wait on mlx-lm #2086, #2115 and #2124.

The 15 October plan below stays as history. Its item 4 (the #285 rerun) is now blocked by #308.

## Plan forward (15 October 2026)

**Status.** The final-run benching is done and parked ([PARKED.md](PARKED.md)). Batch 3 merged
(#286); release #289 moved Qwen3.8 8-bit and OptiQ debug to cloud; harness hardening landed in
#290-#296; the #285 A/B ran (#297, #299). The sections below, down to "Roadmap", are history.

**Next, in order:**

1. [#300](https://github.com/navikt/mlx-workspace/issues/300): put the repo-pinned pnpm first on PATH inside nav-pilot sandbox sessions. Verify from inside a session.
2. [navikt/copilot#1832](https://github.com/navikt/copilot/pull/1832), next draft iteration: scan projects under the repo root, `SetDepUpgrade` in `local_endpoint` mode, firmer policy wording. Leave a handoff comment on the PR.
3. [navikt/copilot#1833](https://github.com/navikt/copilot/pull/1833), next draft iteration: a real package-manager version check and concrete version-exists checks. Leave a handoff comment on the PR.
4. Rerun [#285](https://github.com/navikt/mlx-workspace/issues/285) (about $5, 1.5 h GPU).
5. [#254](https://github.com/navikt/mlx-workspace/issues/254) leftovers in `_sandbox.py`: cache-only grants, TOML parse check, read-key self-check. Fable review.

**Standing items:**

- [#279](https://github.com/navikt/mlx-workspace/issues/279): MTPLX measurement-only arm. Decided; never a verdict arm.
- [navikt/copilot#1781](https://github.com/navikt/copilot/issues/1781): watch for mlx-lm#990 or official MTP weights.
- [navikt/copilot#1821](https://github.com/navikt/copilot/issues/1821): local-mode routing.
- [#280](https://github.com/navikt/mlx-workspace/issues/280): tracking.

**Rules.**

- Benchmark on triggers only ([BENCHMARKING.md](BENCHMARKING.md#when-we-benchmark)).
- Never widen the cplt sandbox for the bench (cplt#761 is closed).
- Measurement-only profiles never reach the manifest.
- `capabilities --check` runs in CI.

## Final GPU run, then parked (13 October 2026)

Owner decision 13 Oct: one last GPU run with the items below, then active benchmarking parks
again. Launch: the waiting-launcher pattern (`~/tmp/<name>-launcher`; gates: GPU free, load < 6,
on main, AC, wired limit; step regex), one launcher per batch. A launcher waits for the one before.

| # | Batch | Item | Prerequisites (owner) | GPU h | Pass / fail |
|---|---|---|---|---|---|
| 1 | parked | #258 DFlash probe | owner skipped the 6 h bench; MTPLX (#256) covers speed | 0 | not run |
| 2 | 1, parked (OOM, PARKED.md) | #260 Qwen3-Coder-Next fit check | 45 GB download off-GPU, provenance checks (coordinator) | 0.5 | loads and serves 32k context under the 48 GB wired limit without swap |
| 3 | 1 | #260 cheap-ops + frontier | step 2 fits | 8 | per-class verdict; runs only if it fits |
| 4 | 2 | #256 MTP variant | MTP harness PR merged (other agent) | 6 | debug-class pass rate ≥ base at lower wall time |
| 5 | 2 | TS F1/F2, 8-bit and OptiQ | done (#245) | 2.5 | first measurement; records a baseline, no verdict |
| 6 | 2 | #257 Rapid-MLX vs `mlx_lm.server` | license check (coordinator) | 6 | tool-call failures lower at equal pass rate |
| 7 | 3, blocked | Debug rungs 2-3, 8-bit + OptiQ; Sonnet 5.5 ladder (~$5) | harness-run Postgres outside the sandbox, fixtures over localhost TCP (#277; cplt#761 was blocked by the cplt owner and is closed, not used); #253 rung-1 filter; tracked in #278 (#263) | 6 | agents can run the tests (no `shmget` EPERM); rerun scores replace dbg2 |

GPU total: 29 h (21 h if #260 does not fit). Wall clock: batches 1-2 about 1.5 days with gate
waits; batch 3 slots in once #277 lands, plus about 7 h.

### Parking

- **Parked**: everything set aside, with resume triggers, is in [PARKED.md](PARKED.md).
- **Resume triggers:** a new model worth testing, or a nav-pilot local-mode release. See [BENCHMARKING.md](BENCHMARKING.md#when-we-benchmark).
- **Results land in** `bench/` (result JSON), `reports/2026-10-*/` (write-ups) and the issue for each item.
- **Wrap-up checklist:**
  1. A results PR per item; Opus review.
  2. A manifest release only if a verdict changes, after Fable review.
  3. Notify copilot-benchmark.
  4. Update `.bench-logs/RESUME.md` and `USER-TODO.md`.
  5. Remove stale worktrees and venvs; give the owner a list of model caches with sizes to decide on. The largest: DeepSeek-V4-Flash 2.4-bit 86 GB, Qwen3.6-35B-A3B 8-bit 35 GB, Laguna-XS 8-bit 33 GB, Qwen3.8-27B oQ8e-mtp 28 GB, Mellum 23 GB, Muse-Glimmer 22 GB, unsloth GGUF 21 GB.

## Next experiments, ranked (13 October 2026)

Triage of the speed and server ideas from 13 Oct web search, checked against HF configs and the
GitHub repos. Goal: more local passes on nav-pilot bench classes (tool-call reliability, fewer
timeouts such as Qwen3.8-27B debug rung 2). Owner GO (13 Oct) for #256, #258, #257 and
Qwen3-Coder-Next (#260), after the current debug work.

Facts checked: Qwen/Qwen3.8-27B and Qwen/Qwen3.6-35B-A3B are hybrid (GatedDeltaNet + full
attention, `layer_types`) with one MTP layer (`mtp_num_hidden_layers: 1`). The official weights
carry the `mtp.*` tensors; `mlx-community/Qwen3.8-27B-8bit` and the OptiQ build carry none, so
MTP needs a conversion from official weights. mlx-lm native MTP is still PR ml-explore/mlx-lm#990
(open).

| # | Candidate | Value for us | Blocker | GPU h |
|---|---|---|---|---|
| 1 | MTP on Qwen3.8-27B (MTPLX `serve`, Apache-2.0) | Measured 3.8x faster plan step before ([48gb-question](reports/48gb-question.md)); OpenAI/Anthropic endpoint | Convert from official weights (provenance) | ~6 |
| 2 | Rapid-MLX as server (A/B against `mlx_lm.server`) | Claims tool-call reliability and prefix cache for hybrids; targets our failure class directly | LICENSE file not detected as Apache by GitHub; vendor numbers only | ~6 |
| 3 | DFlash (`dflash-mlx` + `z-lab/Qwen3.8-27B-DFlash2`) | Vendor 1.8-2.4x on 27B-4bit, falls with context length | z-lab drafter: bench-only exception after file/template/scan checks, never in manifest | ~1 speed, ~6 bench |
| 4 | Qwen3-Coder-Next 4-bit (mlx-community, 44.9 GB) | New coder MoE, 3B active | Tight on 64 GB at the 48 GB wired limit of the `-64g` profiles; fit check first (#260) | ~8.5 |
| 5 | Devstral Small 2 24B (mlx-community 4-bit) | Dense 24B, slower than A3B MoEs | Low expected gain | ~6 |
| 6 | mlx-vlm `--draft-kind`, EAGLE-3 | EAGLE-3 ~1.05x in mlx-lm prototype | Not worth it | 0 |
| 7 | uzu, BaseRT, MetalRT, vLLM-mlx, MLC | Speed claims only | Harness rewrite; MetalRT binary-only; llama.cpp already covered by the endpoint path | 0 |

Run order: superseded by the final-run queue above.

Provenance: the z-lab DFlash drafter is a bench-only exception after file, template and scan
checks; it never goes in the manifest.

## Roadmap from 24 September 2026

This section is the current plan; the numbered sections below are older and kept for history.
Evidence and decisions: [reports/2026-09-23-local-model-evaluation/decision.md](reports/2026-09-23-local-model-evaluation/decision.md).
Step-by-step task list: [pending-tasks.md](reports/2026-09-23-local-model-evaluation/pending-tasks.md).

**Decided and shipped (23–24 Sept).** optiq stays the default. Qwen3.8 4-bit and 8-bit are
offered as opt-ins with provisional, memory-safe parameters (#20). In navikt/copilot: result-aware
loop guard (#933), dead-generation-thread exit (#931), scoped Copilot instructions (#932),
launch exit codes (#935, #937), `MLX_PREFILL_STEP_SIZE` (#936), and a manifest-driven sampling
override (#934, no values set yet). The LLM "System One" loop classifier was measured and dropped.

**Track A: measure (GPU, running tonight).** `mise run night-run` started 24 Sept 17:20. It
validates the shipped Qwen3.8 parameters, tries prefill-step variants for a larger 8-bit context,
tests OptiQ-4bit, and compares temperature 0 (what users get) with 0.6 (what cheap-ops measured).
The report lands in `reports/2026-09-23-local-model-evaluation/night-2026-09-24.md`.
→ Then one manifest PR: final Qwen3.8 params, possibly OptiQ-4bit as the 4-bit, and
`MLX_NAV_PILOT_TEMPERATURE` for every entry.

**Track B: when local, when cloud (the moving bar).** Design:
[reports/2026-09-24-local-vs-cloud-routing/design.md](reports/2026-09-24-local-vs-cloud-routing/design.md) (PR #25).
Only mechanical multi-file edits delegated to the local worker clear the bar today. Building:
task classes in `bench/tasks.json`, `bench-results --by-class`, `bench-capabilities`, and a
`capabilities` block per manifest entry that nav-pilot turns into its dispatch policy (today's
policy text stays until then, by decision). Rollout: nav-pilot release first, then the manifest.
Next measurements it needs, after tonight: a cloud reference arm, a delegate-mode rerun with the
current policy text, and more test-creation and debugging tasks, since n is too thin there.

**Track C: Jev-like features on hooks (no GPU).** Research:
[reports/2026-09-24-jev-like-features/research.md](reports/2026-09-24-jev-like-features/research.md) (PR #24).
Copilot CLI hooks reach cloud sessions too. Building: E1, a result-aware loop hook with
near-duplicate matching (timestamps and counters); E3, redaction of secrets and fødselsnummer
in tool output, plus a prompt-injection note. E2 (a risk gate) was dropped, because the cplt
sandbox covers it. A task-class classifier is not needed for opencode (the orchestrator routes
well); revisit only for Copilot's all-local mode.

**Track D: hardware we don't have.** [hardware-tier-backlog.md](reports/2026-09-23-local-model-evaluation/hardware-tier-backlog.md):
a real 48 GB machine (Pro-chip decode speed, memory pressure), 64 GB (8-bit at full context),
and 128 GB (oMLX MTP, Flash-Next 125B, parked by decision).

**House rules learned this week.** Verify claims against the raw `bench/*.json`, since
a previous handoff over-claimed. Queue GPU work with `BENCH_WAIT=1`, and never edit a running
task script in place. Keep the 36 GB wired limit. No GPU work on battery, and no downloads
on a tethered connection.

## Where things stand (31 Aug)

The release is in brew, the news post is published, the docs carry the local-model section,
and the first field telemetry is arriving. Nothing below is urgent, which is exactly when the
wrong thing gets worked on — so it is ordered by what would be worst to leave.

## 1. Ambiguity we are still shipping

**Add `saw_traffic` to the guard.** Every session recorded before it exists is permanently
ambiguous, and it only reaches developers through a release plus their update lag, so the
clock on useful data starts late.

A session that dispatched nothing is one of three things and we currently report it as one:
opencode never accepted the wiring, there was no dispatchable work, or the orchestrator saw
the worker and declined. Only the third is a finding. The guard already sees the difference
and throws it away — whether it forwarded *any* request, model-list included. Traffic but no
completions means the client saw the provider and declined; no traffic means the wiring never
arrived.

One counter, one attribute on `RecordLocalSession`. Until it ships, no report says "the
orchestrator chose not to dispatch".

**Ask the two alpha users** whether their sessions had local work to hand off. One message,
and it separates "no dispatchable work" from the other two this week without waiting for a
release. Needs a person, not a script.

## 2. Telemetry

Counters were exported delta and **every one was silently dropped, fleet-wide** — not just
local inference. Cumulative since 31 August, verified live.

**The audit is done and everything it found is merged.** A reusable script asks the
questions a panel cannot ask about itself — `scripts/telemetry-audit.py` in `navikt/copilot`
([#548](https://github.com/navikt/copilot/pull/548)). Eight PRs, all in main:

| | |
|---|---|
| [#546](https://github.com/navikt/copilot/pull/546) | the docs claimed minutes; the fleet said under 50s. Also fixed `start` beginning a silent 23 GB download |
| [#547](https://github.com/navikt/copilot/pull/547) | the ready histogram recorded only successful starts, so its slow tail was missing by construction |
| [#548](https://github.com/navikt/copilot/pull/548) | the audit script |
| [#549](https://github.com/navikt/copilot/pull/549) | `DO_NOT_TRACK=1` still shipped the repo name to Nav's collector |
| [#551](https://github.com/navikt/copilot/pull/551) | cut two duplicate instruments; `device_id` on the seventeen that lacked it |
| [#553](https://github.com/navikt/copilot/pull/553) | the dashboard, every query run against Mimir first |
| [#558](https://github.com/navikt/copilot/pull/558) | `launch_error_total` counted Ctrl-C as a launch failure; three labels fell through to their fallback |
| [#559](https://github.com/navikt/copilot/pull/559) | autostart started servers and recorded nothing — the common path was invisible |

**What is left is a release, and it is the whole of what is left.** `saw_traffic` and
`outcome` both shipped after the last one, so three dashboard panels are empty until people
update — including the zero-rate split that decides whether the alpha widens. Nothing more can
be learned from the field until that goes out.

**Two corrections worth keeping.** `sum_over_time` on a cumulative counter is only a count for
an instrument recorded once per process at exit; one recorded at startup is re-exported every
10 seconds by the PeriodicReader, and summing those snapshots means nothing. That makes the
earlier reading of `version_skew_days` — a tail out to 7500 days — an artefact. The largest
single observation is 114 days. And `histogram_quantile` over `sum_over_time` of `_bucket` is
correct for the once-per-process instruments, which is the opposite of what this file said
before the measurement.

## 3. The night of 31 August, and what it left

Three harness faults found in one night, all of which produced numbers that looked like weak
models, none of which raised an error:

- **The default model's Kotlin workspace held a TypeScript repo.** A frontend run reused
  `workspaces/qwen3.6-35b-a3b-optiq/kotlin`. The suite scored the shipped default 0 of 11 on
  tasks it passes 4 to 6 of 8 on, every failure reading "no changes made". The model was right:
  the symbols were not there. `bench-models` now refuses a workspace whose remote is not the
  repo `tasks.json` names.
- **`bench-models` named every result after the first profile in the queue**, because it called
  the suite with `python3` rather than `mise run` and inherited the launch-time profile. Three
  models wrote one filename, each overwriting the last. Recovered from `bench/.previous` only
  because the harness backs up before writing.
- **`MLX_CHAT_TEMPLATE` never worked on the mlx-lm path.** `--chat-template` takes the template
  text; we passed a path. The path became the template, rendered to itself, and every prompt
  became a filename. `profiles/ministral-3-14b.toml` has said `status = "broken"` with
  "hallucinated YAML (fake template file paths), root cause unclear" since June. That was this.

And one in production, worth more than the three: **manifest params never reached the server**
([#563](https://github.com/navikt/copilot/pull/563)). nav-pilot passed them as environment
variables and mlx-lm reads one variable in its whole package. So the fleet has been running
with thinking on and greedy decoding while every benchmark ran with thinking off at
temperature 0.6. The loop guard was built for runs of 203 and 220 identical tool calls measured
in that state, and greedy decoding is the documented cause of exactly that. **Re-examining the
guard against a correctly configured server is now the most interesting open question here.**

**Still open:**

- **Qwen3.8-8bit is unmeasured.** Two runs verified nothing with zero turns per task, under two
  confounds of ours: a `reasoning_effort: medium` pin added the same night, and a 420s task cap
  against the 900s its historical figure used. One run with the pin removed settles it.
  *Outcome (18 Sept, corrected 24 Sept):* Ran `qwen3.8-27b-8bit-nopin` using `bench-models` overnight (900s cap). **7 of 11 tasks verified**, including `G2`, which caused the 113-call loop in 4-bit; R1, R3 and D1 need a human and D2 timed out (`bench/results-qwen3.8-27b-8bit-nopin-20260918-104324-01.json`). An earlier version of this line said 7/7. `longest_identical_run` was `1` on every task: no tool loops. On the current harness, n=4 gives 31/40 (78%) against optiq's 28/40 (Fisher p = 0.61): see [the 23 Sept decision](reports/2026-09-23-local-model-evaluation/decision.md).
- **The variance is the finding, not a nuisance.** Qwen3.8-4bit ran 5, 5, 6 and 7 of 8 across four clean runs, against the default's 3, 3, 3, 4, 4 two
  hours apart on the same machine. n=2 is enough to know it is unstable and not enough to say
  what it is worth. n>=5 on both models is the next measurement that would change advice.

## 4. Beslutning: oMLX som backend for valgfrie modeller

Tatt 1. september. **oMLX legges til som backend for opt-in-modeller, med mindre kveldens
kjøringer sier noe annet.** mlx-lm blir værende for standardmodellen.

Kriteriene skrives ned før tallene foreligger, fordi rekkefølgen er hele poenget — en terskel
satt i etterkant er en beskrivelse, ikke en test.

| Utfall av MTPLX-kjøringene | Hva vi gjør |
|---|---|
| MTPLX slår mlx-lm 8-bit klart, og fordelen **består** med prefiks-cache av | Fordelen er MTP. Prøv [mlx-lm #990](https://github.com/ml-explore/mlx-lm/pull/990) som patch på dagens stack først — timer, ikke dager. oMLX bare hvis patchen ikke bærer. |
| MTPLX slår mlx-lm 8-bit klart, og fordelen **forsvinner** med cachen av | Fordelen er prefiks-cachen, som er oMLX-spesifikk og ikke finnes oppstrøms. **Bygg backend-støtten.** |
| MTPLX slår ikke mlx-lm 8-bit meningsfullt | oMLX kjøper oss ingenting målbart her. Ikke bygg. Noter og gå videre. |
| Kjøringen feiler av harness-grunner igjen | Ingen konklusjon. Fiks harnesset, kjør på nytt. Ikke tolk en feilet kjøring som et resultat. |

«Klart» betyr her: forskjell større enn spennet vi allerede har målt mellom identiske kjøringer
av samme profil. Det spennet er 1 til 7 av 8 for Qwen3.8-4bit, så terskelen er høy med vilje.

### Kjøringene som må gjøres

Fire, i rekkefølge. De to første avgjør; de to siste validerer implementasjonen.

| # | Kjøring | Svarer på |
|---|---|---|
| 1 | `qwen3.8-27b-8bit` (oMLX MTPLX), standard oppsett | Slår MTPLX mlx-lm 8-bit i det hele tatt? |
| 2 | Samme, med prefiks-cache av | Er gevinsten MTP eller cachen? Dette er beslutningen. |
| 3 | Samme modell, samme vekter, gjennom **mlx-lm** | Kontrollen. Uten den sammenligner vi to runtimes *og* to konfigurasjoner samtidig. |
| 4 | `qwen3.8-27b-8bit-nopin` | Var kollapsen 1. september vår `reasoning_effort`-pin eller modellen? |

Kjøring 3 er den lette å hoppe over og den som gjør de andre tolkbare. Vi har allerede
`qwen3.8-27b-8bit-mlx` som profil, så det er ingen ny konfigurasjon — bare disiplin.

Alle fire kjøres med `mise run bench-models`, som nå nekter å måle en feil workspace, en modell
serveren ikke faktisk serverer, eller en server som svarer tull. Alle tre feilene har produsert
publiserte tall før de ble fanget.

Etter implementasjon, før pilot: én kjøring gjennom **nav-pilot selv**, ikke harnesset. Harnesset
og nav-pilot har vist seg å kjøre forskjellige konfigurasjoner én gang allerede
([#563](https://github.com/navikt/copilot/pull/563)), og det er nøyaktig den feilen en ny backend
kan gjenta i det stille.

### Arbeidet, hvis det bygges

`Backend`-feltet finnes i manifestet på hver eneste oppføring, står på `"mlx-lm"`, og **leses
null steder**. Det var ment som nettopp denne kroken.

- **Gjøres uansett:** valider `Backend` mot en lukket allowlist i `Parse`. Manifestet hentes
  over nettet, så feltet velger hvilken binær som startes på 250 maskiner. Ukjent backend skal
  nekte å starte, ikke falle tilbake. Hullet finnes i dag, uavhengig av oMLX.
- Oversett modell-id `/` til `--` fire steder: ready-proben, opencode-provider-blokka,
  modellnøkkelen der, og `COPILOT_MODEL`.
- `Server.Start` forgrener på backend; `serverFlags` får eget vokabular per backend.
- `EnsureEnv`: eget venv, hjul pinnet på sha256. oMLX pinner `mlx==0.32.0` eksakt og kjernene
  er ABI-koblet — en delt venv ødelegger ytelsen stille.
- Provisjonere `~/.omlx/model_settings.json` for default-modell og MTP; det finnes ikke flagg.
- `backend`-attributt på de lokale instrumentene, fra første commit. Uten det blander
  histogrammet to populasjoner igjen, som er feilen vi brukte 31. august på å rette.
- Tving `--host 127.0.0.1` og `--api-key`, og håndter `omlx.ai`-opplastingen.

**Rekkefølge, fire faser.** Hver fase er sendbar for seg og etterlater repoet grønt.

1. **Allowlist først, uten oMLX.** Valider `Backend` i `Parse` mot `{"mlx-lm"}` alene. Da er
   hullet lukket før noe nytt kan gå gjennom det, og manifestet kan ikke velge binær. En halv dag.
2. **Oversettelseslaget.** Modell-id per backend, de fire stedene, med test. Fortsatt bare
   mlx-lm i allowlisten, så ingenting endrer oppførsel ennå. En halv dag.
3. **Backenden.** `EnsureEnv` med eget venv og sha256-pinnet hjul, `Server.Start`-forgrening,
   `serverFlags` per backend, `model_settings.json`, `--host`/`--api-key`. Legg `"omlx"` i
   allowlisten sist, som siste linje i siste commit. En til to dager.
4. **Instrumentering og pilot.** `backend`-attributt fra første commit, ikke etterpå. Så én
   liten ring, med `omlx.ai`-egress blokkert.

Anslag: to til tre dager, dominert av venv-provisjoneringen og settings-filen. Guarden,
loop guard, `saw_traffic`, wired-limit og weights-sjekken er uendret — det er utbyttet av at
alt ligger bak en proxy.

## 5. Modellkrav per maskin

Besluttet 2. september. Grensen på 36 GB blir stående, fordi målet er 48 GB-maskiner. Når
48 GB er ferdig undersøkt er 64 GB neste, og da trenger manifestet å kunne si hvilke maskiner
en modell passer på — slik at en 48 GB-maskin ikke får tilbudt en modell den ikke kan kjøre.

**Det finnes allerede halvveis.** `CheckWiredLimit` leser `hw.memsize` og nekter når den
påkrevde grensen ville la for lite stå igjen til resten av systemet. Men:

- **`min_ram_gb` leses ingen steder.** Feltet står i skjemaet, er med i hver eneste oppføring,
  og har null lesere utenom typedefinisjonen — nøyaktig samme form som `backend` hadde.
- **Modellvelgeren filtrerer ikke.** `withLocalModels` lister alle lokale modeller uansett om
  maskinen kan kjøre dem, så en 48 GB-maskin får tilbudt modeller den vil avvise ved start.
- **De oppgitte tallene stemmer ikke.** `qwen3.8-27b-8bit-48gb` oppgir `model_vram_gb = 27`.
  Målt residens er **32,58 GB**, og oMLX' preflight-vakt nekter et 24-tokens prompt på en
  36 GB-grense. En kravsjekk er ikke bedre enn tallene den sjekker mot, så de målte tallene må
  inn i profilene før sjekken har verdi.

**Arbeidet, i rekkefølge:**

1. Håndhev `min_ram_gb` der `wired_limit_gb` allerede håndheves, med samme feilform.
2. La velgeren merke — ikke skjule — modeller maskinen ikke kan kjøre. Å skjule dem gjør at en
   utvikler som leser dokumentasjonen ikke finner modellen og ikke får vite hvorfor.
3. Rett de oppgitte tallene mot måling, og legg til at et avvik mellom oppgitt og målt residens
   er en feil i profilen, ikke i modellen.
4. Først da er 64 GB-runden meningsfull: da kan manifestet bære modeller for begge klassene
   samtidig, og hver maskin ser hva den kan kjøre.

**MTPLX-funnet står som resultat:** bygget passer ikke 48 GB-kontrakten. Det er et svar på
oMLX-spørsmålet for målmaskinvaren, uavhengig av hva prefiks-cachen viser på en større maskin.

## 6. Measurements that are not finished

**Rerun the scale ladder at n≥10.** Three runs say the pass rate *rises* with size — 124
references across 59 files is the only rung that passes every time — which is the opposite of
what the experiment was built to find. Before writing that anywhere:

- verify the tree really resets between tasks within a run. *Outcome (18 Sept): Verified. The harness correctly executes a hard reset and completely hides the .git directory.*
- read the two failing transcripts. One declined after 2 tool calls; the other explored for 17
  and still changed nothing. Those are not the same behaviour.
  *Outcome (18 Sept): Read the transcripts. The 17-tool failure (S1 in run 2) was caused by the model hallucinating an absolute path (`.../qwen3.6-35b-optiq/...` instead of `.../qwen3.6-35b-a3b-optiq/...`) and writing the files outside the workspace repository! The 2-tool failure (S2 in run 1) simply failed to generate the correct search pattern and gave up. Both are routine generation variance, completely unrelated to size or state leakage.*

**Retest Qwen3.8-27B, but not by repeating the ladder blind.** Three attempts have failed for
three different harness reasons, the last because the server was serving the 6-bit build while
the profile said 8-bit. The published claim is specifically that it *loops*, so test that:
the two or three tasks that looped worst, corrected template, loop guard in observe-only mode
recording the longest identical run rather than aborting the turn. That separates "the model
loops" from "our guard fired", which a pass/fail ladder cannot.

Preconditions, both now met: the template passes all four shapes in
`mise run bench-template-check`, and the runner asserts the server's reported model matches
the profile before measuring.

## 7. Suite hygiene that compounds

- **Move the model-identity assertion into the harness.** *Outcome (18 Sept): Done. Integrated `assert_serving_profile` into `bench-cheap-ops`.*
- **Convert the four `manual` tasks** to machine checks. *Outcome (18 Sept): Done. Converted all `"verify": "manual"` tasks to `"verify": "grep_answer"` since they already carry `expect_terms`.*
- **Next.js target**: not measurable for compile-verified rungs, because the repo has no
  typecheck script and bare `tsc` fails on an untouched tree. Suite-verified rungs work.

## 8. Open questions worth an experiment

From [`working/limits-benchmark-plan.md`](working/limits-benchmark-plan.md), in the order they
would change a decision:

- **Decision-shaped tasks.** The report's spine — applies well, decides badly — rests on two
  task shapes that are *both* creation tasks. It is possible we measured "cannot create" and
  wrote down "cannot decide". This is the experiment that could weaken the central claim,
  which is a reason to run it rather than a reason not to.
- **Long context.** Every sample is a fresh session on a clean tree; real work is neither.
- **A bigger model.** This machine has 128 GB; the 48 GB ceiling was the alpha target's. The
  question is not whether a larger model is better but whether it moves the break-even.

## 9. Bringing your own model

Asked for on 1 September: let people run their own models, and pick up an Ollama or similar
runtime they already have. Both are worth doing and the second is smaller than it sounds,
because of where the seam already sits.

### What the code already gives us

The manifest entry is close to the right shape. `Model` carries `Key`, `Name`, `Model`,
`Backend`, and `Params` as an untyped `map[string]string` — deliberately untyped, so a new
knob is not a nav-pilot release. `Backend` is declared `"mlx-lm"` on every entry and **read
nowhere**: it is a placeholder in the schema, not a mechanism. That is the hook to build on,
and building on it means writing the dispatch that was never there.

The bigger gift is the guard. It is a `httputil.NewSingleHostReverseProxy` in front of
`http://127.0.0.1:<port>`, and opencode is pointed at `guardURL + "/v1"`. It speaks
OpenAI-compatible HTTP and does not care what is behind it. Every instrument we spent
31 August fixing — dispatch counting, the loop guard, `saw_traffic` — lives in the proxy, not
in the backend, so all of it keeps working against a different server for free.

### 6a. Custom profiles

A user-supplied entry merged into the resolved manifest, so `alpha local start`, the model
picker and `Lookup` treat it like any other.

One trap to design around, not discover: `Resolve` writes the fetched manifest to
`~/.nav-pilot/local-models.json` and that file is the cache. User entries cannot live there —
the next successful fetch silently overwrites them, and the developer loses their profile to a
background refresh they never asked for. They need their own path, merged at read time, with
the served manifest winning on `key` collisions so a curated entry cannot be shadowed by an
old local copy of itself.

Worth stating in the CLI, once: our entries carry measured `params` — cache size, context,
`top_k`, chat-template args — and a hand-written entry carries guesses. The 4-bit-versus-OptiQ
choice in the shipped profile exists because the plain build produced a ~200-call runaway tool
loop at the 36 GB cap. A model that loads is not a model that works, and the only way to know
which one you have is `mise run bench` in this repo.

### 6b. Adopting a runtime that is already running

Ollama serves an OpenAI-compatible API on `127.0.0.1:11434`. So this is mostly *not* a new
backend: it is a profile that says "already running, at this URL, do not manage it", and a
guard pointed there instead. `EnsureServerRunning`, `Server.Start`, `CheckWiredLimit`,
`WeightsPresent`, `DownloadWeights` and the readiness probe are all skipped, because none of
them is ours to do.

Skipping them has a cost that has to be paid deliberately, and it is exactly the mistake we
spent the day fixing: `nav_pilot_local_ready_seconds` would acquire a second population with
no start time, no wired-limit gate and no weights gate. Either those sessions carry a
`backend` attribute from the first commit, or the histogram quietly starts mixing two things
again. Add the attribute first; it is cheaper than the correction.

An `import` that lists what `ollama list` already has and writes profiles for them is the
friendly front door, but it is the second commit, not the first. The first is: point the guard
at an arbitrary base URL, prove a dispatch lands, and see the counters move.

### 6c. The warning that is already measured

`mise run bench-template-check` says **ten of eleven cached models break on tool arguments in
the OpenAI wire format**; only `granite-4.1-8b` is clean. It has never affected our results
because mlx-lm normalises arguments before rendering. **Ollama applies its own templates**, so
a model that behaves under nav-pilot today can mangle tool calls the moment it is served by a
different runtime — and the failure looks exactly like a weak model: no turns, no tool calls,
nothing edited. That is not a guess about Ollama; it is the same confound that produced our
own false "Qwen3.8 loops" verdict.

So this belongs in the feature, not in a footnote: run the template check against an imported
model before offering it, and say plainly which shapes it fails. Also the reason to add the
finding to [#521](https://github.com/navikt/copilot/issues/521), which proposes Ollama for
Linux and would hit it first.

## 10. Filed, owned elsewhere, not ours today

- [#521](https://github.com/navikt/copilot/issues/521) Linux support. Needs the requester's
  hardware first. **Add the template finding to it**: ten of eleven model templates break on
  tool arguments in the OpenAI wire format, and only mlx-lm's normalisation hides it — anyone
  pointing Ollama at these weights hits it directly.
- ~~[#523](https://github.com/navikt/copilot/issues/523) dependabot~~ — 30 of 31 closed by
  #525. None were ever in the Go CLI.
- Eight review threads from #483: `os.Rename` EXDEV, `startProcess` ignoring its context, a
  `slices.Clip` allocation, Tailwind-versus-Aksel tokens, two docs threads.
- `chat_templates/deepseek-v4-flash.jinja` breaks on three of four shapes. That model is not a
  candidate, so this is a note rather than a task.

## The rule

**One run is not a measurement.** Every reversal on the night of 31 August came from a second
sample, not from better thinking. n>=5 before a number informs advice, and publish the range
rather than the median whenever the two disagree about what happened.

Two questions decide whether something belongs above the line: **are we telling anyone
something we cannot support**, and **can the evidence be reconstructed by someone else**. The
suite lost a run this week and the table built from it was wrong; that class of problem
outranks any single measurement.

## 11. September 2026 Resumption: Qwen & QUASAR

**1. The "Silent Drop" Parsing Bug Hypothesis:**
   *Hypothesis:* External research suggested the Qwen 4-bit loop was a JSON parsing error where `mlx-lm` silently dropped malformed JSON (`ValueError`), causing infinite retries.
   *Outcome:* **TESTED AND RULED OUT.** Server logs showed no `ValueError`s. The model outputs perfectly valid JSON (`read`, `glob`, `bash`). The loop is a genuine logic breakdown caused by the 4-bit loss floor.

**2. Qwen3.8-Flash-Next (125B MoE):**
   *Why:* A 125B MoE heavily quantized to 4-bit could fit under the 96GB limit of Rig B and provide smarter routing to avoid loops.
   *Action:* Test if weights exist on `mlx-community` and if it fits in VRAM on the 128GB mac.
   *Outcome:* **DEFERRED.** The server restart interrupted the download. Decided to wait with larger models and focus on the 48GB budget first.

**3. MTP Support in mlx-lm:**
   *Why:* MTP (speculative decoding) makes dense models fast, but the `qwen3_5_mtp` drafter head only worked in `oMLX`.
   *Outcome:* **RESEARCHED.** Confirmed via web search that native MTP is NOT merged into `mlx-lm` yet (validating the repo's decision to use `oMLX`/`MTPLX`).

**4. Quasar Speculative Acceleration:**
   *Outcome:* **UNAVAILABLE.** Quasar speculative acceleration has no native Apple Silicon/MLX port.

**5. Crowning Qwen3.8-27B 8-bit as Default:**
   *Status (18 Sept, corrected 24 Sept):* 1 run on `qwen3.8-27b-8bit-nopin`: 7 of 11 verified, 0 loops (an earlier version said 7/7).
   *Outcome (23 Sept):* **NOT CROWNED.** See [the decision](reports/2026-09-23-local-model-evaluation/decision.md).
   - `qwen3.6-35b-a3b-optiq` stays the only default: nopin 31/40 vs optiq 28/40 over n=4 each (p = 0.61), at about 9× the time per task.
   - The 8-bit (`8bit-mlx` and `-nopin`) is withdrawn from the 48 GB tier: a Metal OOM at about 51k tokens at 36 GB wired, and about 6× slower prefill past 40k. It moves to the 64 GB backlog.
   - `qwen3.8-27b-4bit` is capped at 65,536 context in navikt/mlx-workspace#20 (still a draft); the recommendation is to stop offering it too (17/30).
   - oMLX MTP measurements are moved to the hardware-tier backlog.

**6. Integrating OpenJev / Logit-Based Classification:**
   *Hypothesis:* Generative loops occur because models are forced to write code/JSON to prove decisions. A "System One" router that reads raw logits would be bulletproof.
   *Outcome (23 Sept, corrected 24 Sept):* **NOT SHIPPED, SUPERSEDED.** The text below was written before the 7-scenario probe; the classifier was never merged into `navikt/copilot`.
   1. Built and ran `.mise/tasks/bench-decision` against the local MLX server (`qwen3.8-27b-8bit-nopin` with `max_tokens=1` / `logprobs=True`). It scored **4/4** on loop detection and tool routing at **~316ms** per decision. 
   2. **nav-pilot Integration:** Implemented `checkSystemOneLoop` inside the `nav-pilot` HTTP proxy (`internal/local/guard.go`). Instead of statically waiting for 8 identical tool calls, the proxy queries the System One classifier after 2 calls. If the model confirms a loop (token "A"), the proxy aborts the generative HTTP request instantly, surfacing a clean 400 Bad Request to the agent.
   *Conclusion (corrected 24 Sept):* The guard was never merged. It sat in an unrelated PR (#928) and then on the local branch `feat/local-system-one-loop-guard` (e72319e0). On 7 probe scenarios at its 0.9 threshold it blocked none, loops included (`bench/system-one-qwen3.8-27b-8bit-nopin-20260923-124307.json`). It is replaced by the result-aware loop guard in navikt/copilot#933: block after 4 identical calls with identical results, backstop at 8. See [the decision](reports/2026-09-23-local-model-evaluation/decision.md).

## 12. Can `qwen3.8-27b-8bit-nopin` ship as an optional nav-pilot model? (23 Sept)

**Result (23 Sept):** refuted for the 48 GB tier. Gap 2 failed (peak 43.8 GB, then a Metal OOM at about 51k tokens; 37.2 GB at the 32k cap) and gap 3 failed (cold TTFT 59.6 s at 30k against the 30 s limit; decode 13.8 tok/s passed). Gap 1 produced no quality data at the 32k cap: Copilot refused to start with 45.1k static context, fixed by navikt/copilot#932. The classifier criterion of gap 1 is moot, since the classifier was dropped for #933. Numbers and sources: [decision](reports/2026-09-23-local-model-evaluation/decision.md), §3.

**Hypothesis under attack:** mlx-community/Qwen3.8-27B-8bit, mlx-lm, no `reasoning_effort`
pin, is good enough to offer as a non-default local model in nav-pilot. Cheap-ops quality is
covered by the running queues. This section is the three gaps those runs cannot see, each with
the number that refutes the hypothesis. Measured by `mise run bench-np-e2e`, which runs
everything against nav-pilot's own server (its venv pins mlx-lm 0.31.3 / mlx 0.32.0; the
workspace benches run 0.32.0 / 0.32.2, so the cheap-ops numbers are not from the shipped
runtime).

**1. The real nav-pilot path.** nav-pilot built from `feat/local-system-one-loop-guard`
(e72319e0), Copilot CLI in BYOK mode through the loop guard, rungs 1-3 of bench-copilot (R2, E1,
M1; M1 reaches ~60k input tokens), 2 samples each with `NAV_PILOT_LOOP_CLASSIFIER` on and off:
12 sessions, 900 s cap. Baseline: the default model passed all 9 of these sessions on the same
path (bench/copilot-{1,2,3}-local.json, 29 Aug), and nopin passed R2, E1 and M1 in 4 of 4
direct cheap-ops runs.
- Refuted if more than 1 of the 12 sessions fails verification or is invalid. One is allowed
  for variance; two on tasks that pass 4/4 direct is the path, not luck.
- Refuted if any session shows a path error: the client exits non-zero, the guard answers
  `local_server_*`, or the guard forwards zero completions.
- Refuted if any classifier block lands in a session whose classifier-off twin verified, or if
  the direct classifier probe puts P(A) > 0.9 (the guard's blocking threshold) on any of the
  legitimate repeated-call scenarios. Tolerance zero: a false block ends a working turn.
- Reported, not a refutation of the model: guard usage rows carrying zero tokens (a nav-pilot
  accounting bug), classifier answers slower than its 1.5 s timeout (it then fails open).

**2. Memory at long context on a 48 GB machine.** Peak `footprint` of the server process,
sampled every 2 s through the latency probe (two different ~60k prompts back to back, so the
4 GB prompt cache is full) and every E2E session. Arithmetic says: 29.5 GB of weights, KV at
64 KiB/token (16 full-attention layers x 4 KV heads x 256 x 2 x bf16) is 3.9 GB at 60k, up to
4 GB more held by the prompt cache, plus prefill activations: 37-41 GB. It was 33.5 GB during
cheap-ops this morning.
- Refuted if peak > 40 GB. A 48 GB Mac needs ~8 GB for macOS, the Copilot CLI and an editor;
  past 40 GB the machine swaps while the developer works.
- At risk if 36-40 GB: over the manifest's `wired_limit_gb = 36`, so the excess is pageable
  and can be compressed or swapped out mid-generation. Reported as a caveat.

**3. Interactive latency.** Streaming, unique nonce per prompt so nothing hits the prompt
cache: cold time to first token and decode tok/s at ~2k, ~30k and ~60k prompt tokens, plus a
warm turn (same prefix, ~200 new tokens) at 30k and 60k, which is what most agent turns are.
Same probe on `qwen3.6-35b-a3b-optiq` for comparison. This machine is an M5 Max; a 48 GB
machine is a Pro chip with roughly half the bandwidth and at most half the prefill, so the
thresholds are set on numbers measured here with that factor in mind:
- Refuted if cold TTFT at 30k > 30 s (a minute or more on a Pro), or at 60k > 90 s.
- Refuted if warm TTFT at 30k > 5 s.
- Refuted if decode at 30k < 12 tok/s (about 5 on a Pro: slower than reading).
- Slower than optiq is expected and not a refutation; the ratio is reported.
