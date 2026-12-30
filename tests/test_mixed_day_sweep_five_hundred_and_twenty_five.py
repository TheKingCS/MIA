"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_five.py — mixed day sweep 525, the new year.

What it is: the fixes from putting a day of new year questions through whole turns. What it does: checks that a new
year's budget, decluttering the house, the old Christmas tree, setting goals and sticking to resolutions reach their
rows in core/money_rules, core/house_fixes and core/time_help (a new goal-setting row); a good resolution, a vision
board and reviewing the year stay the model's. How: the route list and each module's answer.
"""

from core import assistant_turn, house_fixes, money_rules, time_help


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_new_year_questions_reach_their_rows():
    assert "money_rule" in _routes("how do I start a new year's budget")
    assert money_rules.money_rule(None, "how do I start a new year's budget").startswith("A budget")
    for said, start in (("how do I declutter the house", "Starting to declutter"),
                        ("what do I do with the christmas tree after", "An old Christmas tree")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    for said, start in (("how do I set goals for the new year", "Setting goals for the year"),
                        ("how do I stick to my resolutions", "Start smaller than seems worth it")):
        assert "time_help" in _routes(said), said
        assert time_help.time_help(None, said).startswith(start), said


def test_open_new_year_questions_stay_the_models():
    for said in ("what is a good new year's resolution", "how do I make a vision board", "how do I review my year"):
        assert not {"money_rule", "house_fix", "time_help"} & set(_routes(said)), said
