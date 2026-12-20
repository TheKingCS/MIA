"""Mixed day sweep two hundred and fifty-six (2026-12-20), a machine's history: "what did I do to the truck last",
"what have I done to the truck" and "show me the truck's service history" went to the model. One of his machines
asked about says its upkeep jobs by when each was last done and its dated notes, newest first ("last": the newest
alone), and one with nothing logged says so. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_six.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn


def test_a_machines_history_is_said_newest_first():
    context = live_model_check._build_context()
    store = context.maintenance
    van = store.add_asset("Quillvanette", category="Vehicle")
    week_ago = (date.today() - timedelta(days=7)).isoformat()
    store.add_task(van.asset_id, "Quillfluid Flush", interval_days=365, last_completed=week_ago)
    store.update_asset(van.asset_id, notes=f"{date.today().isoformat()}: Put new quilltires on")
    said = assistant_turn._machine_history(context, "what have I done to the quillvanette")
    assert said.startswith("On the Quillvanette, newest first: Put new quilltires on (")
    assert "Quillfluid Flush (" in said
    assert assistant_turn._machine_history(context, "what did I do to the quillvanette last").startswith(
        "The last thing done on the Quillvanette: Put new quilltires on, ")
    assert assistant_turn._machine_history(context, "show me the quillvanette's service history").startswith(
        "On the Quillvanette")


def test_a_machine_with_nothing_logged_says_so_and_a_person_is_left_alone():
    context = live_model_check._build_context()
    context.maintenance.add_asset("Quilltiller", category="Equipment")
    assert assistant_turn._machine_history(context, "what's been done on the quilltiller").startswith(
        "Nothing is logged as done on the Quilltiller yet.")
    assert assistant_turn._machine_history(context, "what did I do to quillsarah") is None
