"""
tests/test_mixed_day_sweep_four_hundred_and_six.py — mixed day sweep 406, clearing snow.

What it is: the fixes from putting a snow day through whole turns. What it does: checks that a clogged chute, throwing
weak and shear pins reach core/equipment_rules' snowblower row (widened), that plowing with a tractor and ice without
salt reach answers no route reached, and that storing a snowblower, salt on the driveway and snow sticking to the
shovel reach new rows, each of which went to the model; and that a PTO shear pin keeps the tractor's answer. How: the
route list, equipment_rules.equipment_rule and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, equipment_rules, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_snowblower_and_plow_reach_their_rows():
    for said, start in (("how do I clear a clogged snowblower chute", "A snowblower not throwing snow"),
                        ("my snowblower is throwing snow weak", "A snowblower not throwing snow"),
                        ("what are shear pins on a snowblower", "A snowblower not throwing snow"),
                        ("how do I store a snowblower for summer", "Storing a snowblower for summer"),
                        ("how do I plow snow with a tractor", "Snow with a tractor")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_salt_and_the_shovel_reach_their_rows():
    for said, start in (("should I use salt on the driveway", "Salt on the driveway"),
                        ("how do I keep snow from sticking to my shovel", "Snow sticking to the shovel"),
                        ("what can I use instead of salt on ice", "Melting ice without rock salt")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_a_pto_shear_pin_keeps_the_tractors_answer():
    assert equipment_rules.equipment_rule(None, "the pto shear pin broke").startswith("A PTO shear pin")
