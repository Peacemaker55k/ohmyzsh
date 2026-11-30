#!/usr/bin/env python3
"""Exercise eza's missing-command failure and corrected PATH invocation."""
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/eza/eza.plugin.zsh"
ZSH = shutil.which("zsh")
if not ZSH:
    raise SystemExit("FAIL: zsh is required")

with tempfile.TemporaryDirectory(prefix="omz-eza-") as td:
    base = pathlib.Path(td)
    empty_path = base / "empty-path"
    empty_path.mkdir()
    missing_env = os.environ.copy()
    missing_env["PATH"] = str(empty_path)
    missing = subprocess.run(
        [ZSH, "-f", "-c", f'zmodload zsh/zutil; source "{PLUGIN}"; print -r -- "source-status:$?"'],
        env=missing_env, text=True, capture_output=True
    )
    expected_message = "eza not found in PATH"
    print("case=missing-eza")
    print("actual_exit_status=", missing.returncode)
    print("actual_stdout=", repr(missing.stdout))
    print("actual_stderr=", repr(missing.stderr))
    if missing.returncode != 0 or "source-status:1" not in missing.stdout or expected_message not in missing.stderr:
        raise SystemExit("FAIL: missing-eza branch did not report status 1 and diagnostic")

    bindir = base / "bin"
    bindir.mkdir()
    log = base / "eza.argv"
    stub = bindir / "eza"
    stub.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" >> \"$EZA_LOG\"\n")
    stub.chmod(0o755)
    success_env = os.environ.copy()
    success_env.update({"PATH": str(bindir) + os.pathsep + "/usr/bin:/bin", "EZA_LOG": str(log)})
    success_script = f'zmodload zsh/zutil; source "{PLUGIN}"; print -r -- "alias-value:${{aliases[la]}}"; setopt aliases; eval "la"'
    success = subprocess.run(
        [ZSH, "-f", "-c", success_script],
        env=success_env, text=True, capture_output=True
    )
    actual_args = log.read_text().splitlines() if log.exists() else []
    print("case=corrected-PATH-and-alias")
    print("actual_exit_status=", success.returncode)
    print("actual_stdout=", repr(success.stdout))
    print("actual_eza_argv=", actual_args)
    print("actual_stderr=", repr(success.stderr))
    if success.returncode or "alias-value:eza -la" not in success.stdout or actual_args != ["-la"]:
        raise SystemExit("FAIL: corrected invocation did not run eza -la")
    print("PASS: missing dependency fails clearly; corrected PATH succeeds")
