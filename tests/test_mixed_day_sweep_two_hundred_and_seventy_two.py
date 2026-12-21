"""Mixed day sweep two hundred and seventy-two (2026-12-21), the truck: "I filled up the truck for 60 dollars" (no
gallons) went to the model, a reading was "Logged 84000 miles for 'Oil Change'", "when do my tags expire?" said the
tags weren't kept with a Renew Tags task on the truck (and "the tags is due"), and a note put on the truck or its notes
asked went to the model. Now each is done or answered in code, said on the item it's for.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_two.py
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn, renewal_said


def test_a_note_put_on_an_item_is_kept_and_read_back_with_its_day_in_words():
    context = live_model_check._build_context()
    context.maintenance.add_asset("Quillsledge")
    said = assistant_turn._asset_notes_said(context, "what notes do I have on the quillsledge")
    assert said.startswith("No notes on the Quillsledge yet.")
    said = assistant_turn._asset_notes_said(context, "add a note to the quillsledge that the runner is bent")
    assert "The runner is bent" in said
    said = assistant_turn._asset_notes_said(context, "show me the notes on the quillsledge")
    assert said == "Notes on the Quillsledge: Today: The runner is bent."
    assert assistant_turn._asset_notes_said(context, "add a note to the quillnothing that it leaks") is None


def test_a_renewal_kept_as_an_upkeep_task_is_answered_from_it():
    context = live_model_check._build_context()
    kayak = context.maintenance.add_asset("Quillkayak")
    context.maintenance.add_task(kayak.asset_id, "Renew Permit", interval_days=365, last_completed="2026-03-01")
    said = renewal_said.answer(context, "when does the quillkayak permit expire", date(2026, 12, 21))
    assert said == "Renew Permit (Quillkayak) is due March 1, 2027 (70 days away)."


def test_filling_up_something_that_is_not_his_vehicle_is_never_gas_money():
    context = live_model_check._build_context()
    said = assistant_turn._spent_reply(context, "I filled up the pool for 60 dollars")
    assert said is None or "gas" not in said.lower()
