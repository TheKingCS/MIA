"""A farm stand and market sweep (2026-12-12): forty questions on selling at a stand, a market or a fair, finding customers and marketing through whole turns; thirty-six had gone to the model.

What it does: checks each now reaches its own answer in core/money_rules.py (`MARKET`, checked first: an honor
stand, a CSA, finding and keeping customers, pricing produce, getting into and setting up at a market, cards and the
cash float in his currency, display, restaurants, stores, wholesale, a craft fair, email and Instagram, a name, a
logo and photos, online and shipping, a complaint, a discount, whether the day was worth it, tracking sales, how
much to bring, firewood and honey), and that the honey and firewood rows leave a license or permit question to the
rules' own rows.
How: `_own_tool_for` for the route, `money_rule` with the country set for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

MARKET = {
    'how do I run an honor system farm stand?': 'An honor-system farm stand: a l',
    'how do I keep people from stealing from my farm stand?': 'An honor-system farm stand: a l',
    'how do I start a CSA?': 'A CSA (community-supported agri',
    'how much should a CSA share cost?': 'A CSA (community-supported agri',
    'how do I find customers for my eggs?': 'Finding customers: start with t',
    'how do I price my vegetables?': 'Pricing produce and eggs: see w',
    'how do I price eggs?': 'Pricing produce and eggs: see w',
    'how do I get into a farmers market?': 'Getting into a farmers market: ',
    'how do I set up a booth at a farmers market?': 'A market booth that sells: a 10',
    'how do I make my market booth look good?': 'A market booth that sells: a 10',
    'what do I need for my first farmers market?': 'A first market: canopy and weig',
    'how do I take card payments at a market?': 'Taking cards at a market: a pho',
    'how much change should I bring to a market?': 'A market float: about $100 to $',
    'how do I display produce?': 'Displaying produce: piled full ',
    'how do I keep produce fresh at the market?': 'Keeping produce fresh at the ma',
    'how do I sell to restaurants?': 'Selling to restaurants: visit i',
    'how do I sell to a grocery store?': 'Selling to a grocery store: sta',
    'should I sell wholesale or retail?': 'Wholesale or retail: retail (ma',
    'how do I sell at a craft fair?': 'Selling at a craft fair: apply ',
    'how do I get repeat customers?': 'Repeat customers: the same day ',
    'how do I start an email list for my farm?': 'An email list and newsletter: a',
    'how do I market my farm on Instagram?': 'Marketing on Instagram: post 3 ',
    'how do I write a farm newsletter?': 'An email list and newsletter: a',
    'what should I put on my farm business card?': 'A business card: your farm or s',
    'how do I name my farm?': 'Naming the farm or shop: short,',
    'how do I make a logo for my farm?': 'A logo: one simple mark that re',
    'how do I take good product photos?': 'Product photos: daylight by a w',
    'how do I sell online from my homestead?': 'Selling online from the homeste',
    'how do I ship homemade goods?': 'Shipping handmade goods: weigh ',
    'how do I handle a customer complaint?': 'A customer complaint: listen to',
    'how do I offer a discount without losing money?': "A discount that doesn't lose mo",
    'how do I know if my market day was worth it?': 'Was a market day worth it: take',
    'how do I track sales at a market?': "Tracking a market day's sales: ",
    'how many items should I bring to a craft fair?': 'How much to bring to a fair: en',
    'how do I sell firewood?': 'Selling firewood: sell seasoned',
    'how do I sell honey?': 'Selling honey: raw honey from y',
}


@pytest.fixture
def in_the_us(monkeypatch):
    """The person lives in the US."""
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "US")


@pytest.mark.parametrize("question", sorted(MARKET))
def test_each_market_question_reaches_its_own_answer(question, in_the_us):
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(SimpleNamespace(), question).startswith(MARKET[question])


def test_the_float_is_said_in_his_currency(monkeypatch, in_the_us):
    import core.region

    monkeypatch.setattr(core.region, "money", lambda amount, spec=",.2f": f"£{format(amount, spec)}")
    said = money_rules.money_rule(SimpleNamespace(), "how much change should I bring to a market?")
    assert "£100 to £150" in said and "$" not in said


@pytest.mark.parametrize("question, start", [("do I need a license to sell honey?", "Selling honey (US): most state"),
                                             ("can I sell eggs from my farm?", "Selling your own hens' eggs: m")])
def test_a_license_to_sell_stays_the_rules_row(question, start, in_the_us):
    assert money_rules.money_rule(SimpleNamespace(), question).startswith(start)
