"""A shipping and packing sweep (2026-12-12): forty questions a maker asks about shipping handmade goods through whole turns; thirty-nine had gone to the model and processing time got canning's answer.

What it does: checks each now reaches its own answer in core/money_rules.py (`SHIPPING`, checked first), that the
Postal Service's services are said only in the US, that the broad words stay narrow (a tax return and a canning
processing time are no shipping rows), and that the knife answer keeps the edge covered.
How: `_own_tool_for` for the route, `money_rule` for the answers, `core.region.country_of` patched to the US.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

import core.region  # noqa: E402
from core import money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

SHIPPING = {
    'how do I ship a cutting board?': 'Shipping a cutting board: oil i',
    'how do I pack a wooden bowl for shipping?': 'Packing something fragile (a bo',
    'how do I ship pottery without breaking?': 'Packing something fragile (a bo',
    'how do I ship candles in summer?': 'Shipping candles: wrap the jar ',
    'how do I ship soap?': 'Shipping soap: fully cured bars',
    'what box size should I use for shipping?': 'The right box: about 2 in bigge',
    'how much should I charge for shipping?': 'Pricing shipping: pack one of e',
    'should I offer free shipping?': 'Free shipping: buyers favor it ',
    'how do I calculate shipping costs?': 'Pricing shipping: pack one of e',
    'what is the cheapest way to ship a small package?': 'The cheapest way to ship small ',
    'what is USPS ground advantage?': 'USPS Ground Advantage is the Po',
    'how do I use flat rate boxes?': 'Flat-rate boxes (US Postal Serv',
    'how do I print shipping labels at home?': 'Printing shipping labels at hom',
    'what label printer should I get?': 'Printing shipping labels at hom',
    'how do I weigh packages?': 'Weighing packages: a digital sh',
    'what is dimensional weight?': 'Dimensional weight: carriers ch',
    'how do I ship internationally?': 'Shipping abroad: a customs form',
    'do I need a customs form?': 'Shipping abroad: a customs form',
    'how do I insure a package?': 'Insuring a package: some servic',
    'what do I do if a package is lost?': "A package that hasn't come: che",
    'what do I do if an item arrives broken?': 'An item that arrived broken: sa',
    'how do I handle a return?': 'Returns: decide your policy bef',
    'should I accept returns?': 'Returns: decide your policy bef',
    'how do I write a return policy?': 'Returns: decide your policy bef',
    'how do I make my packaging look nice?': "Good packaging that's kind: kra",
    'what eco friendly packing material should I use?': "Good packaging that's kind: kra",
    'should I include a thank you note?': "A thank-you note: yes, it's che",
    'how do I ship a knife?': 'Shipping a knife (US): the Post',
    'can I mail a knife?': 'Shipping a knife (US): the Post',
    'how do I ship a large furniture piece?': 'Shipping furniture or something',
    'how do I ship a chair?': 'Shipping furniture or something',
    'what is freight shipping?': 'Shipping furniture or something',
    'how long should processing time be?': 'Processing time is how long you',
    'how do I ship faster?': 'Shipping faster: keep pieces in',
    'how do I deal with a customer who says they never got it?': "A package that hasn't come: che",
    'how do I ship to a PO box?': 'Shipping to a PO box: the post ',
    'can I reuse boxes for shipping?': "Reusing boxes: fine if they're ",
    'how do I pack fragile items?': 'Packing something fragile (a bo',
    'how do I ship a framed piece?': 'Shipping a framed piece: tape a',
    'where can I get cheap shipping supplies?': 'Shipping supplies cheap: buy bo',
}


@pytest.mark.parametrize("question", sorted(SHIPPING))
def test_each_shipping_question_reaches_its_own_answer(question, monkeypatch):
    monkeypatch.setattr(core.region, "country_of", lambda context: "US")
    assert _own_tool_for(SimpleNamespace(), question) == ("money_rule", True)
    assert money_rules.money_rule(None, question).startswith(SHIPPING[question])


def test_the_postal_services_are_said_only_in_the_us(monkeypatch):
    monkeypatch.setattr(core.region, "country_of", lambda context: "GB")
    for question in ("what is USPS ground advantage?", "how do I use flat rate boxes?",
                     "what is the cheapest way to ship a small package?"):
        assert "Ground Advantage" not in money_rules.money_rule(None, question)


@pytest.mark.parametrize("question", ["how do I file my tax return?",
                                      "how long is the processing time for green beans?"])
def test_the_broad_words_are_no_shipping_rows(question):
    said = money_rules.money_rule(None, question) or ""
    assert not said.startswith(("Returns:", "Processing time is"))


def test_the_knife_answer_keeps_the_edge_covered(monkeypatch):
    monkeypatch.setattr(core.region, "country_of", lambda context: "US")
    assert "sheath it" in money_rules.money_rule(None, "how do I ship a knife?")
