"""
tests/test_mixed_day_sweep_six_hundred_and_two.py — mixed day sweep 602, homestead how-tos (all code) then storms.

What it is: the fix from putting a day of storm and weather questions through whole turns. What it does: checks that
a watch or a warning, showering in a thunderstorm and a storm's signs get core/offgrid_rules' new rows, that wind chill,
frost cover and a tornado watch reach its older rows and safe ice and lightning's distance core/woods_rules' rows, all
through new routes, and that a tree on "my" power line reaches the emergency floor's shock answer. How: the route
list, offgrid_rules.offgrid_rule, woods_rules.woods_rule and first_aid_floor.
"""

from core import assistant_turn, first_aid_floor, offgrid_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_storm_question_gets_its_row():
    for said, start in (("what's the difference between a watch and a warning", "A watch or a warning"),
                        ("is it safe to shower during a thunderstorm", "Showering in a thunderstorm"),
                        ("how do I know if a storm is coming", "Signs a storm is coming"),
                        ("what's a wind chill", "Wind chill is"),
                        ("how do I protect my plants from frost tonight", "Protecting plants from frost"),
                        ("what's a tornado watch", "A tornado watch means")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
    for said, start in (("how do I tell if ice is safe to walk on", "Ice: stay off"),
                        ("how far away is lightning if I count", "How far away a storm is")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_a_tree_on_my_power_line_is_the_shock_emergency():
    assert "shock" in first_aid_floor.kinds("what do I do if a tree falls on my power line")
