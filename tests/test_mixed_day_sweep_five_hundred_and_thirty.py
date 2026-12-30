"""
tests/test_mixed_day_sweep_five_hundred_and_thirty.py — mixed day sweep 530, the chainsaw and firewood.

What it is: the fixes from putting a day of chainsaw and firewood questions through whole turns. What it does: checks
that "what oil goes in the chainsaw" reaches core/equipment_rules' bar oil row (which points to the gas mix too) and a
saw pinched in the cut core/craft_rules' older pinched log row; a pinched nerve and the gas mix stay out. How: the route list
equipment_rule and craft_rule.
"""

from core import assistant_turn, craft_rules, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_chainsaw_questions_reach_their_rows():
    assert "equipment_rule" in _routes("what oil goes in the chainsaw")
    assert equipment_rules.equipment_rule(None, "what oil goes in the chainsaw").startswith("Bar and chain oil")
    assert "craft_rule" in _routes("the saw is pinched in the cut")
    assert craft_rules.craft_rule(None, "the saw is pinched in the cut").startswith("A pinched log or stuck bar")
    assert "two-stroke mix" in equipment_rules.equipment_rule(None, "what oil goes in the chainsaw")


def test_a_pinched_nerve_and_the_gas_mix_are_not_these_rows():
    for said in ("I pinched a nerve", "what oil goes in the chainsaw gas"):
        assert not (equipment_rules.equipment_rule(None, said) or "").startswith(("Bar and chain", "A chainsaw stuck")), said
