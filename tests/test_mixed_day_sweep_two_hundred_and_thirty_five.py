"""Mixed day sweep two hundred and thirty five (2026-12-20): workouts, sleep and medicine said in everyday words.

What it is: checks of `assistant_life_actions.timed_workout` and `workout_question`, the routes in `assistant_turn`,
the quick command for "I worked out" and `vitals_said`'s "my pill", each of which had gone to the model or answered
wrongly.
What it does: checks "I worked out for 45 minutes" logs 45 minutes (it was told "No training is planned today"), "I
ran 2 miles in 20 minutes" keeps both, workouts are counted over a month, distances added up and the longest walk
found from the log, "how much did I sleep this week" reads his sleep, and "my pill" is his one medication, or a
question when he keeps several.
How: fake stores for the counts (the shared context's workout log is written by other tests) and
`live_model_check._build_context()` for the logging.
"""
import re
from datetime import date
from types import SimpleNamespace

from tests import live_model_check
from core import assistant_life_actions as life
from core import assistant_turn, vitals_said

TODAY = date(2026, 12, 20)


def _log(*sessions):
    """A context whose workout log holds these (date, notes) sessions."""
    rows = [SimpleNamespace(date=d, notes=n, sets_logged=[]) for d, n in sessions]
    return SimpleNamespace(workout=SimpleNamespace(all_sessions=lambda: rows, all_exercises=lambda: []))


def test_a_workout_said_with_its_time_is_logged_with_those_minutes():
    """"I worked out for 45 minutes" and "I walked for half an hour yesterday" are logged with their minutes."""
    ctx = live_model_check._build_context()
    before = len(ctx.workout.all_sessions())
    assert life.timed_workout(ctx, "I worked out for 45 minutes") == "Logged your workout: 45 minute workout."
    assert "30 minute walk" in life.timed_workout(ctx, "I walked for half an hour yesterday")
    assert len(ctx.workout.all_sessions()) == before + 2
    assert life.timed_workout(ctx, "I worked out for 0 minutes") is None
    assert life.timed_workout(ctx, "I worked on the fence for 2 hours") is None


def test_a_distance_said_with_its_time_keeps_both():
    """"I ran 2 miles in 20 minutes" is one session, its line saying both, of 20 minutes."""
    ctx = live_model_check._build_context()
    reply = assistant_turn._everyday_reply(ctx, "I ran 2 miles in 20 minutes")
    assert reply == "Logged your workout: ran 2 miles in 20 minutes."


def test_workouts_are_counted_over_the_month_and_the_year():
    """The month's sessions are counted, last month's apart; this week stays the week's summary's."""
    ctx = _log(("2026-12-02", ""), ("2026-12-15", ""), ("2026-11-20", ""))
    assert life.workout_question(ctx, "how many workouts this month", TODAY) == "2 workouts this month."
    assert life.workout_question(ctx, "how many workouts did I do last month", TODAY) == "1 workout last month."
    assert life.workout_question(ctx, "how many workouts this year", TODAY) == "3 workouts this year."
    assert life.workout_question(ctx, "how many workouts this week", TODAY) is None


def test_distances_are_added_up_and_the_longest_found():
    """Walks are added up over the month, runs kept apart, kilometers turned to miles; the longest walk is named."""
    ctx = _log(("2026-12-18", "walked 3 miles"), ("2026-12-10", "walked 2.5 miles\nran 2 miles in 20 minutes"),
               ("2026-11-03", "walked 5 km"), ("2026-12-12", "45 minute walk"))
    assert life.workout_question(ctx, "how far have I walked this month", TODAY) == "5.5 miles this month, in 2 walks."
    assert life.workout_question(ctx, "how far did I run this month", TODAY) == "2 miles this month, in 1 run."
    longest = life.workout_question(ctx, "what's my longest walk", TODAY)
    assert longest == "Your longest walk is 3.1 miles, on Tuesday, Nov 3: walked 5 km."
    assert life.workout_question(ctx, "what's my longest swim", TODAY).startswith("No swim with a distance")


def test_the_new_questions_reach_the_workout_summary():
    """Each routes to get_workout_summary in code; "how many workouts this week" keeps its own route."""
    for said in ("how many workouts this month", "how far have I walked this month", "what's my longest walk",
                 "how many miles did I run last week"):
        assert "get_workout_summary" in [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(said)], said


def test_how_much_did_i_sleep_reads_his_sleep():
    """"How much did I sleep this week" and "how many hours did I sleep last night" ask his sleep."""
    for said in ("how much did I sleep this week", "how many hours did I sleep last night", "how did I sleep"):
        assert assistant_turn._SLEEP_ASK.match(said), said
    assert not assistant_turn._SLEEP_ASK.match("how much did I sleep in the car")


def test_my_pill_is_his_one_medication_or_a_question():
    """With one kept, "my pill" is it; with several, she asks which, and logs none."""
    taken = []
    store = SimpleNamespace(meds=[{"id": "m1", "name": "Quillopril", "active": True}],
                            taken_today=lambda med_id, day: 1)
    acts = SimpleNamespace(execute=lambda c, name, args: taken.append(args["name"]) or f"Took {args['name']}.")
    ctx = SimpleNamespace(health=store, assistant_actions=acts)
    assert vitals_said.answer(ctx, "did I take my pill today", TODAY) == "Quillopril: yes, 1 dose logged today."
    assert vitals_said.answer(ctx, "I took my pill", TODAY) == "Took Quillopril." and taken == ["Quillopril"]
    store.meds.append({"id": "m2", "name": "Quillstatin", "active": True})
    asked = vitals_said.answer(ctx, "I took my pill", TODAY)
    assert re.search(r"^Which one: Quillopril or Quillstatin\?$", asked) and taken == ["Quillopril"]
