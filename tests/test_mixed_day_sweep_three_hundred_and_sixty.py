"""
tests/test_mixed_day_sweep_three_hundred_and_sixty.py — mixed day sweep 360, the generator and a winter storm.

What it is: the fixes from putting a winter storm through whole turns. What it does: checks that heating with "the"
gas stove or the oven reaches core/fix_rules' carbon monoxide warning (only "a gas stove" did; the rest went to the
model), and that what a generator can power reaches generator_size. How: fix_rule and the route list.
"""

from core import assistant_turn, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_heat_from_the_stove_gets_the_warning():
    for said in ("is it safe to use the gas stove for heat", "can I heat the house with the oven"):
        assert "fix_rule" in _routes(said), said
        assert fix_rules.fix_rule(None, said).startswith("No: never heat a house with a gas stove or oven"), said


def test_what_a_generator_runs_is_its_size():
    for said in ("what can my generator power", "what will the generator run"):
        assert "generator_size" in _routes(said), said
