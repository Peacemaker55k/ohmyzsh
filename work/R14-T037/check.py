#!/usr/bin/env python3
"""Verify Nmap plugin aliases against temporary command stubs (no network access)."""
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/nmap/nmap.plugin.zsh"
ZSH = shutil.which("zsh")
if not ZSH:
    raise SystemExit("FAIL: zsh is required")

with tempfile.TemporaryDirectory(prefix="omz-nmap-") as td:
    base = pathlib.Path(td)
    bindir = base / "bin"
    bindir.mkdir()
    nmap_log = base / "nmap.argv"
    sudo_log = base / "sudo.argv"
    nmap = bindir / "nmap"
    nmap.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" >> \"$NMAP_LOG\"\nprintf 'stub nmap complete\\n'\n")
    nmap.chmod(0o755)
    sudo = bindir / "sudo"
    sudo.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" >> \"$SUDO_LOG\"\n")
    sudo.chmod(0o755)

    script = f"""
setopt aliases
source "{PLUGIN}"
eval 'nmap_open_ports 192.0.2.10'
eval 'nmap_list_interfaces'
eval 'nmap_slow 192.0.2.10'
"""
    env = os.environ.copy()
    env.update({"PATH": str(bindir) + os.pathsep + "/usr/bin:/bin",
                "NMAP_LOG": str(nmap_log), "SUDO_LOG": str(sudo_log)})
    result = subprocess.run([ZSH, "-f", "-c", script], cwd=ROOT, env=env,
                            text=True, capture_output=True)
    actual_nmap = nmap_log.read_text().splitlines() if nmap_log.exists() else []
    actual_sudo = sudo_log.read_text().splitlines() if sudo_log.exists() else []
    print("case=three-plugin-entry-points")
    print("actual_exit_status=", result.returncode)
    print("nmap_argv_lines=", actual_nmap)
    print("sudo_argv_lines=", actual_sudo)
    print("stdout=", repr(result.stdout), "stderr=", repr(result.stderr))
    expected_nmap = ["--open", "192.0.2.10", "--iflist"]
    expected_sudo = ["nmap", "-sS", "-v", "-T1", "192.0.2.10"]
    if result.returncode or actual_nmap != expected_nmap or actual_sudo != expected_sudo:
        raise SystemExit("FAIL: alias command/argument contract mismatch")
    if "stub nmap complete" not in result.stdout:
        raise SystemExit("FAIL: documented fixture output missing")
    print("PASS: open-ports, interface-list and slow-scan aliases")
