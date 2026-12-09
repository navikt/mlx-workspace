#!/usr/bin/env python3
"""Shared cplt sandbox invocation for every task that launches a model client.

Models escape when nothing stops them. One walked out of its workspace with an
absolute path and listed every other model's finished solution. Another invented
a CLI, then tried to `npm install -g` and `brew tap` it into existence. Both went
through a harness that trusted them to stay put.

Every client launch goes through here so the sandbox cannot be forgotten in one
place and remembered in another.
"""
import atexit
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


# opencode reads the personal config at ~/.config/opencode, which carries a
# nav-pilot exported AGENTS.md and 38 global skills. All of it lands in the
# system prompt: 32,754 characters measured on the wire, none of it chosen by
# the benchmark. Point XDG_CONFIG_HOME at this directory instead so a run sees
# the workspace AGENTS.md and nothing else. See issue #12.
BENCH_CONFIG_HOME = Path(__file__).resolve().parents[2] / "bench" / "opencode-home"


# gh's config dir for a bench session: never created, outside every write grant. With
# XDG_CONFIG_HOME at BENCH_CONFIG_HOME (writable), gh's dir would be writable inside the
# sandbox, and cplt 2026.12.08's gh guard then refuses to start, silently under --quiet:
# every sample of the 2026-12-09 Qwen4 run ended in 5 s with 0 tool calls. Not the real
# ~/.config/gh: that would hand the model the user's GitHub token.
BENCH_GH_CONFIG_DIR = BENCH_CONFIG_HOME.parent / "opencode-gh"


def bench_env(env: dict) -> dict:
    """Return env with opencode's config home pointed at the benchmark copy."""
    return {**env, "XDG_CONFIG_HOME": str(BENCH_CONFIG_HOME), "GH_CONFIG_DIR": str(BENCH_GH_CONFIG_DIR)}


