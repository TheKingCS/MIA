"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_six.py — mixed day sweep 596, carpentry.

What it is: the fix from putting a day of carpentry questions through whole turns. What it does: checks that deck
screw length, nails or screws for framing and what a 2x4 holds get core/craft_rules' new rows, and that squaring a
frame, outdoor wood, a shelf, wood glue and nail holes reach its older rows, all through the new route; and that nails
or screws for something that isn't framing stay off the framing row. How: the route list and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_carpentry_question_gets_its_row():
    for said, start in (("how long should deck screws be", "Deck screws"),
                        ("what's the difference between a nail and a screw for framing", "Nails or screws for framing"),
                        ("how much weight can a 2x4 hold", "What a 2x4 holds"),
                        ("how do I square a frame", "Squaring a cabinet"),
                        ("what wood is best for outdoor projects", "Woods for outdoor furniture"),
                        ("how do I build a shelf", "A simple wall shelf"),
                        ("what glue is best for wood", "Glue for woodworking"),
                        ("how do I fill nail holes", "Filling nail holes")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_nails_or_screws_for_a_birdhouse_is_not_the_framing_row():
    assert craft_rules.craft_rule(None, "nails or screws for a birdhouse") is None
