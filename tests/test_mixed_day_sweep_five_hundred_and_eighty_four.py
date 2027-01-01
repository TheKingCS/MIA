"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_four.py — mixed day sweep 584, fishing (and a wood stove day).

What it is: the fix from putting a day of fishing questions through whole turns (a day of wood stove questions first
went all to code). What it does: checks that keeping minnows alive, the line for bass and the best lure for trout reach
core/woods_rules' older rows (the trout row widened) through a new woods_rule route, and how long raw fish keeps in the
fridge core/kitchen_making's raw meat row through a new making_food route; freezing fish stays the model's. How: the
route list and the two modules.
"""

from core import assistant_turn, kitchen_making, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_minnows_line_and_trout_lures_get_the_woods_rows():
    for said, start in (("how do I keep minnows alive", "Minnows dying"),
                        ("what line should I use for bass", "Line by the fish"),
                        ("what is the best lure for trout", "Trout: they like cold"),
                        ("what's the best bait for trout", "Trout: they like cold")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_raw_fish_in_the_fridge_gets_the_raw_meat_row():
    said = "how long does fish keep in the fridge"
    assert "making_food" in _routes(said)
    assert "fish 1 to 2 days" in kitchen_making.making_food(None, said)


def test_freezing_fish_is_still_not_routed_to_these():
    assert not {"woods_rule", "making_food"} & set(_routes("how do I freeze fish"))
