"""Tests for core/plan_mentions.py: a plan said in passing, offered for the calendar.

What it checks: which statements are read as a plan with its day and time (and which never are: questions, negatives,
work, a day it can't read), that the offer comes after MIA's reply through a whole turn and "add it" next turn puts
it on the calendar as the person (undoable), that anything else lets it go, that nothing is offered in a private
conversation or twice when it's already on the calendar. How: on the shared test world with an action center, and a
stand-in model.
"""

from datetime import date
from types import SimpleNamespace

import pytest

from core import plan_mentions
from core.actions import ActionCenter
from tests.engine_world import build_world

FRIDAY = date(2026, 12, 18)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """The shared test world with an action center."""
    context = build_world(tmp_path, monkeypatch)
    context.actions = ActionCenter()
    return context


@pytest.mark.parametrize("said, title, day, time", [
    ("I have a dentist appointment Thursday at 2", "Dentist appointment", "2026-12-24", "14:00"),
    ("I need to call the plumber tomorrow", "Call the plumber", "2026-12-19", None),
    ("the library books are due Friday", "Library books due", "2026-12-18", None),
    ("I have to mail a package today", "Mail a package", "2026-12-18", None),
    ("my friend's birthday is Saturday", "Friend's birthday", "2026-12-19", None),
    ("I'm meeting Sam for coffee at 10", "Coffee with Sam", "2026-12-18", "10:00"),
    ("I'm hosting dinner on Sunday", "Host dinner", "2026-12-20", None),
    ("the vet is coming Tuesday at 9", "Vet coming", "2026-12-22", "09:00"),
    ("I have the vet on the 22nd at 3pm", "Vet", "2026-12-22", "15:00"),
    ("the farrier is coming on the 5th", "Farrier coming", "2027-01-05", None),
    ("I have a meeting next Friday", "Meeting", "2026-12-25", None),
    ("my birthday is March 3", "Birthday", "2027-03-03", None),
])
def test_a_plan_said_with_its_day_is_read_as_its_event(said, title, day, time):
    found = plan_mentions.noticed(said, FRIDAY)
    assert (found["title"], found["date"], found["time"]) == (title, day, time)


@pytest.mark.parametrize("said", [
    "do I have a dentist appointment Thursday?", "I don't have to work Saturday", "I have to go to work tomorrow",
    "I have a lot to do tomorrow", "my mom is coming to visit next weekend", "I have jury duty next month",
    "my party is February 30", "I need to buy stamps", "the neighbor's dog is in our yard again",
])
def test_no_plan_is_read_from_a_question_a_negative_work_or_a_day_it_cannot_read(said):
    assert plan_mentions.noticed(said, FRIDAY) is None


def test_the_offer_comes_after_her_reply_and_add_it_puts_it_on_the_calendar(world):
    from core.assistant_turn import run_assistant_turn
    from core.conversation_manager import ConversationManager
    from core.llm_manager import ChatReply

    world.conversations = ConversationManager(world, data_dir=world.my_dir)
    world.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content="Good luck with it."))
    conversation = world.conversations.create_conversation()
    replies = run_assistant_turn(world, conversation, "I have a dentist appointment Thursday at 2").replies
    assert replies[0] == "Good luck with it."
    assert replies[-1].startswith("Want me to put “Dentist appointment” on your calendar for Thursday, ")
    assert replies[-1].endswith("at 2:00 PM? Say “add it”.")
    [done] = run_assistant_turn(world, conversation, "add it").replies
    assert done.startswith("Added Dentist appointment to the calendar.") and "undo that" in done
    [event] = world.calendar.all_events()
    assert (event.title, event.time) == ("Dentist appointment", "14:00")


def test_anything_but_add_it_lets_the_offer_go(world):
    conversation = SimpleNamespace(mode="normal", journal=False, off_record=False, private_turn=False,
                                   pending_track=None, pending_note=None, pending_offer=None, pending_plan=None)
    assert plan_mentions.offer_after(world, conversation, "I need to call the plumber tomorrow")
    assert plan_mentions.answer_offer(world, conversation, "yes") is None
    assert conversation.pending_plan is None and not world.calendar.all_events()


def test_nothing_is_offered_in_private_or_when_the_calendar_already_has_it(world):
    private = SimpleNamespace(mode="normal", journal=True, off_record=False, private_turn=False, pending_track=None,
                              pending_note=None, pending_offer=None, pending_plan=None)
    assert plan_mentions.offer_after(world, private, "I need to call the plumber tomorrow") is None
    found = plan_mentions.noticed("I need to call the plumber tomorrow")
    world.calendar.add_event(title="Plumber", date=found["date"])
    talk = SimpleNamespace(mode="normal", journal=False, off_record=False, private_turn=False, pending_track=None,
                           pending_note=None, pending_offer=None, pending_plan=None)
    assert plan_mentions.offer_after(world, talk, "I need to call the plumber tomorrow") is None
