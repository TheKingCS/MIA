"""
tests/test_mixed_day_sweep_four_hundred_and_forty_nine.py — mixed day sweep 449, sheep in winter.

What it is: the fixes from putting a winter with sheep through whole turns. What it does: checks that a good mineral
for sheep reaches core/animal_facts' sheep minerals (no route reached it) and keeping the lambs warm the newborn row
(it got "which animal?"; sweep 439's row, widened), while a bare "keep the kids warm" stays off it. How: the route list
and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sheep_in_winter_reach_their_rows():
    for said, start in (("what's a good mineral for sheep", "Minerals for sheep"),
                        ("how do I keep the lambs warm", "Keeping newborn kids or lambs warm")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_keeping_the_kids_warm_is_not_the_lambs_answer():
    assert not (animal_facts.say(None, "how do I keep the kids warm") or "").startswith("Keeping newborn kids or lambs")
