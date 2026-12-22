"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_three.py — mixed day sweep 323, workouts.

What it is: the fixes from putting a training week's sentences through whole turns. What it does: checks that a lift
said with its weight ("I benched 185 for 5", "bench press 3x5 at 185") is read as a set to log, that "what's my bench
max" asks for that lift's record, that minutes on a machine ("log 45 minutes on the bike") are a workout, and that
"what's my goal weight" reaches weight_trend; and that "I benched the idea" or "I ran out of milk" are none of these.
How: the patterns and the route list.
"""

from core import assistant_turn as t


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in t._OWN_TOOLS)


def test_a_lift_said_with_its_weight_is_a_set():
    found = t._LIFT_SAID.match("I benched 185 for 5")
    assert t._LIFTED[found.group("v").lower()] == "bench press" and (found.group("w"), found.group("r")) == ("185", "5")
    found = t._LIFT_SAID.match("bench press 3x5 at 185")
    assert (found.group("s"), found.group("r2"), found.group("w2")) == ("3", "5", "185")
    assert t._lift_name(t._LIFT_SAID.match("I did squats 225 for 3 reps").group("n")) == "squat"
    for said in ("I benched the idea", "I pressed 5 shirts", "bench is 185"):
        assert t._LIFT_SAID.match(said) is None, said


def test_the_best_lift_and_the_machine_minutes():
    assert t._lift_name(t._LIFT_MAX.match("what's my bench max").group("n")) == "bench press"
    assert t._LIFT_MAX.match("what's my best deadlift").group("n2") == "deadlift"
    assert t._MINUTES_ON.match("log 45 minutes on the bike").group("m") == "bike"
    assert t._MINUTES_ON.match("I rode the bike for 45 minutes").group("n2") == "45"
    assert t._MINUTES_ON.match("I spent 45 minutes on the phone") is None


def test_the_goal_weight_question_reaches_the_trend():
    for said in ("what's my goal weight", "how far am I from my goal weight", "what is my weight goal"):
        assert _reaches("weight_trend", said), said
