"""A second money sweep (2026-12-11): forty debt, credit, saving, investing, tax, insurance, scam and estate questions
went through whole turns with a stubbed model; 26 had gone to the model, and "do I need to file taxes for my side
business?" got side-business ideas (the phrase "side business" picked that tool). Each now reaches core/money_rules'
last rows, US rules only where the person's country is the US. Pricing ("charge per hour", "price my products")
is left alone: it is the business tools' (H-0104 waits on the owner).
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, money_rules, region  # noqa: E402

MONEY = [
    "do I need to file taxes for my side business?",
    "how do quarterly estimated taxes work?",
    "how do I pay off debt faster?",
    "what is the debt snowball?",
    "how do I check my credit report?",
    "how do I freeze my credit?",
    "what is compound interest?",
    "how does a Roth IRA work?",
    "what is the difference between a Roth and traditional IRA?",
    "what is an index fund?",
    "how do I start investing?",
    "what can I deduct for my business?",
    "what is a sinking fund?",
    "how do I save money on groceries?",
    "how do I save money on a homestead?",
    "should I buy or lease a truck?",
    "what is escrow?",
    "should I refinance my mortgage?",
    "how does homeowners insurance work?",
    "do I need an umbrella policy?",
    "what is a deductible?",
    "how do I spot a scam?",
    "what do I do if my identity is stolen?",
    "how do I make a will?",
    "what is a living trust?",
    "how do I get a farm tax exemption?"
]
AWAY = [
    "how do I start my truck?",
    "what is a snowball fight?",
    "how do I freeze corn?",
    "what is a trust fall?",
    "will it rain tomorrow?",
    "how do I check my email?",
    "how much should I charge per hour?",
    "how do I price my products?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_money_question_from_the_sweep_reaches_the_money_table_and_gets_an_answer():
    for said in MONEY:
        assert _routed(said) == "money_rule", said
        assert money_rules.money_rule(SimpleNamespace(), said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "money_rule", said


def test_the_us_rules_are_said_only_in_the_us(monkeypatch):
    monkeypatch.setattr(region, "country_of", lambda context: "GB")
    elsewhere = lambda said: money_rules.money_rule(SimpleNamespace(), said)  # noqa: E731
    for said in ("how do I check my credit report?", "how do I freeze my credit?", "how does a Roth IRA work?",
                 "what can I deduct for my business?", "what do I do if my identity is stolen?",
                 "how do I get a farm tax exemption?"):
        answer = elsewhere(said)
        assert answer and "(US)" not in answer and "in the US" not in answer and "IRS" not in answer, said


def test_the_money_answers_carry_no_currency_sign_and_warn_where_it_matters():
    rule = lambda said: money_rules.money_rule(SimpleNamespace(), said)  # noqa: E731
    for said in MONEY[2:]:  # the side tax's figures come through core.region.money, in his own currency
        assert "$" not in rule(said), said
    assert "Never give a verification code" in rule("how do I spot a scam?")
    assert "not advice" in rule("how do I start investing?")
    assert "AnnualCreditReport.com" in rule("how do I check my credit report?")
