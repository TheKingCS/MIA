"""
core.request_conflicts
========================

A request that contradicts itself is asked about before anything is planned (the C01-T04 live run, 2026-12-30,
D-030: a coop due March 3 that can't be started until March 10 got a build schedule, an $800 budget with $1,100 of
items got a shopping plan, a vegetarian got a week of venison, and a 4 x 8 ft bed called "40 square feet" was planned
at 40). The model and the plan calculators answer what they're given, so the conflict is found here, in code, from
the request's own words, and said back as a question: which should she go by?

`conflict(text)` (pure): the first conflict found, said in a sentence, or None. Four kinds:
- **dates**: something due by one day that can't start until a later one ("before March 3", "can't start until
  March 10");
- **money**: a total budget that the amounts listed after it come to more than;
- **diet**: "I'm vegetarian" (or vegan) with a meat (or, vegan, an animal food) asked for in the same request;
- **area**: "4 feet by 8 feet, which is 40 square feet", where the sides don't multiply to the area said.
`reply(text)` (pure): the question she asks, or None.

Pure logic: no store, no model.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

_MONTHS = {m: i for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                       "september", "october", "november", "december"), start=1)}
_MONTH = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|" \
         r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?\s+(\d{1,2})(?:st|nd|rd|th)?"
_DUE = re.compile(r"\b(?:before|by|no later than|due(?: on| by)?|arrive[sd]? on|finished (?:by|on))\s+(?:the\s+)?"
                  + _MONTH, re.I)
_START = re.compile(r"\b(?:can'?t|cannot|can not|won'?t be able to|unable to|not able to)\s+(?:even\s+)?(?:start|begin|"
                    r"get to it|break ground)\w*(?:\s+\w+){0,3}?\s+(?:until|till|before)\s+(?:the\s+)?" + _MONTH
                    + r"|\b(?:not|won'?t start)\s+until\s+(?:the\s+)?" + _MONTH, re.I)
_MONEY = r"\$\s?(\d[\d,]*(?:\.\d{1,2})?)"
_BUDGET = re.compile(r"\bbudget\b[^.$]{0,25}?" + _MONEY + r"|" + _MONEY + r"\s+(?:total\s+)?budget\b", re.I)
_DIET = re.compile(r"\b(?:i'?m|i am|we'?re|we are)\s+(?:a\s+|strictly\s+|strict\s+)?(vegetarian|vegan)s?\b|"
                   r"\bi (?:don'?t|do not|never) eat (meat)\b", re.I)
_MEAT = r"beef|steak|pork|bacon|ham|sausage|chicken|turkey|lamb|mutton|goat meat|venison|elk|bison|duck|veal|brisket|" \
        r"ribs|pepperoni|salami|jerky|meatballs?|hamburgers?|burgers?|fish|salmon|tuna|shrimp|crab|lobster"
_ANIMAL = _MEAT + r"|eggs?|cheese|milk|butter|yogurt|honey|cream"
_AREA = re.compile(r"(\d+(?:\.\d+)?)\s*(?:feet|foot|ft\.?|')\s*(?:by|x|×)\s*(\d+(?:\.\d+)?)\s*(?:feet|foot|ft\.?|')?"
                   r"[^.?!]{0,30}?\b(?:which is|that'?s|that is|so it'?s|making it|making|=|equals|for a total of|or)\s+"
                   r"(?:about\s+)?(\d+(?:\.\d+)?)\s*(?:square feet|sq\.? ?ft\.?|sq\.? feet|ft²|square foot)", re.I)


def _day(month: str, day: str) -> Optional[date]:
    """Pure logic. A month and day as a date in a fixed year (only their order matters), or None."""
    name = month.lower().rstrip(".")
    number = next((n for full, n in _MONTHS.items() if full.startswith(name[:3])), None)
    try:
        return date(2000, number, int(day)) if number else None
    except ValueError:
        return None


def _said(month: str, day: str) -> str:
    """Pure logic. A month and day as he'd say it ("March 3")."""
    found = _day(month, day)
    return f"{found:%B} {found.day}" if found else f"{month} {day}"


def _amount(text: str) -> float:
    """Pure logic. "$1,100" as 1100.0."""
    return float(text.replace(",", ""))


def conflict(text: str) -> Optional[str]:
    """Pure logic. The first way the request contradicts itself (see the module's opening), in a sentence, or None."""
    said = str(text or "")
    due, start = _DUE.search(said), _START.search(said)
    if due and start:
        month, day = (start.group(1), start.group(2)) if start.group(1) else (start.group(3), start.group(4))
        by, begin = _day(due.group(1), due.group(2)), _day(month, day)
        if by and begin and begin > by:
            return (f"it has to be done by {_said(due.group(1), due.group(2))}, but it can't start until "
                    f"{_said(month, day)}")
    budget = _BUDGET.search(said)
    if budget:
        total = _amount(budget.group(1) or budget.group(2))
        rest = said[budget.end():]
        items = [_amount(m) for m in re.findall(_MONEY, rest)]
        if len(items) >= 2 and sum(items) > total:
            return (f"the budget is ${total:,.0f}, but the amounts listed come to ${sum(items):,.0f}")
    diet = _DIET.search(said)
    if diet:
        vegan = (diet.group(1) or "").lower() == "vegan"
        food = re.search(r"\b(" + (_ANIMAL if vegan else _MEAT) + r")\b", said[:diet.start()] + " " + said[diet.end():],
                         re.I)
        if food:
            word = food.group(1).lower()
            if diet.group(2):
                return f"you said you don't eat meat, but {word} {'are' if word.endswith('s') else 'is'} meat"
            who = "vegan" if vegan else "vegetarian"
            return f"you said you're {who}, but {word} {'aren' if word.endswith('s') else 'isn'}'t {who}"
    area = _AREA.search(said)
    if area:
        a, b, stated = (float(area.group(i)) for i in (1, 2, 3))
        if abs(a * b - stated) > 0.5:
            return (f"{area.group(1)} by {area.group(2)} feet is {a * b:g} square feet, not {area.group(3)}")
    return None


# Something asked of her (a plan, a schedule, a list, a count, "sound right?"), not only something told
_ASKS = re.compile(r"\?|\b(?:plan|schedule|make|write|draw up|list|figure|work out|build|how many|how much|what should|"
                   r"help me|give me|put together|come up with|sound right)\b", re.I)


def reply(text: str) -> Optional[str]:
    """Pure logic. The question asked about a request that contradicts itself: what doesn't add up, and which to go
    by, before anything is planned; None when it doesn't, or when nothing is asked of her (`_ASKS`: a thing he only
    tells her is kept as he said it)."""
    if not _ASKS.search(str(text or "")):
        return None
    found = conflict(text)
    if found is None:
        return None
    return f"Before I plan that, one thing doesn't add up: {found}. Which should I go by?"
