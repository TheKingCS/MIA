"""A two-hundred-and-ninetieth mixed day (2026-12-21): the house and chores.

What it is: sweep 290 found "list my chores" and "what chores are left this week" going to the model (a chore said is
kept as a mission: "add clean the gutters to my chores"), and "did I take out the trash" answering "at 15:06".
What it does: checks those chore questions reach the missions list, "what chores do I have" stays her day, and the
time he did something is said on a 12-hour clock. How: the list_missions route and core/did_it._clock.
"""

from core import assistant_turn, did_it


def test_his_chores_are_his_missions():
    routes = [(n, p) for n, p, *_ in assistant_turn._OWN_TOOLS]
    missions = [p for n, p in routes if n == "list_missions"]
    for said in ("list my chores", "what chores are left this week", "show me my house chores",
                 "what housework is still left"):
        assert any(p.match(said) for p in missions), said
    assert not any(p.match("what chores do I have") for p in missions)


def test_the_time_is_on_a_twelve_hour_clock():
    assert did_it._clock("15:06") == "3:06 PM"
    assert did_it._clock("09:00") == "9 AM"
    assert did_it._clock("00:30") == "12:30 AM"
    assert did_it._clock("") == ""
