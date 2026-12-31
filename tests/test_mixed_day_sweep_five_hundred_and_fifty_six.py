"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_six.py — mixed day sweep 556, rainwater.

What it is: the fixes from putting a day of rainwater questions through whole turns. What it does: checks that
rainwater on the garden reaches core/crop_growing's new row (never core/offgrid_rules: the eightieth sweep), whether
collecting it is legal and gutter size core/offgrid_rules' new rows, a
first-flush diverter, a freezing barrel and linking two barrels its older rows, a roof's gallons rain_catchment, and
that the rows leave the lawn, burning trash and the garden's rain alone. How: the route list and offgrid_rule.
"""

from core import assistant_turn, crop_growing, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_rainwater_questions_reach_their_rows():
    said = "can I water my garden with rain water"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("Rainwater on the garden")
    for said, start in (("is it legal to collect rain water", "Collecting rainwater: in the US"),
                        ("what size gutter do I need", "Gutter size"),
                        ("how do I make a first flush diverter", "A first-flush diverter"),
                        ("can rain barrels freeze", "Winterizing a rain barrel"),
                        ("how do I connect two rain barrels", "Connecting rain barrels")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
    assert "rain_catchment" in _routes("how many gallons can I collect from my roof")


def test_the_new_rows_leave_other_questions_alone():
    for said in ("is it legal to burn trash", "how much rain does my garden need", "how often should I water the lawn"):
        answer = offgrid_rules.offgrid_rule(None, said) or ""
        assert not answer.startswith(("Rainwater on the garden", "Collecting rainwater", "Gutter size")), said
