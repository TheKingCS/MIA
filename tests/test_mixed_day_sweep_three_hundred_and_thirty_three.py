"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_three.py — mixed day sweep 333, the woodshop.

What it is: the fixes from putting an afternoon in the shop through whole turns. What it does: checks that "what's 3/4
plus 5/8" says "1 3/8" as a tape measure does (it was "1.375"), while thirds and whole answers stay as they were;
that "what's the cost of 3 sheets of plywood at 45 each" is worked out (it went to the model); and that the grit to
start sanding with and furniture wood's moisture content are answered and routed. How: money_math.arithmetic,
shop_facts.shop_rule and the route list.
"""

from core import assistant_turn, money_math, shop_facts


def test_inch_fractions_are_said_in_fractions():
    assert money_math.arithmetic(None, "what's 3/4 plus 5/8") == "That's 1 3/8 (1.375)."
    assert money_math.arithmetic(None, "what's 7/8 minus 1/4") == "That's 5/8 (0.625)."
    assert money_math.arithmetic(None, "what is 1/3 plus 1/3") == "That's 0.6667."
    assert money_math.arithmetic(None, "what's 1/2 plus 1/2") == "That's 1."


def test_a_price_each_asked_as_the_cost_is_worked_out():
    for said in ("what's the cost of 3 sheets of plywood at 45 each", "what do 3 sheets of plywood at $45 each cost"):
        assert money_math.arithmetic(None, said) == "3 sheets of plywood at $45.00 each is $135.00.", said
        assert any(n == "arithmetic" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said


def test_the_starting_grit_and_woods_moisture_are_answered():
    for said, start in (("what grit should I start sanding with", "Sandpaper: 60 to 80 grit"),
                        ("what's the moisture content for furniture wood", "Wood's moisture content: 6 to 8%")):
        assert shop_facts.shop_rule(said).startswith(start), said
        assert any(n == "shop_rule" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said
