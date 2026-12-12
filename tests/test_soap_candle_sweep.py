"""A soap and candle sweep (2026-12-12): forty questions on soap, candles and body care through whole turns; thirteen had gone to the model and five got another question's answer.

What it does: checks each now reaches its own answer: lye's danger and a splash, a lye calculation, soda ash,
melt-and-pour, body butter, beard oil, a wax's flash point and pricing soap in core/craft_rules.py (`SOAP`, checked
first); soap from his own lard or tallow worked out as a starter bar (core/soap_said.py, tallow's own bar now, not
lard's); selling and labeling soap in core/money_rules.py (`LOCAL`, the US rule there, the country's own authority
elsewhere); and that a kind of soap and beeswax or tallow candles are no longer the crafts course's lye or melting
lesson (core/lesson_answer `NOT_ASKS`), while plain "how do I make soap" still is.
How: `_own_tool_for` for the route, the tables for the answers, lesson_answer.find for the lessons.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, lesson_answer, money_rules, soap_said  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

CRAFT = {
    "is lye dangerous?": "Lye (sodium hydroxide) is dange",
    "what do I do if I get lye on my skin?": "Lye on the skin: take off anyth",
    "how do I calculate lye for soap?": "Calculating lye for soap: every",
    "what is soda ash on soap?": "Soda ash is the white, chalky f",
    "how do I make melt and pour soap?": "Melt-and-pour soap: the lye wor",
    "how do I make beard oil?": "Beard oil: about 1 oz jojoba an",
    "what is the flash point of candle wax?": "A wax's flash point (where its ",
    "how do I price handmade soap?": "Pricing handmade soap: add up a",
    "what oils make a good soap bar?": "Oils for soap, by what each bri",
    "can I make soap without lye?": "All true soap is made with lye:",
    "how much essential oil goes in soap?": "Scenting soap with essential oi",
    "what wick size should I use for a candle?": "A candle's wick goes by the con",
}


@pytest.mark.parametrize("question", sorted(CRAFT))
def test_each_soap_and_candle_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(CRAFT[question])


def test_body_butter_is_its_own_not_lotions():
    assert craft_rules.craft_rule(None, "how do I make body butter?").startswith("Body butter (no water")


@pytest.mark.parametrize("fat", ["lard", "tallow"])
def test_soap_from_his_own_fat_is_a_starter_bar_of_that_fat(fat):
    question = f"how do I make soap from {fat}?"
    assert _own_tool_for(SimpleNamespace(), question) == ("soap_lye_said", True)
    assert soap_said.say(None, question).startswith(f"A starter bar from your own {fat} (24 oz {fat},")


@pytest.mark.parametrize("question, start", [("can I sell homemade soap?", "Selling homemade soap (US)"),
                                             ("do I need to label my soap?", "Labeling soap (US)")])
def test_selling_and_labeling_soap_are_the_us_rule_there(question, start, monkeypatch):
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "US")
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(SimpleNamespace(), question).startswith(start)
    monkeypatch.setattr(core.region, "country_of", lambda context: "GB")
    assert "(US)" not in money_rules.money_rule(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["how do I make cold process soap", "how do I make goat milk soap",
                                      "how do I make melt and pour soap", "how do I make beeswax candles",
                                      "how do I make tallow candles"])
def test_a_kind_of_soap_or_candle_is_no_crafts_lesson(question):
    assert lesson_answer.find(question) is None


def test_plain_soap_making_is_still_the_lye_lesson():
    assert lesson_answer.find("how do I make soap") == ("crafts", "lye_safe")
