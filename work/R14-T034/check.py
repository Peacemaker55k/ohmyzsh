#!/usr/bin/env python3
"""Isolated contract checks for the node-docs function."""
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/node/node.plugin.zsh"
ZSH = shutil.which("zsh")
if not ZSH:
    raise SystemExit("FAIL: zsh is required")

with tempfile.TemporaryDirectory(prefix="omz-node-") as td:
    work = pathlib.Path(td)
    # A matching file would be expanded if the function passed an unquoted glob.
    (work / "guides").mkdir()
    (work / "guides" / "my api matching").touch()
    script = r"""
function node { print -r -- 'v22.1.0'; }
function open_command { print -r -- "$#"; print -r -- "$1"; }
source "$PLUGIN"
node-docs 'guides/my api *'
node-docs
"""
    env = os.environ.copy()
    env["PLUGIN"] = str(PLUGIN)
    result = subprocess.run([ZSH, "-f", "-c", script], cwd=work, env=env,
                            text=True, capture_output=True)
    print("case=quoted-space-and-glob")
    print("actual_exit_status=", result.returncode)
    print("actual_stdout=", repr(result.stdout))
    print("actual_stderr=", repr(result.stderr))
    expected = (
        "1\nhttps://nodejs.org/docs/v22.1.0/api/guides/my api *.html\n"
        "1\nhttps://nodejs.org/docs/v22.1.0/api/all.html\n"
    )
    if result.returncode != 0 or result.stdout != expected:
        raise SystemExit("FAIL: quoted section/default contract mismatch")
    print("PASS: exact single-argument URL preserved; default section is all")
