"""
tests.test_eighteenth_sweep
=============================

The eighteenth live sweep (2026-12-01): "I want to start selling eggs" from his flock in code
(core/egg_sales.py), the hens a number of eggs takes reached in code, "sold 3 dozen eggs for $15" kept as egg sales
when there's no egg good, "got paid $1200" kept as income, "how much money did I make this month?" and "where did it
come from?" from all he took in (core/money_periods.made), and "what can I make with what's in my pantry?" as his
recipes, never the products plan; and a sale said with its buyer ("to Sarah") kept. Placeholder numbers only
(DEC-0002).
"""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace as E

from core import assistant_turn, egg_sales, follow_on, money_periods, question_plans
from core.flock import Entry, Flock

TODAY = date(2026, 12, 1)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_selling_eggs_and_the_hens_it_takes_reach_their_own_answers():
    for words, name in (("I want to start selling eggs", "start_selling_eggs"), ("how do I sell my eggs?",
                                                                                 "start_selling_eggs"),
                        ("how many hens would I need to sell 10 dozen a week?", "hens_for_eggs"),
                        ("what can I make with what's in my pantry?", "suggest_recipes"),
                        ("what should I make for dinner tonight", "suggest_recipes"),
                        ("how much money did I make this month?", "money_made")):
        assert _route(words) == name, words
    assert _route("how many hens do I have?") is None
    assert question_plans._not_for("products", "what can I make with what's in my pantry?")


def test_starting_to_sell_is_his_dozens_and_his_floor_price():
    flock = Flock(flock_id="f", name="Layers", hens=8)
    entries = [Entry(entry_id=str(i), flock_id="f", kind="eggs", date=(TODAY - timedelta(days=i)).isoformat(), count=6)
               for i in range(10)]
    entries.append(Entry(entry_id="feed", flock_id="f", kind="feed", date=TODAY.isoformat(), pounds=50, cost=18))
    context = E(flock=E(flocks=[flock], entries_for=lambda fid: entries))
    said = egg_sales.start_selling(context, TODAY)
    assert said.startswith("Your 8 hens laid 42 eggs in the last 7 days: about 3.5 dozen a week")
    assert "$3.60 in feed" in said and "$4.10 is your floor" in said and "state's rules" in said
    assert egg_sales.start_selling(E(flock=None), TODAY).startswith("There's no flock in MIA yet")


def test_what_he_took_in_is_his_income_by_source_and_the_shop():
    income = [E(entity_id="", date="2026-12-01", category="Salary", description="Paid", amount=1200.0),
              E(entity_id="", date="2026-12-01", category="Other", description="Egg sales: 3 dozen", amount=15.0),
              E(entity_id="biz", date="2026-12-01", category="Other", description="LLC", amount=999.0),
              E(entity_id="", date="2026-11-30", category="Salary", description="Paid", amount=300.0)]
    context = E(budget=E(all_income=lambda: income), ledger=E(total_revenue=lambda s, e: 80.0))
    said = money_periods.made(context, "how much did I make this month", TODAY)
    assert said.startswith("You took in $1,295.00 this month: Salary $1,200.00, the shop's sales $80.00, Egg sales "
                           "$15.00.")
    assert money_periods.made(context, "", TODAY, every=True).startswith("Where the $1,295.00 this month came from")
    assert follow_on.kind("where did it come from?") == "source"
    empty = E(budget=E(all_income=lambda: []), ledger=None)
    assert money_periods.made(empty, "", TODAY).startswith("Nothing logged as coming in this month")


def test_pay_and_egg_sales_said_are_kept_as_income():
    for words in ("got paid $1200", "I got paid $40 for the eggs today", "just got paid $1,200 yesterday"):
        assert assistant_turn._GOT_PAID.match(words), words
    assert assistant_turn._GOT_PAID.match("I got paid $40 for the eggs today").group("f") == "eggs"
    assert not assistant_turn._GOT_PAID.match("I got paid a compliment")
    found = assistant_turn._SOLD_ONE.match("sold 3 dozen eggs for $15")
    assert found and found.group("n") == "dozen eggs"


def test_the_review_s_cases_units_flocks_paychecks_and_the_products_plan():
    """The review (2026-12-01): an egg good's own unit, the good the words name when there are several, a pay that's
    his tracked paycheck marked received (never counted twice), pay said more ways, eggs to hatch never the hens
    sum, and real products questions still the products plan's."""
    goods = {"h": E(recipe_id="h", name="Hen Eggs", makes_unit="half-dozen"),
             "d": E(recipe_id="d", name="Duck Eggs", makes_unit="dozen")}
    ran = []
    actions = E(execute=lambda ctx, name, args: ran.append((name, args)) or "done")
    has = lambda name: True  # noqa: E731
    one = E(craft_recipes=E(all_recipes=lambda: [goods["h"]]), flock=E(flocks=[E(egg_recipe_id="h")]))
    assistant_turn._eggs_sold(one, actions, has, 36, 15.0)
    assert ran[-1] == ("sell_goods", {"item": "Hen Eggs", "quantity": 6.0, "amount": 15.0})
    two = E(craft_recipes=E(all_recipes=lambda: list(goods.values())),
            flock=E(flocks=[E(egg_recipe_id="d"), E(egg_recipe_id="h")]))
    assert assistant_turn._eggs_sold(two, actions, has, 36, 15.0).startswith("Which eggs were those")
    assistant_turn._eggs_sold(two, actions, has, 12, 6.0, "duck")
    assert ran[-1][1]["item"] == "Duck Eggs"
    for words in ("I got paid $50 to mow a lawn", "got paid $1200 but spent it all", "got paid $300 for 2 days of work"):
        assert assistant_turn._GOT_PAID.match(words), words
    assert assistant_turn._PAY_PERIOD.match("last week")
    assert _route("how many hens do I need for 50 eggs to hatch") is None
    assert not question_plans._not_for("products", "Which of my product recipes makes the most profit?")
    assert not question_plans._not_for("products", "What products could I make from what I have?")


def test_a_sale_said_with_its_buyer_is_kept_and_the_flock_s_month_reaches_the_feed_cost():
    """A sweep (2026-12-01): "I sold 2 dozen eggs to Sarah for $10" had gone to the model ("to Sarah"), and "how much
    does my flock cost me a month?" to the tools' costs."""
    found = assistant_turn._SOLD_ONE.match("I sold 2 dozen eggs to Sarah for $10")
    assert found and found.group("n") == "dozen eggs" and found.group("who") == "Sarah"
    assert _route("how much does my flock cost me a month?") == "feed_cost"
