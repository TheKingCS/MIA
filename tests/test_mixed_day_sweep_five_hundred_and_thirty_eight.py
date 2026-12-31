"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_eight.py — mixed day sweep 538, cattle in winter.

What it is: the fix from putting a winter day of cattle questions through whole turns. What it does: checks that
"what minerals do cows need" (and goats and sheep) reaches core/animal_facts' older minerals rows, and that chickens,
which have no minerals row, aren't routed to an empty answer (horses, pigs, rabbits and waterfowl got theirs in sweeps 539 to 542). How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_minerals_questions_reach_their_rows():
    for said, start in (("what minerals do cows need", "Minerals for cattle"),
                        ("what minerals do goats need", "Minerals for goats"),
                        ("what minerals do sheep need", "Minerals for sheep")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_chickens_have_no_minerals_route():
    assert "animal_facts" not in _routes("what minerals do chickens need")
