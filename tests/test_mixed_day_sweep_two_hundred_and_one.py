"""A two-hundred-and-first mixed day (2026-12-19): an evening at home.

What it is: sweep 201 found "I walked 2 miles" only noted (core/did_it), never kept as a workout, so "how many
workouts this week" couldn't count it.
What it does: checks a distance walked, run, biked or swum is logged as a workout (yesterday's on yesterday), and
"I ran out of milk" or "walked the dog" never is. How: `_everyday_reply` on a context whose tools only record.
"""

from types import SimpleNamespace

from core import assistant_turn as turn


def _recorder():
    """A context with a workout store whose tools only record what they'd run."""
    ran = []
    actions = SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok", _actions={"log_workout": 1})
    return ran, SimpleNamespace(assistant_actions=actions, workout=object(), health=None)


def test_a_distance_done_is_a_workout():
    ran, context = _recorder()
    assert turn._everyday_reply(context, "I walked 2 miles") == "ok"
    assert ran[-1] == ("log_workout", {"exercises": ["walked 2 miles"]})
    turn._everyday_reply(context, "I ran a mile yesterday")
    assert ran[-1][1]["exercises"] == ["ran a mile"] and ran[-1][1]["date"]
    turn._everyday_reply(context, "we biked 10 km this morning")
    assert ran[-1][1] == {"exercises": ["biked 10 km"]}


def test_what_isn_t_a_distance_is_left_alone():
    for words in ("I ran out of milk", "I walked the dog", "I ran 2 errands"):
        assert not turn._DISTANCE_DONE.match(words), words
