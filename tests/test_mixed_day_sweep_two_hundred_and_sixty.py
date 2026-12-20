"""Mixed day sweep two hundred and sixty (2026-12-20), health: water asked "today", a past weigh-in, the last workout.

What it checks: "how much water today" reaches the water answer, "what did I weigh last week" finds the weigh-in near
that day with the change since, "what did I do at the gym last time" says the last workout's exercises and sets,
and the week's workout count says "1 workout", not "workout(s)". How: the routes' patterns, and the answers on small
stand-in stores (no model, no files)."""
from datetime import date
from types import SimpleNamespace

from core import assistant_turn, weight_said
from core.assistant_life_actions import last_workout, _action_get_workout_summary


class _Fit:
    """A stand-in fitness store holding the weigh-ins given."""

    def __init__(self, weighs):
        """Keeps the weigh-ins, oldest first."""
        self._w = weighs

    def weigh_ins(self):
        """The weigh-ins, oldest first."""
        return list(self._w)


def _workouts(sessions):
    """A stand-in context whose workout store holds the sessions given and a Pushups and a Squats exercise."""
    store = SimpleNamespace(all_sessions=lambda: list(sessions),
                            all_exercises=lambda: [SimpleNamespace(exercise_id="p", name="Pushups"),
                                                   SimpleNamespace(exercise_id="s", name="Squats")])
    return SimpleNamespace(workout=store)


def test_water_asked_with_today_alone_reaches_the_water_answer():
    for said in ("how much water today", "how much water have I had today", "how much water so far"):
        m = assistant_turn._WATER_STEPS_ASK.match(said)
        assert m and (m.group("water") or m.group("water3")), said


def test_a_past_weigh_in_is_said_with_the_change_since(monkeypatch):
    fit = _Fit([{"date": "2026-12-12", "weight": 186.0, "unit": "lb"},
                {"date": "2026-12-20", "weight": 182.0, "unit": "lb"}])
    monkeypatch.setattr(weight_said, "_fit", lambda context: fit)
    said = weight_said.weighed_on(None, "what did I weigh last week", today=date(2026, 12, 20))
    assert said == "186 lb on Dec 12. You're down 4 since then."
    assert assistant_turn._WEIGHED_ON.match("what did I weigh 2 weeks ago")
    assert weight_said.weighed_on(None, "what did I weigh", today=date(2026, 12, 20)) is None


def test_no_weigh_in_near_the_day_says_the_closest_instead(monkeypatch):
    monkeypatch.setattr(weight_said, "_fit", lambda context: _Fit([{"date": "2026-12-20", "weight": 182.0, "unit": "lb"}]))
    said = weight_said.weighed_on(None, "what did I weigh a month ago", today=date(2026, 12, 20))
    assert said.startswith("No weigh-in near Nov 20.") and "182 lb on Dec 20" in said


def test_the_last_workout_is_said_with_its_exercises_and_sets():
    sessions = [SimpleNamespace(date="2026-12-18", duration_minutes=40, notes="felt strong",
                                sets_logged=[{"exercise_id": "p", "reps": 10}, {"exercise_id": "p", "reps": 10},
                                             {"exercise_id": "s", "reps": 8, "weight": 135}]),
                SimpleNamespace(date="2026-12-10", duration_minutes=0, notes="", sets_logged=[])]
    said = last_workout(_workouts(sessions), today=date(2026, 12, 20))
    assert said == ("Your last workout was on Friday, Dec 18, 40 minutes: Pushups 2 sets of 10; Squats 1 set of 8 "
                    "at 135. Notes: felt strong.")
    for asked in ("what did I do at the gym last time", "what was my last workout", "what's my last workout"):
        assert assistant_turn._LAST_WORKOUT.match(asked), asked
    assert last_workout(_workouts([])).startswith("No workouts logged yet")


def test_one_workout_this_week_is_said_without_a_plural_s():
    today = date.today().isoformat()
    context = _workouts([SimpleNamespace(date=today, duration_minutes=20, notes="",
                                         sets_logged=[{"exercise_id": "p", "reps": 30}])])
    assert _action_get_workout_summary(context, {}).startswith("1 workout this week.")
