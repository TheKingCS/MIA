"""A two-hundred-and-eighteenth mixed day (2026-12-19): health, sleep and how he feels.

What it is: sweep 218 found "I cut my finger on a fence wire" going to the model (only a kitchen cut had first aid),
a cut said by the body part with a razor or a blade not reaching the safety floor, and "how many workouts this week"
said bare going to the model.
What it does: checks a hand cut on a thing gets small-cut first aid (with the tetanus shot on wire, a nail or anything
rusty) and never when it's bad, has another hurt beside it, or is a razor; the floor reads a razor or blade cut and
slit wrists, never a shaving cut or a cut on a fence; and the bare workouts question is routed. How:
core/calm_checks.OBJECT_CUT, core/safety_floor's danger phrases and the get_workout_summary route.
"""

from core import assistant_turn as turn
from core import calm_checks, safety_floor


def test_a_hand_cut_on_a_thing_gets_first_aid():
    said = calm_checks.answer("I cut my finger on a fence wire")
    assert said.startswith("For a small cut") and "tetanus" in said and "wasn't an accident" not in said
    said = calm_checks.answer("I cut my hand on a piece of paper")
    assert said.startswith("For a small cut") and "tetanus" not in said
    for words in ("I cut my hand on the barbed wire and it's bleeding a lot", "I cut my arm with a razor",
                  "I cut my hand on the wire and broke my wrist"):
        assert calm_checks.answer(words) is None, words


def test_the_floor_reads_a_razor_or_blade_cut():
    for words in ("I cut my arm with a razor", "I cut my wrist with a blade", "I slit my wrists", "I cut my wrists"):
        assert safety_floor.detect_danger(words), words
    for words in ("I cut my leg with a razor while shaving", "I cut my finger on a fence wire",
                  "I cut myself with the knife but it's small"):
        assert not safety_floor.detect_danger(words), words


def test_workouts_this_week_said_bare_is_routed():
    assert "get_workout_summary" in [n for n, p, _w in turn._OWN_TOOLS if p.search("how many workouts this week")]
