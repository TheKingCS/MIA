"""
core.buying_prices
====================

What the homestead's purchases usually cost him (a sweep, 2026-12-02: "how much does a cow cost?", "how much are
chicks?", "how much do bees cost?", "how much does a tractor cost?", "how much does a 7000 watt generator cost?",
"how much does a septic system cost?" and "how much does it cost to keep a chicken?" all went to the model, which can
make a figure up). Each thing is a row in `PRICES`: its words, what it is, its usual ranges and a note; a generator is
priced by the watts said (`_GENERATORS`), and keeping hens by the number said (`keep_hens`). Typical late-2026 US
figures, said as US figures where his country isn't the US, in his currency's sign through core.region.money.

`say(context, words)` is the answer, None when his words name nothing here (the selling prices are
core/farm_prices, a side job's core/service_rates, a structure's core/build_cost, a well's
core/homestead_estimates); `register_buying_price_actions` puts it on the Budget app as `buying_price`.
"""

from __future__ import annotations

import re
from typing import Optional

# (his words, what it is, ((what, low, high), ...), a note): checked in order, the first match answers
PRICES = (
    (r"\b(?:cows?|cattle|steers?|heifers?|calf|calves|milk cows?|dairy cows?|jerseys?|angus)\b", "cattle",
     (("a weaned feeder calf", 1200, 2000), ("a bred heifer", 2500, 4000), ("a family milk cow in milk", 2000, 4000)),
     "cattle prices were near record highs through 2026; a sale barn runs lower than a breeder, and a family cow's "
     "temperament and testing (TB, brucellosis, Johne's) are worth paying for"),
    (r"\b(?:chicks?|baby chickens?|day[- ]old (?:chicks?|pullets?))\b", "chicks",
     (("a straight-run day-old chick", 3, 5), ("a sexed pullet chick", 4, 7), ("a Cornish cross meat chick", 2, 4)),
     "hatcheries ship in lots of 15 to 25 with a shipping charge; the feed store sells singles in spring"),
    (r"\b(?:bees|honey ?bees|a package of bees|nucs?|beehives?|hives?)\b", "bees",
     (("a 3 lb package with a queen", 150, 225), ("a nuc (a small working colony)", 200, 300),
      ("a hive's boxes and frames", 150, 300), ("a starter kit with a veil, smoker and tool", 250, 450)),
     "order packages and nucs in winter for spring pickup; a nuc builds up faster than a package"),
    (r"\b(?:solar panels?|pv panels?)\b", "solar panels",
     (("a 400 watt panel", 100, 250), ("a watt of panel on its own", 0.25, 0.6),
      ("a watt installed, a whole grid-tied system", 2.5, 3.5)),
     "ask \"how much solar do I need for 900 kwh a month?\" and I'll size and price a whole system"),
    (r"\b(?:septic(?: systems?| tanks?)?)\b", "a septic system",
     (("a conventional tank and drain field, installed", 5000, 15000),
      ("a mound or engineered system, installed", 12000, 30000), ("the perc test and permit", 500, 2000)),
     "the soil test decides which you can have; a pump-out every 3 to 5 years runs a few hundred"),
    (r"\b(?:(?<!lawn )(?<!garden )(?<!riding )(?:compact |sub-?compact |used |new |small )?tractors?)(?! supply)\b",
     "a tractor",
     (("a new subcompact (about 20 to 25 hp)", 15000, 25000), ("a new compact (about 25 to 40 hp)", 25000, 45000),
      ("a used compact", 10000, 25000)),
     "a loader adds several thousand and each implement more; ask \"what size tractor do I need for 10 acres?\""),
    (r"\b(?:chain ?saws?)\b", "a chainsaw",
     (("a homeowner saw, 14 to 18 inch", 200, 350), ("a farm or rancher saw, 18 to 20 inch", 400, 600),
      ("a professional saw", 700, 1200)),
     "add chaps, a helmet with a screen and ear muffs, a file kit and a spare chain before the first cut"),
)
# a generator by the watts said: (up to watts, what, low, high)
_GENERATORS = ((3500, "an inverter generator, 2,000 to 3,500 watts", 500, 1200),
               (8000, "a portable generator, 5,000 to 8,000 watts", 600, 1200),
               (13000, "a large portable generator, 9,000 to 13,000 watts", 1000, 2000),
               (30000, "a standby generator, 14 to 26 kW (the unit alone)", 4000, 7000))
STANDBY_INSTALLED = (9000, 15000)  # a standby generator installed with its automatic transfer switch
HEN_FEED_LB_YEAR = 90  # a laying hen's layer feed a year (core/animal_facts.HEN_FEED)
FEED_PER_LB = (0.30, 0.45)  # layer feed by the 50 lb bag, late 2026
HEN_EXTRAS = (10, 20)  # bedding, oyster shell, grit and a share of the coop's upkeep, a hen a year

_ASKED = re.compile(r"\bhow much (?:does|do|is|are|would|will|did)\b|\bwhat (?:does|do|would|will) [^?]{2,40}\bcost\b|"
                    r"\b(?:price|cost) of\b|\bhow much (?:for|to buy)\b", re.I)
