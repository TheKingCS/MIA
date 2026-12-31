"""
tests/test_mixed_day_sweep_five_hundred_and_forty_five.py — mixed day sweep 545, a cat.

What it is: the fixes from putting a day of cat questions through whole turns. What it does: checks that a cat's age
in human years reaches core/animal_facts' new row (and "my cat years ago" doesn't), and how much a cat should eat,
barn cats, trimming nails, scratching the couch and spaying their older rows (widened). How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_cat_questions_reach_their_rows():
    for said, start in (("how much should my cat eat a day", "Feeding a cat"),
                        ("how do I keep barn cats healthy", "Barn cats"),
                        ("how often should I trim my cat's nails", "Trimming a cat's nails"),
                        ("how do I get my cat to stop scratching the couch", "Stopping a cat scratching furniture"),
                        ("how old is my cat in human years", "A cat's age in human years"),
                        ("should I get my cat spayed", "When to spay or neuter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_cat_got_years_ago_is_not_cat_years():
    assert not (animal_facts.say(None, "I got my cat years ago") or "").startswith("A cat's age in human years")
