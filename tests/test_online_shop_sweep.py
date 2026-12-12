"""An online shop sweep (2026-12-12): forty questions a maker asks about running an Etsy shop through whole turns; thirty-eight had gone to the model.

What it does: checks each now reaches its own answer in code (core/money_rules.py's `ONLINE`; Etsy's fees and what
sells stay core/craft_rules.py's), that the custom-work price and deposit aren't the custom orders answer, that the
broad words stay narrow (a security deposit and a bank deposit are no custom-work rows), and that the reviews
answer never offers anything for a review.
How: `_own_tool_for` for the route, `money_rule` or `craft_rule` (whichever the route names) for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ONLINE = {
    'how do I write a good Etsy title?': 'A good listing title: say plain',
    'how many tags should I use on Etsy?': 'Etsy tags: use all 13, each up ',
    'how do I get found on Etsy?': 'Getting found on Etsy (its SEO)',
    'what is Etsy SEO?': 'Getting found on Etsy (its SEO)',
    'how do I write a product description?': 'A product description: the firs',
    'how many photos should a listing have?': 'Listing photos: use every slot ',
    'should I use Etsy ads?': 'Etsy Ads: wait until a listing ',
    'how do Etsy fees work?': 'Most Etsy shops are small: many',
    "what are Etsy's fees?": 'Most Etsy shops are small: many',
    'how do I get my first sale on Etsy?': 'Your first sale: 20 or more lis',
    'how do I get more reviews?': 'More reviews: ship fast and pac',
    'what do I do about a bad review?': 'A bad review: wait a day before',
    'how do I respond to a bad review?': 'A bad review: wait a day before',
    'should I make a video for my listing?': 'A listing video: yes, Etsy show',
    'how do I set up an Etsy shop?': 'Setting up an Etsy shop: a shop',
    'what should I name my shop?': 'A shop name: short, easy to spe',
    'how do I write an about section?': 'An About section: who you are a',
    'how often should I list new items?': 'Listing new items: a few a week',
    'how do I renew listings?': 'Renewing listings: each listing',
    'what is a star seller?': "Star Seller is Etsy's badge for",
    'how do I become a star seller?': "Star Seller is Etsy's badge for",
    'should I put my shop on vacation mode?': 'Vacation mode: turn it on if yo',
    'how do I run a sale on Etsy?': 'Running a sale on Etsy: Shop Ma',
    'how do I make a coupon code?': 'A coupon code on Etsy: Shop Man',
    'how do I take custom orders?': 'Taking custom orders: say on yo',
    'how do I price custom work?': 'Pricing custom work: your norma',
    'how much deposit should I take for a custom order?': 'A deposit on custom work: 25 to',
    'what do I do if a customer wants a refund?': 'A customer who wants a refund: ',
    'how do I handle a difficult customer?': 'A difficult customer: stay calm',
    'how do I reply to customer messages fast?': 'Answering messages fast: the Et',
    'how do I build a brand?': 'Building a brand: one name and ',
    'how do I tell my story as a maker?': 'Telling your story as a maker: ',
    'should I sell on Amazon Handmade?': 'Amazon Handmade: you apply and ',
    'should I have my own website?': 'Your own website: worth it once',
    'how do I get repeat customers online?': 'Repeat customers online: a than',
    'what sells best on Etsy?': 'What sells on Etsy: personalize',
    'how do I find what to make next?': 'What to make next: look at what',
    'how do I know if a product will sell?': 'Will it sell: search Etsy for i',
    'should I sell digital downloads?': 'Selling digital downloads (plan',
    'how do I sell plans for my builds?': 'Selling digital downloads (plan',
}

_RULES = {"money_rule": money_rules.money_rule, "craft_rule": craft_rules.craft_rule}


@pytest.mark.parametrize("question", sorted(ONLINE))
def test_each_online_shop_question_reaches_its_own_answer(question):
    tool, own = _own_tool_for(SimpleNamespace(), question)
    assert own and tool in _RULES
    assert _RULES[tool](None, question).startswith(ONLINE[question])


@pytest.mark.parametrize("question", ["how much is a security deposit?", "how do I make a bank deposit?"])
def test_the_broad_words_are_no_custom_work_rows(question):
    assert not (money_rules.money_rule(None, question) or "").startswith("A deposit on custom work")


def test_the_reviews_answer_never_offers_anything_for_one():
    assert "Never offer anything for a review" in money_rules.money_rule(None, "how do I get more reviews?")
