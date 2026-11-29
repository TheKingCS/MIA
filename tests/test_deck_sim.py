"""
tests.test_deck_sim
=====================

The framing sim's deck (core/deck_sim, on core/frame_sim's machinery): ten steps judged in code (footings below the
frost line, 6x6 posts, joists for the span under the code's table, 5/4 decking on the diagonal, the ledger's bolts and
flashing, hangers, the guard, balusters, risers), by voice and on screen, drawn to scale, and made a mission with the
deck's numbers and its safety steps; and the Fable review's cases: unsafe answers wrong, natural answers read, other
words passed on, no false starts.
"""

from types import SimpleNamespace

import pytest

from core import deck_sim, frame_sim
from tests.test_frame_sim import _Missions, _turns

RIGHT = ["42 inches", "6x6", "2x10 at 16", "no, it needs 12 inch spacing", "half inch lag screws, staggered",
         "flashing behind and over it", "joist hangers", "yes, 36 inches", "3 1/2 in", "7"]
START = "simulate building a 12 by 16 deck"


def _at(n, last):
    """Her verdict on `last` at step n+1 of a 12 x 16 deck, the earlier steps answered right."""
    return _turns(SimpleNamespace(), RIGHT[:n] + [last], first=START)[-1]


def test_a_whole_deck_answered_right_is_ten_of_ten_and_becomes_a_mission():
    context = SimpleNamespace(missions=_Missions())
    said = _turns(context, RIGHT + ["make it a mission"], first=START)
    assert said[0].startswith("Let's build a 12 x 16 deck (12 ft out from the house, 16 ft along it)")
    assert "Framing sim done (12 x 16 deck): built, guarded and with its stairs, 10 of 10 right" in said[-2]
    assert said[-1].startswith("Made the mission \"Build the 12 x 16 deck\" with 10 steps")
    steps = [o.description for o in context.missions.all_missions()[0].objectives]
    assert "call 811" in steps[0] and "R507.9.2" in steps[2] and "2x10 joists" in steps[6]
    assert "7 risers of 6 7/8 in" in steps[-1] and "handrail" in steps[-1]


@pytest.mark.parametrize("n, words, starts", [
    (0, "24 inches", "Too shallow"), (1, "4x4", "Not here"), (2, "2x8 at 16", "That deck would bounce"),
    (3, "yes that works", "It doesn't"), (3, "16 is not too far", "It doesn't"),
    (4, "16d nails", "Never nails"), (4, "bolts through the brick veneer", "Never into brick veneer"),
    (4, "lag it to the siding", "Never into brick veneer"), (4, "deck screws", "Not deck screws or glue"),
    (5, "caulk", "It needs flashing"), (5, "no flashing, just caulk", "It needs flashing"),
    (5, "duct tape", "It needs flashing"), (6, "toenail them", "Joist hangers"),
    (6, "toenail them, hangers aren't needed", "Joist hangers"), (7, "no", "It does"), (7, "no, 36", "It does"),
    (7, "yes, 32 inches", "32 in is too low"), (8, "6 inches", "Too wide"), (9, "5", "Too few"),
    (9, "0 risers", "A stair needs risers"),
])
def test_unsafe_deck_answers_are_wrong(n, words, starts):
    assert _at(n, words).startswith(starts), words


@pytest.mark.parametrize("n, words", [
    (0, "6 inches below the frost line"), (0, "below frost"), (0, "four feet"),
    (0, "at least 12 inches below the frost line"), (1, "6 by 6"), (1, "6x6s"), (1, "6x6 pressure treated"),
    (3, "it doesn't"), (4, "lag bolts, not nails"), (4, "LedgerLOK screws"), (6, "Simpson hangers"),
    (7, "yes, 3 feet"), (7, "it's more than 30 inches up so 36 inches"), (7, "thirty six inches"),
    (8, "4 inches"), (8, "three and a half inches"), (9, "48 divided by 7.75 is 6.19, so 7"), (9, "8"),
])
def test_natural_right_answers_are_read_as_right(n, words):
    said = _at(n, words)
    assert said.startswith("Right") or said.startswith("That works"), (words, said)


def test_other_words_mid_deck_go_on_and_no_false_starts():
    for n, words in ((3, "I'm at work"), (4, "need more nails"), (4, "screw it"), (6, "need more nails"),
                     (5, "deck the halls"), (7, "that works for me")):
        assert _at(n, words) is None, words
    nobody = SimpleNamespace(messages=[])
    for words in ("I'm building a slide deck simulation", "simulate shuffling a deck and building a hand",
                  "deck the halls", "the deck of cards"):
        assert frame_sim.reply(SimpleNamespace(), nobody, words) is None, words
    shed = frame_sim.reply(SimpleNamespace(), nobody, "simulate building a 10 by 12 shed next to the deck")
    assert shed.startswith("Let's frame a 10 x 12 shed")
    out = frame_sim.reply(SimpleNamespace(), nobody, "simulate building a 20 by 12 deck")
    assert out.startswith("Let's build a 12 x 20 deck (12 ft out from the house, 20 ft along it)")


def test_the_decks_numbers_are_worked_out_right():
    assert deck_sim.risers_for(48) == (7, 48 / 7) and deck_sim.least_joist(12) == "2x10"
    assert deck_sim.least_joist(16.5) == "2x12" and deck_sim.least_joist(17) == ""
    assert deck_sim.deck_span("2x10", 24) == 11.0 and deck_sim.deck_span("2x8", 12) == 13.0
    assert frame_sim.shed_for(14, 10, "deck").width == 14  # a deck's width is how far out it goes, as labelled


def test_the_deck_on_screen_is_drawn_as_it_goes_up():
    found = frame_sim.run(12, 16, RIGHT[:3], "deck")
    assert found["shed"]["kind"] == "deck" and found["next"]["title"] == "Decking" and "end" not in found["drawing"]
    roles = {p["role"] for p in found["drawing"]["plan"]["parts"]}
    assert {"footing", "post", "joist", "beam"} <= roles and "ledger" not in roles
    sagging = frame_sim.run(12, 16, ["skip", "skip", "2x6 at 24"], "deck")["drawing"]["plan"]["label"]
    assert "2x10 joists at 16 in, the ones that would carry it" in sagging
    whole = frame_sim.run(12, 16, ["skip"] * 10, "deck")
    side = {p["role"] for p in whole["drawing"]["side"]["parts"]}
    assert whole["done"] and {"ledger", "flashing", "hanger", "guard", "baluster", "stair"} <= side
    boards = [p for p in whole["drawing"]["plan"]["parts"] if p["role"] == "deckboard"]
    assert all(p["kind"] == "rect" and p["w"] == 16 * 12 for p in boards)  # square across, not the diagonal
    footing = next(p for p in whole["drawing"]["side"]["parts"] if p["role"] == "footing")
    assert footing["y"] <= -deck_sim.FROST_IN  # its bottom below the frost line
    assert frame_sim.run(12, 16, RIGHT[:1] + ["remind me to call mom"], "deck")["unread"]
    assert frame_sim.run(12, 16, RIGHT[:9] + ["0"], "deck")["steps"][-1]["ok"] is False
