"""
core.buy_or_rent
==================

"Should I buy or rent a tiller?" worked out in code (a sweep, 2026-12-01: it was answered with the finds for his
projects, which never said a word about renting). For the tool his words name (`TOOLS`: typical late-2026 rental
day rates and new prices, said as typical), the days of renting that cost what buying does, and against the days a
year he says he'd use it ("3 days a year"), the years until buying pays; what owning costs beside the price
(upkeep, storage, the resale left) and when renting wins anyway. His own figures in his words ("rent for $85 a day",
"buy for $1,400") come first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

# tool: (the words that name it, a day's rent (low, high), new (low, high), a note)
TOOLS = {
    "tiller": (r"(?:rear[- ]tine |front[- ]tine )?tillers?|rototillers?", (60, 90), (800, 2000),
               "a rear-tine for breaking new ground; a small front-tine for beds"),
    "log splitter": (r"(?:log |wood )?splitters?", (75, 120), (1200, 2500), "a 25-ton gas splitter"),
    "wood chipper": (r"(?:wood )?chippers?|chipper shredders?", (150, 300), (1500, 4000), ""),
    "stump grinder": (r"stump grinders?", (150, 250), (2500, 5000), ""),
    "post hole auger": (r"(?:post ?hole |earth )?augers?|post hole diggers?", (60, 100), (300, 600),
                        "a one-man gas auger; two-man and tractor ones cost more"),
    "pressure washer": (r"pressure washers?|power washers?", (60, 90), (300, 600), ""),
    "trencher": (r"trenchers?|ditch witch", (100, 200), (2000, 4000), "walk-behind"),
    "skid steer": (r"skid ?steers?|bobcats?", (250, 400), (30000, 60000), "a used one far less"),
    "mini excavator": (r"(?:mini )?excavators?|mini diggers?", (300, 450), (40000, 70000), "a used one far less"),
    "aerator": (r"(?:lawn |core )?aerators?", (70, 100), (1000, 2500), ""),
    "floor sander": (r"floor sanders?|drum sanders?", (60, 100), (1500, 3000), ""),
    "generator": (r"generators?", (60, 100), (500, 1500), "a portable one; it also covers outages, renting never "
                                                           "does when they come"),
    # a sweep of decisions (2026-12-01): "should I buy a tractor?" had gone to the model
    # never a lawn or garden tractor (a riding mower) or Tractor Supply (the review)
    "tractor": (r"(?<!lawn )(?<!garden )(?<!riding )(?:compact |sub-?compact |small |used )?tractors?(?! supply)",
                (150, 300), (20000, 35000),
                "a 25 hp compact with a loader new, a used one about half; it does many jobs (mowing, moving "
                "dirt and hay, snow, a tiller or post auger on it), so count every job's days, and a used one plus its "
                "upkeep often beats both"),
}
_DAYS = re.compile(r"(\d{1,3}|one|two|three|four|five|six|ten)\s*(?:days?|times)\s*(?:a|per|each|every)\s*year", re.I)
_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}
_RENT = re.compile(r"rent(?:s|ing|al)?[^$\d]{0,20}\$?\s?(\d[\d,]*)(?: dollars)?\s*(?:a|per|/)\s*day", re.I)
_BUY = re.compile(r"(?:buy(?: one| it)?(?: new)?(?: for)?|costs?|price is|pay)\s*\$\s?(\d[\d,]*)|\$\s?(\d[\d,]*)\s*new|"
                  # "buy a used tractor for $12,000": up to three plain words between, never "for my neighbor" or
                  # "$5 a day" (the review)
                  r"\bbuy (?:a|an|the|one)\s+(?:(?!(?:for|my|his|her|our|their|your|the)\b)[a-z-]+\s+){1,3}for\s*\$\s?"
                  r"(\d[\d,]*)(?!\s*(?:a|per|/|an)\s*(?:day|hour|week))",
                  re.I)  # never "rents for $85"; "buy a tractor for $12,000" (2026-12-01)


def tool_in(words: str) -> Optional[str]:
    """Pure logic. The tool his words name, the longest words winning, or None."""
    best, longest = None, 0
    for name, (pattern, *_rest) in TOOLS.items():
        found = re.search(rf"\b(?:{pattern})\b", str(words or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


def say(context, words: str = "") -> str:
    """The answer (see the module's opening); his own rent or price read from his words ("rents for $85 a day",
    "buy a tractor for $12,000")."""
    from core.region import money

    said = str(words or "")
    tool = tool_in(said)
    if tool is None:
        return "Which tool? I have typical rent and buy prices for " + ", ".join(TOOLS) + "."
    _pattern, rent, buy, note = TOOLS[tool]
    his_rent = _RENT.search(said)
    his_buy = _BUY.search(said)
    rent = (float(his_rent.group(1).replace(",", "")),) * 2 if his_rent else rent
    buy = (float((his_buy.group(1) or his_buy.group(2) or his_buy.group(3)).replace(",", "")),) * 2 if his_buy else buy
    m = lambda v: money(v, ",.0f")  # noqa: E731
    span = lambda pair: m(pair[0]) if pair[0] == pair[1] else f"{m(pair[0])} to {m(pair[1])}"  # noqa: E731
    even = (buy[0] / rent[1], buy[1] / rent[0])

    def count(pair, unit):
        """"12 days" or "9 to 33 days"."""
        return f"{pair[0]:.0f} {unit}" if round(pair[0]) == round(pair[1]) else f"{pair[0]:.0f} to {pair[1]:.0f} {unit}"

    out = (f"A {tool} rents for about {span(rent)} a day and costs about {span(buy)} new"
           + (f" ({note})" if note else "") + f": about {count(even, 'days')} of renting buy one.")
    days = _DAYS.search(said)
    if days:
        raw = days.group(1).lower()
        per_year = int(raw) if raw.isdigit() else _WORDS[raw]
        years = (even[0] / per_year, even[1] / per_year)
        paid = count(years, "years") if years[1] >= 1 else "under a year"
        out += (f" At {per_year} day{'s' if per_year != 1 else ''} a year, buying pays for itself in about "
                f"{paid}" + (": rent it." if years[0] > 5 else
                                                            ": buying makes sense if you'll keep it running." if
                                                            years[1] <= 3 else "."))
    else:
        out += " Tell me how many days a year you'd use it and I'll say which wins."
    return (out + " Owning adds upkeep (oil, blades, a carburetor that gums up sitting), storage and the hauling you "
            "skip, and gets back about half when you sell a used one; renting wins for a job once a year or a big "
            "machine, buying when you'd use it often or the rental yard is far. Typical late-2026 prices.")


def register_buy_or_rent_actions(registry) -> None:
    """Registers buy_or_rent (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="buy_or_rent", domain="toolbox",
        description="Whether to buy or rent a tool or machine: typical rent a day and new price, the days that pay for "
                    "it, and against the days a year he'd use it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("buy or rent", "rent or buy", "worth buying a", "should i rent")))
