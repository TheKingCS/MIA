"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_four.py — mixed day sweep 484, electrical.

What it is: the fixes from putting a day of household electrical through whole turns. What it does: checks that a
space heater on an extension cord gets core/house_fixes' never (core/offgrid_rules' tool-cord row took it), a dead
outlet its older row, how much on one outlet, half the house out and a buzzing dimmer new rows, and a wire gauge the
breaker it takes (core/shop_sums asked which circuit); a saw's extension cord and installing a dimmer keep their
rows. How: the route list, house_fixes.house_fix, offgrid_rules.offgrid_rule and shop_sums.wire_for_amps.
"""

from core import assistant_turn, house_fixes, offgrid_rules, shop_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_electrical_reaches_its_rows():
    for said, start in (("can I use an extension cord for a space heater", "A space heater never goes"),
                        ("an outlet stopped working", "An outlet with no power"),
                        ("how many things can I plug into one outlet", "How much on one outlet"),
                        ("the power is out in half the house", "Half the house without power"),
                        ("the dimmer buzzes", "A buzzing dimmer")):
        assert _routes(said)[0] == "house_fix", said
        assert house_fixes.house_fix(None, said).startswith(start), said
    assert offgrid_rules.offgrid_rule(None, "can I use an extension cord for a space heater") is None
    assert shop_sums.wire_for_amps(None, "what size breaker do I need for a 12 gauge wire").startswith(
        "12 gauge copper wire takes a 20 A breaker")


def test_the_near_misses_keep_their_rows():
    assert offgrid_rules.offgrid_rule(None, "what extension cord for a table saw").startswith("An extension cord for a tool")
    assert house_fixes.house_fix(None, "how do I install a dimmer switch").startswith("Installing a dimmer")
    assert shop_sums.wire_for_amps(None, "what size wire").startswith("Which circuit, in amps")
