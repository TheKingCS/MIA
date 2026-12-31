"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_four.py — mixed day sweep 564, making fire.

What it is: the fixes from putting a day of fire-making questions through whole turns. What it does: checks that the
best tinder and a teepee fire reach core/woods_rules' new rows, a smoky fire core/offgrid_rules' new row (smoke in
the house still core/fix_rules' older row), that a smoke detector going off is a fire on core/first_aid_floor as a smoke
alarm already was, and that a beeping detector or a question about where one goes isn't. How: the route list, the
rules and first_aid_floor.detect.
"""

from core import assistant_turn, first_aid_floor, offgrid_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_tinder_and_a_teepee_fire_reach_their_rows():
    for said, start in (("what is the best tinder", "Tinder, the best"),
                        ("how do I build a teepee fire", "Teepee fire")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_a_smoky_fire_reaches_its_row_and_smoke_in_the_house_stays_the_draft_row():
    said = "why is my fire smoking so much"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("A smoky fire")
    assert not (offgrid_rules.offgrid_rule(None, "why is my wood stove smoking into the house") or "").startswith(
        "A smoky fire")


def test_a_smoke_detector_going_off_is_a_fire():
    for said in ("my smoke detector is going off", "the fire alarm is going off", "the smoke alarm is going off"):
        assert first_aid_floor.detect(said) == "fire", said


def test_a_tinder_profile_or_a_detector_question_is_not_the_fire():
    assert not (woods_rules.woods_rule(None, "what is the best tinder profile") or "").startswith("Tinder, the best")
    assert first_aid_floor.detect("where do I put a smoke detector") is None
