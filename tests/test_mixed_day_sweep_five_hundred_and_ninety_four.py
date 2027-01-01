"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_four.py — mixed day sweep 594, plumbing (all code) then a sick day.

What it is: the fix from putting a day of sick-day questions through whole turns. What it does: checks that a stuffy
nose asked about gets core/body_sums' cold row (sleeping with one keeps its own row), that a cold or the flu and
antibiotics for a sinus infection get new rows, that "what helps an upset stomach" reaches the stomach row, all through
the new route, and that a dog's upset stomach stays off it. How: the route list and body_sums.body_rule.
"""

from core import assistant_turn, body_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_sick_day_question_gets_its_row():
    for said, start in (("what's good for a stuffy nose", "A cold: rest"),
                        ("is it a cold or the flu", "A cold or the flu"),
                        ("do I need antibiotics for a sinus infection", "Antibiotics for a sinus infection: usually not"),
                        ("what helps an upset stomach", "An upset stomach")):
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith(start), said
    assert body_sums.body_rule("how do I sleep with a stuffy nose").startswith("Sleeping with a stuffy nose")


def test_a_dogs_upset_stomach_is_not_the_persons():
    assert "body_rule" not in _routes("what helps my dog's upset stomach")
    assert body_sums.body_rule("what helps my dog's upset stomach") is None
