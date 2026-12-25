"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_five.py — mixed day sweep 425, Christmas leftovers.

What it is: the fixes from putting the day after Christmas through whole turns. What it does: checks that leftover ham
reaches core/kitchen_making's leftovers, that freezing mash (it got the recipe) and pie reach its new HOLIDAY_TABLE rows,
that turkey for a dog reaches a new core/animal_facts row (bones keep theirs), and that recycling the tree reaches
core/house_fixes, each of which went to the model. How: the route list and each module's answer.
"""

from core import animal_facts, assistant_turn, house_fixes, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_christmas_leftovers_reach_the_kitchen_rows():
    for said, start in (("how long is leftover ham good for", "Leftovers in the fridge"),
                        ("can I freeze mashed potatoes", "Freezing mashed potatoes"),
                        ("how long is pumpkin pie good for", "How long pie keeps")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_turkey_for_a_dog_is_not_its_bones():
    said = "can I feed leftover turkey to my dog"
    assert "animal_facts" in _routes(said)
    assert animal_facts.say(None, said).startswith("Turkey for a dog")
    assert animal_facts.say(None, "can dogs eat turkey bones").startswith("Cooked bones")


def test_recycling_the_tree_reaches_the_house_row():
    said = "how do I recycle my christmas tree"
    assert "house_fix" in _routes(said)
    assert house_fixes.house_fix(None, said).startswith("An old Christmas tree")
