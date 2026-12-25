"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_seven.py — mixed day sweep 397, lambing season.

What it is: the fixes from putting the sheep's lambing season through whole turns. What it does: checks that what's
needed for lambing reaches core/animal_facts' lambing prep (an answer no route reached), that tube-feeding a lamb reaches
its new LAMBING row, and that "should I shear before lambing" is reshaped to the shearing answer, each of which went to
the model. How: the route list, reshaped and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(assistant_turn.reshaped(said))]


def test_lambing_season_reaches_its_rows():
    for said, start in (("what do I need for lambing", "Getting ready for lambing"),
                        ("how do I tube feed a lamb", "Tube-feeding a lamb")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_shearing_before_lambing_gets_the_shearing_answer():
    said = assistant_turn.reshaped("should I shear before lambing")
    assert said == "when should I shear my sheep"
    assert "animal_facts" in _routes("should I shear before lambing")
    assert animal_facts.say(None, said).startswith("Shearing sheep")
