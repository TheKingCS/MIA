"""
tests.test_seventieth_sweep
=============================

A sweep of hard times (2026-12-02): a generator or small engine that won't start, a smoking wood stove, keeping warm
without power, boiling and storing water, a first aid kit (core/fix_rules), how cold or hot is too much for each
animal (core/animal_facts COLD and HEAT), and a well pump that won't stop (core/home_trouble), each where the model
had answered or a wrong answer came; and a fresh review's cases of the money round (a house, car or stocks sold never
side income's tax, a lumber store's boards never the farm table's, the cost to feed a pig never its price, fence
posts and welding rod never a job's rate, compost's yards never in scientific notation, firewood's rule abroad);
and the review of this round's own (a sump pump, a kitchen stove, a solar generator, a calf's cold).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import animal_facts, assistant_turn, fix_rules, home_trouble, money_rules, more_sums, service_rates


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_check_by_its_subject():
    """Each answer by what the words ask, routed; a computer and a generator's size never these, and a car the
    truck table's (a vehicle sweep, 2026-12-11)."""
    for words, start in (("what do I do if my generator won't start?", "A generator that won't start"),
                         ("why won't my generator start?", "A generator that won't start"),
                         ("why won't my chainsaw start?", "A small engine that won't start"),
                         ("my lawn mower won't start", "A small engine that won't start"),
                         ("why is my wood stove smoking?", "A stove smoking into the house"),
                         ("how do I keep my house warm without power?", "Keeping warm without power"),
                         ("how long should I boil water to make it safe?", "Bring clear water to a rolling boil"),
                         ("how long does stored water last?", "Store-bought bottled water"),
                         ("what should be in a first aid kit?", "A first aid kit for a homestead")):
        assert fix_rules.fix_rule(None, words).startswith(start), words
        assert _route(words) == ("fix_rule", True), words
    for words in ("why won't my computer start?", "is my generator big enough?"):
        assert _route(words) is None, words
    # a car's own answer since a vehicle sweep (2026-12-11), never the generator's
    assert _route("why won't my car start?") == ("truck_rule", True)
    assert "carbon monoxide" in fix_rules.fix_rule(None, "how do I keep my house warm without power?")


def test_too_cold_and_too_hot_by_animal():
    """Each animal's own, the young read as theirs; "kids" alone never (children)."""
    for words, start in (("how cold is too cold for goats?", "Healthy grown goats"),
                         ("how hot is too hot for chickens?", "Hens start to suffer above about 85 F"),
                         ("how hot is too hot for rabbits?", "Rabbits suffer above about 85 F"),
                         ("is it too cold for my pigs tonight?", "Pigs feel cold more than most"),
                         ("how cold is too cold for lambs?", "Sheep in full wool"),
                         ("how cold is too cold for calves?", "Cattle with a dry winter coat")):
        assert animal_facts.say(None, words).startswith(start), words
        assert _route(words) == ("animal_facts", True), words
    assert _route("how cold is too cold for kids?") is None


def test_a_pump_that_won_t_stop_is_its_own():
    """Never the no-water steps; the quit pump still is."""
    assert home_trouble.reply("my well pump keeps running, what's wrong?").startswith("A pump that won't stop")
    assert home_trouble.reply("the well pump quit").startswith("First, fill what you can")


def test_the_review_of_the_money_round():
    """The review's cases (2026-12-02)."""
    for words in ("how much tax do I owe on selling my house", "how much tax will I pay on selling my car",
                  "do i need to pay taxes on my stock sales", "how much sales tax do i collect on selling eggs",
                  "how much do boards cost at Home Depot", "how much are cedar boards for a fence",
                  "how much does it cost to feed a pig", "what's the usual rate for a fence permit",
                  "how much do people charge for fence posts", "what's the going rate for welding rod",
                  "what is the going rate for hauling hay"):
        assert _route(words) is None, words
    assert _route("how much tax do I owe on selling eggs?") == ("money_rule", True)
    assert _route("how much do people charge to build a fence?") == ("service_rate", True)
    big = more_sums.compost_needed(None, "how much compost for a 20000 sq ft field 2 inches deep")
    assert "123.5 cubic yards" in big and "e+" not in big
    assert more_sums.compost_needed(None, "how much compost for a 20x30 garden 6 inches deep").startswith("A layer")
    gb = SimpleNamespace(config=SimpleNamespace(get=lambda key, default=None: "GB" if key == "region.country" else default))
    firewood = money_rules.money_rule(gb, "do i need a permit to sell firewood")
    assert firewood.startswith("Selling firewood") and "food" not in firewood
    assert "typical US figures" in service_rates.rate(gb, "how much can I charge for mowing a lawn?")
    assert "15.3%" in money_rules.money_rule(None, "how much should I set aside for taxes on my side income?")


def test_an_emergency_fund_from_a_new_budget_s_own_days():
    """Two weeks logged are at least a month, never spread over three (the review)."""
    from datetime import date

    class Budget:
        """1,000 out over the last two weeks."""

        def total_expenses(self, start, end):
            """What went out."""
            return 1000.0

        def all_expenses(self):
            """The entries, the first two weeks back."""
            return [SimpleNamespace(date="2026-11-18"), SimpleNamespace(date="2026-12-01")]

    said = money_rules.emergency_fund(SimpleNamespace(budget=Budget()), "", today=date(2026, 12, 2))
    assert "1,013 a month" in said and "from the last 30 days logged" in said


def test_the_review_of_the_hard_times_round():
    """A bare "the pump" (a sump pump in the basement) never the well's steps; a kitchen stove's or a chimney's smoke
    never the wood stove checklist, which names a chimney fire; a solar, standby or electric machine never the gas
    checklist; bottled and tap water's keeping answered; "too cold out for" read; a dog never its gestation (its own cold answer since the pet sweep, 2026-12-10); a calf's
    cold from about 50 F; a brooder's heat (the review, 2026-12-02)."""
    for words in ("the pump keeps running", "the pump in the basement keeps running"):
        said = home_trouble.reply(words)
        assert said is None or "double breaker" not in said, words
    for words in ("why is my chimney smoking?", "why is the stove smoking?", "my solar generator won't start",
                  "my standby generator won't start", "my electric mower won't start", "my battery chainsaw won't start"):
        assert _route(words) is None, words
    assert "chimney fire" in fix_rules.fix_rule(None, "why is my wood stove smoking?")
    for words in ("how long does bottled water last?", "how long does tap water last?"):
        assert _route(words) == ("fix_rule", True), words
    assert animal_facts.say(None, "is it too cold out for my chickens?").startswith("Grown, feathered hens")
    # a dog has its own answer since the pet sweep (2026-12-10), never a livestock figure
    assert animal_facts.say(None, "how cold is too cold for my dog?").startswith("Too cold for a dog outside")
    assert "about 50" in animal_facts.say(None, "how cold is too cold for calves?")
    assert "95 F the first week" in animal_facts.say(None, "how cold is too cold for chicks?")
