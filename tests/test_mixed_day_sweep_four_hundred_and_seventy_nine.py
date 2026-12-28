"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_nine.py — mixed day sweep 479, cookware.

What it is: the fixes from putting a day of pots and pans through whole turns. What it does: checks that "can cast
iron go in the oven" no longer gets canning's "never" (core/canning_times skips "can X go in"; real oven, dishwasher
and microwave canning still get it), and that cast iron in the oven, a stained stainless pan, an enameled Dutch oven
and a cracked wooden spoon reach new core/house_fixes rows; a tub and a stainless fridge keep their own. How: the
route list, canning_times.method_no and house_fixes.house_fix.
"""

from core import assistant_turn, canning_times, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_thing_going_in_the_oven_is_not_canning():
    for said in ("can cast iron go in the oven", "can glass go in the microwave",
                 "can stainless steel be put in the dishwasher"):
        assert canning_times.method_no(said) is None, said
    for said in ("can I can green beans in the oven", "canning tomatoes in the oven", "oven canning",
                 "canning jars in the dishwasher", "can beans in the microwave"):
        assert canning_times.method_no(said).startswith("Never"), said


def test_cookware_reaches_its_rows():
    for said, start in (("can cast iron go in the oven", "Cast iron in the oven"),
                        ("how do I get stains out of my stainless pan", "A stained stainless pan"),
                        ("how do I clean an enameled dutch oven", "Cleaning an enameled Dutch oven"),
                        ("my wooden spoon cracked", "A cracked wooden spoon")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    assert house_fixes.house_fix(None, "how do I clean the enamel tub").startswith("Cleaning a bathtub")
    assert house_fixes.house_fix(None, "how do I clean the stainless fridge").startswith("Cleaning stainless steel")
