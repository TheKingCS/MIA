"""
core.money_rules
==================

A household's money rules of thumb, in code (a money sweep, 2026-12-02: each went to the model). `money_rule`
answers by what his words ask (`RULES`, each needing its own subject): an emergency fund (with his own month's spending
from the budget when he has logged it: `emergency_fund`), the 50/30/20 split, the tax on side income (the US figures
only where his country is the US, else his country's tax office), and selling eggs or baked goods from home (cottage
food rules, by state).

Usual rules, said as such; his own figures and his state's rules come first. Read only.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DAYS_LOOKED_BACK = 90  # his last three months of expenses make "a month" of his own
MIN_DAYS = 30  # never fewer: a week of groceries is no month


def emergency_fund(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how much should I have in an emergency fund?": 3 to 6 months of expenses, said in his own money when the
    budget holds his expenses (the last three months, or the days since his first in them, at least 30), else the
    rule and how to get his figure."""
    from core.region import money

    rule = ("An emergency fund is 3 to 6 months of your must-pay expenses (housing, food, utilities, insurance, debt "
            "payments), in savings you can reach in a day; 6 or more with one income, irregular or self-employed "
            "income, or animals and a homestead that can need a vet or a pump on short notice. Start with one "
            "month, then build it before investing.")
    budget = getattr(context, "budget", None)
    if budget is None:
        return rule
    today = today or date.today()
    try:
        went = budget.total_expenses((today - timedelta(days=DAYS_LOOKED_BACK)).isoformat(), today.isoformat())
    except Exception:  # noqa: BLE001  a budget that can't be read is the rule alone
        log.exception("Couldn't read the budget's expenses")
        went = 0
    if not went:
        return rule + " Log your expenses and I'll put your own figure on it."
    # a new budget's few weeks are its own span, never spread over three months (the review, 2026-12-02)
    start = today - timedelta(days=DAYS_LOOKED_BACK)
    days = DAYS_LOOKED_BACK
    try:
        dates = [date.fromisoformat(str(e.date)[:10]) for e in budget.all_expenses() if str(e.date or "")[:10]]
        first = min((d for d in dates if start <= d <= today), default=None)
        if first is not None:
            days = max(MIN_DAYS, (today - first).days + 1)
    except Exception:  # noqa: BLE001  no dates to read: the three months
        days = DAYS_LOOKED_BACK
    month = went / (days / 30.4)
    span = "the last three months" if days >= DAYS_LOOKED_BACK - 7 else f"from the last {days} days logged"
    return (f"Your logged spending runs about {money(month, ',.0f')} a month ({span}), so 3 to 6 months "
            f"is about {money(month * 3, ',.0f')} to {money(month * 6, ',.0f')}. " + rule)


# the US figures, said through core.region.money (`side_tax`)
_TAX_US = ("In the US: income from selling eggs, goods or side jobs is taxable once it's a profit (sales less what it "
           "cost you), and over {floor} of net profit a year also owes self-employment tax, about 15.3%, on top of "
           "income tax. Set aside about 25 to 30% of the profit, pay it as quarterly estimates (Form 1040-ES) once you "
           "expect to owe {quarterly} or more, and keep every receipt: feed, supplies, mileage and a share of tools "
           "count against it. A tax preparer is worth it the first year.")
_TAX_ELSE = ("Side income is usually taxable once it's a profit (sales less what it cost you). Keep every receipt, set "
             "aside a share of the profit as you go (a quarter is a common cushion), and check your country's tax "
             "office for the threshold and how often to pay.")


def side_tax(context, words: str = "") -> str:
    """For "how much should I set aside for taxes on my side income?": the US figures where his country is the US
    (`core.region.country_of`, the dollar figures through core.region.money), else the general rule and his
    country's tax office."""
    from core.region import country_of

    try:
        country = country_of(context)
    except Exception:  # noqa: BLE001  no settings: the general rule
        country = ""
    if country != "US":
        return _TAX_ELSE
    from core.region import money

    return _TAX_US.format(floor=money(400, ",.0f"), quarterly=money(1000, ",.0f"))


_FOOD_ELSE = ("Selling food you make or raise is ruled by each country (and often each region) differently: your local "
              "food safety authority or agriculture department has what's allowed from home and what needs a license.")


def _us_rule(text: str, elsewhere: str = _FOOD_ELSE):
    """Pure logic. A rule said only where his country is the US (states' rules), else `elsewhere`, his country's own
    office's (`core.region.country_of`; firewood's is forestry's, never food's: the review)."""
    def say(context, words: str = "") -> str:
        """The US rule, or the pointer to his country's food authority."""
        from core.region import country_of

        try:
            country = country_of(context)
        except Exception:  # noqa: BLE001  no settings: the general pointer
            country = ""
        if country == "US":
            return text
        return elsewhere
    return say


