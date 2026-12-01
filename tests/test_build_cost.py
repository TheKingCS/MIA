"""
tests.test_build_cost
=======================

A build's materials priced by phase (core/build_cost, the house plan's step 2): his own prices first, else typical
prices said as estimates, else named unpriced; and "what would a 24 by 32 house cost to build?"; any structure's
cost in his words ("how much would it cost to build a 10 by 12 chicken coop?"), priced whole; and "how much solar do I
need?" reaching the sizing in code.
"""

from types import SimpleNamespace

from core import assistant_turn, build_calcs, build_cost


def test_typical_prices_and_phases():
    assert build_cost.typical_price("2x6 x 16 ft") == 13.6
    assert build_cost.typical_price("pressure-treated 2x6 x 16 ft") == 18.36
    assert build_cost.typical_price("roof trusses, common, 24 ft span, 6/12") == 168.0
    assert build_cost.typical_price("a unicorn") is None
    assert build_cost.phase_of("architectural shingles") == "roof"
    assert build_cost.phase_of("concrete for the thickened edge") == "foundation"
    assert build_cost.phase_of("2x6 x 8 ft") == "framing"


def test_his_own_price_wins():
    house = build_calcs.house(24, 32)
    shingles = SimpleNamespace(name="architectural shingles", unit_cost=30.0)
    found = build_cost.priced(house, [shingles])
    line = next(entry for entry in found["lines"] if entry["name"] == "architectural shingles")
    assert line["how"] == "yours" and line["cost"] == 35 * 30.0
    assert found["mine"] == 1 and found["total"] > 20000


def test_the_words_reach_it():
    said = assistant_turn._own_tool_reply(SimpleNamespace(), "what would a 24 by 32 house cost to build?")
    assert said.startswith("Materials for the 24 x 32 ft house, 1 story (768 sq ft): about $")
    assert "contingency" in said and "never a quote" in said and "By phase: foundation" in said
    two = assistant_turn._own_tool_reply(SimpleNamespace(), "how much would it cost to build a 28x40 two story house?")
    assert "2 stories" in two
    assert assistant_turn._own_tool_reply(SimpleNamespace(), "what would a 2 by 4 house cost?") is None


def test_what_a_coop_would_cost_is_asked_in_his_words_and_priced_whole():
    from types import SimpleNamespace as E

    from core.assistant_plan_actions import cost_reply

    said = cost_reply(E(config=None), "how much would it cost to build a 10 by 12 chicken coop?")
    assert said.startswith("Materials for the 10 x 12 ft chicken coop") and "No price for" not in said
    assert "never a quote" in said
    assert cost_reply(E(config=None), "how much would a chicken coop cost").startswith("Tell me its size")
    assert cost_reply(E(config=None), "how much would it cost me to fix the truck") is None
    assert build_cost.typical_price("metal roof panels x 12 ft") == 45.0
    assert build_cost.typical_price("1/2 in hardware cloth, 3 x 25 ft roll") == 60.0
    assert build_cost.typical_price("4x4 x 10 ft pressure-treated posts") == round(1.35 * 10 * 1.35, 2)


def test_how_much_solar_he_needs_reaches_the_sizing_in_code():
    from types import SimpleNamespace as E

    from core.parity import desktop_registry

    said = assistant_turn._own_tool_reply(E(assistant_actions=desktop_registry(), config=None),
                                          "how much solar do I need?")
    assert said and "kWh" in said  # the sizing asks for his use, never "not enough information"
