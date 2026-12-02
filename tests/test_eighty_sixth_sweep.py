"""
tests.test_eighty_sixth_sweep
===============================

A feed and buying sweep (2026-12-02): "how much feed do 10 chickens eat a month?" had been one hen's figures and "how
much will 3 pigs eat to butcher weight?" the model's; now a flock's feed is worked out for the number said, or his
own hens (core/animal_facts.feed_for), in pounds and 50 lb bags, and pigs to butcher weight are the pig plan's. And "add that to my shopping list" after a feed,
hay or seed amount puts it on the grocery list, read from her answer to that question (core/follow_on.shopping_items
through core/assistant_turn._then_reply), never from whatever she said since, and a build's materials stay the
project's. And its fresh review's cases: "add it to my grocery list", bags rounded up, thousands of bales, nothing
of 0, one pig, the number he says first; a day's hay asks how long, and the list says the amount it added.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import animal_facts, assistant_turn, follow_on


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_grocery_item tool, recorded."""

    _actions = {"add_grocery_item": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and says it as the tool would."""
        self.ran.append((name, args))
        return "Added " + ", ".join(args["items"]) + " to the grocery list."


def test_feed_for_the_number_said_or_his_flock():
    """Ten hens' month in pounds and bags; two hens half a bag; his own 12 hens; one hen and no number still the one
    hen's figures; three pigs to butcher weight the pig plan's."""
    ten = animal_facts.say(E(), "how much feed do 10 chickens eat a month?")
    assert ten.startswith("For 10 laying hens: about 2.5 lb of layer feed a day, 75 lb a month (about 1 1/2 bags of 50 lb)")
    assert "(about half a 50 lb bag)" in animal_facts.say(E(), "how much feed do 2 hens eat?")
    mine = E(flock=E(flocks=[E(hens=8), E(hens=4)]))
    assert animal_facts.say(mine, "how much feed does my flock eat?").startswith("For your 12 hens: about 3 lb")
    assert animal_facts.say(E(), "how much feed does a hen eat?").startswith("A laying hen eats about 1/4 lb")
    assert animal_facts.say(E(), "how much feed does my flock eat?").startswith("A laying hen eats")
    for words in ("how much feed does a pig eat to butcher weight?", "how much feed does my flock eat?",
                  "how much feed do 10 chickens eat a month?"):
        assert _route(words) == ("animal_facts", True), words
    assert _route("how much will 3 pigs eat to butcher weight?") == ("pig_plan", True)


def test_add_that_to_my_shopping_list():
    """Feed, hay and seed potatoes onto the grocery list in what's bought (a month's bags only when a month takes one);
    after anything else, never; a build's materials never read as feed."""
    for answer, items in (
            (animal_facts.say(E(), "how much feed do 10 chickens eat a month?"),
             ["2 bags of layer feed (50 lb, a month's)"]),
            (animal_facts.say(E(), "how much feed do 2 hens eat?"), ["1 bag of layer feed (50 lb)"]),
            ("2 pigs raised from an 8-week feeder to about 250 lb eat about 1,450 lb of hog feed in all (725 lb a pig)",
             ["29 bags of hog feed (50 lb)"]),
            ("For 2 goats at 4 lb a day, for 150 days: about 1,380 lb of hay, with 15% added for what's wasted: 28 small "
             "square bales at 50 lb or 1.4 round bales at 1,000 lb.", ["28 small square bales of hay"]),
            ("For 100 feet of row: about 10 lb of seed potatoes, cut to pieces", ["10 lb seed potatoes"])):
        assert follow_on.shopping_items(answer) == items, answer
    assert follow_on.shopping_items("Materials for a 10 x 12 ft chicken coop: 14 2x4s ...") is None
    for words in ("add that to my shopping list", "put the feed on my grocery list", "add them to the shopping list"):
        assert follow_on.kind(words) in ("shop", "list"), words
    ask = "how much feed do 10 chickens eat a month?"
    context = E(assistant_actions=_Actions())
    said = animal_facts.say(E(), ask)
    out = assistant_turn._then_reply(context, _convo(ask, said, "add that to my shopping list"),
                                     "add that to my shopping list")
    assert out == "Added 2 bags of layer feed (50 lb, a month's) to the grocery list."
    # read from her answer to that question, even with a follow-on between
    convo = _convo(ask, said, "how much would that cost?", "About $40.", "put the feed on my grocery list")
    assert assistant_turn._then_reply(context, convo, "put the feed on my grocery list").startswith("Added 2 bags")
    other = E(assistant_actions=_Actions())
    assert assistant_turn._then_reply(other, _convo("how big a coop for 6 hens?", "About 24 square feet.",
                                                    "add that to my shopping list"), "add that to my shopping list") is None
    assert not other.assistant_actions.ran


