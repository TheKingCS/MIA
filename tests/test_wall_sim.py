"""
tests.test_wall_sim
=====================

The framing sim's house wall (core/wall_sim, on core/frame_sim's machinery): nine steps judged in code (precut studs,
the first layout mark, the window's rough opening, a header as thick as a 2x6 wall, the sill's height, the cripples,
the top plate's joints, sheathing nailing, house wrap), by voice and on screen, drawn to scale, and made a mission.
"""

from types import SimpleNamespace

import pytest

from core import frame_sim, wall_sim
from tests.test_frame_sim import _Missions, _turns

RIGHT = ["104 5/8", "15 1/4", "36 1/2 by 48 1/2", "two 2x6s with 2 inches of foam between", "34", "31", "24 inches",
         "6 on the edges and 12 in the field", "over"]
START = "simulate framing a 16 ft house wall"


def _at(n, last):
    """Her verdict on `last` at step n+1 of the wall, the earlier steps answered right."""
    return _turns(SimpleNamespace(), RIGHT[:n] + [last], first=START)[-1]


def test_a_whole_wall_answered_right_is_nine_of_nine_and_becomes_a_mission():
    context = SimpleNamespace(missions=_Missions())
    said = _turns(context, RIGHT + ["make it a mission"], first=START)
    assert said[0].startswith("Let's frame a 9 x 16 wall (9 ft tall, 16 ft long, 2x6, with a window)")
    assert "Framing sim done (9 x 16 wall): framed, sheathed and wrapped, 9 of 9 right" in said[-2]
    assert said[-1].startswith("Made the mission \"Build the 9 x 16 wall\" with 8 steps")
    steps = [o.description for o in context.missions.all_missions()[0].objectives]
    assert "104 5/8 in" in steps[0] and "15 1/4" in steps[1] and "34 in" in steps[4]


@pytest.mark.parametrize("n, words, starts", [
    (0, "109 1/8", "Not quite"), (1, "16", "16 in is the stud's center"), (2, "36 by 48", "The rough opening is"),
    (3, "two 2x6s with a half inch spacer", "Two boards and a 1/2 in spacer"), (3, "a 2x4 header", "A 2x4 isn't deep"),
    (4, "36", "Not quite"), (5, "34", "Not quite"), (6, "12 inches", "At least 24 in"),
    (7, "12 on the edges and 6 in the field", "6 in on the edges"), (8, "under", "Over: an upper course"),
])
def test_wrong_wall_answers_say_why(n, words, starts):
    assert _at(n, words).startswith(starts), words


def test_the_walls_numbers_and_sizes():
    assert wall_sim.rough_opening() == (36.5, 48.5) and wall_sim.sill_top_in() == 34 and wall_sim.cripple_in() == 31
    assert wall_sim.wall_height_in(frame_sim.Shed(8, 12, "wall")) == 97.125
    nobody = SimpleNamespace(messages=[])
    tall = frame_sim.reply(SimpleNamespace(), nobody, "simulate framing a 10 ft tall 20 foot wall")
    assert tall.startswith("Let's frame a 10 x 20 wall")
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate framing a 12 by 30 wall").startswith(
        "The framing sim frames a house wall 8, 9 or 10 ft tall")


def test_the_wall_on_screen_is_drawn_as_it_goes_up():
    found = frame_sim.run(9, 16, RIGHT[:2], "wall")
    assert found["shed"]["kind"] == "wall" and found["next"]["title"] == "The window's rough opening"
    roles = {p["role"] for p in found["drawing"]["plan"]["parts"]}
    assert {"plate", "stud"} <= roles and "header" not in roles and found["drawing"]["plan"]["up"]
    whole = frame_sim.run(9, 16, ["skip"] * 9, "wall")["drawing"]["plan"]["parts"]
    kings = [p for p in whole if p["role"] == "king"]
    assert {"header", "sill", "cripple", "jack", "sheet", "wrap"} <= {p["role"] for p in whole} and len(kings) == 2
    studs = [p for p in whole if p["role"] == "stud"]
    for stud in studs:  # no stud inside the opening, none in a king
        assert stud["x"] + 1.5 <= kings[0]["x"] or stud["x"] >= kings[1]["x"] + 1.5
