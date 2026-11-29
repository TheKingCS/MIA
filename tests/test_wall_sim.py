"""
tests.test_wall_sim
=====================

The framing sim's house wall (core/wall_sim, on core/frame_sim's machinery): nine steps judged in code (precut studs,
the first layout mark, the window's rough opening, a header as thick as a 2x6 wall, the sill's height, the cripples,
the top plate's joints, sheathing nailing, house wrap), by voice and on screen, drawn to scale, and made a mission;
the Fable review's cases (natural answers, wrong headers, idioms, sizes, other walls); and every wall from 8 to 24 ft
at each height drawn with no layout gap over 16 in and its joints on the wall.
"""

from types import SimpleNamespace

import pytest

from core import frame_sim, wall_sim
from tests.test_frame_sim import _Missions, _turns

RIGHT = ["104 5/8", "15 1/4", "36 1/2 by 48 1/2", "two 2x6s with 2 1/2 inches of foam between", "34", "31", "24 inches",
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
    (3, "two 2x6s with a half inch spacer", "Two plies and 1/2 in between"), (3, "a 2x4 header", "A 2x4 isn't deep"),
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


@pytest.mark.parametrize("n, words", [
    (0, "104 and five eighths"), (1, "fifteen and a quarter"), (1, "16 minus 3/4"), (2, "48 1/2 by 36 1/2"),
    (2, "a half inch bigger each way"), (3, "three 2x6s"), (6, "no less than 24 inches"), (6, "not less than 24"),
    (6, "four feet"), (7, "12 in the field and 6 on the edges"), (7, "6 in edges 1 foot in the field"),
    (8, "not under, over"), (8, "shingle style"), (8, "it overlaps the one below"),
])
def test_natural_wall_answers_are_read_as_right(n, words):
    assert _at(n, words).startswith("Right"), words


@pytest.mark.parametrize("n, words", [
    (2, "not a half inch bigger"), (3, "an LVL"), (3, "two 2x6s, 3 inches thick"), (3, "two 2x6s with no foam"),
    (3, "one 2x6 with foam"), (3, "two 2x6 and a 2 inch spacer"), (6, "about 16 feet long"),
])
def test_the_reviews_wrong_wall_answers_are_wrong(n, words):
    assert not _at(n, words).startswith("Right"), words


def test_the_reviews_idioms_and_sizes():
    assert _at(8, "i'm over it") is None and _at(8, "on top of that") is None
    assert frame_sim.wall_size("a wall 20 ft long") == (9, 20) and frame_sim.wall_size("24 ft garage wall") == (9, 24)
    assert frame_sim.wall_size("a 9 foot wall") == (9, 16) and frame_sim.wall_size("a 2x6 wall") == (9, 16)
    nobody = SimpleNamespace(messages=[])
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate building a retaining wall").startswith(
        "The framing sim frames a wood-framed house wall")
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate building a house with 9 ft walls").startswith(
        "The framing sim builds sheds and decks for now")
    with pytest.raises(ValueError):
        frame_sim.shed_for(7, 16, "wall")


@pytest.mark.parametrize("tall", [8, 9, 10])
def test_every_walls_layout_header_and_joints_draw_right(tall):
    for half_feet in range(16, 49):
        parts = frame_sim.run(tall, half_feet / 2, ["skip"] * 9, "wall")["drawing"]["plan"]["parts"]
        length = half_feet / 2 * 12
        studs = sorted(p["x"] for p in parts if p["role"] in ("stud", "king"))
        kings = sorted(p["x"] for p in parts if p["role"] == "king")
        gaps = [(a, b) for a, b in zip(studs, studs[1:]) if (a, b) != (kings[0], kings[1])]  # the opening's own span
        assert all(b - a <= 16 + 1e-6 for a, b in gaps), (tall, half_feet)
        for joint in (p for p in parts if p["role"] == "joint"):
            assert 0 < joint["x1"] < length, (tall, half_feet)
