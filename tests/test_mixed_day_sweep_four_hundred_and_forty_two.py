"""
tests/test_mixed_day_sweep_four_hundred_and_forty_two.py — mixed day sweep 442, pigs in winter.

What it is: the fixes from putting pigs in winter through whole turns. What it does: checks that butcher weight and
pig feed reach core/animal_facts' answers no route reached, and that feeding in winter, out in the snow and frozen
food (it got "which animal?") reach new HOG_DAY rows, each of which went to the model; frozen food for chickens stays
out of the pigs' answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_pigs_in_winter_reach_their_rows():
    for said, start in (("how much should I feed my pigs in winter", "Feeding pigs in winter"),
                        ("can pigs stay outside in the snow", "Pigs out in the snow"),
                        ("how much does a pig need to weigh to butcher", "Pigs, grown"),
                        ("can pigs eat frozen food", "Frozen food for pigs"),
                        ("what do I feed pigs besides feed", "Feeding pigs")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_frozen_food_for_chickens_is_not_the_pigs_answer():
    assert not (animal_facts.say(None, "can chickens eat frozen food") or "").startswith("Frozen food for pigs")
