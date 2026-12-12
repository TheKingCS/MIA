"""A maker business sweep (2026-12-12): forty questions on growing a small maker business through whole turns; thirty-seven had gone to the model.

What it does: checks each now reaches its own answer in core/money_rules.py (`GROWTH`, after `ONLINE`), that a
quote and an LLC stay the Small business basics course's lessons, that the broad words stay narrow (hiring a
roofer, a phone's photo gallery and stopping mistakes are no business rows), and that the wholesale minimum is said
in his currency.
How: `_own_tool_for` for the route, `money_rule` for the answers, `lesson_answer.find` for the lessons.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import lesson_answer, money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

GROWTH = {
    'how do I batch my work?': 'Batching: make several of a pie',
    'how do I make things faster in the shop?': 'Making things faster: time each',
    'how do I manage my time as a maker?': 'Time as a maker: block the week',
    'how do I balance making and selling?': 'Balancing making and selling: m',
    'how do I avoid burnout as a maker?': 'Avoiding burnout as a maker: se',
    'how many hours a week should I work on the business?': 'Hours on the business: as many ',
    'when should I quit my job for my business?': 'Quitting a job for the business',
    'how do I scale my business?': 'Scaling a maker business: raise',
    'when should I hire help?': 'Hiring help: when you turn down',
    'should I hire an apprentice?': 'An apprentice: a good fit when ',
    'how do I teach a class?': 'Teaching a class: one project p',
    'how much should I charge for a workshop class?': 'Pricing a class: materials for ',
    'how do I start teaching woodworking classes?': 'Teaching a class: one project p',
    'how do I get into a gallery?': 'Getting into a gallery: visit a',
    'how does consignment work?': 'Consignment: a shop shows your ',
    'what percent does a consignment shop take?': 'Consignment: a shop shows your ',
    'how do I sell wholesale to stores?': 'Selling wholesale to stores: pr',
    'what is a line sheet?': 'A line sheet is a one- or two-p',
    'how do I make a line sheet?': 'A line sheet is a one- or two-p',
    'what should my wholesale minimum be?': 'A wholesale minimum: often $150',
    'how do I get commissions?': 'Getting commissions: show custo',
    'should I make a contract for custom work?': 'A contract for custom work: yes',
    'how do I protect my designs?': 'Protecting designs: in most cou',
    'can I copyright my designs?': 'Protecting designs: in most cou',
    'someone copied my design what do I do?': 'Protecting designs: in most cou',
    'should I get business insurance?': 'Business insurance for a maker:',
    'what is product liability insurance?': 'Business insurance for a maker:',
    'how do I set goals for my business?': 'Business goals: one for money (',
    'how do I make a business plan?': 'A business plan for a maker, a ',
    'what should be in a business plan?': 'A business plan for a maker, a ',
    'how do I track which products make money?': 'Which products earn: for each, ',
    'how do I decide what to stop making?': 'What to stop making: anything t',
    'how do I raise my prices?': 'Raising prices: raise them when',
    'when should I raise prices?': 'Raising prices: raise them when',
    'how do I handle the holiday rush?': 'The holiday rush: build stock f',
    'how do I plan for the slow season?': 'The slow season: build stock an',
    'how do I get press coverage?': 'Getting press: local first: new',
    'how do I get a booth at a big show?': 'Getting into a big show: most a',
}


@pytest.mark.parametrize("question", sorted(GROWTH))
def test_each_maker_business_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(None, question).startswith(GROWTH[question])


@pytest.mark.parametrize("question", ["how do I write a quote for a commission?", "do I need an LLC?"])
def test_a_quote_and_an_llc_stay_lessons(question):
    assert lesson_answer.find(question)


@pytest.mark.parametrize("question", ["should I hire someone to fix my roof?", "how do I clear my photo gallery?",
                                      "how do I stop making mistakes?"])
def test_the_broad_words_are_no_business_rows(question):
    said = money_rules.money_rule(None, question) or ""
    assert not said.startswith(("Hiring help", "Getting into a gallery", "What to stop making"))


def test_the_wholesale_minimum_is_in_his_currency(monkeypatch):
    import core.region

    monkeypatch.setattr(core.region, "money", lambda amount, spec=",.2f": f"<{amount:{spec}}>")
    assert "<150>" in money_rules.money_rule(None, "what should my wholesale minimum be?")
