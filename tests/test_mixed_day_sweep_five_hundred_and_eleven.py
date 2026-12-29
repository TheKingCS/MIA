"""
tests/test_mixed_day_sweep_five_hundred_and_eleven.py — mixed day sweep 511, tires.

What it is: the fixes from putting a day of tire questions through whole turns. What it does: checks that seating
a bead, tire slime, patching a sidewall and cracked tires reach core/equipment_rules' new rows, and an inner tube
and a wheelbarrow tire going flat its older rows; a weld's bead and slime for kids stay out. How: the route list and
equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_tire_questions_reach_their_rows():
    for said, start in (("how do I patch an inner tube", "Patching a tube"),
                        ("the wheelbarrow tire keeps going flat", "A wheelbarrow tire that won't hold air"),
                        ("how do I seat a tire bead", "Seating a tire bead"),
                        ("what is tire slime", "Tire sealant"),
                        ("can I patch a sidewall", "A sidewall can't be safely patched"),
                        ("the tires are cracking", "Cracked tires")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_a_weld_bead_and_play_slime_are_not_tire_rows():
    for said in ("how do I set the bead on a weld", "how do I make slime for kids"):
        assert not (equipment_rules.equipment_rule(None, said) or "").startswith(("Seating a tire", "Tire sealant")), said
