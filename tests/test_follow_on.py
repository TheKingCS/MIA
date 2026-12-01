"""
tests.test_follow_on
======================

What comes after one of her code answers, from that answer (core/follow_on.py and core/assistant_turn._then_reply, an
eleventh live sweep in one conversation, 2026-12-01): "how much would that cost?" after the hay, the rabbits, the
fruit trees or the hives is its cost; "make it a project" after a structure's cost starts its project at his size;
"add those materials to my list" then says they're on its needs list already, never the grocery list. And a
twelfth's: a generator's cost, what to preserve from the food plan, a part's price, "remind me to do that Saturday".
And a thirteenth's: debt-free in code, a winter's heat, barrels from gallons, more a month on his debts, "send them
a reminder" (invoice drafts for his yes) and "make more of those" (a build for his yes). And a fourteenth's: what's
next to plant, a coop's cost for the hens named, "how can I cut that?" after his loads.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*said):
    """A conversation of his messages."""
    return E(messages=[E(role="user", content=s) for s in said])


def test_his_follow_on_words_are_read():
    assert follow_on.kind("how much would that cost?") == "cost"
    assert follow_on.kind("what would that cost to set up?") == "cost"
    assert follow_on.kind("make it a project") == "project"
    assert follow_on.kind("add those materials to my shopping list") == "list"
    assert follow_on.kind("how much would a shed cost?") == ""


def test_the_hay_and_the_rabbits_are_priced_from_the_question_they_follow():
    hay = assistant_turn._then_reply(E(assistant_actions=None), _convo(
        "how much hay do I need for 2 goats for the winter?", "how much would that cost?"), "how much would that cost?")
    assert hay.startswith("The 1,380 lb of hay: 28 small squares at about $8 to $15 each is $224 to $420")
    rabbits = assistant_turn._then_reply(E(assistant_actions=None), _convo(
        "how many rabbits for meat for a family of 4?", "what would that cost to set up?"),
        "what would that cost to set up?")
    assert rabbits.startswith("Setting up 4 does (one spare) and 1 buck")


def test_make_it_a_project_then_the_list_never_goes_to_groceries():
    ran = []

    class Actions:
        _actions = {"start_plan_project": 1}

        def execute(self, context, name, args):
            ran.append((name, args))
            return 'Started the project "10 x 12 ft chicken coop".'

    context = E(assistant_actions=Actions())
    ask = "how much would a 10 by 12 chicken coop cost to build?"
    said = assistant_turn._then_reply(context, _convo(ask, "make it a project"), "make it a project")
    assert said.startswith("Started the project") and ran[0][0] == "start_plan_project"
    assert ran[0][1]["name"] == "chicken coop" and ran[0][1]["size"] == ask
    convo = E(messages=[E(role="user", content=ask), E(role="assistant", content="Materials for..."),
                        E(role="user", content="make it a project"),
                        E(role="assistant", content='Started the project "10 x 12 ft chicken coop".'),
                        E(role="user", content="add those materials to my list")])
    said = assistant_turn._then_reply(context, convo, "add those materials to my list")
    assert said.startswith("That's started already as 10 x 12 ft chicken coop") and len(ran) == 1


def test_a_project_only_follows_a_build_she_priced():
    """The review (2026-12-01): an iPad's cost, a recipe's or a repair's is never a project."""
    class Actions:
        _actions = {"start_plan_project": 1}

        def execute(self, context, name, args):
            raise AssertionError("never started")

    for ask in ("what would an ipad cost?", "how much would it cost to make pad thai for 4?",
                "how much would it cost to repair a 10x12 deck?"):
        assert assistant_turn._then_reply(E(assistant_actions=Actions()), _convo(ask, "make it a project"),
                                          "make it a project") is None, ask


def test_a_cost_after_a_chat_is_never_hers():
    assert assistant_turn._then_reply(E(assistant_actions=None), _convo("I had a rough day", "how much would that cost?"),
                                      "how much would that cost?") is None


