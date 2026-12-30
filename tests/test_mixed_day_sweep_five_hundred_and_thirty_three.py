"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_three.py — mixed day sweep 533, bees in winter.

What it is: the fixes from putting a day of beekeeping questions through whole turns. What it does: checks that
wrapping a hive, opening it in winter and when to order bees reach core/animal_facts' older rows; "when should I
check for mites" isn't routed (chickens get mites too). How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_bee_questions_reach_their_rows():
    for said, start in (("how do I wrap a hive", "Wrapping a hive"),
                        ("should I open the hive in winter", "Opening a hive in winter"),
                        ("when do I order bees", "Ordering bees")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_checking_for_mites_is_not_routed_to_the_bees():
    assert "animal_facts" not in _routes("when should I check for mites")
