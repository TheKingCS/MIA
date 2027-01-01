"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_seven.py — mixed day sweep 597, wood finishing.

What it is: the fix from putting a day of wood-finishing questions through whole turns. What it does: checks that time
between coats, oil on a cutting board, oil- or water-based poly (said "oil and water based"), removing old varnish and a
sticky finish reach core/craft_rules' rows, and that darkening wood without stain gets its new row, all through the new
route; and that old varnish on floors stays off the furniture's removing row. How: the route list and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_finishing_question_gets_its_row():
    for said, start in (("how long should polyurethane dry between coats", "Time between coats"),
                        ("can I use olive oil on a cutting board", "A cutting board's finish"),
                        ("what's the difference between oil and water based poly", "Oil- or water-based polyurethane"),
                        ("how do I remove old varnish", "Removing an old finish"),
                        ("why is my finish sticky", "A tacky finish"),
                        ("how do I make wood darker without stain", "Darker wood without stain")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_old_varnish_on_floors_is_not_the_furniture_stripping_row():
    said = "how do I remove old varnish from my floors"
    assert "craft_rule" not in _routes(said)
    assert not (craft_rules.craft_rule(None, said) or "").startswith("Removing an old finish")
