"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_seven.py — mixed day sweep 377, a sick day at home.

What it is: the fixes from putting a sick day through whole turns. What it does: checks that bringing a fever down,
work with the flu, medicine for a stuffy nose, food when sick, throwing up and when to see a doctor for a cough reach
new core/body_sums rows, that a cough keeping him awake gets the cough at night (it got sleeping better's answer), and
that a stuffy nose said alone keeps sleeping with one. How: the route list and body_sums.body_rule.
"""

from core import assistant_turn, body_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_sick_day_reaches_its_rows():
    for said, start in (("how do I break a fever", "Bringing a fever down"),
                        ("should I go to work with the flu", "Stay home with the flu"),
                        ("what can I take for a stuffy nose", "A stuffy nose: saline"),
                        ("what should I eat when I'm sick", "Eating when you're sick"),
                        ("I threw up", "After throwing up"),
                        ("I can't sleep because I'm coughing", "A cough at night"),
                        ("when should I see a doctor for a cough", "A cough and the doctor")):
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith(start), said


def test_a_stuffy_nose_said_alone_keeps_its_sleep_answer():
    assert body_sums.body_rule("I have a stuffy nose").startswith("Sleeping with a stuffy nose")
