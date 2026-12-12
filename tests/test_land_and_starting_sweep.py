"""A land and starting sweep (2026-12-12): forty buying-land, starting-out and farm-business questions through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer: core/land_rules.py's `BUYING` (what to check buying land, a perc
test, mineral rights, easements, a survey, zoning, floods, water rights, deed restrictions, raw land, financing and
owner financing, a driveway's and power's cost, the first things on a new homestead, a layout, permaculture zones,
an acre, the hardest part, a full-time job, money from it, land without restrictions) and core/money_rules.py (an
ag exemption, a farm tax ID, a farm stand, selling meat, an inspected processor, insurance, an LLC, farm records, a
homestead exemption); that US dollar figures are marked as such outside the US, and that US-only rules point
elsewhere to the country's own office.
How: `_own_tool_for` for the route, `land_rule` or `money_rule` for the answer, the country patched.
"""
from types import SimpleNamespace
from unittest import mock

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

import core.region as region  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.money_rules import money_rule  # noqa: E402

LAND = {
    'what should I look for when buying land?': 'Buying land, what',
    'what is a perc test?': 'A perc (percolation)',
    'what are mineral rights?': 'Mineral rights are',
    'what is an easement?': 'An easement is',
    'what is a land survey?': 'A land survey',
    'how do I check zoning for land?': 'Checking zoning: call',
    'what is a conservation easement?': 'A conservation easement',
    'how do I check if land floods?': 'Checking if land',
    'how do I check water rights?': 'Water rights decide',
    'what is a deed restriction?': 'A deed restriction',
    'should I buy raw land?': 'Raw land is',
    'how do I finance land?': 'Financing land: most',
    'what is owner financing?': 'Owner (seller) financing:',
    'what does it cost to put in a driveway?': 'A gravel driveway',
    'how much does it cost to run power to land?': 'Running power to',
    'what should I do first on a new homestead?': 'On a new',
    'how do I plan a homestead layout?': 'Laying out a',
    'what is permaculture zoning?': 'Permaculture zones lay',
    'can I homestead on one acre?': 'Homesteading on an',
    'what is the hardest part of homesteading?': 'The hardest parts',
    'how do I homestead while working full time?': 'Homesteading around a',
    'how do I make money homesteading?': 'Money from a',
    'how do I find land with no restrictions?': 'Land with few',
}

MONEY = {
    'what is agricultural tax exemption?': 'A farm tax',
    'how do I get a farm tax id?': 'A farm tax',
    'what is a farm stand?': 'A farm stand',
    'how do I sell meat legally?': 'Selling meat (US):',
    'what is a USDA inspected processor?': 'A USDA-inspected processor',
    'how do I get farm insurance?': 'Farm insurance: a',
    'what is an LLC for a farm?': 'An LLC for',
    'how do I keep farm records?': 'Farm records: every',
    'what is a homestead exemption?': 'A homestead exemption',
}


def _in(country):
    """The country his settings would say, for one test."""
    return mock.patch.object(region, "country_of", lambda context: country)


@pytest.mark.parametrize("said", sorted(LAND))
def test_each_buying_land_and_starting_question_gets_its_own_answer(said):
    with _in("US"):
        assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
        assert land_rule(None, said).startswith(LAND[said])


@pytest.mark.parametrize("said", sorted(MONEY))
def test_each_farm_business_question_gets_its_own_answer(said):
    with _in("US"):
        assert _own_tool_for(SimpleNamespace(), said) == ("money_rule", True)
        assert money_rule(None, said).startswith(MONEY[said])


def test_us_dollar_figures_are_marked_as_such_outside_the_us():
    with _in("GB"):
        said = land_rule(None, "what does it cost to put in a driveway?")
    assert "US$15" in said and "Typical US figures" in said
    with _in("US"):
        assert "about $15" in land_rule(None, "what does it cost to put in a driveway?")


def test_us_only_farm_rules_point_elsewhere_to_the_countrys_own_office():
    with _in("GB"):
        said = money_rule(None, "how do I sell meat legally?")
    assert "your country's" in said and "USDA" not in said
