"""
tools.qa_engine.__main__
========================

The runner for the engine acceptance checks: ``python -m tools.qa_engine [ids...]`` runs each named check (by
benchmark id such as C02-T01, or module name such as c02_t01; none named means all of them, in order) and prints
each one's RESULT line.

How: every check runs as its own process (``python -m tools.qa_engine.<check>`` from this repository), because each
relies on a fresh process per MIA_HOME. QA_MIA_ROOT and QA_OUT are made absolute before they are passed on, so a
relative path means the same folder to every check; output is unbuffered, so a check that ends with os._exit still
prints its RESULT line. Progress goes to stderr, RESULT lines to stdout. The runner exits 0 whatever the checks
found: the results are in the RESULT lines and the results folder, not the exit code.
"""
import os
import subprocess
import sys

from tools.qa_engine.common import PKG_ROOT, PY

CHECKS = ["c02_t01", "c02_t02", "c02_t03", "c03_t04", "c04_t02", "c06_t01", "c06_t04", "c11_t05", "c13_t03", "c14_t05",
          "c15_t01", "c15_t02"]


def module_for(name):
    """The check module for a benchmark id ("C02-T01") or a module name ("c02_t01"); None when there is no such
    check."""
    mod = name.strip().lower().replace("-", "_")
    return mod if mod in CHECKS else None


def bench_id(mod):
    """The benchmark id of a check module: c02_t01 -> C02-T01."""
    return mod.upper().replace("_", "-")


def child_env():
    """The environment every check runs in: this one, unbuffered, with QA_MIA_ROOT and QA_OUT made absolute."""
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    for key in ("QA_MIA_ROOT", "QA_OUT"):
        if env.get(key):
            env[key] = os.path.abspath(env[key])
    return env


def run_one(mod):
    """Runs one check as its own process and prints its RESULT line (or says it printed none); returns the lines."""
    print(f"running {bench_id(mod)} ...", file=sys.stderr, flush=True)
    proc = subprocess.run([PY, "-m", f"tools.qa_engine.{mod}"], cwd=str(PKG_ROOT), env=child_env(),
                          capture_output=True, text=True)
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("RESULT ")]
    for ln in lines:
        print(ln, flush=True)
    if not lines:
        tail = (proc.stderr.strip().splitlines() or ["(nothing on stderr)"])[-1]
        print(f"NO RESULT {bench_id(mod)}: the check exited with code {proc.returncode} and printed no RESULT line; "
              f"last stderr line: {tail[:300]}", flush=True)
    return lines


def main(argv):
    """Runs the checks named in argv (all of them when none is named); always returns 0."""
    names = argv or CHECKS
    for name in names:
        mod = module_for(name)
        if mod is None:
            print(f"NO RESULT {name}: no such check (known: {', '.join(bench_id(m) for m in CHECKS)})", flush=True)
            continue
        run_one(mod)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
