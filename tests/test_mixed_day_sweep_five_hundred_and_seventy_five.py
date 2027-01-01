"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_five.py — mixed day sweep 575, bikes.

What it is: the fixes from putting a day of bicycle questions through whole turns. What it does: checks that a bike
chain's "how often should I replace" never gets core/maintenance_said's chainsaw chain answer, and reaches
core/equipment_rules' chain wear row (widened); that bike tire pressure and seat height reach their older rows; and
that a chainsaw chain still gets its own answer. How: the route list, equipment_rule and maintenance_said.typical.
"""

from core import assistant_turn, equipment_rules, maintenance_said


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_bike_questions_reach_their_rows():
    for said, start in (("how much air should my bike tires have", "Bike tire pressure"),
                        ("how high should my bike seat be", "Seat height"),
                        ("how often should I replace a bike chain", "Checking chain wear")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_a_bike_chain_never_gets_the_chainsaw_answer_but_a_chainsaw_still_does():
    bike = maintenance_said.typical("how often should I replace a bike chain") or ""
    assert "chainsaw" not in bike.lower()
    saw = maintenance_said.typical("how often should I replace a chainsaw chain") or ""
    assert saw.startswith("A chainsaw chain is replaced")
