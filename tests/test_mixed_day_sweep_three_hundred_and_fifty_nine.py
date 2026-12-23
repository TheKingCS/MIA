"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_nine.py — mixed day sweep 359, the plumbing in a freeze.

What it is: the fixes from putting a hard freeze's plumbing through whole turns. What it does: checks that when to
drip the faucets reaches core/winter_house.drip_tonight (it had nowhere to go, and the leaky-faucet row would have
answered it), and that a frozen outside spigot, a frozen drain and a toilet that won't fill have rows in
core/house_fixes (each went to the model). How: house_fix and the route list.
"""

from types import SimpleNamespace

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_when_to_drip_is_the_frost_nights():
    for said in ("how cold before I should drip the faucets", "when should I drip my faucets"):
        assert _routes(said)[0] == "drip_tonight", said


def test_the_freezes_plumbing_reaches_its_rows():
    for said, start in (("the outside spigot is frozen", "A frozen outside spigot"),
                        ("the drain is frozen", "A frozen drain"),
                        ("the toilet won't fill", "A toilet that won't fill")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(SimpleNamespace(), said).startswith(start), said
