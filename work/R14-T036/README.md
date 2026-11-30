# R14-T036 verification evidence

This directory contains the task-specific executable contract check in `check.py`.

## Run and record evidence

From the repository root, run:

```sh
bash work/R14-T036/run.sh
```

The script records the Zsh and Python versions, performs the required native syntax check,
runs the isolated contract assertions, and saves combined expected/actual output to
`work/R14-T036/evidence.txt`. All test files, working directories, PATH entries, and stub
commands are created in temporary directories and removed automatically.

## Inputs and expected results

Temporary HOME/XDG/custom directories; expected precedence is explicit NVM_DIR, then HOME/.nvm, then XDG config. Missing installation must not load nvm.

The Python check prints actual arguments, exit statuses, stdout/stderr, and assertion
results. The assertions encode the expected values above; a mismatch exits non-zero.

**Execution status:** The script is committed as the reproducible evidence generator.
The execution log is intentionally not fabricated; generate `evidence.txt` by running
the script in an environment with Zsh and Python 3 installed.
