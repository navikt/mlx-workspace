# Benchmarking

How this workspace measures local models. Read it before running anything, and before trusting a
number someone else produced. Results land in `bench/results-<key>.json`, `bench/weather-<key>.json`
and `bench/cache-<key>.json`, tracked in git as the evidence behind `MODELS.md`; transcripts go to
`.bench-logs/`, untracked. Runs are moved, never deleted: anything excluded from medians and from
MODELS.md tables goes to `bench/quarantine/` under a suffix naming the condition it is evidence for,
listed there. Do not edit `bench/specs/weather-cli.md` or `bench/specs/cheap-ops.md` once a model has been
measured against one: every recorded number assumes the version in the workspace at the time.

## When we benchmark

Routine benchmarking has stopped. A run needs a trigger:

- **A new candidate model.** It follows the protocol below.
- **A nav-pilot release that touches local mode.** A short regression check.
- **A client or sandbox update** (opencode, cplt, mlx-lm). First the preflight, then one real session with tool calls
  before any night run. On 2026-12-08 two such updates turned a whole night into empty samples (#305, #307).

Open items in [reports/UNMEASURED.md](reports/UNMEASURED.md) are parked until a trigger fires.
Current state: [MODEL-STATUS.md](MODEL-STATUS.md).

### New-model protocol

Owner decision 2026-12-10. Each step gates the next.

1. **Scout, monthly.** Look at official organisations and `mlx-community` for open-weight models released since the
   last scout that fit the 64 GB tier (4-bit at about 40 GB or less with KV cache) and do tool calling. Check every claim
   against the model card. Write the shortlist to `reports/<date>-<topic>/scout.md`. Example:
   [reports/2026-12-07-qwen4/scout.md](reports/2026-12-07-qwen4/scout.md).
2. **Owner approves each download.** Weights pass [Model sources](#model-sources). A model that needs an
   unreleased mlx-lm runs from its own pinned venv (`MLX_LM_BIN`, `MLX_LM_VERSION`, `MLX_LM_MLX_VERSION`), after the
   upstream diff has been read in full.
3. **Tool-call probe.** One chat completion with a tool. No parsed `tool_calls` means "rejected: parser", and it stops here.
4. **Frontier standard set**, against an optiq rerun on the same harness: create-file and edit-multi-mechanical,
   r1–r4, variant base, 5 runs. The decision rule is written in `plan.md` before the first sample. Example:
   [reports/2026-12-07-qwen4/plan.md](reports/2026-12-07-qwen4/plan.md).
5. **Capability classes**, only for a model that passes step 4. These are cheap-ops passes, because `bench-capabilities`
   takes read-qa, edit-single, edit-multi-mechanical and create-file from cheap-ops only. 11 passes is the minimum
   for read-qa to reach trusted. Example: [reports/2026-12-10-qwen4-capabilities/plan.md](reports/2026-12-10-qwen4-capabilities/plan.md).
6. **Opt-in.** A model trusted in at least one class may ship as a non-default, opt-in entry in
   `manifest/models.json`, once nav-pilot can install the runtime it needs. nav-pilot routes only the trusted classes to it.
   The manifest is a release: Fable review before merge.

Throughout: the model sees a controlled prompt, the workspace `AGENTS.md` only. The user's global instructions and
the cplt brief are blocked, so results compare across models (owner decision 2026-12-10, issue #12). Every result
records the client version (`meta.opencode`). Results from opencode v2 onwards are not comparable with v1 history.

## The three benchmarks

**cheap-ops** is the shape we intend to route locally: eleven short operations inside
`navikt/isoppfolgingstilfelle`, a real Kotlin service the model did not write. Read-only questions,
single-file edits, multi-file edits, generated tests. `bench/tasks.json` pins prompts, files,
symbols and verification mode.

**weather-cli** builds a Node CLI from scratch against `bench/specs/weather-cli.md`: argument parsing,
Geonorge geocoding, the Met.no forecast API, output formatting, five named test files. It is harder
than anything we would route locally, and stays because a model that wins it can lose on routine
edits in code it did not write.

**cache-probe** measures prompt cache reuse across turns sharing a growing prefix. mlx-lm issue #980
reports that cache falling back to full recompute for the Qwen3.5 family, our chosen model's
architecture, and an agent re-sends 6 to 15k tokens per tool call, so if it held here it would be
most of our wall clock. It does not: every model measured returns 99.3 to 99.5% hit rates. Run it
for every model, because the failure is silent and would be blamed on the model.

## Running cheap-ops

```bash
mise run model-use qwen3.6-35b-a3b   # writes profile params into mise.local.toml
mise run vram-set <gb>               # only if model-use warns the wired limit is wrong
mise run server                      # in a second terminal
mise run server-wait                 # blocks until the model answers, not just until the port binds
mise run bench-cheap-ops             # all tasks
mise run bench-cheap-ops M1 D2       # named tasks only
```

It clones the target repo into `workspaces/<key>/kotlin/` on first run and writes results after
every task, so an interrupted run keeps what it measured.

| Variable | Default | Effect |
|---|---|---|
| `MLX_ACTIVE_PROFILE` | none, required | Profile key, set by `model-use`. Every benchmark exits without it |
| `BENCH_TASK_TIMEOUT` | `420` | Per-task cap in seconds, recording a failure instead of losing a run. Task E3 once looped 77 identical tool calls twice and burned two 90-minute budgets |
| `BENCH_RESTART_SERVER` | `1` | Restart the server before each task. Any other value skips it |
| `BENCH_WEATHER_TIMEOUT` | `5400` | Per-phase cap for `bench-weather-cli`, in seconds |
| `BENCH_KEEP_WORKSPACE` | unset | `1` stops `bench-weather-cli` clearing the workspace first |
| `MLX_SERVER_PORT` | `8080` | Inference port, also the port opened through the sandbox |
| `MLX_SERVER_WAIT_SECONDS` | `900` | How long `server-wait` waits for a bind plus a first token |

A single prompt takes the same path: `mise run opencode-headless "<prompt>"`. Everything after the
task name goes to `opencode run --standalone` (opencode v2, #307). `--continue`, `--session`, `--model` and `--agent`
are passed through but not yet verified under v2 (#311). Every invocation logs JSONL events to `.bench-logs/<key>-<timestamp>.jsonl`.

## Running weather-cli and cache-probe

```bash
mise run bench-weather-cli   # clears the workspace, restarts the server, sends both prompts
mise run cache-probe         # 4 turns; pass a number for more
```

`bench-weather-cli` sends both prompts in one session so the implementation turn sees the plan
turn's output. They are hardcoded and match the "Standard benchmark prompts" section of `MODELS.md`
verbatim; changing either invalidates comparison with earlier runs. It runs `npm install` and
`npm test` itself, reading counts from node:test, jest or mocha output. The test result is not the
grade: score the code against the rubric in `MODELS.md`. To drive it by hand, run
`mise run workspace-clear` then `mise run opencode`; both tasks provision the spec into
`workspaces/<key>/weather-cli/` and copy the current `AGENTS.md` into the workspace root on every
launch, so rule edits at the repo root reach the model.

`cache-probe` needs a running server. It reads `usage.prompt_tokens_details.cached_tokens` per reply
and writes `bench/cache-<key>.json`. Its verdict is mechanical: "reuses the cache" when the last
turn takes under 0.6 times the first, "no reuse, and it got slower" when over 1.1 times, otherwise
"no useful reuse". Read turn 0 against the last turn, not the hit percentages alone.

## The tasks

`mise tasks` lists them all with descriptions. The ones that matter:

| Task | Does |
|---|---|
| `bench-cheap-ops` | The capability ladder: eleven tasks against one target, per model |
| `bench-hybrid` | The cost ladder: a cloud orchestrator dispatching to the local model, against a dispatch-disabled control |
| `bench-copilot` | The same question for the Copilot CLI, where the whole session runs locally |
| `bench-refactor` | Three strategies over one rename, with a differential quality measure |
| `bench-queue` | A day of unattended runs in priority order, writing results as it goes |
| `bench-validate-target` | Proves a target is measurable **before** GPU time is spent: baseline green, every break unique and every break actually failing |
| `secrets` | Scans the whole history for committed credentials |
| `model-use`, `model-status`, `vram-set` | Switch model, check the server, raise the wired-memory limit |

Two of these exist because of specific failures. `bench-validate-target` exists because a
suite that was red for an unrelated reason scored a model 0 of 8, and `secrets` because this
repo has committed a credential before.

## Verification rules

Each rule exists because its absence produced a wrong number.

**An edit task that changed no files fails.** `changed_files()` runs `git status --porcelain` and
fails before any Gradle work for `compile`, `test` and `rename` tasks. An untouched checkout
compiles and its suite passes, so those checks alone certify the repository, not the model, and
Granite scored four false passes this way.

**The model does not verify itself.** One submission reported "20/20 passing" with eight assertions
inside a catch block that swallowed them. `compile` runs `./gradlew compileKotlin`, `test` runs
`./gradlew test`, and `rename` greps `src` for the old symbol first, so a rename leaving references
behind fails even when the project builds. Both Gradle targets run `--offline` with `JAVA_HOME` set
to the JDK path in `bench/tasks.json`, because the project pins `jvmToolchain(21)`.

**The workspace is clean before every task.** `reset_repo()` runs `git reset --hard` plus
`git clean -qfd`, keeping only `build` and `.gradle`; two of three workspaces in an earlier round
held a previous run's code. `mise run workspace-clear` is the weather-cli equivalent.

**The server restarts before every task.** It degrades across a long session: after some number of
tasks the model stops calling tools entirely, and one task that produced 0 turns and 0 tool calls
passed with 6 turns and 9 tool calls after nothing changed but a restart. `restart_server()` stops
it, relaunches it detached, then blocks on `server-wait`, which sends a real completion request
rather than checking the socket, because mlx-lm loads weights lazily and starting on bind alone
charges loading to thinking time. It retries three times: a server launched before the previous one
released the port dies on the bind.

**AGENTS.md is checked before every launch.** `check_prompt()` in `.mise/tasks/_sandbox.py` refuses
to start when the last think-start in `AGENTS.md` comes after the last think-end. mlx_lm picks the
initial generation state by scanning the rendered prompt for exactly that (`server.py:568-574`), so
an unclosed tag sends every model's output to the reasoning field, where opencode discards it. Our
own rules 6 and 7 did this and cost two models and most of a day, so describe reasoning blocks in
words and never write the tags. The warning lives here because `AGENTS.md` is itself a prompt.
Issue #10.

**The client brings its own prompt, so it runs with its own config home.** opencode reads
`~/.config/opencode`, which carried an exported AGENTS.md and 38 global skills, 32,754 characters on
the wire the benchmark never chose. `bench_env()` points `XDG_CONFIG_HOME` at
`bench/opencode-home/`; numbers measured before that are quarantined. Issue #12. opencode v2
(2026-12-08) has no `--pure` and ignores file plugin paths; every session runs `run --standalone`,
because the default background service runs outside cplt. The `_sandbox.py` self-check, run in CI
and in night-run-3's preflight, fails on a launch written without it.

**Everything runs sandboxed under cplt.** Client launches go through `cplt_argv()` in `_sandbox.py`,
so interactive and headless runs cannot drift apart. The sandbox confines the model to
`workspaces/<key>/`, opens localhost only on the inference port, and grants opencode write access to
its own state directories plus read access to the repo-root `opencode.json`. One model walked out
with an absolute path and listed every other model's finished solution. Without `cplt` a run
continues unsandboxed with a warning.

## Machine state

The machine is part of the measurement, and these four are done by hand around a run.

- **Nothing else touches disk or network.** Every task restarts the server, which re-reads the
  weights, so a concurrent download competes for the same disk: Qwen3.8-27B timed out on four of
  eight tasks during a run overlapping a 22 GB download, its input tokens per task halved. Run
  `mise run model-download <key>` before the run, never during it.
- **Record machine state before and after every run**, with `sysctl vm.swapusage` and `vm_stat`.
  Swap at 15 of 16 GB with six orphaned clients once made three tasks twelve times slower than an
  hour earlier; without the state log that looked like a model result, and was reported as one.
- **Kill the client when a task times out.** `subprocess` kills `mise run`, not the process it
  launched, so the timeout path also runs `pkill -f "opencode run --standalone"` and
  `pkill -f "cplt --__cplt-env-fd [0-9]+ --agent opencode"`. Six orphans accumulated over one day of killed runs, each
  holding session state, and the machine ended up in swap.
- **A failed model switch must abort.** Results are keyed by whatever profile is active, so a
  refused `model-use` merges into the previous model's file, which cost three tasks of a finished
  run. Queue scripts use `mise run model-use <key> || exit 1`, and the runner backs up an existing
  results file to `bench/.previous/` first.

## Waiting launchers

Unattended runs start from a launcher script (`reports/*/*-launcher`, copied to `~/tmp`) that
waits for a free GPU and then runs a queue. The rules for a new launcher:

- **Gate on the GPU, not on a sibling's marker.** Wait for no `.bench-logs/.queue.lock`, no
  benchmark, night-run or model-server process, AC power, the right wired limit and a 1-minute load
  average below 6, for 5 minutes straight. Phase C's steps 1 and 6-12 were lost to a load above 8. A queue's bench tasks take the lock one step at a time, so the lock alone is free for
  a moment between steps; the night-run process check covers those moments. A `.done` marker from
  another launcher may order the runs, but must not be the only gate.
- **One instance per launcher.** Keep a pidfile in `.bench-logs/` and exit when it names a live
  process. Kill the old pid before relaunching an edited copy.
- **Never run a finished queue twice.** Exit, both at start and after the wait, when the
  launcher's own `.done` marker exists. On 29 September a stale after-64-6 waiter survived a
  relaunch, both copies saw the GPU free at 18:09, and the second copy reran the whole queue from
  23:38 to 04:25 after the other had already finished it. The GPU was never idle: it spent
  4 h 47 min on a duplicate run while the next queue waited on it.
- **Touch the `.done` marker only when every pass succeeded**, before any slow step of the
  launcher's own. A pass succeeded when every step ended `OK` or `TIMEOUT`: a step that runs
  out of its time budget keeps its samples and is a normal outcome (#252). A `FAIL` (the gradle
  preflight included), `SKIP` or `UNREACHABLE` step stops the launcher with a non-zero exit and no
  marker, so a fixed relaunch can still start. `night-run-3` exits 3 in that case and logs
  `steps not OK: <n>=<status> ...`, so the launcher checks the exit code only and quotes that line
  (#197). `bench-nais-upgrade` exits 3 when a model or task did not run. A check that fails
  before the run leaves no marker either.
- **The main checkout is live while a queue runs.** Launchers and queues run from
  `~/mlx-workspace` itself and read untracked files there. While any queue or launcher is
  running or waiting, no agent deletes, cleans, stashes or switches branches in that checkout; do
  other work in a `git worktree`. On 30 September an agent deleted the untracked
  `bench/frontier/validated-17d0cf33d776.json` at about 07:00 while the v2 ladders night ran from
  it, and steps 4-7 failed in a second each at 08:35. A launcher's preflight checks the files its
  queue needs, so a missing file stops the launcher with one log line instead of failing every step.

`reports/2026-10-12-open-questions/oq-launcher` follows these rules.

## Night dispatcher

`mise run night-dispatch` runs approved queues on its own, so no launcher needs arming. A
LaunchAgent (`launchd/no.nav.mlx-night-dispatch.plist`) calls it every 30 minutes; it acts only
in the window, Monday to Friday 21:00-07:00 and all of Saturday and Sunday (Europe/Oslo). The
header of `.mise/tasks/night-dispatch` lists every guard.

- **Approve a queue** with a PR that adds `bench/queue/approved/<NN-name>.queue`. Only files
  merged to `main` run, in name order. The header names `launcher: night-run-3`, `wired_gb`,
  `est_hours`, `start_by` (a date), `harness` (the harness_sha) and one
  `weights: <profile> <revision>` line per profile; the body is `night-run-3` queue lines with
  the profile in the 9th column.
- **Skipped, not waited for:** a queue that needs more wired memory than
  `iogpu.wired_limit_mb` (raising it needs sudo, so it is the owner's), that would not finish
  before the window ends, whose weights are missing or whose harness_sha differs. The reason goes
  to the night's status file.
- **Stop it** for a night with `touch ~/.bench-pause`; remove the file to resume. The pause
  file, a user who becomes active, and the end of the window all stop the running pass; its
  results go to `bench/quarantine/` (`-paused`, `-user-active`, `-window-end`) and the queue
  runs again on a later night. Each model gets a tool-call probe first, and a pass in which no
  sample made a tool call is quarantined (`-no-tool-calls`) and ends the queue.
- **Results** arrive as a draft PR from `bench/night-results-<date>`. Nothing is pushed to `main`
  and nothing merges by itself. A queue gets its done marker only when every pass succeeded and
  the push went through; a failed push is retried on the next fire. Rename the file to run it
  again.
- It runs in its own worktree, `~/mlx-night`, never in `~/mlx-workspace`, and runs `mise trust`
  on it when it creates it. Install with `mise run night-dispatch -- install`, remove with
  `-- uninstall`; `mise run night-status` shows the latest night. Install writes the absolute
  directories of git, gh, python3, opencode, mise and caffeinate into the LaunchAgent's PATH, not
  the mise shims, so rerun install after changing tool versions.

## Queued runs

- **Every queued run names the decision it gates.** The plan says which shipped setting, model
  choice or manifest verdict the run can change, and which result would change it. A run that
  cannot change anything does not get GPU time. The report ends with the decision that was made,
  or "no decision:" and the reason.
- **Stop rule for local delegation.** If the v2 base ladders
  ([reports/2026-09-29-v2-ladders](reports/2026-09-29-v2-ladders/plan.md)) make no class `trusted`
  on optiq or on the 64 GB 8-bit profile, stop the ladder runs for that profile. Before that
  profile gets more GPU time, write a short gap analysis: is the gap in model quality, in the harness, or in the task
  design?

## Loop detection

A looping model and a merely slow one produce the same wall clock, and the difference is the whole
verdict. `loop_check()` reads the task's JSONL log, pairs each `tool_use` event as (tool name,
arguments), and counts the longest run of identical consecutive calls. Five or more sets `looped_on`
and prints a LOOP warning; shorter runs are recorded but not flagged. Qwen3.8-27B-4bit ran the same
`rg` command 113 times after a successful edit, misdiagnosed as slowness twice before this existed.
The log path is scraped from the `log: ...jsonl` line `opencode-headless` prints on exit. A killed
task never prints it, and a killed task is exactly the one that looped, so the check falls back to
the newest `.bench-logs/<key>-*.jsonl` for the active profile.

## Result file format

One JSON object per file, keyed by task id, written after each task.

| Field | Meaning |
|---|---|
| `task`, `kind`, `seconds` | Task id and kind from `bench/tasks.json`, and wall clock to client exit |
| `turns`, `tool_calls` | `step_finish` and `tool_use` events, from the headless summary line |
| `tokens_in`, `tokens_out` | Summed across turns, from the same line |
| `truncated` | True when a turn ended with `reason=length`, meaning output was cut off |
| `exit`, `timed_out` | Client exit code, `-1` when unparsed; whether the task hit the cap |
| `files_changed` | Lines of `git status --porcelain` after the run |
| `tool_calls_logged`, `longest_identical_run`, `looped_on` | From the JSONL log, independent of the summary line: calls counted, longest run of identical consecutive calls, and the tool name when that run reached 5 |
| `verified` | `true`, `false`, or `null` when the task needs a human |
| `note` | Why it passed or failed, for example `no changes made`, `compile failed` |
| `terms_found`, `terms_expected` | Only for `expect_terms` tasks, matched against the reply text |

On a timed-out task `turns`, `tool_calls`, `tokens_in`, `tokens_out` and `exit` are `null`, not
zero: the summary line is printed at the end of a run, so a killed task leaves nothing to parse, and
zero would claim the model did nothing when the truth is that we do not know. That was misread
twice. `seconds`, `files_changed` and the loop fields stay real; `verified` is `false`.

`verified: null` is not a pass. Most read tasks are judged by hand against `terms_expected`; a task
declaring `verify: "grep_answer"` is checked automatically, passing only when every expected term
appears in the reply. That mode was unimplemented until 28 August 2026, so R2 carries
`verified: null` in every earlier file. `bench-weather-cli` writes a different shape: a `phases`
list, `total_seconds`, a `tests` block with `passed`, `exit`, `runner`, `pass_count` and
`fail_count`, and the files produced.

## Model sources

Every model we download, for a benchmark or for `manifest/models.json`, passes these checks
before it is used. Record the result in the queue's `plan.md`.

- **Source.** Use the official model organisation or `mlx-community`. If the only MLX build comes
  from an individual uploader, convert the official base weights with `mlx_lm.convert` instead.
- **Base model.** The card's `base_model` points to a repo under the real official organisation,
  and the architecture in `config.json` matches it.
- **Files.** Besides the card and licence, only safetensors, JSON, tokenizer and Jinja template
  files. No `.py`, `.pkl`, `.bin` or `.pt` files, and no `auto_map`, `model_file` or
  `trust_remote_code` in the configs. The safetensors headers parse.
- **Chat template.** It matches the base model's template. Read any difference: a template can
  carry hidden instructions or inject tool calls.
- **Scan.** The Hugging Face security scan has finished and flags nothing.
- **Profiles.** No profile sets `MLX_TRUST_REMOTE_CODE`. Profiles that predate this rule
  (`k2-horizon-mova-36b-a4b-4bit`, `occamy-1.0-4bit-64g`, `qwen3.8-27b-8bit*`) stay bench-only and
  are never offered in `manifest/models.json`.

Models that `manifest/models.json` ships get the same checks again whenever their entry
changes.

### Finding candidates

Public leaderboards are a source of ideas, not evidence. Artificial Analysis
(<https://artificialanalysis.ai/>) and front ends built on its data, such as
<https://slopalytics.com/>, rank models by a general intelligence index, price, speed and
thinking-token volume. Use them to shortlist open-weight models that may fit 64 GB: a high index,
few active parameters, a small quantised size. Heavy thinking-token use hints at the 420 s
timeout risk.

Their scores never replace our own runs. They measure hosted, full-precision models on general
tasks; we measure 4-bit MLX builds on our agentic Kotlin tasks, where the quantisation and the
server's tool-call parser decide the result. A candidate still passes the source checks above
and the tool-call probe before it gets a standard set.

## Model profiles

A profile is `profiles/<key>.toml`: a `[meta]` block, notes, and a `[params]` block of `MLX_*`
variables. `mise run model-use <key>` writes every param into `mise.local.toml`, sets
`MLX_ACTIVE_PROFILE`, regenerates `opencode.json` and `.aider.conf.yml`, and warns when the GPU
wired limit or a running server no longer matches, changing neither for you.
`.mise/tasks/_profiles.py` validates on load, so a misspelled param is a hard error and
`IGNORED_BY_BACKEND` warns when a profile declares a param the backend cannot apply.
`profiles/qwen3.6-35b-a3b.toml` is the worked example, with a comment on every param naming the
measurement behind its value.

Sampling comes from the model card, not the harness defaults `MLX_TEMP=0.6`, `MLX_TOP_P=1.0`,
`MLX_TOP_K=0` (disabled), `MLX_MIN_P=0.0`; `MLX_TEMP=0.0` and `top_k` disabled both produced
repetition loops on Qwen3.5-9B. The four repetition-control params travel in the request body, not
on the server command line, so `opencode-init` writes the non-default ones into `opencode.json`.
Confirm sampling flags with `ps` and penalties in a request body.

`mise run model-manifest` generates `manifest/models.json` from those profiles, the file nav-pilot
fetches at `alpha local init`, so a model cannot be offered to users without being runnable here. It
enforces publishers limited to `mlx-community` and `lmstudio-community`, exactly one model carrying
`default: true`, and only keys listed in its `OFFERED` table published.

## models.json is a release, not a data file

Released nav-pilot fetches `manifest/models.json` from this repo's `main` branch at runtime
(`cli/nav-pilot/internal/local/local.go:83`). There is no version pin and no staging step: the
moment a PR touching it merges to `main`, every user's next `alpha local init` reads the new file.
Review it like you would review a release, not a config tweak.

A PR that changes `manifest/models.json` must say the user impact in its body: which verdicts or
fields change, and whether nav-pilot reads them (for example, only `delegate == "trusted"` affects
routing and the gate; most other fields are display-only). Get a Fable review focused on user
impact before merge. CI enforces the PR-body requirement; it does not replace the review.

A delegate verdict is `trusted` only if the pooled hybrid/control median cost ratio across the class's priced cells is at most 1.00; one cheap cell no longer carries the class.

## Known limitations

One run per model, so per-task variance is unmeasured and a 20-second difference on one task is not
a result. Almost everything is measured through opencode, which discards all output from some
families: Qwen3-Coder-30B-A3B (`qwen3_moe`) and Granite 4.1 8B (`granite`) answer the same server
correctly when queried directly, so their numbers measure the pairing. cheap-ops covers one Kotlin
service, every read task except R2 is scored by a person, and MODELS.md mixes two rigs under
different wired caps. What survives that is in `MODELS.md`, under "How far these results can be
trusted".
