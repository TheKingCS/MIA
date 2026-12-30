"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_four.py — mixed day sweep 534, fishing.

What it is: the fixes from putting a day of fishing questions through whole turns. What it does: checks that the
best time of day to fish reaches core/fishing_times' best_time_to_fish (worked out in code, not the model), and
setting the hook and spooling a reel core/woods_rules' new rows; a hook on the wall stays out of the hook row. How:
the route list and woods_rule.
"""

from core import assistant_turn, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_fishing_questions_reach_their_tools():
    for said in ("what time of day is best for fishing", "when is the best time to fish"):
        assert _routes(said)[:1] == ["best_time_to_fish"], said
    for said, start in (("how do I set the hook", "Setting the hook"), ("how do I spool a reel", "Spooling a reel")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_a_hook_on_the_wall_is_not_the_fishing_row():
    assert not (woods_rules.woods_rule(None, "how do I set a hook in the wall") or "").startswith("Setting the hook")