def own_home(prefix: str, copies=(".local/share/opencode/auth.json",)) -> tuple[Path, dict]:
    """A HOME of the run's own (#119, #227), so nav-pilot, opencode and cplt never write
    the real ~/.nav-pilot, ~/.config/opencode or ~/.copilot. `copies` (relative to the
    real HOME) are copied in, never linked. mise, Gradle and gh keep their real dirs.
    Returns (home, env overrides). The copy holds auth tokens, so it goes at exit, and a
    SIGTERM (night-run-3's kill_tree) is turned into an exit so atexit still runs."""
    real = Path.home()
    home = Path(tempfile.mkdtemp(prefix=f"{prefix}{os.getpid()}-"))  # night-run-3 reads the pid
    atexit.register(shutil.rmtree, home, True)
    if signal.getsignal(signal.SIGTERM) is signal.SIG_DFL:
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    for rel in copies:
        if (real / rel).is_file():
            (home / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(real / rel, home / rel)
    env = dict(HOME=str(home),
               MISE_DATA_DIR=os.environ.get("MISE_DATA_DIR", str(real / ".local/share/mise")),
               MISE_STATE_DIR=os.environ.get("MISE_STATE_DIR", str(real / ".local/state/mise")),
               GRADLE_USER_HOME=os.environ.get("GRADLE_USER_HOME", str(real / ".gradle")),
               GH_CONFIG_DIR=os.environ.get("GH_CONFIG_DIR", str(real / ".config/gh")))
    return home, env


# mlx_lm's server decides whether generation starts in reasoning state by scanning
# the rendered prompt for the last think-start against the last think-end
# (server.py:568-574). An unclosed think tag anywhere in the prompt, including in
# AGENTS.md, sends every model's output to the reasoning field, where opencode
# discards it. That cost us two models and most of a day. See issue #10.
THINK_OPEN = "<" + "think>"
THINK_CLOSE = "</" + "think>"


def check_prompt(agents_md) -> None:
    """Refuse to launch when AGENTS.md would poison the reasoning state."""
    text = agents_md.read_text()
    if text.rfind(THINK_OPEN) > text.rfind(THINK_CLOSE):
        raise SystemExit(
            f"\u2717 {agents_md} ends with an unclosed think tag.\n"
            f"  Every model's output would go to the reasoning field and be discarded.\n"
            f"  Describe reasoning blocks in words instead of writing the tags. Issue #10."
        )


def cplt_argv(workspace_dir: Path, repo_root: Path, server_port: str = "8080",
              extra: list[str] | None = None) -> list[str] | None:
    """Return the cplt argv prefix, or None when cplt is not installed.

    Callers append their own client arguments after the returned list.
    """
    if not shutil.which("cplt"):
        return None
    home = Path.home()
    argv = [
        "cplt",
        "--agent", "opencode",
        "--project-dir", str(workspace_dir),
        # Localhost is blocked by default to prevent SSRF, so the inference
        # server's port has to be allowed back in explicitly.
        "--allow-localhost", server_port,
        # opencode keeps its session database, logs and snapshots outside the
        # project. Without write access it dies at startup with
        # "Unexpected server error".
        "--allow-write", str(home / ".local/share/opencode"),
        "--allow-write", str(home / ".cache/opencode"),
        "--allow-read", str(home / ".config/opencode"),
        # opencode walks up the tree looking for config and reads the repo-root
        # opencode.json, one level above the sandbox boundary. A denial there is
        # fatal, not "no config here". Grant that one file rather than the repo
        # root, so sibling workspaces stay unreadable.
        "--allow-read", str(repo_root / "opencode.json"),
        # opencode writes into its config home at startup (a .gitignore, and
        # auth state), so read access alone makes it exit with
        # "Unexpected error: FileSystem.writeFile".
        "--allow-write", str(BENCH_CONFIG_HOME),
    ]
    argv += prompt_isolation(workspace_dir)
    argv += toolchain_grants(repo_root)
    argv += pg_grants(os.environ.get(PG_ENV))
    argv += extra or []
    return argv


def prompt_isolation(workspace_dir: Path) -> list[str]:
    """Keep the model's prompt to the workspace's own AGENTS.md (issue #12) under opencode v2.

    cplt adds its brief (CPLT_BRIEF.md) as an instruction: --no-brief drops it (measured:
    system prompt 11,228 chars with the brief, 6,826 without). v2 also loads every AGENTS.md
    and CLAUDE.md from the workspace up to $HOME; cplt already denies reading ~/AGENTS.md, so
    --deny-path changes nothing measured today and is defence against a cplt that allows it.
    Only narrows. The unsandboxed fallback (no cplt) gets none of this."""
    home, out = Path.home().resolve(), ["--no-brief"]
    ws = workspace_dir.resolve()
    if home not in ws.parents:
        return out
    for d in ws.parents:
        for name in ("AGENTS.md", "CLAUDE.md"):
            if (d / name).exists():
                out += ["--deny-path", str(d / name)]
        if d == home:
            break
    return out


# bench-frontier's harness-run Postgres (#277): the fixture tests reach a server the
# harness started outside the sandbox, over one localhost port, instead of starting
# embedded Postgres in the sandbox, which needs SysV shared memory cplt denies (#263).
PG_ENV = "BENCH_PG_URL"


def pg_port(url: str | None) -> int | None:
    m = re.match(r"jdbc:postgresql://127\.0\.0\.1:(\d+)/", url or "")
    return int(m.group(1)) if m else None


def pg_grants(url: str | None) -> list[str]:
    """One localhost port and the variable naming it; nothing when no server runs."""
    port = pg_port(url)
    return ["--allow-localhost", str(port), "--pass-env", PG_ENV] if port else []


def toolchain_grants(repo_root: Path) -> list[str]:
    """Let the sandboxed model actually build and test.

    Without these, `./gradlew` reaches a mise shim, the shim reads config
    outside the boundary, and the model gets "Operation not permitted (os error
    1)". We measured 2,672 of those across the recorded transcripts against
    2,176 mentions of gradlew: essentially every attempt to compile or run a
    test was refused by us, not by the code.

    So `verify=compile` and `verify=test` were not measuring what they claim.
    They were measuring whether a model can write correct Kotlin with no
    compiler and no test run — blind. A developer has both, which makes the
    numbers a poor guide to the thing they were collected to decide.

    These grants are deliberately toolchain-only. The isolation that has
    actually caught something stays: sibling workspaces stay unreadable, and
    the machine outside these paths stays unwritable. A model that reads a
    sibling's finished solution is the failure this sandbox exists for, and
    nothing here opens that.
    """
    home = Path.home()
    grants: list[str] = []
    for path in (home / ".local/share/mise", home / ".config/mise"):
        if path.exists():
            grants += ["--allow-read", str(path)]
    # Gradle and Maven write caches and daemon state; read access alone fails.
    for path in (home / ".gradle", home / ".m2"):
        if path.exists():
            grants += ["--allow-write", str(path)]
    # mise resolves the toolchain from config at the repo root, one level above
    # the sandbox boundary. Granted per file rather than by directory so a
    # sibling workspace does not come with it.
    for name in ("mise.toml", "mise.local.toml", ".mise.toml"):
        cfg = repo_root / name
        if cfg.exists():
            grants += ["--allow-read", str(cfg)]
    return grants

def warn_unsandboxed(stream) -> None:
    print("⚠  cplt not found — launching unsandboxed.", file=stream)
    print("   The model can read sibling workspaces and modify this machine.", file=stream)
    print("   Install it with: brew install cplt", file=stream)


# opencode v2 (Homebrew opencode-v2, 2026-12-08) dropped --pure and runs sessions in a host
# background service unless told otherwise; that service lives outside cplt. Every session
# the bench starts passes `run --standalone`, and unported_runs() in the self-check holds
# every task in this directory to it.
_RUN_RE = re.compile(r'"(?:--|opencode|--print-logs)",\s*"run"(?!,\s*"--standalone")')
# The interactive launch (`opencode` task): cplt's "--" or "opencode" followed by anything but
# --standalone. shortcut: string matching only; an argv built from variables is not seen,
# so a new launcher must spell its argv out literally.
_TUI_RE = re.compile(r'\("cplt", argv \+ \["--"(?!,\s*"--standalone")|\["opencode"\](?!\s*\+)|\["opencode",\s*(?!"run"|"--standalone"|"--version")"')


def unported_runs(text: str) -> list[str]:
    """Launches of `opencode run` without --standalone, and any leftover v1 --pure."""
    return ([m.group(0) for m in _RUN_RE.finditer(text)] + [m.group(0) for m in _TUI_RE.finditer(text)]
            + re.findall(r'"--pure"', text))


def opencode_preflight(repo_root: Path) -> bool:
    """Run one real `opencode run --standalone` session in cplt against a stub model that
    answers with a shell tool call, the way opencode-headless launches it. True only when
    opencode is v2 and the shell call completed inside the sandbox."""
    import http.server
    import threading
    try:
        ver = subprocess.run(["opencode", "--version"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"\u2717 opencode --version: {e}"); return False
    m = re.search(r"v?(\d+)\.", ver)
    if not m or int(m.group(1)) < 2:
        print(f"\u2717 {ver.strip() or 'opencode ?'}: the bench needs v2 (run --standalone)"); return False

    def sse(delta, finish=None):
        return "data: " + json.dumps({"id": "p", "object": "chat.completion.chunk", "model": "stub",
                                       "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}) + "\n\n"

    class Stub(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers.get("content-length") or 0)) or b"{}")
            names = {(t.get("function") or {}).get("name") for t in req.get("tools") or []}
            done = any(m.get("role") == "tool" for m in req.get("messages") or [])
            if "shell" in names and not done:
                call = {"index": 0, "id": "c1", "type": "function", "function": {
                    "name": "shell", "arguments": json.dumps({"command": "echo PREFLIGHT_OK", "description": "preflight"})}}
                body = sse({"role": "assistant", "tool_calls": [call]}) + sse({}, "tool_calls")
            else:
                body = sse({"role": "assistant", "content": "done"}) + sse({}, "stop")
            self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
            self.wfile.write((body + "data: [DONE]\n\n").encode())

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = str(srv.server_address[1])
    # Under workspaces/ like a real run: cplt treats /tmp as writable, so a probe there proves less.
    ws = repo_root / "workspaces" / f"_opencode-preflight-{os.getpid()}"
    ws.mkdir(parents=True)
    (ws / "opencode.json").write_text(json.dumps({
        "provider": {"stub": {"npm": "@ai-sdk/openai-compatible", "name": "stub",
                              "options": {"baseURL": f"http://127.0.0.1:{port}/v1", "apiKey": "x"},
                              "models": {"stub": {"limit": {"context": 32000, "output": 4000}}}}},
        "model": "stub/stub", "small_model": "stub/stub"}))
    try:
        argv = cplt_argv(ws, repo_root, port, extra=["--yes", "--quiet"])
        if argv is None:
            print("\u2717 cplt not on PATH"); return False
        r = subprocess.run(argv + ["--", "run", "--standalone", "--format", "json", "preflight"], cwd=ws,
                           capture_output=True, text=True, timeout=180, env=bench_env(os.environ))
    except subprocess.TimeoutExpired:
        print("\u2717 opencode preflight session timed out after 3 min"); return False
    finally:
        srv.shutdown()
        shutil.rmtree(ws, ignore_errors=True)
    ok = any((e.get("part") or {}).get("tool") == "shell" and "PREFLIGHT_OK" in str(
        ((e.get("part") or {}).get("state") or {}).get("output")) for e in _events(r.stdout))
    if not ok:
        print("\n".join((r.stdout + r.stderr).splitlines()[-8:]))
    return ok


def _events(text: str):
    for line in text.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            pass


def bench_cplt_config(dest: Path, src: Path | None = None, pg_port: int | None = None) -> Path:
    """Write a benchmark-only cplt config to dest: the user's config plus
    sandbox.allow_localhost_any, for CPLT_CONFIG. Never touches the user's file.

    Gradle's client talks to its daemon (and the Kotlin daemon) over TCP on a random
    localhost port, and cplt has no narrower grant than any-port. Since 29 Sep 15:11
    the global config lacks the key, so `./gradlew` inside the bench sandbox failed
    with "Could not connect to the Gradle daemon" and invalidated create-file runs.
    """
    src = src or Path.home() / ".config/cplt/config.toml"
    text = src.read_text() if src.exists() else ""
    if not tomllib.loads(text).get("sandbox", {}).get("allow_localhost_any"):
        text, n = re.subn(r"(?m)^(allow_localhost_any\s*=\s*)false\b", r"\1true", text)
        if not n:
            text, n = re.subn(r"(?m)^\[sandbox\][^\n]*\n", lambda m: m.group(0) + "allow_localhost_any = true\n", text, count=1)
        if not n:
            text += "\n[sandbox]\nallow_localhost_any = true\n"
    # MockK's inline mocking self-attaches through /tmp/.java_pid<PID>, which cplt blocks
    # unless asked: 59 of the fixture's 153 tests failed in the sandbox without it (#277).
    if not tomllib.loads(text).get("sandbox", {}).get("allow_jvm_attach"):
        text = re.sub(r"(?m)^allow_jvm_attach\s*=.*\n", "", text)
        text = re.sub(r"(?m)^\[sandbox\][^\n]*\n", lambda m: m.group(0) + "allow_jvm_attach = true\n", text, count=1)
    if tomllib.loads(text).get("sandbox", {}).get("allow_localhost_any") is not True:
        raise SystemExit(f"\u2717 could not add allow_localhost_any to a copy of {src}")
    # The cloud arm starts cplt through nav-pilot with HOME set to a temp dir (own_home),
    # so cplt's own ~ toolchain grants and toolchain_grants' argv never reach it, and
    # on 13 Oct 2026 every in-session gradlew died on mise's JDK ("sandbox blocked
    # open() libjli.dylib"). The same grants as absolute paths, in the config it reads.
    g = toolchain_grants(Path(__file__).resolve().parents[2])
    allow = tomllib.loads(text).get("allow", {})
    for flag, key in (("--allow-read", "read"), ("--allow-write", "write")):
        allow[key] = allow.get(key, []) + [g[i + 1] for i in range(0, len(g), 2) if g[i] == flag]
    if pg_port:  # pg_grants, as config: the cloud arm's cplt is started by nav-pilot
        allow["localhost"] = allow.get("localhost", []) + [pg_port]
        # The user's own pass_env (e.g. MISE_STATE_DIR) is kept; PG_ENV is appended to it.
        keep = tomllib.loads(text).get("sandbox", {}).get("pass_env", [])
        text = re.sub(r"(?m)^pass_env\s*=.*\n", "", text)
        names = keep + [PG_ENV] * (PG_ENV not in keep)
        text = re.sub(r"(?m)^\[sandbox\][^\n]*\n", lambda m: m.group(0) + f"pass_env = {json.dumps(names)}\n", text, count=1)
        try:
            got = tomllib.loads(text).get("sandbox", {}).get("pass_env")
        except tomllib.TOMLDecodeError:
            got = None
        if got != names:  # an unusual shape (multi-line array, dotted keys): refuse, never guess
            raise SystemExit(f"\u2717 could not merge {PG_ENV} into sandbox.pass_env of a copy of {src}")
    text = re.sub(r"(?ms)^\[allow\][^\n]*\n.*?(?=^\[|\Z)", "", text)
    text += "\n[allow]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in allow.items())
    dest.write_text(text)
    return dest


def gradle_preflight(probe: Path, repo_root: Path) -> bool:
    """Run `./gradlew -q help` in a scratch Gradle project inside `cplt exec`, under
    whatever CPLT_CONFIG the caller exported, with the same toolchain grants as a run.
    `--version` never contacts a daemon; `help` does. False when the client cannot
    reach its daemon, so a night step fails fast instead of measuring a blocked build.
    """
    wrappers = sorted(repo_root.glob("workspaces/*/gradle/wrapper/gradle-wrapper.properties"))
    if not wrappers:
        print("\u2717 no workspaces/*/gradlew to copy for the gradle preflight")
        return False
    src = wrappers[0].parents[2]
    shutil.copytree(src / "gradle/wrapper", probe / "gradle/wrapper", dirs_exist_ok=True)
    shutil.copy2(src / "gradlew", probe / "gradlew")
    (probe / "settings.gradle.kts").write_text('rootProject.name = "probe"\n')
    # A short idle timeout, so the probe's daemon does not linger into the step.
    (probe / "gradle.properties").write_text("org.gradle.daemon.idletimeout=60000\n")
    # The bench's JDK, not the caller's: on 9 Oct 2026 this probe passed on mise's
    # ambient java while every task pointed JAVA_HOME at a deleted temurin-21 dir.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _profiles
    jdk = _profiles.jdk_home(json.loads((repo_root / "bench/tasks.json").read_text()).get("jdk"))
    v = subprocess.run([str(jdk / "bin/java"), "-version"], capture_output=True, text=True) \
        if (jdk / "bin/java").exists() else None
    if not v or not re.search(r'version "21[."]', v.stderr):
        print(f"\u2717 JAVA_HOME={jdk} is not a JDK 21: {v.stderr.strip()[:200] if v else 'no bin/java'}")
        return False
    env = {**os.environ, "JAVA_HOME": str(jdk), "PATH": f"{jdk}/bin:{os.environ.get('PATH', '')}"}
    argv = ["cplt", "--project-dir", str(probe), *toolchain_grants(repo_root),
            "exec", "--", "./gradlew", "-q", "help"]
    try:
        r = subprocess.run(argv, cwd=probe, capture_output=True, text=True, timeout=300, env=env)
    except subprocess.TimeoutExpired:
        print("\u2717 gradle preflight timed out after 5 min")
        return False
    out = r.stdout + r.stderr
    print(out[-2000:], end="")
    ok = r.returncode == 0 and "Could not connect to the Gradle daemon" not in out
    mark = "\u2713" if ok else "\u2717"
    print(f"{mark} gradle preflight in cplt (JAVA_HOME={jdk}, CPLT_CONFIG={os.environ.get('CPLT_CONFIG', '-')}): exit {r.returncode}")
    return ok


if __name__ == "__main__" and sys.argv[1:2] == ["config"]:
    bench_cplt_config(Path(sys.argv[2]))
elif __name__ == "__main__" and sys.argv[1:2] == ["gradle"]:
    sys.exit(0 if gradle_preflight(Path(sys.argv[2]), Path(__file__).resolve().parents[2]) else 1)
elif __name__ == "__main__" and sys.argv[1:2] == ["opencode"]:
    sys.exit(0 if opencode_preflight(Path(__file__).resolve().parents[2]) else 1)
elif __name__ == "__main__":
    import tempfile
    assert unported_runs('["opencode", "--pure", "run"]') and unported_runs('["--", "run", "--format"]')
    assert not unported_runs('["--", "run", "--standalone", "--format"] ["mise", "run", "x"]')
    assert unported_runs('os.execvp("cplt", argv + ["--", *sys.argv[1:]])')
    assert unported_runs('os.execvp("opencode", ["opencode", "--print-logs"] + sys.argv[1:])')
    assert not unported_runs('os.execvp("cplt", argv + ["--", "--standalone", *a]) ["opencode", "--standalone"]')
    here = Path(__file__).resolve().parent
    bad = {f.name: u for f in sorted(here.iterdir()) if f.is_file() and f.name != "_sandbox.py"
           and (u := unported_runs(f.read_text(errors="replace")))}
    pi = prompt_isolation(Path.home() / "x" / "y")
    assert pi[0] == "--no-brief" and all(Path(v).parent in (Path.home(), Path.home() / "x") for v in pi[2::2]), pi
    if (Path.home() / "AGENTS.md").exists():
        assert str(Path.home() / "AGENTS.md") in pi, pi
    assert prompt_isolation(Path("/opt/elsewhere")) == ["--no-brief"]
    assert not bad, f"opencode run without --standalone (host service escapes cplt): {bad}"
    d = Path(tempfile.mkdtemp())
    for body in ("", "[sandbox]\nyes = true\n", "[sandbox]\nallow_localhost_any = false\n",
                 "[allow]\nread = []\n", "[sandbox]\nallow_localhost_any = true\n"):
        (d / "u.toml").write_text(body)
        out = tomllib.loads(bench_cplt_config(d / "b.toml", d / "u.toml").read_text())
        assert out["sandbox"]["allow_localhost_any"] is True, body
        assert out["sandbox"]["allow_jvm_attach"] is True, body
        assert (d / "u.toml").read_text() == body  # the user's file is never changed
        if (Path.home() / ".gradle").exists():
            assert str(Path.home() / ".gradle") in out["allow"]["write"], out
        out = tomllib.loads(bench_cplt_config(d / "b.toml", d / "u.toml", pg_port=5555).read_text())
        assert out["allow"]["localhost"] == [5555] and out["sandbox"]["pass_env"] == [PG_ENV], out
    # A user pass_env (since 2026-11-04 the real config has MISE_STATE_DIR) is kept, PG_ENV added once.
    for keep in (["MISE_STATE_DIR"], ["MISE_STATE_DIR", PG_ENV]):
        (d / "u.toml").write_text(f"[sandbox]\npass_env = {json.dumps(keep)}\n")
        out = tomllib.loads(bench_cplt_config(d / "b.toml", d / "u.toml", pg_port=5555).read_text())
        assert out["sandbox"]["pass_env"] == ["MISE_STATE_DIR", PG_ENV], out
    for odd in ('[sandbox]\npass_env = [\n  "A",\n]\n', 'sandbox.pass_env = ["A"]\n'):
        (d / "u.toml").write_text(odd)
        try:
            bench_cplt_config(d / "b.toml", d / "u.toml", pg_port=5555)
            raise AssertionError(f"accepted {odd!r}")
        except (SystemExit, tomllib.TOMLDecodeError):  # refused loudly either way
            pass
    assert pg_grants("jdbc:postgresql://127.0.0.1:5555/postgres?user=postgres") == \
        ["--allow-localhost", "5555", "--pass-env", PG_ENV]
    assert pg_grants(None) == [] and pg_grants("jdbc:postgresql://db.example:5432/x") == []
    e = bench_env({"GH_CONFIG_DIR": str(Path.home() / ".config/gh")})
    assert e["GH_CONFIG_DIR"] == str(BENCH_GH_CONFIG_DIR) and not BENCH_GH_CONFIG_DIR.exists(), e
    assert BENCH_CONFIG_HOME not in BENCH_GH_CONFIG_DIR.parents, BENCH_GH_CONFIG_DIR
    print("\u2713 _sandbox self-check passed")
