"""
tests/test_mixed_day_sweep_five_hundred_and_nine.py — mixed day sweep 509, the house in winter.

What it is: the fixes from putting a day of winter house questions through whole turns. What it does: checks that
dry air and a smelly humidifier reach core/house_fixes' new rows, the cold upstairs and closing vents its older rows,
and keeping warm without the furnace core/fix_rules' keeping-warm row (widened); dry skin, dry firewood, an
incubator's humidity and dry bread stay out of the dry-air row. How: the route list, house_fix and fix_rule.
"""

from core import assistant_turn, fix_rules, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_house_questions_reach_their_rows():
    for said, start in (("the house is too dry", "Dry winter air"),
                        ("how do I add humidity in winter", "Dry winter air"),
                        ("the humidifier smells", "Cleaning a humidifier"),
                        ("the house is cold upstairs", "A house that won't warm up"),
                        ("should I close vents in empty rooms", "Closing vents in unused rooms")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "how do I keep the house warm without the furnace"
    assert "fix_rule" in _routes(said)
    assert fix_rules.fix_rule(None, said).startswith("Keeping warm without power")


def test_dry_skin_wood_bread_and_an_incubator_are_not_the_dry_air_row():
    for said in ("my skin is too dry", "the firewood is too dry", "the bread is too dry",
                 "how do I add humidity to the incubator"):
        assert not (house_fixes.house_fix(None, said) or "").startswith("Dry winter air"), said
