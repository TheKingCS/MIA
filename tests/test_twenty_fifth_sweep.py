"""
tests.test_twenty_fifth_sweep
===============================

A sweep (2026-12-01) of making money and producing: a log's board feet by the three log rules and what a sawmill
costs and earns (core/log_scale.py), and what homestead goods sell for (core/farm_prices.py), each of which went to
the model. Placeholder figures only.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, farm_prices, log_scale


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_the_log_rules_match_their_published_tables():
    assert round(log_scale.doyle(16, 16)) == 144
    assert abs(log_scale.scribner(16, 16) - 162) < 5
    assert abs(log_scale.international(16, 16) - 180) < 3
    assert log_scale.sizes("a 16 inch oak log 10 feet long") == (16.0, 10.0)
    said = log_scale.say(None, "how many board feet in a 16 inch oak log 10 feet long?")
    assert said.startswith("A 16 inch log 10 feet long: about 108 board feet by the International 1/4 inch rule")
    assert "as hardwood about $161 to $377" in said and "softwood" not in said
    assert log_scale.say(None, "how many board feet in this log?").startswith("Give me the log's small-end diameter")
    assert "a new portable band sawmill" in log_scale.sawmill(None).lower()


def test_a_farm_good_is_named_and_never_a_verb_a_child_or_a_store_price():
    for words, name in (("how much is a jar of honey worth?", "honey"), ("how much do microgreens sell for?",
                                                                          "microgreens"),
                        ("how much could I sell a goat for?", "goat"), ("how much do duck eggs sell for?", "duck eggs"),
                        ("what does a half a hog sell for?", "pork"), ("how much does honey sell for?", "honey")):
        assert farm_prices.named(words) == name, words
    for words in ("how much can I sell my kids for?", "how much is honey at walmart?", "how much is my truck worth?"):
        assert farm_prices.named(words) is None, words


def test_a_good_s_price_with_his_own_beside_it():
    """A good's typical prices, the price before its unit (a sweep: "about a loaf $8.00" read badly) and whole dollars
    without cents (a goat sweep, 2026-12-13), with his own."""
    context = E(products=E(all_products=lambda: [E(name="Wildflower Honey 1 lb", base_price=14.0)]))
    said = farm_prices.say(context, "how much is a jar of honey worth?")
    assert said.startswith("Honey usually sells for about $10 to $16 a 1 lb jar; $30 to $45 a quart (3 lb)")
    assert "Yours: Wildflower Honey 1 lb at $14.00." in said


def test_each_question_reaches_its_answer_and_near_misses_do_not():
    for words, name in (("how many board feet in a 16 inch log 10 feet long?", "log_board_feet"),
                        ("how much does a sawmill cost?", "sawmill_economics"),
                        ("how much can I make with a sawmill?", "sawmill_economics"),
                        ("how much is a jar of honey worth?", "farm_price")):
        assert _route(words) == name, words
    # price_my_goods comes first but its gate passes only his own recipes; farm_price's own pattern takes it
    farm = next(pattern for name, pattern, _ in assistant_turn._OWN_TOOLS if name == "farm_price")
    assert farm.search("what should I charge for a pint of jam?")
    assert _route("how much is a cord of firewood worth?") == "firewood_price"
    assert _route("how many board feet in ten 2x6s 8 feet long?") != "log_board_feet"


def test_the_review_s_cases_stay_fixed():
    """The sweep's review (2026-12-01): a good's word describing another thing is never the good; store prices stay
    out; a backlog or a log cabin is never a log to scale; feet and inches are a length."""
    for words in ("how much does an air fryer go for?", "how much does cough syrup sell for?",
                  "how much does goat feed cost?", "how much do honey extractors sell for", "how much is beef jerky worth",
                  "how much are easter eggs worth", "how much do eggs at the supermarket sell for?",
                  "how much does the garlic bread cost"):
        assert farm_prices.named(words) is None, words
    assert farm_prices.named("how much is half a cow worth?") == "beef"
    assert farm_prices.named("how much do eggs sell at a farm store?") == "eggs"
    assert farm_prices.say(None, "how much do eggs sell for").startswith("Eggs usually sell for")
    assert "cost floor" not in farm_prices.say(None, "how much could I sell a goat for?")
    for words in ("figure my backlog out", "scale a catalog", "how many board feet in a log cabin?"):
        assert _route(words) != "log_board_feet", words
    assert log_scale.sizes("an 8'6\" log 14 inches across") == (14.0, 8.5)
    assert _route("what does honey sell for at the farmers market?") == "farm_price"
