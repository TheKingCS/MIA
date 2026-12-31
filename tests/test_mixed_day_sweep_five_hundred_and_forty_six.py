"""
tests/test_mixed_day_sweep_five_hundred_and_forty_six.py — mixed day sweep 546, hay.

What it is: the fixes from putting a day of hay questions through whole turns. What it does: checks that a bale's
weight, bales to a ton, testing hay, the best hay for goats and alfalfa for horses reach core/land_rules' new rows,
a hay fire its older row, and round bales a cow needs core/homestead_sums' hay_needed; and that a bale's price is
left to the model (it varies by region). How: the route list, land_rules.land_rule and hay_needed.
"""

from core import assistant_turn, homestead_sums, land_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_hay_questions_reach_their_rows():
    for said, start in (("how much does a round bale weigh", "Bale weights"),
                        ("how many square bales in a ton", "Bale weights"),
                        ("can hay catch fire", "Wet hay catches fire"),
                        ("how do I test my hay", "Testing hay"),
                        ("what's the best hay for goats", "Hay for goats and sheep"),
                        ("is alfalfa good for horses", "Alfalfa for horses")):
        assert "land_rule" in _routes(said), said
        assert land_rules.land_rule(None, said).startswith(start), said


def test_round_bales_a_cow_needs_are_worked_out():
    said = "how many round bales per cow for winter"
    assert "hay_needed" in _routes(said)
    assert "round bales" in homestead_sums.hay_needed(None, said)


def test_a_bale_s_price_is_left_to_the_model():
    assert "land_rule" not in _routes("how much is a bale of hay")
