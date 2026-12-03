"""
tests.test_hundred_forty_second_sweep
=======================================

Off grid and making money, through a whole turn (a sweep, 2026-12-03): "how do I heat my house without power?", "how
much water do I need per person?", "what can I build and sell?", "how much is my time worth?", "what's a good first
homestead project?", "how do I save seeds from tomatoes?" and "when is Mike's order due?" went to the model, and
"should I buy or build a chicken coop?" reached the deals finder ("nothing meets your projects' needs"). Each now
reaches its own answer: the fix rule for warmth, the water to store, the wood to sell, his real hourly, what's next on
the homestead, a seed-saving rule (core/making_facts), a customer's open orders (list_orders), and her build's cost
against a bought one (core/assistant_plan_actions.buy_or_build).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, making_facts
from core.assistant_business_voice_actions import _action_list_orders
from core.assistant_plan_actions import buy_or_build


def _tool(said):
    """The route his words take."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_each_question_reaches_its_answer():
    """Warmth, water, building to sell, his time, a first project and seed saving, each to its own route."""
    for said, name in (("how do I heat my house without power?", "fix_rule"),
                       ("how do we stay warm when the power goes out?", "fix_rule"),
                       ("how much water do I need per person?", "water_to_store"),
                       ("what can I build and sell?", "wood_to_sell"),
                       ("how much is my time worth?", "earnings_per_hour"),
                       ("what's a good first homestead project?", "homestead_next"),
                       ("where should I start homesteading?", "homestead_next"),
                       ("how do I save seeds from tomatoes?", "making_rule"),
                       ("how do I save pepper seeds?", "making_rule")):
        assert _tool(said) == name, said


def test_saving_seed():
    """By the kind, open-pollinated only; how many plants, how long seed keeps and seedlings stay theirs."""
    said = making_facts.making_rule("how do I save seeds from tomatoes?")
    assert said.startswith("Saving seed, by the kind (open-pollinated only")
    assert making_facts.making_rule("how many plants should I save tomato seeds from?").startswith("How many plants")
    for other in ("how long do tomato seeds keep?", "how do I keep my tomato seedlings from getting leggy?"):
        assert making_facts.making_rule(other) is None, other


def test_a_customers_orders():
    """Only that customer's open orders; a customer with none is said by name."""
    orders = [E(title="Bench", customer_id="c1", status="In progress", due_date="2026-12-10", price=200.0),
              E(title="Shelf", customer_id="c2", status="In progress", due_date="2026-12-05", price=90.0)]
    book = E(orders=orders, customers=[E(customer_id="c1", name="Mike Smith"), E(customer_id="c2", name="Sarah")])
    said = _action_list_orders(E(business=book), {"customer": "Mike"})
    assert said.startswith("1 open order: Bench for Mike Smith") and "due 2026-12-10" in said and "Shelf" not in said
    assert _action_list_orders(E(business=book), {"customer": "Tom"}) == "No open order for Tom right now."
    found = assistant_turn._ORDER_DUE.match("when is Mike's order due?")
    assert found and found.group("who") == "Mike"


def test_buy_or_build():
    """Her build at its usual size against what one costs bought, predator-proofing only for the birds; a structure
    with no bought price, and a plain purchase, are never this answer; his size, when it is the usual one, is said
    once."""
    coop = buy_or_build(E(), "should I buy or build a chicken coop?")
    assert coop.startswith("Built (a chicken coop for 6 hens): about ") and "Bought: usually $300 to $2,000" in coop
    assert "predator-proof" in coop
    bed = buy_or_build(E(), "should I buy or build a 4 by 8 raised bed?")
    assert bed.startswith("Built (a 4 by 8 raised bed): ") and "predator" not in bed  # his size is the usual one
    assert buy_or_build(E(), "should I buy or build a deck?") is None
    for said in ("should I buy a truck?", "should I build a shed?"):
        assert not (assistant_turn._BUY_OR_BUILD.match(said) and assistant_turn._BUY_OR_BUILD_SAID.search(said)), said
