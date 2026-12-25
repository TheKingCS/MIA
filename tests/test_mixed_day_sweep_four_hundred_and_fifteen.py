"""
tests/test_mixed_day_sweep_four_hundred_and_fifteen.py — mixed day sweep 415, the greenhouse in winter.

What it is: the fixes from putting a greenhouse's winter through whole turns. What it does: checks that watering in
winter, a cold frame, condensation and snow on the roof reach core/crop_growing's answers no route reached (the last
two widened), and that venting in winter and a propane heater reach its new COVER rows, each of which went to the
model; snow peas stay out of the snow's row. How: the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_greenhouse_in_winter_reaches_its_rows():
    for said, start in (("condensation in the greenhouse", "Preventing mold in a greenhouse"),
                        ("should I vent the greenhouse in winter", "Venting a greenhouse in winter"),
                        ("can I use a propane heater in the greenhouse", "A propane or kerosene heater"),
                        ("snow on the greenhouse roof", "Keeping snow off a hoop house"),
                        ("do I need to water in the greenhouse in winter", "Watering a greenhouse"),
                        ("what is a cold frame", "A cold frame:")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_snow_peas_are_not_snow_on_the_roof():
    assert not (crop_growing.grow_rule(None, "can I grow snow peas in the greenhouse") or "").startswith("Keeping snow off")
