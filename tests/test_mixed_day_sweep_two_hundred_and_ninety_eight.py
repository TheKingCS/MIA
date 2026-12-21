"""
tests/test_mixed_day_sweep_two_hundred_and_ninety_eight.py — mixed day sweep 298, the shop's stock and shows.

What it is: the fixes from the shop sentences sweep 297 left with the model. What it does: checks that "what's low
in stock" lists products with LOW_LEFT or fewer and materials at their reorder levels (or says nothing is low), that
"when is the next craft fair" gives the first upcoming market day, festival or selling event (or says there's none),
and that "add an order for a bench for Mike" adds Mike as a customer first when the bench is his product, but never
for something he doesn't make. How: the patterns and the pure helpers with stand-in stores, and _own_tool_reply with
a recorder for the actions run.
"""

from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn, maker_marketing


def _product(name, left):
    """A stand-in product with that many in stock."""
    return SimpleNamespace(name=name, quantity_in_stock=left, product_id=name.lower())


def _material(name, on_hand, level):
    """A stand-in material with its amount on hand and reorder level."""
    return SimpleNamespace(name=name, quantity_on_hand=on_hand, reorder_threshold=level, unit="lb")


def test_low_stock_questions_are_recognised():
    for said in ("what's low in stock", "what is out of stock?", "what am I low on in the shop",
                 "are we low on any stock", "what's running low in inventory"):
        assert assistant_turn._LOW_STOCK_ASK.match(said), said
    assert not assistant_turn._LOW_STOCK_ASK.match("what's low in the fridge")


def test_low_stock_lists_products_and_materials():
    context = SimpleNamespace(
        products=SimpleNamespace(all_products=lambda: [_product("Quillbench", 0), _product("Quilltwine bowl", 2),
                                                       _product("Quillstool", 9)]),
        materials=SimpleNamespace(all_materials=lambda: [_material("Quillglue", 1, 2), _material("Walnut", 40, 5)]))
    said = assistant_turn._low_stock(context)
    assert said.startswith("Out of stock: Quillbench. Low: Quilltwine bowl (2 left).")
    assert "Quillglue" in said and "Quillstool" not in said and "Walnut" not in said


def test_nothing_low_is_said_so():
    context = SimpleNamespace(products=SimpleNamespace(all_products=lambda: [_product("Quillstool", 9)]),
                              materials=None)
    assert assistant_turn._low_stock(context).startswith("Nothing's low")


def test_next_show_questions_are_recognised():
    for said in ("when is the next craft fair", "when's our next market?", "what's the next festival"):
        assert assistant_turn._NEXT_SHOW_ASK.match(said), said
    assert not assistant_turn._NEXT_SHOW_ASK.match("when is the next full moon")


def test_the_next_show_is_the_first_coming_up():
    today = date(2026, 12, 21)
    soon = today + timedelta(days=7)
    later = today + timedelta(days=20)
    context = SimpleNamespace(business=SimpleNamespace(markets=[
        SimpleNamespace(date=later.isoformat(), place="Quillbench Square", market_id="m2"),
        SimpleNamespace(date=soon.isoformat(), place="Quilltwine Hall", market_id="m1")]), festivals=None, calendar=None)
    said = maker_marketing.next_text(context, today)
    assert said == "Next: Quilltwine Hall, Monday, December 28 (in 7 days). Then 1 more this month."
    empty = SimpleNamespace(business=None, festivals=None, calendar=None)
    assert maker_marketing.next_text(empty, today).startswith("No market day, festival or selling event")


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    _actions = {"add_order": 1, "add_customer": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context():
    """A stand-in context with no customers, one product (the Quillbench) and a recorder for the actions run."""
    return SimpleNamespace(assistant_actions=_Recorder(), business=SimpleNamespace(customers=[], orders=[]),
                           products=SimpleNamespace(all_products=lambda: [_product("Quillbench", 3)]))


def test_an_order_of_his_product_adds_the_customer_first():
    context = _context()
    assistant_turn._own_tool_reply(context, "add an order for a quillbench for Mike")
    assert [n for n, _ in context.assistant_actions.ran] == ["add_customer", "add_order"]


def test_an_order_of_something_he_doesnt_make_adds_no_customer():
    context = _context()
    assistant_turn._own_tool_reply(context, "add an order for 2 bags of feed for Mike")
    assert "add_customer" not in [n for n, _ in context.assistant_actions.ran]
