"""
tests.test_deck_sim
=====================

The framing sim's deck (core/deck_sim, on core/frame_sim's machinery): ten steps judged in code (footings below the
frost line, 6x6 posts, joists for the span, diagonal decking, the ledger's bolts and flashing, hangers, the guard,
balusters, risers), by voice and on screen, drawn to scale, and made a mission with the deck's numbers.
"""

from types import SimpleNamespace

from core import deck_sim, frame_sim
from tests.test_frame_sim import _Missions, _turns

RIGHT = ["42 inches", "6x6", "2x8 at 16", "no, it needs 12 inch spacing", "half inch lag screws, staggered",
         "flashing behind and over it", "joist hangers", "yes, 36 inches", "3 1/2 in", "7"]


def test_a_whole_deck_answered_right_is_ten_of_ten_and_becomes_a_mission():
    context = SimpleNamespace(missions=_Missions())
    said = _turns(context, RIGHT + ["make it a mission"], first="simulate building a 12 by 16 deck")
    assert said[0].startswith("Let's build a 12 x 16 deck") and "step 1 of 10" in said[0]
    assert "Framing sim done (12 x 16 deck): built, guarded and with its stairs, 10 of 10 right" in said[-2]
    assert said[-1].startswith("Made the mission \"Build the 12 x 16 deck\" with 8 steps")
    steps = [o.description for o in context.missions.all_missions()[0].objectives]
    assert "2x8 joists" in steps[4] and "7 risers of 6 7/8 in" in steps[-1]


def test_unsafe_deck_answers_are_wrong():
    def at(n, last):
        """Her verdict on `last` at step n+1, the earlier steps answered right."""
        return _turns(SimpleNamespace(), RIGHT[:n] + [last], first="simulate building a 12 by 16 deck")[-1]
    assert at(0, "24 inches").startswith("Too shallow")
    assert at(1, "4x4").startswith("Not here")
    assert at(2, "2x6 at 16").startswith("That deck would bounce")
    assert at(3, "yes that works").startswith("It doesn't")
    assert at(4, "16d nails").startswith("Never nails") and at(4, "lag bolts, not nails").startswith("Right")
    assert at(5, "caulk").startswith("Caulk fails")
    assert at(6, "toenail them").startswith("Joist hangers")
    assert at(7, "no").startswith("It does") and at(7, "yes, 32 inches").startswith("32 in is too low")
    assert at(8, "6 inches").startswith("Too wide")
    assert at(9, "5").startswith("Too few") and at(9, "8").startswith("That works")


def test_the_decks_numbers_are_worked_out_right():
    assert deck_sim.risers_for(48) == (7, 48 / 7) and deck_sim.least_joist(12) == "2x8"
    assert deck_sim.least_joist(16) == "2x12" and deck_sim.least_joist(18) == ""
    assert deck_sim.deck_span("2x10", 24) == 12.0


def test_the_deck_on_screen_is_drawn_as_it_goes_up():
    found = frame_sim.run(16, 12, RIGHT[:3], "deck")
    assert found["shed"]["kind"] == "deck" and found["next"]["title"] == "Decking" and "end" not in found["drawing"]
    roles = {p["role"] for p in found["drawing"]["plan"]["parts"]}
    assert {"footing", "post", "joist", "beam"} <= roles and "ledger" not in roles
    whole = frame_sim.run(12, 16, ["skip"] * 10, "deck")
    side = {p["role"] for p in whole["drawing"]["side"]["parts"]}
    assert whole["done"] and {"ledger", "flashing", "hanger", "guard", "baluster", "stair"} <= side
    footing = next(p for p in whole["drawing"]["side"]["parts"] if p["role"] == "footing")
    assert footing["y"] <= -deck_sim.FROST_IN  # its bottom below the frost line
    assert frame_sim.run(12, 16, RIGHT[:1] + ["remind me to call mom"], "deck")["unread"]
