"""
tests.test_hundred_forty_fifth_sweep
======================================

His orders kept and marked by voice (a sweep, 2026-12-03): "add an order for 2 birdhouses for Mike" and "mark Mike's
order done" went to the model, which had no tool to keep an order. Now add_order keeps one (order.add, undoable): what
and how many, for a customer he has (else asked to add them first), the price said or his product's price times how
many (else asked, never guessed), and the day due; "Mike ordered 3 birdhouses" too, only for a customer of his. "Mark
Mike's order done" and "Mike picked up his order" are order_status, only for a customer of his. Its review's cases
(the twenty-first) are here too.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn
from core.assistant_business_voice_actions import _action_add_order


def _book():
    """Two customers and no orders."""
    return E(orders=[], customers=[E(customer_id="c1", name="Mike Smith"), E(customer_id="c2", name="Sarah Jones")])


def _context(ran, products=()):
    """A context whose actions record each proposal and run it, with his products."""
    def propose(context, kind, params, proposed_by=""):
        ran.append((kind, params))
        return E(proposal_id="p1")

    return E(business=_book(), products=E(all_products=lambda: list(products)),
             actions=E(propose=propose, approve=lambda c, pid: E(status="executed", result="Added.")))


_BIRDHOUSE = E(name="Birdhouse", base_price=25.0)
_BOARD = E(name="Cutting board", base_price=50.0)


def test_an_order_kept_from_his_words():
    """His product's price (by its whole name) times how many, the customer by name, the day due; a price said
    wins."""
    ran = []
    said = _action_add_order(_context(ran, [_BIRDHOUSE]), {"what": "birdhouses", "quantity": "2", "customer": "Mike"})
    assert said == "Added. (Say “undo that” to take it back.)"
    assert ran == [("order.add", {"title": "2 birdhouses", "customer_id": "c1", "quantity": 2, "price": 50.0})]
    ran.clear()
    _action_add_order(_context(ran), {"what": "cutting board", "quantity": "a", "customer": "sarah jones",
                                      "price": "45", "due": "2026-12-12"})
    assert ran == [("order.add", {"title": "Cutting board", "customer_id": "c2", "quantity": 1, "price": 45.0,
                                  "due_date": "2026-12-12"})]


def test_what_it_asks_rather_than_guess():
    """A customer he doesn't have, a thing that's no product of his with no price said, or no count are asked;
    nothing is kept."""
    ran = []
    assert _action_add_order(_context(ran), {"what": "bench", "customer": "Tom"}).startswith(
        "I don't have Tom as a customer yet")
    assert _action_add_order(_context(ran), {"what": "bench", "customer": "Mike"}).startswith(
        "What's the agreed price for bench?")
    assert _action_add_order(_context(ran), {"what": "bench", "customer": "Mike", "quantity": "lots"}) == "How many?"
    assert ran == []


def test_the_words_that_reach_them():
    """"Add an order ... for Mike" and "Mike ordered ..." (a product of his) read; "for the hens" and "Grandma ordered
    pizza" never; "mark Mike's order done" is Ready."""
    found = assistant_turn._ORDER_ADD.match("Add a new order for a cutting board for Sarah Jones for $45 due Friday")
    assert found.group("what") == "cutting board" and found.group("who") == "Sarah Jones"
    assert found.group("price") == "45" and found.group("due") == "Friday"
    ran = []
    context = E(business=_book(), products=E(all_products=lambda: [_BIRDHOUSE]), assistant_actions=E(_actions={"add_order": 1, "order_status": 1},
                                                      execute=lambda c, n, a: ran.append((n, a)) or "done"))
    assert assistant_turn._own_tool_reply(context, "Mike ordered 3 birdhouses") == "done"
    assert ran[-1] == ("add_order", {"what": "birdhouses", "quantity": "3", "customer": "Mike", "price": "", "each": "",
                                     "due": ""})
    for said in ("Grandma ordered pizza", "put in an order for chicken feed for the hens"):
        ran.clear()
        assert assistant_turn._own_tool_reply(context, said) != "done" and not ran, said
    assert assistant_turn._own_tool_reply(context, "mark Mike's order done") == "done"
    assert ran[-1] == ("order_status", {"order": "Mike", "status": "ready"})  # made, not yet handed over
    assert assistant_turn._own_tool_reply(context, "Mike picked up his order") == "done"
    ran.clear()
    assert assistant_turn._own_tool_reply(context, "mark Amazon's order delivered") != "done" and not ran


def test_the_twenty_first_reviews_cases():
    """When it was ordered is never its title; "at" a price is each; counts past ten and a dozen; a product only by its
    whole name; "next Friday" asked; a day after a name never part of it; "Mike ordered lunch" never an order; "what
    do I have this week" stays the calendar's (a fresh review of d8f68dea and 18b058df)."""
    for said, groups in (("Mike ordered 2 birdhouses yesterday", {"what": "birdhouses", "n": "2"}),
                         ("Mike ordered a birdhouse from me", {"what": "birdhouse"}),
                         ("Mike ordered 3 birdhouses at $25", {"each2": "25"}),
                         ("add an order for a dozen birdhouses for Mike", {"n": "a dozen"}),
                         ("add an order for a bench for Sarah tomorrow", {"who": "Sarah", "due": "tomorrow"})):
        found = assistant_turn._ORDER_ADD.match(said) or assistant_turn._ORDER_ORDERED.match(said)
        assert found and all(found.group(k) == v for k, v in groups.items()), said
    ran = []
    _action_add_order(_context(ran, [_BIRDHOUSE]), {"what": "birdhouses", "quantity": "3", "customer": "Mike",
                                                    "each": "25"})
    assert ran[-1][1]["price"] == 75.0
    _action_add_order(_context(ran, [_BIRDHOUSE]), {"what": "birdhouses", "quantity": "a dozen", "customer": "Mike"})
    assert ran[-1][1]["quantity"] == 12 and ran[-1][1]["price"] == 300.0
    ran.clear()
    assert _action_add_order(_context(ran, [_BOARD]), {"what": "serving board", "customer": "Sarah"}).startswith(
        "What's the agreed price")
    assert _action_add_order(_context(ran, [_BOARD]), {"what": "cutting board", "customer": "Sarah",
                                                       "due": "next friday"}).startswith("This coming Friday")
    assert ran == []
    context = E(business=_book(), products=E(all_products=lambda: [_BIRDHOUSE]),
                assistant_actions=E(_actions={"add_order": 1}, execute=lambda c, n, a: ran.append(n) or "done"))
    assert assistant_turn._own_tool_reply(context, "Mike ordered lunch for $12") != "done" and ran == []
    tool = (assistant_turn._own_tool_for(E(assistant_actions=None), "what do I have this week?") or (None,))[0]
    assert tool != "get_week"
