#!/usr/bin/env python3
"""Isolated Bundler wrapper checks; all executables and project state are temporary."""
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/bundler/bundler.plugin.zsh"
ZSH = shutil.which("zsh")
if not ZSH:
    raise SystemExit("FAIL: zsh is required")

def stub(path, log):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" >> \"$CALL_LOG\"\n")
    path.chmod(0o755)

def run_case(name, project, pathdirs, call):
    env = os.environ.copy()
    env["CALL_LOG"] = str(project / "argv.log")
    env["PATH"] = os.pathsep.join(map(str, pathdirs)) + os.pathsep + "/usr/bin:/bin"
    script = f'source "{PLUGIN}"\n{call}\n'
    result = subprocess.run([ZSH, "-f", "-c", script], cwd=project, env=env,
                            text=True, capture_output=True)
    actual = (project / "argv.log").read_text().splitlines() if (project / "argv.log").exists() else []
    print(f"case={name} exit={result.returncode} argv={actual!r} stderr={result.stderr!r}")
    if result.returncode:
        raise SystemExit(f"FAIL: {name} returned non-zero")
    return actual

with tempfile.TemporaryDirectory(prefix="omz-bundler-") as td:
    base = pathlib.Path(td)
    project = base / "project"
    project.mkdir()
    (project / "Gemfile").touch()
    bindir = base / "bin"
    bindir.mkdir()
    stub(bindir / "bundle", base / "bundle.log")

    args = run_case("bundle-exec-preserves-argv", project, [bindir],
                    "bundled_rake 'argument with spaces' '*'")
    if args != ["exec", "rake", "argument with spaces", "*"]:
        raise SystemExit(f"FAIL: bundle argv mismatch: {args!r}")

    (project / "argv.log").unlink(missing_ok=True)
    (project / "bin").mkdir()
    stub(project / "bin" / "rake", base / "binstub.log")
    args = run_case("local-binstub-preserves-argv", project, [bindir],
                    "bundled_rake 'argument with spaces' '*'")
    if args != ["argument with spaces", "*"]:
        raise SystemExit(f"FAIL: binstub argv mismatch: {args!r}")

    # Exercise the three task-specified aliases directly against a stub bundle.
    for alias, invocation, expected in [
        ("ba", "eval 'ba sample-gem'", ["add", "sample-gem"]),
        ("bck", "eval 'bck'", ["check"]),
        ("bcn", "eval 'bcn --force'", ["clean", "--force"]),
    ]:
        (project / "argv.log").unlink(missing_ok=True)
        args = run_case(f"{alias}-alias", project, [bindir], invocation)
        if args != expected:
            raise SystemExit(f"FAIL: {alias} argv mismatch: {args!r}")

    fallback = base / "fallback"
    fallback.mkdir()
    fallback_bin = base / "fallback-bin"
    fallback_bin.mkdir()
    stub(fallback_bin / "rake", base / "fallback.log")
    args = run_case("missing-bundler-fallback", fallback, [fallback_bin],
                    "bundled_rake 'edge argument'")
    if args != ["edge argument"]:
        raise SystemExit(f"FAIL: fallback argv mismatch: {args!r}")
    print("PASS: bundle exec, binstub, ba/bck/bcn aliases and missing-dependency branches")
