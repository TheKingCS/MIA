"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_one.py — mixed day sweep 431, on the ice.

What it is: the fixes from putting ice fishing through whole turns. What it does: checks that gray ice, perch depth,
a tip-up, keeping the hole open, the best time, what to do if you fall through and keeping the catch reach
core/woods_rules' new DEEP_COLD rows, each of which went to the model, and that someone who has just fallen through
never gets the how-to row. How: the route list and woods_rules.woods_rule.
"""

from core import assistant_turn, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_on_the_ice_reaches_its_rows():
    for said, start in (("is gray ice safe", "Ice by its look"),
                        ("how deep should I fish for perch in winter", "How deep in winter"),
                        ("what is a tip up", "A tip-up"),
                        ("how do I keep my ice hole from freezing", "Keeping an ice hole open"),
                        ("what time of day is best for ice fishing", "Best time to ice fish"),
                        ("what to do if I fall through the ice", "If you go through the ice"),
                        ("how long can I keep fish on ice", "Keeping a catch")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_someone_who_fell_through_never_gets_the_how_to_row():
    for said in ("my son fell through the ice what do I do", "I just fell through the ice how do I get warm"):
        assert not (woods_rules.woods_rule(None, said) or "").startswith("If you go through the ice"), said
