"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_five.py — mixed day sweep 465, plumbing.

What it is: the fixes from putting a day of plumbing troubles through whole turns. What it does: checks that a noisy
water heater and low pressure at the shower reach core/house_fixes' answers (no route reached them), and that low
pressure through the whole house isn't taken by the shower's route. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_plumbing_reaches_its_answers():
    for said, start in (("water heater is making noise", "A water heater that pops or rumbles"),
                        ("low water pressure in the shower", "Weak pressure at one shower")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_low_pressure_in_the_whole_house_is_not_the_showers_route():
    assert not any(p.pattern.startswith(r"^\s*(?:hey mia,? )?(?:(?:the |my |our )?water heater is making")
                   and p.search("low water pressure in the whole house") for _, p, *_ in assistant_turn._OWN_TOOLS)
