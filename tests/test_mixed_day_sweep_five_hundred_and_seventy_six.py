"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_six.py — mixed day sweep 576, health.

What it is: the fixes from putting a day of health and sleep questions through whole turns. What it does: checks that
six everyday questions reach core/body_sums' older rows (three widened: the caffeine limit, sore muscles after work
and stretching the lower back), that a headache without medicine reaches core/fix_rules' own row, and that a dog's nap never does. How: the route list,
body_rule and fix_rule.
"""

from core import assistant_turn, body_sums, fix_rules

_SIX = (
    ("is it bad to nap during the day", "A nap of 10 to 20 minutes"),
    ("how much caffeine is too much", "Cutting back on caffeine"),
    ("how do I get rid of a cold fast", "For a cold"),
    ("how do I stretch my lower back", "Stretches for a sore lower back"),
    ("what helps sore muscles after work", "Sore from work"),
    ("how do I stop eating late at night", "Night snacking"),
)


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_six_health_questions_reach_their_rows():
    for said, start in _SIX:
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith(start), said


def test_stopping_a_headache_without_medicine_reaches_fix_rules():
    said = "how do I stop a headache without medicine"
    assert "fix_rule" in _routes(said)
    assert fix_rules.fix_rule(None, said).startswith("A headache without medicine")


def test_a_dogs_nap_is_not_routed_to_the_body_rows():
    assert "body_rule" not in _routes("is it bad to let my dog nap")