def test_the_review_of_the_feed_round():
    """The fresh review's cases (2026-12-02): "add it to my grocery list" is the shopping list's, never a machine named
    "grocery list"; bags rounded up from the month's pounds (8 hens' 60 lb is 2 bags), the half kept in the pounds;
    1,725 bales whole; nothing of 0; one pig's feed; a number he says before his own flock's; days under one said so;
    "remind me when it's time" past a frost question only when that line gave his frost date."""
    for words in ("add it to my shopping list", "add it to my grocery list", "can you add that to my shopping list?",
                  "add that to the shopping list please"):
        assert follow_on.kind(words) == "shop", words
    eight = animal_facts.say(E(), "how much feed do 8 hens eat a month?")
    assert "60 lb a month (about 1 1/2 bags of 50 lb)" in eight
    assert follow_on.shopping_items(eight) == ["2 bags of layer feed (50 lb, a month's)"]
    assert "52.5 lb a month" in animal_facts.say(E(), "how much feed do 7 hens eat a month?")
    assert "less than a day" in animal_facts.say(E(), "how much feed do 400 hens eat?")
    assert follow_on.shopping_items("For 20 cows, hay: 1,725 small square bales at 50 lb") == [
        "1,725 small square bales of hay"]
    assert follow_on.shopping_items("For a goat, hay: 0 small square bales at 50 lb") is None
    assert follow_on.shopping_items("For 4 feet of row: about 0 lb of seed potatoes") is None
    assert follow_on.shopping_items("A pig raised from an 8-week feeder to about 250 lb eats about 725 lb of hog feed "
                                    "in all") == ["15 bags of hog feed (50 lb)"]
    mine = E(flock=E(flocks=[E(hens=12)]))
    assert animal_facts.say(mine, "how much feed do 25 hens in my flock eat?").startswith("For 25 laying hens")
    from tests.test_eighty_fifth_sweep import _context, _convo as convo
    for between, made in (("will frost kill my tomatoes?", False), ("my last frost is April 20", True)):
        context = _context()
        said = assistant_turn._then_reply(context, convo("when should I start my tomato seeds?", "x", between, "y",
                                                         "remind me when it's time"), "remind me when it's time")
        assert bool(context.assistant_actions.ran) == made and (said is not None) == made, between


def test_a_days_hay_and_the_amount_said_back():
    """After a day's hay, "add that" asks how long, never the 150-day winter her answer also gave; the winter's hay
    still goes on; the grocery list says the amount it added (core/assistant_domain_actions, the review)."""
    day = ("About 25 lb of hay a day (1 cow at 25 lb a day). For a 150-day winter: about 4,312 lb with 15% added for "
           "what's wasted, 86 small square bales at 50 lb or 4.3 round bales at 1,000 lb.")
    assert follow_on.shopping_items(day, "how much hay does a cow eat a day?").startswith("That was a day's hay")
    assert follow_on.shopping_items(day, "how much hay for a cow for the winter?") == ["86 small square bales of hay"]
    context = E(assistant_actions=_Actions())
    ask = "how much hay does a cow eat a day?"
    out = assistant_turn._then_reply(context, _convo(ask, day, "add it to my shopping list"), "add it to my shopping list")
    assert out.startswith("That was a day's hay") and not context.assistant_actions.ran
