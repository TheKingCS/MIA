"""A bookkeeping and taxes sweep (2026-12-12): forty questions on a small maker's books, deductions, registration and sales tax through whole turns; thirty-six had gone to the model.

What it does: checks each now reaches its own answer in core/money_rules.py (`BOOKS`, checked first): the money sense
(books, cost of goods, inventory, mileage logs, a separate account, paying yourself, margin, an hourly rate, a P&L,
break-even, an accountant) for everyone, and the tax rules (deductions, the mileage rate, a sole proprietor, a DBA,
an EIN, Schedule C, a 1099-K, Etsy income and sales tax, a hobby, a resale certificate, records, depreciation and
Section 179) for the US only, else the country's own tax office (`_BOOKS_ELSE`); that the small-item figure goes
through his currency; and that a farm's records stay the rules sweep's row.
How: `_own_tool_for` for the route, `money_rule` with the country set for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

BOOKS = {
    'how do I keep books for my small business?': 'Keeping the books for a small b',
    'what is cost of goods sold?': 'Cost of goods sold (COGS) is wh',
    'how do I calculate cost of goods sold?': 'Cost of goods sold (COGS) is wh',
    'how do I track inventory for my crafts?': 'Tracking inventory for crafts: ',
    'what business expenses can I deduct?': 'Business deductions (US, Schedu',
    'can I deduct my shop?': 'Deducting your shop (US): a spa',
    'can I deduct tools?': 'Deducting tools (US): yes, tool',
    'can I deduct mileage to markets?': 'Mileage to markets (US): yes, d',
    'what is the standard mileage rate?': 'The standard mileage rate (US) ',
    'how do I track mileage?': 'Tracking mileage: a log written',
    'should I have a separate bank account for my business?': 'A separate bank account for the',
    'what is a sole proprietorship?': 'A sole proprietorship (US) is t',
    'what is a DBA?': 'A DBA ("doing business as", or ',
    'how do I register a business name?': 'A DBA ("doing business as", or ',
    'do I need an EIN?': "An EIN (US) is the business's t",
    'what is a schedule C?': 'Schedule C (US) is the form a s',
    'what are quarterly estimated taxes?': 'US quarterly estimated taxes ar',
    'what is a 1099-K?': 'A 1099-K (US) is the form payme',
    'do I have to report Etsy income?': 'Reporting Etsy income (US): yes',
    'is my hobby a business?': 'Hobby or business (US): the IRS',
    'what is the hobby loss rule?': 'Hobby or business (US): the IRS',
    'how do I collect sales tax online?': 'Sales tax online (US): marketpl',
    'does Etsy collect sales tax for me?': 'Etsy and sales tax (US): Etsy c',
    'what is a resale certificate?': 'A resale certificate (US) lets ',
    'how do I buy supplies tax free?': 'A resale certificate (US) lets ',
    'what receipts should I keep?': 'Business records (US): keep rec',
    'how long should I keep business records?': 'Business records (US): keep rec',
    'what is depreciation?': 'Depreciation (US) spreads a big',
    'should I depreciate a big tool?': 'Section 179 (US) lets a busines',
    'what is section 179?': 'Section 179 (US) lets a busines',
    'how do I pay myself from my business?': 'Paying yourself from a small bu',
    'what is profit margin?': 'Profit margin is the share of e',
    'how do I figure my hourly rate?': 'Figuring your hourly rate: deci',
    'how do I read a profit and loss statement?': 'Reading a profit and loss state',
    'what is a break even point?': 'Break-even is where sales just ',
    'should I hire an accountant?': 'Hiring an accountant: worth it ',
}


@pytest.fixture
def in_the_us(monkeypatch):
    """The person lives in the US."""
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "US")


@pytest.mark.parametrize("question", sorted(BOOKS))
def test_each_bookkeeping_question_reaches_its_own_answer(question, in_the_us):
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(SimpleNamespace(), question).startswith(BOOKS[question])


@pytest.mark.parametrize("question", ["what is a schedule C?", "do I need an EIN?", "what is section 179?",
                                      "can I deduct tools?"])
def test_outside_the_us_the_tax_office_is_named(question, monkeypatch):
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "GB")
    assert money_rules.money_rule(SimpleNamespace(), question) == money_rules._BOOKS_ELSE


def test_the_small_item_figure_is_in_his_currency(monkeypatch, in_the_us):
    import core.region

    monkeypatch.setattr(core.region, "money", lambda amount, spec=",.2f": f"#{format(amount, spec)}")
    assert "#2,500" in money_rules.money_rule(SimpleNamespace(), "what is section 179?")


def test_a_farms_records_stay_the_rules_row(in_the_us):
    assert money_rules.money_rule(SimpleNamespace(), "what records should a small farm keep?").startswith(
        "A small farm's records")
