"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_one.py — mixed day sweep 461, the dairy.

What it is: the fix from putting a day in the dairy through whole turns. What it does: checks that "should I
pasteurize my milk" reaches core/animal_facts' pasteurizing answer (no route reached it), and that ultra-pasteurized
milk in a cheese question isn't taken by the new route. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_pasteurizing_reaches_its_answer():
    said = "should I pasteurize my milk"
    assert "animal_facts" in _routes(said)
    assert animal_facts.say(None, said).startswith("Pasteurizing milk at home")


def test_ultra_pasteurized_milk_in_cheese_is_not_the_pasteurizing_route():
    assert "animal_facts" not in _routes("can I make mozzarella with ultra-pasteurized milk")
