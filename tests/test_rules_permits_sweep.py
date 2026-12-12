"""A rules and permits sweep (2026-12-12): forty questions on zoning, permits, animals in town, neighbours and selling at a market through whole turns; twenty-seven had gone to the model and three got "Compliance isn't kept".

What it does: checks each now reaches its own answer in core/money_rules.py (`LOCAL`, checked first, and the egg and
meat rows widened), said for the US where the person lives in the US, and pointed to their own local offices
elsewhere (`_LOCAL_ELSE`); that selling honey and a septic's and solar's permits no longer get "Compliance isn't
kept"; and that the market's insurance gets its own row, not the market's.
How: `_own_tool_for` for the route, `money_rule` with the country set for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

US = {
    'can I keep chickens in town?': 'Chickens in town (US): many ci',
    'can I sell eggs from my farm?': "Selling your own hens' eggs: m",
    'can I sell meat from my own animals?': 'Selling meat (US): beef, pork,',
    'can I sell produce at a farmers market?': 'Selling at a farmers market (U',
    'do I need insurance to sell at a farmers market?': 'Insurance for a market or fair',
    'what is a farm tax id?': 'A farm tax ID (US): an EIN com',
    'do I need a permit to drill a well?': "A well's permit (US): most sta",
    'can I collect rainwater legally?': 'Collecting rainwater (US): leg',
    'can I live in an RV on my land?': 'Living in an RV on your own la',
    'can I build a tiny house on my land?': 'A tiny house on your land (US)',
    'what is zoning?': 'Zoning is the local government',
    'how do I find out how my land is zoned?': "Finding your land's zoning (US",
    'how do I find my property lines?': 'Finding your property lines: s',
    'do I need a survey before building a fence?': 'A survey before a fence: not a',
    'what is a right to farm law?': 'Right-to-farm laws (every US s',
    'can my neighbor complain about my rooster?': 'A neighbor and a rooster: many',
    'how many animals can I keep per acre?': 'Animals per acre depend on you',
    'do I need a permit to burn brush?': 'Burning brush (US): many count',
    'can I butcher animals on my farm?': 'Butchering on your own farm (U',
    'can I sell plants from my garden?': 'Selling plants (US): many stat',
    'do I need a business license to sell crafts?': 'A business license to sell cra',
    'do I need to collect sales tax at a craft fair?': 'Sales tax at a craft fair (US)',
    'what records should a small farm keep?': "A small farm's records: every ",
    'how do I register a farm with the USDA?': 'Registering a farm with the US',
    'what is an FSA farm number?': 'Registering a farm with the US',
    'are there grants for small farms?': 'Grants for small farms (US): N',
    'do I need a permit to build a pond?': "A pond's permit (US): many nee",
    'do I need a license to sell honey?': 'Selling honey (US): most state',
    'do I need a permit for a septic system?': "A septic system's permit (US):",
    'do I need a permit for solar panels?': "Solar panels' permits (US): a ",
}


@pytest.fixture
def in_the_us(monkeypatch):
    """The person lives in the US."""
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "US")


@pytest.mark.parametrize("question", sorted(US))
def test_each_rules_question_reaches_its_own_answer(question, in_the_us):
    """Routed to money_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(SimpleNamespace(), question).startswith(US[question])


@pytest.mark.parametrize("question", ["can I live in an RV on my land?", "do I need a permit for a septic system?",
                                      "do I need a license to sell honey?"])
def test_outside_the_us_the_local_office_is_named(question, monkeypatch):
    """US rules are never said as another country's: the answer points to the local office."""
    import core.region

    monkeypatch.setattr(core.region, "country_of", lambda context: "GB")
    assert money_rules.money_rule(SimpleNamespace(), question) == money_rules._LOCAL_ELSE


def test_the_markets_insurance_is_its_own_row(in_the_us):
    """Insurance to sell at a market is the insurance row, not the market's selling rules."""
    answer = money_rules.money_rule(SimpleNamespace(), "do I need insurance to sell at a farmers market?")
    assert answer.startswith("Insurance for a market or fair")
