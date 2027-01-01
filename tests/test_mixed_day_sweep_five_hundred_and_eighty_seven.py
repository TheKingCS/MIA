"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_seven.py — mixed day sweep 587, first aid.

What it is: the fix from putting a day of first aid questions through whole turns. What it does: checks that a
daytime cough gets core/body_sums' new row (at night keeps its own), that a jellyfish sting gets core/fix_rules' new
row and never the bee sting's (whose "treat a sting" had taken it), and that a sunburn reaches its older row, all
through new routes; a dog's cough stays off the person's row. How: the route list, body_rule and fix_rule.
"""

from core import assistant_turn, body_sums, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_daytime_cough_gets_its_row_and_at_night_keeps_its_own():
    for said in ("what helps with a cough", "what can I take for a cough"):
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith("A cough: honey"), said
    assert body_sums.body_rule("what helps a cough at night").startswith("A cough at night")
    assert not (body_sums.body_rule("what helps my dog's cough") or "").startswith("A cough: honey")


def test_a_jellyfish_sting_never_gets_the_bee_sting_answer():
    said = "how do I treat a jellyfish sting"
    assert "fix_rule" in _routes(said)
    assert fix_rules.fix_rule(None, said).startswith("A jellyfish sting")
    assert fix_rules.fix_rule(None, "how do I treat a bee sting").startswith("A bee or wasp sting")


def test_a_sunburn_reaches_its_older_row():
    for said in ("what do I do for a sunburn", "how do I treat a sunburn"):
        assert "fix_rule" in _routes(said), said
        assert fix_rules.fix_rule(None, said).startswith("Sunburn:"), said
