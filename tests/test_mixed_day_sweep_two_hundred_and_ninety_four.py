"""A two-hundred-and-ninety-fourth mixed day (2026-12-21): exercise.

What it is: sweep 294 found "how close am I to my running goal" answered "You don't have a savings goal yet" (the
savings route took any "... goal"), and "I went for a 30 minute bike ride" and "what workouts did I do this week" going
to the model.
What it does: checks a fitness or habit goal is never taken for a savings goal (a savings one still is), a timed
outing said with "went for" is logged as "log a 30 minute bike ride" is, and the week's workouts reach the summary.
How: the routes' patterns and `_WENT_FOR`.
"""

from core import assistant_turn


def _routes(name):
    """Every pattern of that route."""
    return [p for n, p, *_ in assistant_turn._OWN_TOOLS if n == name]


def test_a_fitness_goal_is_never_a_savings_goal():
    savings = _routes("get_savings_goals")
    for said in ("how close am I to my running goal", "how's my weight loss goal going", "how far am I from my steps goal"):
        assert not any(p.match(said) for p in savings), said
    assert any(p.match("how close am I to the tractor goal") for p in savings)


def test_a_timed_outing_is_a_workout():
    for said, log in (("I went for a 30 minute bike ride", "log a 30 minute bike ride"),
                      ("went for a 45 minute walk yesterday", "log a 45 minute walk yesterday"),
                      ("I took a 2 hour hike", "log a 2 hour hike")):
        rewritten = assistant_turn._WENT_FOR.sub(r"log a \g<n> \g<unit> \g<what>\g<day>", said)
        assert rewritten == log and assistant_turn._LOG_ACTIVITY.match(rewritten), said
    assert assistant_turn._WENT_FOR.match("I went for a drive") is None


def test_the_week_s_workouts_are_the_summary():
    assert any(p.match("what workouts did I do this week") for p in _routes("get_workout_summary"))
