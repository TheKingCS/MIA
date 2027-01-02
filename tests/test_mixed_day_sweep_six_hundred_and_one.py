"""
tests/test_mixed_day_sweep_six_hundred_and_one.py — mixed day sweep 601, pests.

What it is: the fix from putting a day of pest questions through whole turns. What it does: checks that "what keeps
mosquitoes away?" reaches core/house_fixes' mosquito row (widened), that spiders and squirrels at the bird feeder get
its new rows and plants that repel bugs core/crop_growing's new row, all through new routes, and that a spider bite
keeps its first-aid answer. How: the route list, house_fixes.house_fix and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_pest_question_gets_its_row():
    for said, start in (("what keeps mosquitoes away", "Fewer mosquitoes in a yard"),
                        ("are spiders good to keep around", "Spiders: mostly good"),
                        ("how do I keep squirrels off the bird feeder", "Squirrels off a bird feeder")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "what plants repel bugs"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("Plants that repel bugs")


def test_a_spider_bite_is_not_the_spiders_row():
    assert not (house_fixes.house_fix(None, "I got bit by a spider") or "").startswith("Spiders: mostly good")
    assert "house_fix" not in _routes("I got bit by a spider")
