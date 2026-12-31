"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_seven.py — mixed day sweep 537, sheep breeding and lambing.

What it is: the fixes from putting a season of sheep breeding and lambing questions through whole turns. What it
does: checks that a ewe's heat reaches core/animal_facts' new row, how many ewes a ram covers the older ewes-to-a-ram
row (widened), and putting the ram in, a ewe close to lambing, a lambing kit and jug, a bottle lamb's milk and a cold lamb their older rows; a goat in
heat keeps the doe row. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sheep_breeding_questions_reach_their_rows():
    for said, start in (("when do sheep go into heat", "Ewes in heat"),
                        ("how many ewes can one ram cover", "Ewes to a ram"),
                        ("when should I put the ram in", "When to put the ram in"),
                        ("how do I know a ewe is about to lamb", "Signs a ewe is close to lambing"),
                        ("what do I need in a lambing kit", "Getting ready for lambing"),
                        ("what is a jug for lambing", "Getting ready for lambing"),
                        ("how much milk does a bottle lamb need", "Feeding a bottle lamb"),
                        ("how do I tell if a lamb is cold", "A weak lamb or kid")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_goat_in_heat_keeps_the_doe_row():
    assert animal_facts.say(None, "when do goats go into heat").startswith("A doe in heat")
