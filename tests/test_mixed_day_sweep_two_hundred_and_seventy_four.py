"""Mixed day sweep two hundred and seventy-four (2026-12-21), the house: "remind me to take the trash out every
Tuesday night" and "what chores do I have this week?" / "what's my cleaning schedule?" went to the model. Now the
weekly reminder is set at that part of the day's usual time (an hour said with it is that part's: "night at 9" is 9
pm), and the week's chores are his routines' progress.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_four.py
"""
from core import assistant_turn


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_a_weekly_reminder_with_a_part_of_the_day_is_read():
    for said, part in (("remind me to take the trash out every tuesday night", "night"),
                       ("remind me to water the plants every sunday morning", "morning"),
                       ("remind me to take the trash out every tuesday night at 9", "night")):
        found = assistant_turn._REMIND_EVERY.match(said)
        assert found and found.group("part0") == part, said
    assert assistant_turn._REMIND_EVERY.match("remind me to call mom every sunday").group("part0") is None


def test_the_week_s_chores_are_his_routines():
    for said in ("what chores do I have this week", "what's my cleaning schedule?", "what are my chores this week"):
        assert "list_household_routines" in _routes(said), said
    assert "list_household_routines" not in _routes("what's a good cleaning schedule")
