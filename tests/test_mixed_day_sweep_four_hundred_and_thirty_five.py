"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_five.py — mixed day sweep 435, the chainsaw and firewood.

What it is: the fixes from putting a day of cutting firewood through whole turns. What it does: checks that bar oil
and storing a saw reach core/equipment_rules' answers and bucking core/woods_rules' (answers no route reached), and
that chaps, firewood length and cutting below zero reach new DEEP_COLD rows, each of which went to the model; glue or
stain in the cold stays out of the cutting answer. How: the route list and each module's function.
"""

from core import assistant_turn, equipment_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_chainsaw_reaches_equipment_answers():
    for said, start in (("what bar oil should I use in winter", "Bar and chain oil"),
                        ("how do I store my chainsaw for summer", "Storing a chainsaw")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_firewood_reaches_the_woods_rows():
    for said, start in (("what chaps should I wear for the chainsaw", "Chainsaw chaps"),
                        ("how do I buck a log without pinching the bar", "Bucking a log"),
                        ("how long should firewood be cut", "Firewood length"),
                        ("can I cut wood when it's below zero", "Cutting below zero")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_glue_or_stain_in_the_cold_is_not_cutting_wood():
    for said in ("can I use wood glue when it's freezing", "can I use wood stain in freezing weather"):
        assert not (woods_rules.woods_rule(None, said) or "").startswith("Cutting below zero"), said
