"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_one.py — mixed day sweep 561, the coop.

What it is: the fixes from putting a day of chicken coop questions through whole turns. What it does: checks that a
coop's bedding, deep litter, hardware cloth for a run and whether to heat the coop reach core/animal_facts' older
rows (the no-heat row widened). How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_coop_questions_reach_their_rows():
    for said, start in (("what bedding is best for a chicken coop", "Bedding for chickens"),
                        ("how do I do deep litter", "Two ways, both fine"),
                        ("what size hardware cloth for a chicken run", "Hardware cloth"),
                        ("should I heat my chicken coop", "Chickens don't need heat in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
