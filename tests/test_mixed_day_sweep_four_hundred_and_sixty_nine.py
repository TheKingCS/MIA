"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_nine.py — mixed day sweep 469, house repairs.

What it is: the fix from putting a day of house repairs through whole turns (all fourteen answered in code). What it
does: checks that a cabinet or cupboard door that won't stay closed gets core/house_fixes' cabinet hinge answer
(widened, with a sentence for it) and no longer the house door's latch answer, which still answers a house door. How:
house_fixes.house_fix.
"""

from core import house_fixes


def test_a_cabinet_door_that_wont_stay_closed_gets_its_hinges():
    for said in ("the cabinet door won't stay closed", "the cupboard door keeps swinging open"):
        answer = house_fixes.house_fix(None, said)
        assert answer.startswith("A sagging cabinet door"), said
        assert "magnetic catch" in answer


def test_a_house_door_still_gets_the_latch_answer():
    for said in ("the back door won't latch", "the door won't stay shut", "the strike plate doesn't line up"):
        assert house_fixes.house_fix(None, said).startswith("A door that won't latch"), said
