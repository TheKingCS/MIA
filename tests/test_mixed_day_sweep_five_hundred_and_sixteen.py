"""
tests/test_mixed_day_sweep_five_hundred_and_sixteen.py — mixed day sweep 516, compost.

What it is: the fixes from putting a day of compost questions through whole turns. What it does: checks that what can
be composted and worms in the compost reach core/crop_growing's new rows, and chicken manure on the garden its older
manure row; a dog with worms, worms in garden soil and the best composting worm stay out of the new worms row. How:
the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_compost_questions_reach_their_rows():
    for said, start in (("what can I compost", "What goes in compost"),
                        ("are there worms in my compost", "Worms in the compost are a good sign"),
                        ("can I put chicken manure on the garden", "Spreading manure on the garden")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_other_worms_are_not_the_compost_worms_row():
    for said in ("the dog has worms", "there are worms in the garden soil", "what kind of worms are best for compost"):
        assert not (crop_growing.grow_rule(None, said) or "").startswith("Worms in the compost"), said
