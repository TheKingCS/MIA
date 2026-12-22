"""
tests/test_mixed_day_sweep_three_hundred_and_eleven.py — mixed day sweep 311, his job's shifts and pay.

What it is: the fix from putting everyday work sentences through whole turns (each went to the model, though the
Dungeon's tools keep shifts and pay). What it does: checks that "I worked 9 hours today" logs a shift, that "I work
tomorrow from 6 to 2" plans an 8-hour shift (its end the next time that clock shows), that "how much will I make this
week" reads the week's loot, and that with no work dungeon kept the words are left alone. How: _shift_said with
actions that record their calls, and on the work dungeon's test household with the real tools.
"""

from types import SimpleNamespace

from core import assistant_turn
from tests.test_crafting import do, shop  # noqa: F401  (the fixture)
from tests.test_work_dungeon import work  # noqa: F401  (the fixture)


def _context():
    """A stand-in context with a work dungeon and actions that record each call."""
    calls = []
    actions = SimpleNamespace(execute=lambda c, n, a: calls.append((n, a)) or f"{n} done.")
    return SimpleNamespace(dungeon=object(), assistant_actions=actions), calls


def test_each_way_of_saying_it_reaches_its_tool():
    context, calls = _context()
    for said in ("I worked 9 hours today", "worked 10 hours yesterday", "I pulled a 12 hour shift last night",
                 "I work tomorrow from 6 to 2", "I'm working Saturday 7:30 to 4", "how much will I make this week",
                 "how much overtime do I have"):
        assert assistant_turn._shift_said(context, said), said
    assert calls == [("log_shift", {"hours": 9.0, "day": "today"}), ("log_shift", {"hours": 10.0, "day": "yesterday"}),
                     ("log_shift", {"hours": 12.0, "day": "yesterday"}),
                     ("plan_shift", {"day": "tomorrow", "hours": 8.0}),
                     ("plan_shift", {"day": "saturday", "hours": 8.5}),
                     ("get_dungeon_loot", {}), ("get_dungeon_loot", {})]


def test_project_hours_and_no_dungeon_are_left_alone():
    context, calls = _context()
    assert assistant_turn._shift_said(context, "I worked 3 hours on the shed") is None
    assert assistant_turn._shift_said(SimpleNamespace(dungeon=None, assistant_actions=context.assistant_actions),
                                      "I worked 9 hours today") is None
    assert calls == []


def test_a_shift_logged_by_voice_counts_in_the_weeks_pay(work):  # noqa: F811
    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_dungeon_actions import register_dungeon_actions

    registry = AssistantActionRegistry()
    register_dungeon_actions(registry)
    work.assistant_actions = registry
    do(work, "dungeon.add", name="Quillworks", hourly=20)
    assert assistant_turn._shift_said(work, "I worked 9 hours today").startswith("Run cleared: +")
    assert "9 hours" in assistant_turn._shift_said(work, "how much will I make this week")
