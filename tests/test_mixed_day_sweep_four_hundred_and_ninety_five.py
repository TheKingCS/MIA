"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_five.py — mixed day sweep 495, the chainsaw.

What it is: the fixes from putting a day of chainsaw questions through whole turns. What it does: checks that a saw
that bogs down and a chain that won't move get new core/equipment_rules rows, the air filter its older row, and
"what chaps do I need" core/woods_rules' chaps row (no route reached them); a tractor or an ATV bogging down and a
chain that comes off keep theirs. How: the route list, equipment_rules.equipment_rule and woods_rules.woods_rule.
"""

from core import assistant_turn, equipment_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_chainsaw_reaches_its_rows():
    for said, start in (("how do I clean the chainsaw air filter", "A small engine's air filter"),
                        ("the chainsaw bogs down", "A chainsaw bogging down"),
                        ("the chainsaw chain won't move", "A chainsaw chain that won't move")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said
    said = "what chaps do I need"
    assert "woods_rule" in _routes(said)
    assert woods_rules.woods_rule(None, said).startswith("Chainsaw chaps")


def test_other_machines_bogging_keep_their_rows():
    for said, start in (("the tractor is bogging down", "A tractor losing power"),
                        ("the atv bogs down", "An ATV bogging down"),
                        ("the chainsaw chain keeps coming off", "A chainsaw chain that comes off")):
        assert equipment_rules.equipment_rule(None, said).startswith(start), said
