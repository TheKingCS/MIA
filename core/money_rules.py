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


def emergency_fund(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how much should I have in an emergency fund?": 3 to 6 months of expenses, said in his own money when the
    budget holds his last three months' expenses, else the rule and how to get his figure."""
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
    month = went / (DAYS_LOOKED_BACK / 30.4)
    return (f"Your logged spending runs about {money(month, ',.0f')} a month (the last three months), so 3 to 6 months "
            f"is about {money(month * 3, ',.0f')} to {money(month * 6, ',.0f')}. " + rule)


_TAX_US = ("In the US: income from selling eggs, goods or side jobs is taxable once it's a profit (sales less what it "
           "cost you), and over 400 dollars of net profit a year also owes self-employment tax, about 15.3%, on top of "
           "income tax. Set aside about 25 to 30% of the profit, pay it as quarterly estimates (Form 1040-ES) once you "
           "expect to owe 1,000 dollars or more, and keep every receipt: feed, supplies, mileage and a share of tools "
           "count against it. A tax preparer is worth it the first year.")
_TAX_ELSE = ("Side income is usually taxable once it's a profit (sales less what it cost you). Keep every receipt, set "
             "aside a share of the profit as you go (a quarter is a common cushion), and check your country's tax "
             "office for the threshold and how often to pay.")


def side_tax(context, words: str = "") -> str:
    """For "how much should I set aside for taxes on my side income?": the US figures where his country is the US
    (`core.region.country_of`), else the general rule and his country's tax office."""
    from core.region import country_of

    try:
        country = country_of(context)
    except Exception:  # noqa: BLE001  no settings: the general rule
        country = ""
    return _TAX_US if country == "US" else _TAX_ELSE


def _us_rule(text: str):
    """Pure logic. A rule said only where his country is the US (states' food rules), else his country's own office's
    (`core.region.country_of`)."""
    def say(context, words: str = "") -> str:
        """The US rule, or the pointer to his country's food authority."""
        from core.region import country_of

        try:
            country = country_of(context)
        except Exception:  # noqa: BLE001  no settings: the general pointer
            country = ""
        if country == "US":
            return text
        return ("Selling food you make or raise is ruled by each country (and often each region) differently: your "
                "local food safety authority or agriculture department has what's allowed from home and what needs a "
                "license.")
    return say


# (what his words ask, the answer or a function of (context, words)), checked in order; each needs its own subject
RULES = (
    (r"\bemergency (?:fund|savings|money|cushion)\b|\brainy day (?:fund|savings)\b|\bsave\w*(?: aside| away)? for "
     r"emergencies\b", emergency_fund),
    (r"\b50 ?/? ?30 ?/? ?20\b|\bfifty thirty twenty\b",
     "The 50/30/20 rule splits take-home pay: about 50% to needs (housing, food, utilities, insurance, minimum "
     "payments), 30% to wants, and 20% to savings and paying debt down faster. It's a starting point: on a homestead, "
     "money put into what cuts a bill for good (a garden, hens, a wood stove) can count toward the 20."),
    (r"^(?![^?]*\b(?:property|sales tax rate|refund|return due|file)\b)[^?]*?(?:\btax\w*\b[^?]*\b(?:side (?:income|"
     r"hustle|business|gig|job)|selling|sales|sell|egg sales|farm income|self[- ]employ\w*|1099|my business|extra "
     r"income)\b|\b(?:side (?:income|hustle|business|gig)|self[- ]employ\w*|egg sales|farm income)\b[^?]*\btax\w*\b|"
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
              "forbid moving it across county or state lines because of pests like the emerald ash borer: buy and sell "
              "it local, or kiln-dried and certified. Your state's forestry or agriculture department has the "
              "quarantine map.")),
)


def money_rule(context, words: str = "") -> Optional[str]:
    """Pure logic but for the budget and his country. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer(context, said) if callable(answer) else answer
    return None


def register_money_rule_actions(registry) -> None:
    """Registers money_rule (the Budget app's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="money_rule", domain="budget",
        description="A money rule of thumb: an emergency fund (with his own spending), the 50/30/20 split, taxes on "
                    "side income, selling eggs or baked goods from home.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: money_rule(c, str(a.get("question") or "")) or (
            "Which one? I know emergency funds, the 50/30/20 rule, taxes on side income, and the rules for selling "
            "eggs or baked goods from home."),
        prompt_arg="question", trigger_phrases=("emergency fund", "50/30/20", "cottage food")))
