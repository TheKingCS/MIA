"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_five.py — mixed day sweep 565, goats.

What it is: the fixes from putting a day of goat questions through whole turns. What it does: checks that CD&T
reaches core/animal_facts' new row, a doe in heat (widened), a lone goat and checking eyelids for worms the older
rows, and that CD&T for cattle never gets the goat and sheep answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_goat_questions_reach_their_rows():
    for said, start in (("how do I know my goat is in heat", "A doe in heat"),
                        ("do goats need a buddy", "Goats can't live alone"),
                        ("what is CDT for goats", "CD&T is the one vaccine"),
                        ("how do I check a goat's eyelids for worms", "Checking goats or sheep for worms")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_cdt_for_cattle_is_not_the_goat_answer():
    assert not (animal_facts.say(None, "what is cdt for cattle") or "").startswith("CD&T is the one vaccine")
