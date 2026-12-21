"""
tests/test_mixed_day_sweep_two_hundred_and_ninety_seven.py — mixed day sweep 297, the shop's orders and sales.

What it is: the fixes from putting everyday shop sentences through whole turns. What it does: checks that "what orders
do I have to ship", "do I have any orders" and "how many orders are waiting" reach list_orders; that "what sold this
week" is the sales question; that an order's price can be said with "dollars"; that "mark the cutting board order
shipped" marks it delivered by its title; and that "add an order for 2 birdhouses for Mike" reaches the order again
instead of stopping at the maker's commands. How: the patterns directly, and _own_tool_reply with a stand-in context
whose assistant_actions records what it runs.
"""

from types import SimpleNamespace

from core import assistant_turn, money_periods


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_everyday_order_questions_reach_list_orders():
    for said in ("what orders do I have to ship", "what orders do we have left to fill?", "do I have any orders",
                 "do we have any new orders today?", "how many orders are waiting", "how many orders do I have open"):
        assert _reaches("list_orders", said), said


def test_what_sold_this_week_is_the_sales_question():
    for said in ("what sold this week", "what has sold today?", "what did I sell yesterday"):
        assert money_periods.SOLD_ASK.match(said), said
    assert not money_periods.SOLD_ASK.match("what sold out at the store")


def test_an_order_price_said_with_dollars_is_kept():
    whole = assistant_turn._ORDER_ORDERED.match("Sarah ordered a cutting board for 40 dollars")
    assert whole and whole.group("price") == "40"
    each = assistant_turn._ORDER_ORDERED.match("Sarah ordered 2 cutting boards for 40 dollars each")
    assert each and each.group("each") == "40"
    added = assistant_turn._ORDER_ADD.match("add an order for a cutting board for Mike for 45 dollars")
    assert added and (added.group("what"), added.group("who"), added.group("price")) == ("cutting board", "Mike", "45")


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    _actions = {"order_status": 1, "add_order": 1, "add_customer": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context():
    """A stand-in context with one customer, Mike, and a recorder for the actions run."""
    book = SimpleNamespace(customers=[SimpleNamespace(name="Mike Quillcraft", customer_id="c1")], orders=[])
    return SimpleNamespace(assistant_actions=_Recorder(), business=book)


def test_an_order_marked_shipped_by_what_it_is_for_is_delivered():
    found = assistant_turn._ORDER_MARK_THING.match("mark the cutting board order shipped")
    assert found and found.group("what") == "cutting board" and found.group("st") == "shipped"
    context = _context()
    reply = assistant_turn._own_tool_reply(context, "mark the cutting board order shipped")
    assert reply == "order_status"
    assert context.assistant_actions.ran[-1] == ("order_status", {"order": "cutting board", "status": "delivered"})


def test_adding_an_order_is_not_stopped_by_the_maker_commands():
    context = _context()
    assistant_turn._own_tool_reply(context, "add an order for 2 birdhouses for Mike")
    assert [n for n, _ in context.assistant_actions.ran][-1:] == ["add_order"]
