#!/usr/bin/env python3
"""Characterization checks for nvm installation-directory selection."""
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/nvm/nvm.plugin.zsh"
ZSH = shutil.which("zsh")
if not ZSH:
    raise SystemExit("FAIL: zsh is required")

def run(home, env_extra, expected, label):
    env = os.environ.copy()
    env.update({"HOME": str(home), "PATH": "/usr/bin:/bin"})
    env.update(env_extra)
    script = f"""
zmodload zsh/zutil
source "{PLUGIN}"
print -r -- "${{NVM_DIR:-<unset>}}"
"""
    result = subprocess.run([ZSH, "-f", "-c", script], env=env,
                            text=True, capture_output=True)
    actual = result.stdout.strip()
    print(f"case={label} exit={result.returncode} expected={expected!r} actual={actual!r} stderr={result.stderr!r}")
    if result.returncode != 0 or actual != expected:
        raise SystemExit(f"FAIL: {label}")

with tempfile.TemporaryDirectory(prefix="omz-nvm-") as td:
    base = pathlib.Path(td)
    home = base / "home"
    home.mkdir()
    preferred = home / ".nvm"
    preferred.mkdir()
    (preferred / "nvm.sh").write_text("function nvm { :; }\n")
    xdg = base / "xdg"
    (xdg / "nvm").mkdir(parents=True)
    (xdg / "nvm" / "nvm.sh").write_text("function nvm { :; }\n")

    run(home, {"XDG_CONFIG_HOME": str(xdg)}, str(preferred),
        "home-directory-precedes-xdg")

    override = base / "custom-nvm"
    override.mkdir()
    (override / "nvm.sh").write_text("function nvm { :; }\n")
    run(home, {"NVM_DIR": str(override), "XDG_CONFIG_HOME": str(xdg)},
        str(override), "explicit-NVM_DIR-wins")

    empty_home = base / "empty-home"
    empty_home.mkdir()
    run(empty_home, {"XDG_CONFIG_HOME": str(base / "missing-xdg")},
        "<unset>", "missing-installation-is-safe")
    print("PASS: directory precedence and missing-installation edge case")
