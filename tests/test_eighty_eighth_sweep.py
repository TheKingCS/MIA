"""
tests.test_eighty_eighth_sweep
================================

A buying sweep (2026-12-02): "how much does a cow cost?", "how much are chicks?", "how much do bees cost?", "how much
does a tractor cost?", "how much does a 7000 watt generator cost?", "how much does a septic system cost?" and "how
much does it cost to keep a chicken?" each went to the model; now each is a typical price from a table in code
(core/buying_prices), a generator's by the watts said, keeping hens by the number said, while a goat's or a pig's
stays the farm table's and a cord of wood the firewood's. And its fresh review's cases: beef shares, parts,
services, weights and other words' matches never these prices, generator sizes read, cattle at 2026's prices. And
"save up for that" after a purchase: a generator with its switch, a table of choices asked which (the row he
named, chicks a flock's worth), keeping hens a running cost, US figures outside the US never a goal.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, buying_prices


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_each_purchase_by_its_words():
    """Each routed and answered from its row (cattle at 2026's prices, a 7000 watt generator in the 3,500 to 8,000
    band); the rest stay with their own tables or the model."""
    for words, start in (("how much does a cow cost?", "For cattle: a weaned feeder calf $1,600 to $2,600"),
                         ("how much are chicks?", "For chicks: a straight-run day-old chick $3 to $5"),
                         ("how much do bees cost?", "For bees: a 3 lb package with a queen $150 to $225"),
                         ("how much does a solar panel cost?", "For solar panels: a 400 watt panel $100 to $250"),
                         ("how much does a septic system cost?", "For a septic system: a conventional tank"),
                         ("how much does a tractor cost?", "For a tractor: a new subcompact"),
                         ("how much does a chainsaw cost?", "For a chainsaw: a homeowner saw"),
                         ("how much does a 7000 watt generator cost?", "A portable generator, 3,500 to 8,000 watts: "
                                                                       "about $600 to $1,200"),
                         ("how much does a 20 kw generator cost?", "A standby generator, about 14 to 26 kW")):
        assert buying_prices.say(E(), words).startswith(start), words
        assert _route(words) == ("buying_price", True), words
    assert "Installed with its automatic transfer switch, about $9,000 to $15,000" in buying_prices.say(
        E(), "how much does a 20 kw generator cost?")
    for words, route in (("how much does a goat cost?", "farm_price"), ("how much does a pig cost?", "farm_price"),
                         ("how much is a cord of firewood?", "firewood_price")):
        assert _route(words) == (route, True), words
    for words in ("how much does a generator cost to run?", "how much does a lawn tractor cost?",
                  "how much is my truck worth?", "how much does a chicken coop cost?", "how much does a generator cost?"):
        assert buying_prices.say(E(), words) is None, words


def test_keeping_hens_by_the_number_said():
    """A hen's year in feed and the rest, times the hens said."""
    one = buying_prices.say(E(), "how much does it cost to keep a chicken?")
    assert one.startswith("Keeping a laying hen runs about $37 to $60 a year: about 90 lb of layer feed")
    twelve = buying_prices.say(E(), "how much does it cost to keep 12 hens a year?")
    assert twelve.startswith("Keeping 12 laying hens runs about $444 to $726 a year: about 1,080 lb")
    assert _route("how much does it cost to keep 12 hens a year?") == ("buying_price", True)


def test_the_review_of_the_buying_round():
    """The fresh review's cases (2026-12-02): a beef share stays the farm table's; a calf muscle, a jersey sweater, a
    vet visit, the skin's hives and bumble bees are never these prices; a part or a service (a tractor tire, a chain,
    a septic pumping) and what a thing weighs, makes or eats are never its price, even called as the tool; "7.5 kw"
    and "a 22kw generac" read, a 4000 watt one said as 3,500 to 8,000; hens by "how much do 6 chickens cost a year";
    cattle at 2026's prices; a US figure written as US dollars outside the US."""
    for words, route in (("how much does a quarter cow cost?", "farm_price"), ("how much is half a cow?", "farm_price")):
        assert _route(words) == (route, True), words
    for words in ("how much is angus beef?", "how much is calf muscle surgery?", "how much does a jersey sweater cost?",
                  "how much is a vet visit for a cow?", "how much is hives medication?", "how much are hives?",
                  "how much do bumble bees cost?", "how much does a tractor tire cost?",
                  "how much does a chainsaw chain cost?", "how much is septic tank pumping?",
                  "how much does a solar panel weigh?", "how much does a solar panel produce?",
                  "how much does a cow eat?", "how much does it cost to butcher a cow?", "how much is my tractor payment?",
                  "how much does a 2000 watt solar generator cost?", "how much does it cost to keep 0 hens?"):
        assert buying_prices.say(E(), words) is None, words
    assert buying_prices.say(E(), "how much does a 7.5 kw generator cost?").startswith("A portable generator")
    assert _route("how much does a 7.5 kw generator cost?") == ("buying_price", True)
    assert buying_prices.say(E(), "how much does a 22kw generac cost?").startswith("A standby generator")
    assert buying_prices.say(E(), "how much does a 4000 watt generator cost?").startswith(
        "A portable generator, 3,500 to 8,000 watts")
    six = buying_prices.say(E(), "how much do 6 chickens cost a year?")
    assert six.startswith("Keeping 6 laying hens") and _route("how much do 6 chickens cost a year?") == (
        "buying_price", True)
    assert "a weaned feeder calf $1,600 to $2,600" in buying_prices.say(E(), "how much does a cow cost?")
    assert buying_prices.say(E(), "how much is a nuc?").startswith("For bees")
    import core.region as region

    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        abroad = buying_prices.say(E(), "how much does a cow cost?")
    finally:
        region.country_of = real
    assert "US$1,600 to US$2,600" in abroad and "in US dollars" in abroad


