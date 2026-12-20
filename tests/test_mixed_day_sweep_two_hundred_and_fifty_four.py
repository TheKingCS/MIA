"""Mixed day sweep two hundred and fifty-four (2026-12-20), an ordinary Sunday: "move my dentist appointment to friday"
moved the Doctor Appointment (they share only "appointment"), and "when is the truck's oil change due", "when do I
need to renew the tags on the truck" and "how long until thanksgiving" went to the model. A word any event's title
could hold never names an event, one upkeep job asked by its machine and its own name says when it's next due (or
that it was never logged), and "how long until" counts down to a holiday. Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_four.py
"""
from datetime import date, timedelta
from types import SimpleNamespace

from tests import live_model_check
from core import assistant_turn, calendar_move


def test_a_shared_word_like_appointment_never_names_another_event():
    doctor = SimpleNamespace(title="Doctor Appointment")
    assert calendar_move.which([doctor], "dentist appointment") is None
    assert calendar_move.which([doctor], "doctor on friday") is doctor


def test_one_upkeep_job_says_when_it_is_next_due_in_either_order():
    context = live_model_check._build_context()
    store = context.maintenance
    van = store.add_asset("Quillwagon", category="Vehicle")
    done = (date.today() - timedelta(days=80)).isoformat()
    store.add_task(van.asset_id, "Quillwax Coat", interval_days=90, last_completed=done)
    store.add_task(van.asset_id, "Quillbelt Check", interval_days=30)
    for said in ("when is the quillwagon's quillwax coat due", "when is the quillwax coat due on the quillwagon",
                 "when do I need to do the quillwax coat on the quillwagon"):
        assert assistant_turn._task_due(context, said).startswith("Quillwax Coat (Quillwagon) is due in 10 days, "), said
    assert assistant_turn._task_due(context, "when is the quillwagon quillbelt check due").startswith(
        "Quillbelt Check (Quillwagon) has never been logged as done")
    assert assistant_turn._task_due(context, "when is the quillwagon's quillnothing due") is None


def test_how_long_until_a_holiday_counts_down_to_it():
    assert assistant_turn._DAYS_UNTIL.match("how long until thanksgiving").group("what") == "thanksgiving"
    assert assistant_turn._DAYS_UNTIL.match("how long is it till christmas?")