def test_the_twelfth_sweeps_follow_ons(monkeypatch):
    """A generator's cost from its sized answer, what to preserve from the food plan, a part's price from what she
    just made, and "remind me to do that Saturday" titled from the question it follows."""
    context = E(assistant_actions=None)
    said = assistant_turn._then_reply(context, _convo("what size generator do I need?", "how much would that cost?"),
                                      "how much would that cost?")
    assert said.startswith("A portable generator around 2,000 running watts: about $400 to $1,100")
    said = assistant_turn._then_reply(context, _convo("how much should I plant to feed my family of 4?",
                                                      "what should I preserve from that?"),
                                      "what should I preserve from that?")
    assert said.startswith("To put by a year's worth for 4 people")
    made = E(messages=[E(role="user", content="make me a seed starting pot"),
                       E(role="assistant", content="Made seed-starting-pot.stl: about 36m to print and about 19 g of "
                                                   "filament (6.5 m)."),
                       E(role="user", content="how much should I sell it for?")])
    said = assistant_turn._then_reply(context, made, "how much should I sell it for?")
    assert said.startswith("It costs about $1.06 to make: $0.38 of plastic (a typical spool price), $0.18 of "
                           "printer time")
    ran = []

    class Actions:
        _actions = {"add_calendar_event": 1}

        def execute(self, c, name, args):
            ran.append((name, args))
            return "added"

    assistant_turn._then_reply(E(assistant_actions=Actions()), _convo("what should I plant this month?",
                                                                     "remind me to do that saturday"),
                               "remind me to do that saturday")
    assert ran[0][1]["title"] == "Follow up on: what should I plant this month" and ran[0][1]["date"]
    assert assistant_turn._reminder_reply(E(), "remind me to do that saturday") is None


def test_a_reminder_about_that_keeps_its_time_and_follows_a_real_question():
    """The review (2026-12-01): "Saturday at 3pm" keeps its time, "ok thanks" is never what "that" is."""
    ran = []

    class Actions:
        _actions = {"add_calendar_event": 1}

        def execute(self, c, name, args):
            ran.append(args)
            return "added"

    context = E(assistant_actions=Actions())
    assistant_turn._then_reply(context, _convo("what should I plant this month?", "ok thanks",
                                               "remind me to do that saturday at 3pm"),
                               "remind me to do that saturday at 3pm")
    assert ran[0]["title"] == "Follow up on: what should I plant this month" and ran[0]["time"] == "15:00"
    assert assistant_turn._then_reply(context, _convo("ok thanks", "remind me to do that saturday"),
                                      "remind me to do that saturday") is None


def test_the_thirteenth_sweeps_answers():
    """Debt-free in code (never the months saved said as the months left), a winter's heat after the heat
    comparison, and barrels from any answer in gallons."""
    from core import debt_math

    debt = E(name="Visa", balance=2000.0, minimum_payment=100.0, interest_rate=20.0, promo_rate=None,
             promo_until="", debt_type="Credit Card")
    budget = E(debt_payoff_priority=lambda: [E(debt=debt)])
    said = debt_math.say_debt_free(E(budget=budget), 300.0)
    assert said.startswith("At the minimums ($100.00 a month): debt-free in") and "months sooner" in said
    winter = assistant_turn._then_reply(E(assistant_actions=None), _convo("what's the cheapest way to heat my house?",
                                                                          "how much would that be for the winter?"),
                                        "how much would that be for the winter?")
    assert winter.startswith("A winter's heat, for a house using 40 to 80 million BTU: natural gas about $632")
    water = E(messages=[E(role="user", content="how much water should I store?"),
                        E(role="assistant", content="Store 120 gallons: a gallon of water a person a day."),
                        E(role="user", content="how many 55 gallon barrels is that?")])
    said = assistant_turn._then_reply(E(assistant_actions=None), water, "how many 55 gallon barrels is that?")
    assert said.startswith("120 gallons is 3 containers of 55 gallons (the last one part full)")
    assert assistant_turn._then_reply(E(assistant_actions=None), _convo("how much is my rent?",
                                                                        "what if I paid 200 more a month?"),
                                      "what if I paid 200 more a month?") is None


def test_more_on_his_debts_only_follows_her_debt_free_answer_and_never_a_lump_sum():
    """The review (2026-12-01): after a mortgage question, a lump sum, a whole payment or one debt named, it's the
    plan's or the model's; with no minimums recorded, she says so, never a billion dollars saved."""
    from core import debt_math

    for words in ("what if I put 1000 on the loan?", "what if I paid 500 a month?",
                  "what if I paid 300 more a month on the card?"):
        assert follow_on.kind(words) == "", words
    assert assistant_turn._then_reply(E(assistant_actions=None), _convo("how much do I owe on my mortgage?",
                                                                        "what if I paid 300 more a month?"),
                                      "what if I paid 300 more a month?") is None
    debt = E(name="Visa", balance=2000.0, minimum_payment=0.0)
    budget = E(debt_payoff_priority=lambda: [E(debt=debt)])
    assert debt_math.say_debt_free(E(budget=budget)).startswith("No minimum payments recorded")
    gen = E(messages=[E(role="user", content="how long will 400 gallons of propane run the generator?"),
                      E(role="assistant", content="400 gallons of propane runs it about 800 hours."),
                      E(role="user", content="how many 55 gallon drums is that?")])
    assert assistant_turn._then_reply(E(assistant_actions=None), gen, "how many 55 gallon drums is that?") is None


