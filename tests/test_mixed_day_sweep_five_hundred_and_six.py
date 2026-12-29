"""
tests/test_mixed_day_sweep_five_hundred_and_six.py — mixed day sweep 506, the generator.

What it is: the fixes from putting a day of generator questions through whole turns. What it does: checks that a
generator that keeps shutting off reaches core/fix_rules' no-start row (widened), no power out of it a new fix_rules
row, fuel stabilizer a new core/equipment_rules row, and running the fridge on it the generator_size tool; a solar
generator and stabilizing spalted wood stay out of these rows. How: the route list, fix_rule and equipment_rule.
"""

from core import assistant_turn, equipment_rules, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_generator_questions_reach_their_rows():
    for said, tool, answer, start in (
            ("the generator keeps shutting off", "fix_rule", fix_rules.fix_rule, "A generator that won't start"),
            ("the generator has no power output", "fix_rule", fix_rules.fix_rule, "A generator that runs but puts out no power"),
            ("should I add stabilizer to generator gas", "equipment_rule", equipment_rules.equipment_rule, "Fuel stabilizer")):
        assert tool in _routes(said), said
        assert answer(None, said).startswith(start), said
    assert "generator_size" in _routes("can I run the fridge on the generator")


def test_solar_generators_and_wood_stabilizing_are_not_these_rows():
    assert not (fix_rules.fix_rule(None, "the solar generator has no power") or "").startswith("A generator that runs")
    assert not (equipment_rules.equipment_rule(None, "how do I stabilize spalted wood") or "").startswith("Fuel stabilizer")