_QUARTERLY_ELSE = ("Your country's tax office sets its own dates and rates for self-employed income: ask it, or tell me the "
             "rule and I'll work your figures.")

# (what his words ask, the answer or a function of (context, words)), checked in order; each needs its own subject
RULES = (
    # a side business started and its books kept (a sweep, 2026-12-02: each went to the model); never its taxes
    (r"^(?![^?]*\b(?:tax\w*|eggs?|trucks?|cars?|plans?|documents?|accounts?|licen[cs]es?|permits?|did|when|llc)\b)"
     r"[^?]*\bhow (?:do|can|should|would) (?:i|we) (?:start|set up|begin|launch|get started with)\b[^?]*\b(?:side "
     r"(?:business|hustle|gig)|small business|(?:a |my |our )business)\b(?!'s)",
     "Starting a side business: pick one thing you can make or do well and a buyer you can name (a neighbor, a market, "
     "Etsy), and sell a few before you spend much: preorders tell you what people want. Price it from your costs, "
     "materials plus your hours at a fair wage plus 10 to 20% for the shop, then check what the same thing sells for. "
     "Check the rules where you live (a business license, the home-food rules for food, a sales tax permit), open a "
     "separate account or card for it, and keep its money and receipts apart from the first sale. Set some of each "
     "sale aside for taxes. Ask \"what should I charge for ...\" or \"how much should I set aside for taxes on my egg "
     "sales?\" and I'll work them out."),
    (r"^(?![^?]*\btax\w*\b)[^?]*\b(?:track\w*|keep(?:ing)? (?:track of|records? of)|record\w*|log\w*|organi[sz]e)\b"
     r"[^?]*\bbusiness\b[^?]*\b(?:expenses?|spending|costs?|receipts?|books?|money|income)\b",
     "Keeping a business's books: run every business charge through its own account or card, so the bank keeps the "
     "record; photograph each receipt the day you get it; put each expense in its category (supplies, feed, fuel, "
     "fees, tools, mileage) and each sale with its date; and keep them three years or more. Here: link your bank and "
     "ask \"which charges need a business?\" to sort them to it, tell me \"drove 34 miles to the feed store for the "
     "business\" to log mileage, and ask \"how's the business money?\" for how it's doing."),
    # a sweep, 2026-12-02: each went to the model; US rules, said only in the US
    (r"^(?![^?]*\b(?:set (?:aside|away)|save|on (?:my|our)|side|eggs?|sales|business|hustle|income)\b)[^?]*?(?:\b(?:"
     r"quarterly|estimated) (?:taxes|tax payments?|taxes due|tax)\b|\bwhen (?:are|is) (?:my )?(?:quarterly|estimated) "
     r"tax)",
     _us_rule("US quarterly estimated taxes are due April 15, June 15, September 15 and January 15 of the next year (the "
              "next business day when one falls on a weekend), with Form 1040-ES. Pay them if you'll owe $1,000 or more "
              "for the year; you're safe from the penalty paying 100% of last year's tax (110% if your income was over "
              "$150,000) or 90% of this year's.", _QUARTERLY_ELSE)),
    (r"\bhow much is (?:the )?self[- ]employment tax\b|\bwhat(?:'s| is) (?:the )?self[- ]employment tax(?: rate)?\b",
     _us_rule("US self-employment tax is 15.3% (12.4% Social Security, up to that year's wage cap, plus 2.9% Medicare) on "
              "92.35% of your net self-employment profit, on top of income tax; half of it is deducted from your "
              "income. Ask \"how much should I set aside for taxes on my egg sales?\" and I'll work out a set-aside.",
              _QUARTERLY_ELSE)),
    (r"\bemergency (?:fund|savings|money|cushion)\b|\brainy day (?:fund|savings)\b|\bsave\w*(?: aside| away)? for "
     r"emergencies\b", emergency_fund),
    (r"\b50 ?/? ?30 ?/? ?20\b|\bfifty thirty twenty\b",
     "The 50/30/20 rule splits take-home pay: about 50% to needs (housing, food, utilities, insurance, minimum "
     "payments), 30% to wants, and 20% to savings and paying debt down faster. It's a starting point: on a homestead, "
     "money put into what cuts a bill for good (a garden, hens, a wood stove) can count toward the 20."),
    # a side income's, never a house, car, land, stocks or timber sold (capital gains, no self-employment tax) or sales
    # tax (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:property|sales tax|refund|return due|file|house|home|car|truck|vehicle|land|acres?|stocks?|shares|"
     r"crypto\w*|bitcoin|timber|inheritance|garage sale|yard sale)\b)[^?]*?(?:\btax\w*\b[^?]*\b(?:side (?:income|"
     r"hustle|business|gig|job)|(?:selling|sales of|sell) (?:my |our )?(?:eggs|honey|goods|produce|vegetables|crafts|"
     r"baked goods|bread|jam|plants|firewood|meat|soap|candles|on etsy)|egg sales|produce sales|farm income|"
     r"self[- ]employ\w*|1099|my business|extra income)\b|\b(?:side (?:income|hustle|business|gig)|self[- ]employ\w*|egg sales|farm income)\b[^?]*\btax\w*\b|"
     r"\bset (?:aside|away) for (?:taxes|tax)\b|\bself[- ]employment tax\b)", side_tax),
    (r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?|regulations?|inspect\w*)\b[^?]*\b(?:sell\w*|sale)\b[^?]*\beggs?\b|"
     r"\bsell\w* eggs?\b[^?]*\b(?:licen[cs]e|permit|legal|allowed|law|rules?|regulations?)\b",
     _us_rule("Selling your own hens' eggs: most US states let a small flock sell straight to customers without a license "
     "(the cutoff runs from about 150 to 3,000 hens by state), as long as they're clean, kept at 45 F or below, and "
     "labeled ungraded with your name and address; many states forbid reusing store cartons. Selling to a store or "
     "restaurant usually needs a license and grading. Your state's department of agriculture has its own rules.")),
    (r"\bcottage food\b|\b(?:sell\w*|sale)\b[^?]*\b(?:baked goods|bread|cookies|jams?|jelly|candy|pies?|cakes?|"
     r"canned goods|pickles|salsa)\b[^?]*\b(?:from (?:my |our )?(?:home|house|kitchen)|licen[cs]e|permit|legal|"
     r"allowed|law)\b|\b(?:licen[cs]e|permit|legal|allowed)\b[^?]*\bsell\w*\b[^?]*\b(?:baked goods|bread|cookies|jams?|"
     r"pies?|cakes?|food)\b",
     _us_rule("Cottage food laws (every US state has a version) let you make and sell shelf-stable foods from your home kitchen "
     "straight to customers: breads, cookies, cakes without cream fillings, jams and jellies, dry mixes, candy, often "
     "high-acid pickles. Meat, dairy, cream pies, low-acid canned goods and most things needing a fridge aren't "
     "allowed. Most states ask for a label (your name, address, ingredients, allergens and \"made in a home kitchen\"), "
     "some a permit, a food handler course or a yearly sales cap. Your state's department of agriculture or health "
     "has its list.")),
    # raw milk and firewood, each its own (a sweep, 2026-12-02)
    (r"\braw milk\b[^?]*\b(?:licen[cs]e|permit|legal|allowed|law|sell\w*|sale)\b|\b(?:licen[cs]e|permit|legal|allowed)\b"
     r"[^?]*\bsell\w*\b[^?]*\braw milk\b|\bherd ?shares?\b",
     _us_rule("Raw milk is the most tightly ruled food there is: some US states allow it sold in stores, some only "
              "from the farm, some only through a herd share (buyers own part of the animal), and some ban its sale "
              "outright. Your state's department of agriculture has its rule; a permit and regular testing are usual "
              "where it's allowed.")),
    (r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?)\b[^?]*\bsell\w*\b[^?]*\bfire ?wood\b|\bsell\w* fire ?wood\b[^?]*"
     r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?)\b",
     _us_rule("Selling firewood rarely needs a license in the US, but most states require selling it by the cord or a "
              "stated part of one (128 cubic feet stacked), never by the \"load\" or \"face cord\" alone, and many "
              "restrict or advise against moving it far (across county or state lines) because of pests like the "
              "emerald ash borer: buy and sell it local, or kiln-dried and certified. Your state's forestry or "
              "agriculture department has its rules.",
              "Selling firewood: sell it by a stated measure (a cord or cubic metres stacked), and keep it local, since "
              "moving firewood spreads tree pests; your country's forestry or agriculture department has its rules.")),
)


def money_rule(context, words: str = "") -> Optional[str]:
    """Pure logic but for the budget and his country. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer(context, said) if callable(answer) else answer
    return None


def register_money_rule_actions(registry) -> None:
    """Registers money_rule (the Budget app's): read only, his own words. Its description names US quarterly tax dates and self-employment tax too."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="money_rule", domain="budget",
        description="A money rule of thumb: an emergency fund (with his own spending), the 50/30/20 split, taxes on "
                    "side income, US quarterly tax dates and self-employment tax, selling eggs or baked goods from "
                    "home.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: money_rule(c, str(a.get("question") or "")) or (
            "Which one? I know emergency funds, the 50/30/20 rule, taxes on side income, quarterly tax dates, "
            "self-employment tax, and the rules for selling eggs or baked goods from home."),
        prompt_arg="question", trigger_phrases=("emergency fund", "50/30/20", "cottage food")))
