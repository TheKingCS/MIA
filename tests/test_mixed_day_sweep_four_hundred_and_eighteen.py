"""
tests/test_mixed_day_sweep_four_hundred_and_eighteen.py — mixed day sweep 418, goats in winter.

What it is: the fixes from putting a goat herd's winter through whole turns. What it does: checks that a goat's
pregnancy signs and minerals reach core/animal_facts' answers no route reached, and that when goats kid, blanketing
and a Christmas tree reach its new GOATS_COLD rows, each of which went to the model (the tree got "which animal?"); a
dull coat and an ornament eaten stay out of those rows. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_goats_in_winter_reach_their_rows():
    for said, start in (("when do goats kid", "When goats kid"),
                        ("how do I know my goat is pregnant", "Telling if she's pregnant"),
                        ("should I blanket my goats", "Blanketing goats"),
                        ("can goats eat christmas trees", "A Christmas tree for goats"),
                        ("what minerals do goats need", "Minerals for goats")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_rough_coat_and_an_eaten_ornament_are_not_those_rows():
    assert not (animal_facts.say(None, "my goat's coat is rough") or "").startswith("Blanketing goats")
    assert not (animal_facts.say(None, "my goat ate a christmas tree ornament") or "").startswith("A Christmas tree for goats")
