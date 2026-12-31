"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_five.py — mixed day sweep 555, winter in the house.

What it is: the fixes from putting a day of winter house questions through whole turns. What it does: checks that
keeping water lines from freezing reaches core/winter_house's keep_pipes (never the AC freezing up), the thermostat
while away core/house_fixes' winter thermostat row, and an AC's lines freezing its AC row. How: the route list,
house_fix and keep_pipes.
"""

from core import assistant_turn, house_fixes, winter_house


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_water_lines_are_pipes_not_the_ac():
    said = "how do I keep my water lines from freezing"
    assert "keep_pipes" in _routes(said)
    assert winter_house.keep_pipes(None, said).startswith("Keeping pipes from freezing")
    assert not (house_fixes.house_fix(None, said) or "").startswith("An AC freezing up")


def test_the_thermostat_while_away_and_an_ac_freezing_reach_house_fix():
    for said, start in (("what temperature should I keep the house when I'm gone", "A thermostat in winter"),
                        ("what should I set the thermostat to when I leave", "A thermostat in winter"),
                        ("my ac lines are freezing", "An AC freezing up")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