def test_save_up_for_a_purchase():
    """After a generator's price, "save up for that" is a goal with its transfer switch (a standby one installed);
    after a table of choices (a cow, a tractor) she asks which, with the first choice's figure as the example
    (core/follow_on.priced_total and savings_args)."""
    from core import follow_on

    class _Actions:
        """The savings tool and the purchase route, recorded."""

        _actions = {"add_savings_goal": 1, "buying_price": 1}

        def __init__(self):
            """Nothing run yet."""
            self.ran = []

        def execute(self, context, name, args):
            """Records the call."""
            self.ran.append((name, args))
            return "Started."

    def then(question):
        """Her reply to "save up for that" after `question`, and the calls made."""
        context = E(assistant_actions=_Actions())
        convo = E(messages=[E(role="user", content=question), E(role="assistant", content="..."),
                            E(role="user", content="save up for that")])
        return assistant_turn._then_reply(context, convo, "save up for that"), context.assistant_actions.ran

    said, ran = then("how much does a 7000 watt generator cost?")
    assert ran == [("add_savings_goal", {"name": "a portable generator (3,500 to 8,000 watts) and its transfer switch",
                                         "amount": 1700.0})]
    said, ran = then("how much does a 22kw generac cost?")
    assert ran == [("add_savings_goal", {"name": "a standby generator, installed", "amount": 15000.0})]
    said, ran = then("how much does a tractor cost?")
    assert said == ('Which one? Say it with its amount, like "I want to save $25,000 for a new subcompact (about 20 '
                    'to 25 hp)".') and not ran
    assert follow_on.kind("save up for that") == "save"


def test_the_review_of_saving_for_a_purchase():
    """The fresh review's cases (2026-12-02): the row his question named is the example ("a bred heifer", "a used
    tractor"); chicks a flock's worth, never a $5 goal; keeping hens is a running cost, never a goal; a "whole house"
    generator is a standby one; outside the US, US figures are said as US dollars and his own amount asked, never
    his sign on them nor a goal made."""
    import core.region as region

    class _Actions:
        """The savings tool and the purchase route, recorded."""

        _actions = {"add_savings_goal": 1, "buying_price": 1}

        def __init__(self):
            """Nothing run yet."""
            self.ran = []

        def execute(self, context, name, args):
            """Records the call."""
            self.ran.append((name, args))
            return "Started."

    def then(question):
        """Her reply to "save up for that" after `question`, and the calls made."""
        context = E(assistant_actions=_Actions())
        convo = E(messages=[E(role="user", content=question), E(role="assistant", content="..."),
                            E(role="user", content="save up for that")])
        return assistant_turn._then_reply(context, convo, "save up for that"), context.assistant_actions.ran

    assert then("how much does a bred heifer cost?")[0].endswith('"I want to save $4,500 for a bred heifer".')
    assert then("how much is a used tractor?")[0].endswith('"I want to save $25,000 for a used compact".')
    assert then("how much are chicks?")[0] == ('Those are a few dollars each; for 25, say "I want to save $125 for 25 '
                                               'chicks".')
    said, ran = then("how much does it cost to keep 12 laying hens?")
    assert said.startswith("That's a yearly running cost, about $726 a year") and not ran
    said, ran = then("how much does a 10kw whole house generator cost?")
    assert ran and ran[0][1]["name"] == "a standby generator, installed"
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        cow, ran_cow = then("how much does a cow cost?")
        gen, ran_gen = then("how much does a 7000 watt generator cost?")
    finally:
        region.country_of = real
    assert cow.startswith("Those were US figures (about US$2,600 for a weaned feeder calf)") and not ran_cow
    assert gen.startswith("That was a US figure (about US$1,700") and not ran_gen
    assert "£" not in cow + gen
