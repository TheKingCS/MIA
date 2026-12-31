"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_two.py — mixed day sweep 552, chainsaws.

What it is: the fix from putting a day of chainsaw questions through whole turns. What it does: checks that a
chainsaw cutting crooked or pulling to one side reaches core/equipment_rules' dull-chain row, which now says why a
sharp chain cuts crooked (cutters filed uneven, worn bar rails), and that a mower's uneven cut keeps its own row. How:
the route list and equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_crooked_chainsaw_reaches_the_dull_chain_row():
    for said in ("my chainsaw cuts crooked", "the chainsaw pulls to the left"):
        assert "equipment_rule" in _routes(said), said
        answer = equipment_rules.equipment_rule(None, said)
        assert answer.startswith("A dull chainsaw chain"), said
        assert "bar's rails" in answer, said


def test_a_mower_cutting_crooked_is_not_the_chainsaw():
    assert not (equipment_rules.equipment_rule(None, "my mower cuts crooked") or "").startswith("A dull chainsaw")