def test_send_them_a_reminder_and_make_more_of_those():
    """"Send them a reminder" after "who owes me?" puts an invoice draft up for each delivered unpaid order (never
    sent; nobody owing says so), and "make more of those" after his best seller a build of its recipe for his yes;
    "what sold the most" is counted from his sales, never the model's guess."""
    from datetime import date

    from core import money_periods, receivables

    assert receivables.chase(E(business=None)).startswith("There are no orders here yet")
    cards = []

    class Actions:
        def propose(self, context, kind, params):
            cards.append((kind, params))
            return E(summary=f"Draft the invoice for {params}")

    order = E(order_id="o1", title="Walnut table", status="Delivered", price=400.0, due_date="2026-11-01",
              customer_id="")
    book = E(orders=[order], customers=[])
    import core.business_actions as ba

    old = ba._paid
    ba._paid = lambda c, o: 0.0
    try:
        said = receivables.chase(E(business=book, actions=Actions()), date(2026, 12, 1))
    finally:
        ba._paid = old
    assert cards == [("order.invoice", {"order_id": "o1"})] and said.endswith("nothing is sent until you press Send.")
    ledger = E(all_revenue=lambda: [E(product_id="p1", quantity_sold=3, amount=120.0, date="2026-06-01")])
    recipe = E(recipe_id="r1", product_id="p1", name="Cutting Board")
    more = money_periods.make_more(E(ledger=ledger, craft_recipes=E(all_recipes=lambda: [recipe]), products=None,
                                     actions=Actions()), date(2026, 12, 1))
    assert cards[-1] == ("craft.start", {"recipe_id": "r1", "times": 1}) and "waiting for your yes" in more
    assert assistant_turn._BEST_SELLER.match("what sold the most this year?")


def test_the_fourteenth_sweeps_follow_ons():
    """What's next to plant when nothing's due yet, a coop's cost for the hens the conversation named, and "how can I
    cut that?" after the biggest loads."""
    from datetime import date

    from core import planting_now

    coming = planting_now.coming_up(date(2027, 4, 20), date(2026, 12, 1))
    assert coming and all(x["days"] > planting_now.DUE_DAYS for x in coming)
    convo = E(messages=[E(role="user", content="how many chickens do I need for a dozen eggs a week?"),
                        E(role="assistant", content="For 12 eggs a week, about 3 hens: ..."),
                        E(role="user", content="how big a coop for them?"),
                        E(role="assistant", content="Inside the coop about 3 to 4 sq ft a bird"),
                        E(role="user", content="how much would that cost to build?")])
    said = assistant_turn._then_reply(E(assistant_actions=None), convo, "how much would that cost to build?")
    assert said.startswith("Materials for the 4 x 4 ft chicken coop for 3 hens")
    cut = assistant_turn._then_reply(E(assistant_actions=None), _convo("what's using the most power?",
                                                                       "how can I cut that?"), "how can I cut that?")
    assert "biggest loads" in cut
    assert assistant_turn._then_reply(E(assistant_actions=None), _convo("my brake hose is too long",
                                                                        "how can I cut that?"),
                                      "how can I cut that?") is None


def test_next_month_counts_from_today_and_the_coop_takes_his_own_count(monkeypatch):
    """The review (2026-12-01): "what about next month?" says what falls in next month with the days from today, and
    a coop's cost is for the hens his own question names, never an earlier answer's; meat birds and huge flocks aren't
    the layers' calculator."""
    from datetime import date

    from core import planting_now

    monkeypatch.setattr(planting_now, "_frost", lambda c, t: date(2027, 4, 20))
    said = planting_now.say_next_month(E(), date(2027, 1, 15))
    assert said.startswith("In February (your last frost is Apr 20): Leeks: start indoors in 25 days (Feb 9)")
    convo = E(messages=[E(role="user", content="how many hens for eggs?"), E(role="assistant", content="about 3 hens"),
                        E(role="user", content="how big a coop for 12 chickens?"),
                        E(role="assistant", content="Inside about 4 sq ft a bird"),
                        E(role="user", content="how much would that cost to build?")])
    said = assistant_turn._then_reply(E(assistant_actions=None), convo, "how much would that cost to build?")
    assert said.startswith("Materials for the 6 x 8 ft chicken coop for 12 hens")
    meat = E(messages=[E(role="user", content="how big a coop for 40 meat birds?"),
                       E(role="assistant", content="about 3 hens"),
                       E(role="user", content="how much would that cost to build?")])
    assert assistant_turn._then_reply(E(assistant_actions=None), meat, "how much would that cost to build?") is None
    assert follow_on.coop_cost(E(), 5000) is None
