"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_six.py — mixed day sweep 496, the bike.

What it is: the fixes from putting a day of bike questions through whole turns. What it does: checks that squealing
brakes, tire pressure, skipping gears, oiling the chain and a wobbly wheel reach core/equipment_rules' older rows
and the seat (widened; no route reached them), and a bike chain's tension, a rusty chain and a loose kickstand new rows;
a chainsaw chain's tension and a chain that falls off keep theirs. How: the route list and
equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_bike_reaches_its_rows():
    for said, start in (("how tight should a bike chain be", "A bike chain's tension"),
                        ("the bike brakes squeal", "Squeaky bike brakes"),
                        ("how much air in bike tires", "Bike tire pressure"),
                        ("the bike gears are skipping", "Adjusting a rear derailleur"),
                        ("how do I oil a bike chain", "Oil a bike chain"),
                        ("the bike seat is too low", "Seat height"),
                        ("the bike wheel wobbles", "Truing a wheel"),
                        ("my bike chain is rusty", "A rusty bike chain"),
                        ("the kickstand is loose", "A loose kickstand")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_a_chainsaw_chain_and_a_falling_chain_keep_their_rows():
    assert equipment_rules.equipment_rule(None, "how tight should the chainsaw chain be").startswith("A chainsaw chain's tension")
    assert equipment_rules.equipment_rule(None, "the bike chain keeps falling off").startswith("A chain that falls off")
