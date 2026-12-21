"""Mixed day sweep two hundred and seventy (2026-12-21), the garden: "I fertilized the tomato bed" (a bed with its own
page) went to the model, "add a task to weed the tomato bed saturday" put "Task to weed the tomato bed" on the
calendar, and "mark weed the tomato bed done" went to the model. Now the thing done is noted with the page's own offer
(a yes keeps it there), the calendar gets "Weed the tomato bed", and an open mission or task of that name is done.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy.py
"""
from tests import live_model_check
from core import assistant_turn, did_it


def test_a_thing_done_to_a_kept_record_is_noted_with_that_record_s_offer():
    context = live_model_check._build_context()
    context.maintenance.add_asset("Quillthistle Bed")
    conversation = context.conversations.start_new_active_conversation()
    from core.passing_mentions import detect_offer

    conversation.pending_offer = detect_offer("I fertilized the quillthistle bed", context)
    said = did_it.reply(context, conversation, "I fertilized the quillthistle bed")
    assert conversation.pending_offer is not None and said.startswith("Noted: fertilized the quillthistle bed.")
    assert conversation.pending_offer.question in said and conversation.pending_offer.shown


def test_a_task_with_a_day_is_put_on_the_calendar_by_its_own_words():
    found = assistant_turn._ADD_EVENT.match("add a task to weed the quillthistle bed saturday")
    assert found and found.group("what") == "weed the quillthistle bed"
    assert assistant_turn._ADD_EVENT.match("add a dentist appointment on friday at 2pm").group("what") == \
        "dentist appointment"


def test_marking_an_open_mission_done_completes_it_and_an_unknown_one_falls_through():
    context = live_model_check._build_context()
    context.missions.add_mission(name="Quillmarrow the hedge")
    said = assistant_turn._task_or_mission_done(context, context.assistant_actions, "quillmarrow the hedge")
    assert said is not None and "Quillmarrow the hedge" in said
    assert assistant_turn._task_or_mission_done(context, context.assistant_actions, "the quillnothing") is None
