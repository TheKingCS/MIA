"""
tests.test_hundred_fiftieth_sweep
===================================

The short things he says to the phone or the glasses (a sweep, 2026-12-03): "set a timer for 10 minutes", "set an
alarm for 6am", "wake me up at 5:30", "note that the well pump made a noise", "what notes do I have?", "what's the
temperature outside?" and "is it going to rain today?" went to the model, and "read my messages" was noted as a
thing he did. Now a timer is an alarm that far ahead (core/reminders_view.in_a_while), an alarm at a time add_alarm
(`_clock_of`: "at 2" with no am or pm is asked), a note add_note, his notes list_notes, the weather get_weather, and a
command to read his messages is never something he did (core/did_it). Its review's cases (the twenty-third) are here
too.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, did_it


def test_the_clock_he_says():
    """Am, pm and a morning hour with neither; "at 2" and a minute past 59 never."""
    assert assistant_turn._clock_of("6", "", "am") == "06:00"
    assert assistant_turn._clock_of("5", "30", "") == "05:30"
    assert assistant_turn._clock_of("7", "15", "p.m.") == "19:15"
    assert assistant_turn._clock_of("12", "", "am") == "00:00"
    assert assistant_turn._clock_of("2", "", "") == ""
    assert assistant_turn._clock_of("6", "75", "am") == ""


def test_each_short_thing():
    """A timer, an alarm, a note each through its tool; the weather and his notes to theirs."""
    ran = []
    context = E(assistant_actions=E(_actions={"add_alarm": 1, "add_note": 1},
                                    execute=lambda c, n, a: ran.append((n, a)) or "done"))
    assert assistant_turn._own_tool_reply(context, "set an alarm for 6am") == "done"
    assert ran[-1] == ("add_alarm", {"label": "Alarm", "time": "06:00"})
    assert assistant_turn._own_tool_reply(context, "wake me up at 5:30") == "done"
    assert ran[-1] == ("add_alarm", {"label": "Wake up", "time": "05:30"})
    assert assistant_turn._own_tool_reply(context, "note that the well pump made a noise") == "done"
    assert ran[-1] == ("add_note", {"title": "The well pump made a noise"})
    found = assistant_turn._TIMER.match("set a timer for 10 minutes")
    assert found and found.group("spec") == "10 minutes"
    assert assistant_turn._TIMER.match("start a 20 minute timer for the bread").group("what") == "bread"
    for said, name in (("what's the temperature outside?", "get_weather"), ("is it going to rain today?", "get_weather"),
                       ("what notes do I have?", "list_notes")):
        assert (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0] == name, said


def test_a_command_is_never_done():
    """"Read my messages", "check my email" are never things he did; "read a chapter today" still is."""
    for said in ("read my messages", "check my email", "show me my notes"):
        assert did_it.activities(said)[0] == [], said
    assert did_it.activities("read a chapter today")[0]


def test_the_twenty_third_reviews_cases():
    """A note is a statement only (never "down", a question, or a recipe for her to write); a timer with seconds is
    the model's; a command ending the message only; his usual spend never with a period said; a project never by a
    money word; saving by years, a year's start or the coming season (a fresh review of db5b817f, a2447636 and
    69da0c78)."""
    from datetime import date

    from core import buying_prices

    for said in ("note that down", "write down a recipe for sourdough bread", "jot down some ideas for her birthday",
                 "note that the vet called?"):
        assert not assistant_turn._NOTE_THAT.match(said), said
    assert assistant_turn._NOTE_THAT.match("jot down that the gate latch is loose").group("what") == "the gate latch is loose"
    ran = []
    context = E(assistant_actions=E(_actions={}, execute=lambda c, n, a: ran.append(a) or "done"))
    assistant_turn._own_tool_reply(context, "set a timer for 1 minute 30 seconds")
    assert ran == []
    assert did_it.activities("read the news and fed the chickens")[0] == ["read the news", "fed the chickens"]
    book = E(total_expenses_by_category=lambda start, end: {"Transportation": 100.0})
    assert assistant_turn._spent_on_reply(E(budget=book), "how much do I spend on gas this month?") is None
    projects = E(all_projects=lambda: [E(project_id="p1", name="Truck")])
    tasks = E(tasks_for_project=lambda pid: [E(title="Replace the brake pads", done=False, due_date="", created_at="")])
    assert assistant_turn._own_tool_reply(E(projects=projects, tasks=tasks, assistant_actions=E(_actions={})),
                                          "what's left on my truck loan?") != "Next on Truck: Replace the brake pads. " \
                                                                                "That's the last open step."
    two = buying_prices.save_monthly(E(), "how much do I need to save to buy a tractor in two years?", date(2026, 12, 3))
    assert "To have it in 2 years: about $625 to $1,042 a month." in two
    fall = buying_prices.save_monthly(E(), "how much should I save for a chainsaw by next fall?", date(2027, 3, 1))
    assert "by next fall (6 months)" in fall
