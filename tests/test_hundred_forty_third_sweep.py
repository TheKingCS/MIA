"""
tests.test_hundred_forty_third_sweep
======================================

His day and week asked plainly, through a whole turn (a sweep, 2026-12-03): "what should I focus on this week?",
"what am I forgetting?", "what do I need to buy at the store?" and "how much feed do the chickens have left?" went to
the model. Now the week is get_week's, what he's forgetting is today's and the overdue (get_today), the store is his
grocery list (list_grocery_list), and the hens' feed is the flock's feed runway (get_eggs).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _tool(said):
    """The route his words take."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_each_question_reaches_its_tool():
    """The week, the day, the store and the feed, each to its own tool."""
    for said, name in (("what should I focus on this week?", "get_week"), ("what's my week look like?", "get_week"),
                       ("what am I forgetting?", "get_today"), ("am I forgetting anything today?", "get_today"),
                       ("what do I need to buy at the store?", "list_grocery_list"),
                       ("what's on my shopping list?", "list_grocery_list"),
                       ("how much feed do the chickens have left?", "get_eggs"),
                       ("how much chicken feed is left?", "get_eggs")):
        assert _tool(said) == name, said


def test_nearby_words_stay_elsewhere():
    """Someone else forgetting, the store's hours, the dog's food and feed of no
    animal said are never these."""
    for said in ("what did my wife forget?", "what time does the store close?", "how much food does the dog have left?",
                 "how much feed is left?"):
        assert _tool(said) not in ("get_today", "list_grocery_list", "get_eggs"), said


def test_the_twentieth_reviews_cases():
    """An invoice only for a customer of his, by whole name words however short (never "Ann" as Joanne); his own
    size priced apart from the usual one a bought price is for; a bare "first project" is never the homestead's (a
    fresh review of 1133b99e and 9a8274a3)."""
    from core.assistant_domain_actions import _action_draft_invoice
    from core.assistant_plan_actions import buy_or_build

    orders = [E(order_id="o1", title="Walnut table", customer_id="c1", status="In progress", created_at="2026-12-01"),
              E(order_id="o2", title="Cutting board", customer_id="c2", status="In progress", created_at="2026-11-01"),
              E(order_id="o3", title="Bench", customer_id="c3", status="In progress", created_at="2026-10-01")]
    book = E(orders=orders, customers=[E(customer_id="c1", name="Joanne Smith"), E(customer_id="c2", name="Ann Lee"),
                                       E(customer_id="c3", name="Jo King")])
    for who, order_id in (("Ann", "o2"), ("Jo", "o3")):
        proposed = []
        actions = E(propose=lambda c, kind, p, got=proposed: got.append(p["order_id"]) or E(summary="Invoice"))
        _action_draft_invoice(E(actions=actions, business=book), {"order": who})
        assert proposed == [order_id], who
    nobody = _action_draft_invoice(E(actions=E(propose=None), business=book), {"order": "Al"})
    assert nobody.startswith("I don't see that order")
    ran = []
    context = E(business=book, assistant_actions=E(_actions={"draft_invoice": 1},
                                                   execute=lambda c, n, a: ran.append(a) or "card"))
    for said in ("invoice paid?", "invoice overdue", "send the invoice to Sarah's email"):
        assert assistant_turn._own_tool_reply(context, said) != "card", said
    assert assistant_turn._own_tool_reply(context, "send an invoice to Ann") == "card" and ran == [{"order": "Ann"}]
    shed = buy_or_build(E(), "should I buy or build a 12 by 16 shed?")
    assert shed.startswith("Yours as you said it: about ") and "Built (an 8 by 10 shed): about " in shed
    assert _tool("what's a good first project?") != "homestead_next"
