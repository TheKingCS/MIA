"""
tools.qa_engine.qa_lib
======================

Shared helpers for the phase-2 memory acceptance checks (C02-T01..T03).

Each check runs its stages as separate Python processes (a real restart) with the same MIA_HOME.
MIA_HOME must already be set in the environment before this module is imported.

What it does: makes a fresh MIA_HOME per test, runs one stage of a check as its own process and reads back the
JSON it printed, builds MIA's headless context and the signed-in person's own view, runs Assistant tools and
screen actions as the model or the person would, and writes the result file and RESULT line.

How: where things are comes from tools.qa_engine.common (the tested checkout, the Python, the results folder, the
temporary folder). A stage runs as ``python -m tools.qa_engine.<check> <stage>`` from the tested checkout, with
``PYTHONPATH`` holding the tested checkout first and this package's repository after it, so MIA's code is imported
from the tested checkout and the check itself from this package.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.qa_engine.common import OUT, PKG_ROOT, PY, WT, temp_root


def fresh_home(test_id):
    """A new, empty MIA_HOME for one test."""
    return tempfile.mkdtemp(prefix=f"home_{test_id}_", dir=temp_root())


def run_stage(script, stage, home, timeout=600):
    """Runs the check `script` (its file; run as `python -m tools.qa_engine.<its name> stage`) as its own process with
    MIA_HOME=home; returns the JSON it printed last (line 'STAGE {...}')."""
    env = dict(os.environ, MIA_HOME=home, QT_QPA_PLATFORM="offscreen",
               PYTHONPATH=os.pathsep.join([WT, str(PKG_ROOT)]))  # MIA from the tested checkout, the check from here
    module = f"{__package__}.{Path(script).stem}"  # the check, run as this package's module (python -m)
    proc = subprocess.run([PY, "-m", module, stage], cwd=WT, env=env, capture_output=True, text=True, timeout=timeout)
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith("STAGE "):
            return json.loads(line[6:])
    raise RuntimeError(f"stage {stage} printed no result (rc={proc.returncode}):\n{proc.stdout[-3000:]}\n{proc.stderr[-3000:]}")


def stage_out(data):
    """Prints a stage's result for the parent."""
    print("STAGE " + json.dumps(data, default=str), flush=True)


def context_for_person(email="qa.tester@example.invalid"):
    """MIA's real headless runtime context and the signed-in person's own view (view_for), creating the profile on
    the first run and reusing it after a restart. Returns (base_context, view, profile_id)."""
    assert os.environ.get("MIA_HOME"), "MIA_HOME must be set"
    from core.config_manager import ConfigManager
    from core.core_runtime import build_core_context
    from core.event_bus import EventBus
    from core.personal_data import view_for

    context = build_core_context(ConfigManager(), EventBus())
    pid = context.config.get("system.active_profile_id")
    if not pid:
        pid = context.profiles.create_profile("QA Tester", make_active=True, email=email).profile_id
    view = view_for(context, pid)
    return context, view, pid


def ensure_recall_tool(context):
    """The headless core runtime (build_core_context, the phone/server path) does not register the `recall` tool;
    the desktop does, in core/assistant_tools.py:389-391 via core.recall_index.register_recall_actions. Registers it
    the same way when missing. Returns whether it was already registered."""
    registry = context.assistant_actions
    had = "recall" in getattr(registry, "_actions", {})
    if not had:
        from core.recall_index import register_recall_actions
        register_recall_actions(registry)
    return had


def tool(context, view, name, args):
    """Runs an Assistant tool exactly as the model's tool call would, on the person's view."""
    return context.assistant_actions.execute(view, name, args)


def person_action(view, kind, params):
    """A screen action as the person presses it: propose then approve (core/actions.py)."""
    actions = view.actions
    proposal = actions.propose(view, kind, params, proposed_by="person")
    done = actions.approve(view, proposal.proposal_id)
    return {"status": done.status, "result": done.result}


def finish(test_id, status, seen, details):
    """Writes the JSON result and prints the RESULT line."""
    OUT.mkdir(parents=True, exist_ok=True)
    with open(f"{OUT}/{test_id}.json", "w", encoding="utf-8") as f:
        json.dump({"id": test_id, "status": status, "seen": seen, "details": details}, f, indent=2, default=str)
    print(f"RESULT {test_id} {status} {seen}")
