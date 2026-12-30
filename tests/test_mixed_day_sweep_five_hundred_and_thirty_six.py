"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_six.py — mixed day sweep 536, goats and sheep in winter.

What it is: the fixes from putting a day of goat and sheep questions through whole turns. What it does: checks that
"when do goats go into heat" reaches core/animal_facts' older doe-in-heat row (widened) instead of the heat-lamp
row, a heated water bucket the warm-water row, and a goat not chewing her cud the off-feed row (widened); a heat
lamp keeps its own row. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_goat_questions_reach_their_rows():
    for said, start in (("when do goats go into heat", "A doe in heat"),
                        ("do goats need a heated water bucket", "Warm water in winter"),
                        ("the goat isn't chewing her cud", "A goat or sheep off its feed")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert animal_facts.say(None, "is my goat in heat").startswith("A doe in heat")


def test_a_heat_lamp_keeps_its_own_row():
    assert animal_facts.say(None, "do goats need a heat lamp").startswith("Grown goats and sheep don't need a heat lamp")
    assert not (animal_facts.say(None, "when do sheep go into heat") or "").startswith("Grown goats")
