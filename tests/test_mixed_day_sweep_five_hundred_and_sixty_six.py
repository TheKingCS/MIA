"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_six.py — mixed day sweep 566, plumbing.

What it is: the fix from putting a day of plumbing questions through whole turns. What it does: checks that fixing a
dripping or leaky shower reaches core/house_fixes' older dripping-shower row (widened), and that a leaky faucet
and a dripping shower head keep their own rows. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_dripping_shower_reaches_its_row():
    for said in ("how do I fix a dripping shower", "how do I fix a leaky shower"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("A dripping shower"), said


def test_a_leaky_faucet_and_a_dripping_shower_head_keep_their_rows():
    assert house_fixes.house_fix(None, "how do I fix a leaky faucet").startswith("A dripping faucet")
    assert not house_fixes.house_fix(None, "how do I fix a dripping shower head?").startswith("A dripping shower:")