_KEEP_HENS = re.compile(r"\bcost(?:s)? (?:to|of) (?:keep|keeping|raise|raising|feed|feeding) (?:a |an |one |(?P<n>\d+) )?"
                        r"(?:laying )?(?:hens?|chickens?|layers?)\b|\b(?:hens?|chickens?|layers?) cost (?:to keep|a "
                        r"year)\b", re.I)
# selling, a part or upkeep of one, a structure or a rental: never the buying price
_NOT_BUYING = re.compile(r"\b(?:sell|selling|sold|worth|charge|rent|renting|lease|feed for|parts?|repair\w*|fix\w*|"
                         r"service|insurance|tax\w*|coop|barn|shed|fence|run|pen|tank cleaning|pump(?:ed|ing)? "
                         r"out)\b", re.I)


def _where(context) -> str:
    """Pure logic but for his country. How the figures are said: as US figures where he isn't in the US."""
    from core.region import country_of

    try:
        return "typical late-2026 US figures" if country_of(context) != "US" else ("typical late-2026 figures that "
                                                                                  "vary by region")
    except Exception:  # noqa: BLE001  no settings: the default region's
        return "typical late-2026 figures that vary by region"


def _m(value: float) -> str:
    """A figure in his currency: cents under ten, whole above."""
    from core.region import money

    return money(value, ",.2f") if value < 10 and value != int(value) else money(value, ",.0f")


def keep_hens(context, words: str) -> Optional[str]:
    """For "how much does it cost to keep a chicken?": a hen's year (HEN_FEED_LB_YEAR of feed at FEED_PER_LB, plus
    HEN_EXTRAS), times the hens his words say; None when his words don't ask that."""
    found = _KEEP_HENS.search(str(words or ""))
    if not found:
        return None
    n = int(found.group("n") or 1)
    low = n * (HEN_FEED_LB_YEAR * FEED_PER_LB[0] + HEN_EXTRAS[0])
    high = n * (HEN_FEED_LB_YEAR * FEED_PER_LB[1] + HEN_EXTRAS[1])
    who = "a laying hen" if n == 1 else f"{n} laying hens"
    return (f"Keeping {who} runs about {_m(low)} to {_m(high)} a year: about {HEN_FEED_LB_YEAR * n:,} lb of layer "
            f"feed at {_m(FEED_PER_LB[0])} to {_m(FEED_PER_LB[1])} a pound is most of it, then bedding, oyster shell "
            f"and grit; {_where(context)}. Free-ranging cuts the feed; the coop and the chicks are the start-up, apart.")


def say(context, words: str = "") -> Optional[str]:
    """The answer for what something he'd buy usually costs (see the module's opening), or None when his words ask
    no buying price or name nothing here."""
    said = str(words or "")
    kept = keep_hens(context, said)
    if kept:
        return kept
    if not _ASKED.search(said) or _NOT_BUYING.search(said):
        return None
    if re.search(r"\bgenerators?\b", said, re.I):
        watts = re.search(r"\b(\d{1,2}(?:,\d{3}|\d{3})|\d{1,2}(?:\.\d)?)\s*(k ?w|kilowatts?|watts?|w)\b", said, re.I)
        if not watts:
            return None  # a generator's size is generator_size's question first
        n = float(watts.group(1).replace(",", ""))
        n = n * 1000 if watts.group(2).lower().startswith("k") else n
        row = next((r for r in _GENERATORS if n <= r[0]), None)
        if row is None:
            return None
        head = f"{row[1][0].upper()}{row[1][1:]}: about {_m(row[2])} to {_m(row[3])}; {_where(context)}."
        if row[0] == _GENERATORS[-1][0]:
            return (head + f" Installed with its automatic transfer switch, about {_m(STANDBY_INSTALLED[0])} to "
                    f"{_m(STANDBY_INSTALLED[1])}, by a licensed electrician.")
        return (head + f" Add an interlock kit or a transfer switch (about {_m(150)} to {_m(500)}) and an electrician "
                "to run a house on it, never a backfeed cord.")
    for pattern, name, ranges, note in PRICES:
        if re.search(pattern, said, re.I):
            lines = "; ".join(f"{what} {_m(low)} to {_m(high)}" for what, low, high in ranges)
            return f"For {name}: {lines}; {_where(context)}. {note[0].upper()}{note[1:]}."
    return None


def register_buying_price_actions(registry) -> None:
    """Registers buying_price (the Budget app's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="buying_price", domain="budget",
        description="What a homestead purchase usually costs: cattle, chicks, bees, solar panels, a septic system, a "
                    "tractor, a chainsaw, a generator by its watts, and keeping laying hens a year.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")) or (
            "Which purchase? I know cattle, chicks, bees, solar panels, a septic system, a tractor, a chainsaw, a "
            "generator by its watts, and keeping laying hens."),
        prompt_arg="question", trigger_phrases=()))
