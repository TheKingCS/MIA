"""
tests/test_mixed_day_sweep_five_hundred_and_fourteen.py — mixed day sweep 514, baking.

What it is: the fixes from putting a day of baking questions through whole turns. What it does: checks that keeping a
sourdough starter alive reaches core/kitchen_making's starter row (widened), fluffy biscuits its flat-biscuit row
(widened), and how long yeast keeps and proofing it a new yeast row; a yeast infection, nutritional yeast and a car's
starter stay out. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_baking_questions_reach_their_rows():
    for said, start in (("how do I keep a sourdough starter alive", "Feeding a sourdough starter"),
                        ("how long does yeast last", "Yeast keeps"),
                        ("how do I proof yeast", "Yeast keeps"),
                        ("how do I make biscuits fluffy", "Flat biscuits")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_infections_nutritional_yeast_and_car_starters_are_not_these_rows():
    for said in ("how do I check the yeast infection", "is nutritional yeast still good",
                 "how do I keep the car starter alive"):
        assert not (kitchen_making.making_food(None, said) or "").startswith(("Yeast keeps", "Feeding a sourdough")), said
