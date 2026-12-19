"""A two-hundred-and-fourth mixed day (2026-12-19): house chores on a rainy day.

What it is: sweep 204 found "I did 3 loads of laundry" logged as a workout (1x3 "Loads Of Laundry", a new exercise:
core/assistant_life_actions.spoken_workout read the 3 as reps), and "what chores are left today" going to the model.
What it does: checks a count of chores or work done is never a workout while real exercise still is, and that the
chores left today reach today's list. How: `spoken_workout` on a context whose workout tool only records, and
`_OWN_TOOLS`' patterns.
"""

from types import SimpleNamespace

from core import assistant_life_actions as life
from core import assistant_turn as turn


def test_chores_counted_are_never_a_workout(monkeypatch):
    ran = []
    monkeypatch.setattr(life, "_action_log_workout", lambda c, a: ran.append(a) or "ok")
    context = SimpleNamespace(workout=object())
    for words in ("I did 3 loads of laundry", "I did 2 batches of soap", "I did 4 trips to the dump"):
        assert life.spoken_workout(context, words) is None, words
    assert life.spoken_workout(context, "I did 30 pushups and a 2 mile run") == "ok"
    assert ran[-1] == {"exercises": ["30 pushups", "2 mile run"]}


def test_the_chores_left_today_reach_today_s_list():
    for words in ("what chores are left today", "what errands are left"):
        first = next((n for n, p, _w in turn._OWN_TOOLS if p.search(words)), None)
        assert first == "get_today", words
