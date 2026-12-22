"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_five.py — mixed day sweep 325, birthdays and people.

What it is: the fixes from putting everyday sentences about people through whole turns. What it does: checks that
"remind me to call Quillsy on her birthday" puts "Call Quillsy" on her next birthday through add_calendar_event, that
a birthday not kept says how to give it, and that "when did I last talk to Quillmo" with no Quillmo in his People says
so (it had gone on to "that isn't one of your upkeep tasks"), while "when did I last call the vet" is left alone.
How: people_said.answer with stand-in People and actions.
"""

from datetime import date
from types import SimpleNamespace

from core import people_said


def _context(birthday="2000-03-03"):
    """His People with one person, Quillsy, and actions that keep what's run."""
    ran = []
    person = SimpleNamespace(person_id="q1", name="Quillsy", birthday=birthday, last_contact="")
    context = SimpleNamespace(
        relationships=SimpleNamespace(all_people=lambda: [person]),
        assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "done"))
    return context, ran


def test_a_reminder_on_her_birthday_is_on_that_day():
    context, ran = _context()
    assert people_said.answer(context, "remind me to call Quillsy on her birthday", today=date(2026, 12, 22)) == "done"
    assert ran == [("add_calendar_event", {"title": "Call Quillsy", "date": "2027-03-03"})]
    context, ran = _context(birthday="")
    said = people_said.answer(context, "remind me to call Quillsy on her birthday", today=date(2026, 12, 22))
    assert said.startswith("I don't have Quillsy's birthday") and ran == []


def test_someone_not_in_his_people_is_said_so():
    context, _ran = _context()
    assert people_said.answer(context, "when did I last talk to Quillmo").startswith("Quillmo isn't in your People")
    assert people_said.answer(context, "when did I last call the vet") is None
