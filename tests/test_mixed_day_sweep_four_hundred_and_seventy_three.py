"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_three.py — mixed day sweep 473, fire making.

What it is: the fixes from putting a day of fire making through whole turns. What it does: checks that "what wood
burns longest" reaches core/firewood's hottest woods (no route reached it), and that putting out a campfire, fatwood
and a fire kept going all night outside reach new core/woods_rules rows (outside had got the wood stove's), while a
wood stove kept all night still gets the banking answer. How: the route list, firewood.say_species and
woods_rules.woods_rule.
"""

from core import assistant_turn, firewood, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_fire_making_reaches_its_rows():
    said = "what wood burns longest"
    assert "firewood_species" in _routes(said)
    assert firewood.say_species(None, said).startswith("The hottest firewood")
    for said, start in (("how do I put out a campfire", "Putting out a campfire"),
                        ("how do I make fatwood", "Fatwood is pine heartwood"),
                        ("how do I keep a fire going all night outside", "Keeping a fire going all night outdoors")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_a_wood_stove_all_night_still_gets_banking():
    for said in ("how do I bank a fire for the night", "keep the wood stove going all night"):
        assert woods_rules.woods_rule(None, said).startswith("Banking a wood stove"), said
