"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_three.py — mixed day sweep 423, chickens in winter.

What it is: the fixes from putting chickens in winter through whole turns. What it does: checks that "stopped laying
in winter" reaches why_hens_not_laying (its route had kept out every "laying in ..."), that chickens in the snow and
a dry coop reach core/animal_facts' older snow and damp-coop rows (widened), and that frozen eggs reach its egg-freezing answer, each of
which went to the model; laying in the nest box stays out of the laying route. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_stopped_laying_in_winter_is_why_they_stopped():
    assert "why_hens_not_laying" in _routes("my chickens stopped laying in winter")
    assert "why_hens_not_laying" not in _routes("my hens stopped laying in the nest box")


def test_chickens_in_winter_reach_their_rows():
    for said, start in (("can chickens go out in the snow", "Many hens won't walk on snow"),
                        ("how do I keep the coop dry", "A damp coop sickens chickens"),
                        ("why are my eggs frozen", "Keeping eggs from freezing")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
