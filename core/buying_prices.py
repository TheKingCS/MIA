"""
core.buying_prices
====================

What the homestead's purchases usually cost him (a sweep, 2026-12-02: "how much does a cow cost?", "how much are
chicks?", "how much do bees cost?", "how much does a tractor cost?", "how much does a 7000 watt generator cost?",
"how much does a septic system cost?" and "how much does it cost to keep a chicken?" all went to the model, which can
make a figure up). Each thing is a row in `PRICES`: its words, what it is, its usual ranges and a note; a generator is
priced by the watts said (`_GENERATORS`, a standby one when he says standby or it's over a portable's size), and
keeping hens by the number said (`keep_hens`), and a pole barn by the square foot for the size said (`pole_barn`, a
sweep 2026-12-02, with a shipping container's row). Typical late-2026 US figures, in his currency's sign through
core.region.money in the US and written as US dollars ("US$1,600") elsewhere, never his own sign on a US figure.

Only a price to buy the thing whole is answered (its review, 2026-12-02): never a part or a service of it (a tractor
tire, a chainsaw chain, a septic pumping), what it weighs, makes or eats, his own ("my tractor payment"), a beef share
(the farm table's "quarter cow"), the skin's hives, a calf muscle or a jersey sweater.

What to save a month for one (`save_monthly`, a sweep 2026-12-03: "how much do I need to save each month to buy a
tractor?") is its usual price over the months to the day he names, a year when none.

`say(context, words)` is the answer, None when his words name nothing here (the selling prices are
core/farm_prices, a side job's core/service_rates, a structure's core/build_cost, a well's
core/homestead_estimates); `register_buying_price_actions` puts it on the Budget app as `buying_price`.
"""

from __future__ import annotations

import re
from typing import Optional

# (his words, what it is, ((what, low, high), ...), a note): checked in order, the first match answers
PRICES = (
    (r"\b(?:cows?|cattle|steers?|heifers?|cal(?:f|ves)(?! muscles?)|(?:jersey|angus|holstein|hereford|dexter) (?:cows?|"
     r"heifers?|steers?|cal(?:f|ves)|cattle))\b", "cattle",
     (("a weaned feeder calf", 1600, 2600), ("a bred heifer", 3000, 4500), ("a family milk cow in milk", 2500, 4500)),
     "cattle prices were near record highs through 2025 and 2026; a sale barn runs lower than a breeder, and a family "
     "cow's temperament and testing (TB, brucellosis, Johne's) are worth paying for"),
    (r"\b(?:chicks|chick|baby chickens?|day[- ]old (?:chicks?|pullets?))\b(?!\s*peas)", "chicks",
     (("a straight-run day-old chick", 3, 5), ("a sexed pullet chick", 4, 7), ("a Cornish cross meat chick", 2, 4)),
     "hatcheries ship in lots of 15 to 25 with a shipping charge; the feed store sells singles in spring"),
    # beekeeping's own words, never the skin's hives or bumble bees (the review)
    (r"\b(?:honey ?bees|packages? of bees|bee packages?|packaged bees|nucs?|nucleus colon\w+|bee ?hives?|hives? of "
     r"bees|(?<!bumble )bees(?= for (?:a|my|the|our) (?:bee)?hive| to start))\b|^(?![^?]*\bbumble)[^?]*\bhow much "
     r"(?:do|does|are|is) (?:a |some )?bees(?: cost)?\s*[?.!]*\s*$", "bees",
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
    (r"\b(?:shipping|cargo|conex) containers?\b|\bconex(?: box)?\b", "a shipping container",
     (("a used 20 ft container (wind and watertight)", 2000, 3500), ("a used 40 ft container", 3000, 5500),
      ("a new (one-trip) 20 ft container", 4000, 6500), ("delivery, by the mile from the depot", 300, 1200)),
     "a level, firm pad (gravel or blocks under the corners) and room for the truck to tilt it off; vents and a "
     "coat of paint keep it dry inside, and many counties count one as a building that needs a permit"),
    (r"\b(?:chain ?saws?)\b", "a chainsaw",
     (("a homeowner saw, 14 to 18 inch", 200, 350), ("a farm or rancher saw, 18 to 20 inch", 400, 600),
      ("a professional saw", 700, 1200)),
     "add chaps, a helmet with a screen and ear muffs, a file kit and a spare chain before the first cut"),
)
# a gas generator by the watts said: (up to watts, what, low, high); a standby one when he says so or it's bigger
_GENERATORS = ((3500, "an inverter generator, 2,000 to 3,500 watts", 500, 1200),
               (8000, "a portable generator, 3,500 to 8,000 watts", 600, 1200),
               (15000, "a large portable generator, 8,000 to 15,000 watts", 1000, 2200))
_STANDBY = ("a standby generator, about 14 to 26 kW (the unit alone)", 4000, 7000)
STANDBY_INSTALLED = (9000, 15000)  # a standby generator installed with its automatic transfer switch
HEN_FEED_LB_YEAR = 90  # a laying hen's layer feed a year (core/animal_facts.HEN_FEED)
FEED_PER_LB = (0.30, 0.45)  # layer feed by the 50 lb bag, late 2026
HEN_EXTRAS = (10, 20)  # bedding, oyster shell, grit and a share of the coop's upkeep, a hen a year

# a price asked: a cost word, or "how much is/are <thing>" with nothing else asked
_ASKED = re.compile(r"\b(?:cost|costs|price|prices|priced|pay for|to buy|go for)\b|^\s*(?:hey mia,? )?(?:so |and |ok,? )?"
                    r"how much (?:is|are) (?:a |an |one |some )?[a-z0-9,.' -]{2,40}\s*[?.!]*\s*$", re.I)
_KEEP_HENS = re.compile(r"\bcost(?:s)? (?:to|of) (?:keep|keeping|raise|raising|feed|feeding) (?:a |an |one |(?P<n>\d+) )?"
                        r"(?:laying )?(?:hens?|chickens?|layers?)\b|\b(?:a |an |one |(?P<n2>\d+) )?(?:laying )?(?:hens?|"
                        r"chickens?|layers?) cost (?:to keep|a year|each year|per year)\b", re.I)
# a part, a service or upkeep of one, its weight or output, a share of meat, his own, a structure, selling, a
# medical or a person's thing: never the buying price (the review)
_NOT_BUYING = re.compile(
    r"\b(?:sell|selling|sold|worth|charge|rent|renting|lease|feed for|parts?|repair\w*|fix\w*|service\w*|insurance|"
    r"tax\w*|coop|barn|shed|fence|run|runs|running|pen|tires?|chains?|bars?|blades?|sharpen\w*|inspect\w*|pump\w*|"
    r"filters?|oil|batter(?:y|ies)|weigh\w*|weight|produce\w*|output|make|makes|generate\w*|eat|eats|drink\w*|"
    r"butcher\w*|process\w*|my|our|payments?|bills?|beef|quarter|half|whole (?:hog|pig|cow|steer|beef|animal)|hanging|pounds?|lb|per|vet|visit|surgery|"
    r"medic\w*|treat\w*|sweaters?|shirts?|solar generators?|power stations?)\b", re.I)


def _us(context) -> bool:
    """Pure logic but for his country. Whether he's in the US (the default region's when settings can't say)."""
    from core.region import country_of

    try:
        return country_of(context) == "US"
    except Exception:  # noqa: BLE001  no settings: the default region's
        return True


def _where(context) -> str:
    """How the figures are said: US figures, said as that where he isn't in the US."""
    return "typical late-2026 figures that vary by region" if _us(context) else ("typical late-2026 US figures, in "
                                                                                "US dollars")


def _m(context, value: float) -> str:
    """A figure: his currency in the US (cents under ten, whole above), else US dollars written as such, never his
    own sign on a US figure (the review)."""
    from core.region import money

    cents = value < 10 and value != int(value)
    if not _us(context):
        return f"US${value:,.2f}" if cents else f"US${value:,.0f}"
    return money(value, ",.2f") if cents else money(value, ",.0f")


def keep_hens(context, words: str) -> Optional[str]:
    """For "how much does it cost to keep a chicken?" or "how much do 6 chickens cost a year?": a hen's year
    (HEN_FEED_LB_YEAR of feed at FEED_PER_LB, plus HEN_EXTRAS), times the hens his words say; None when his words
    don't ask that, or say no hens."""
    found = _KEEP_HENS.search(str(words or ""))
    if not found:
        return None
    n = int(found.group("n") or found.group("n2") or 1)
    if n < 1:
        return None
    low = n * (HEN_FEED_LB_YEAR * FEED_PER_LB[0] + HEN_EXTRAS[0])
    high = n * (HEN_FEED_LB_YEAR * FEED_PER_LB[1] + HEN_EXTRAS[1])
    who = "a laying hen" if n == 1 else f"{n} laying hens"
    return (f"Keeping {who} runs about {_m(context, low)} to {_m(context, high)} a year: about "
            f"{HEN_FEED_LB_YEAR * n:,} lb of layer feed at {_m(context, FEED_PER_LB[0])} to "
            f"{_m(context, FEED_PER_LB[1])} a pound is most of it, then bedding, oyster shell and grit; "
            f"{_where(context)}. Free-ranging cuts the feed; the coop and the chicks are the start-up, apart.")


def _generator(context, said: str) -> Optional[str]:
    """A gas generator's price by the watts said ("7000 watt", "7.5 kw", "a 22kw generac"), standby when he says so
    or it's past a portable's size; None without a size (a generator's size is generator_size's question first)."""
    watts = re.search(r"\b(\d{1,2}(?:,\d{3}|\d{3})|\d{1,3}(?:\.\d)?)\s*-?\s*(k ?w|kilowatts?|watts?|w)\b", said, re.I)
    if not watts:
        return None
    n = float(watts.group(1).replace(",", ""))
    n = n * 1000 if watts.group(2).lower().startswith("k") else n
    if n < 1000:
        return None
    standby = re.search(r"\b(?:standby|whole[- ]house|home standby|generac)\b", said, re.I) or n > _GENERATORS[-1][0]
    if standby:
        what, low, high = _STANDBY
        return (f"{what[0].upper()}{what[1:]}: about {_m(context, low)} to {_m(context, high)}; {_where(context)}. "
                f"Installed with its automatic transfer switch, about {_m(context, STANDBY_INSTALLED[0])} to "
                f"{_m(context, STANDBY_INSTALLED[1])}, by a licensed electrician.")
    what, low, high = next((w, lo, hi) for top, w, lo, hi in _GENERATORS if n <= top)
    return (f"{what[0].upper()}{what[1:]}: about {_m(context, low)} to {_m(context, high)}; {_where(context)}. Add an "
            f"interlock kit or a transfer switch (about {_m(context, 150)} to {_m(context, 500)}) and an electrician "
            "to run a house on it, never a backfeed cord.")


POLE_BARN_SQFT = {"yourself from a kit": (15, 25), "built for you": (25, 45)}  # a basic pole barn, late 2026


def pole_barn(context, words: str) -> Optional[str]:
    """For "how much does a pole barn cost?" or "what would a 30 by 40 pole barn cost to build?": a basic post-frame
    building's square foot (`POLE_BARN_SQFT`, yourself from a kit and built for you), for the size said, said as US
    figures outside the US; None unless his words ask a new pole barn's price (never a part of one, a job on one,
    his own, renting, moving, tearing down or selling one: the review)."""
    said = str(words or "")
    if not re.search(r"\b(?:pole barns?|post[- ]frame (?:barns?|buildings?|shops?))\b", said, re.I) or not re.search(
            r"\b(?:cost|costs|price|priced|how much)\b", said, re.I) or re.search(
            r"\b(?:repair\w*|fix\w*|paint\w*|insur\w*|tax\w*|my|our|heat\w*|insulat\w*|wire|wiring|sell\w*|doors?|"
            r"windows?|concrete|floors?|slabs?|roof\w*|siding|gutters?|demolish\w*|tear\w*|remov\w*|mov\w*|rent\w*|"
            r"leas\w*|worth|charge\w*|permits?)\b", said, re.I):
        return None  # a part, a job on one, his own, renting, moving or selling one: never a new barn's price
    size = re.search(r"\b(\d{2,3})\s*(?:ft|feet|foot|')?\s*(?:x|by)\s*(\d{2,3})(?!\d)", said, re.I)  # "30x40x12" too
    rows = "; ".join(f"{how} about {_m(context, low)} to {_m(context, high)} a square foot"
                     for how, (low, high) in POLE_BARN_SQFT.items())
    out = f"A basic pole barn (a gravel floor, metal siding and roof): {rows}; {_where(context)}."
    if size:
        sqft = float(size.group(1)) * float(size.group(2))
        if 100 <= sqft <= 20000:
            low, high = POLE_BARN_SQFT["yourself from a kit"][0] * sqft, POLE_BARN_SQFT["built for you"][1] * sqft
            out = (f"A {size.group(1)} by {size.group(2)} pole barn ({sqft:,.0f} sq ft): about {_m(context, low)} "
                   f"yourself from a kit to {_m(context, high)} built for you. " + out)
    return (out + " A concrete floor adds about " + _m(context, 6) + " to " + _m(context, 10) + " a square foot, and "
            "insulation, power and doors more; the site work, permit and snow and wind loads for your area change it.")


def say(context, words: str = "") -> Optional[str]:
    """The answer for what something he'd buy whole usually costs (see the module's opening; what to save a month for
    one is `save_monthly`'s; a pole barn's is
    `pole_barn`'s, ahead of the structure words that turn the rest away), or None when his words ask no buying price (`_ASKED`), ask about a part, a service, a weight, his own or a share of meat
    (`_NOT_BUYING`), or name nothing here."""
    said = str(words or "")
    saving = save_monthly(context, said)  # "how much a month to save for a tractor?" (a sweep, 2026-12-03)
    if saving:
        return saving
    kept = keep_hens(context, said)
    if kept:
        return kept
    barn = pole_barn(context, said)
    if barn:
        return barn
    if not _ASKED.search(said) or _NOT_BUYING.search(said):
        return None
    if re.search(r"\b(?:generators?|generac)\b", said, re.I):
        return _generator(context, said)
    for pattern, name, ranges, note in PRICES:
        if re.search(pattern, said, re.I):
            lines = "; ".join(f"{what} {_m(context, low)} to {_m(context, high)}" for what, low, high in ranges)
            return f"For {name}: {lines}; {_where(context)}. {note[0].upper()}{note[1:]}."
    return None


_MONTH_NAMES = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
                "november", "december")
_SAVE_FOR = re.compile(r"^\s*(?:hey mia,? )?how much (?:do|should|would|will) (?:i|we) (?:need to |have to )?(?:save|put "
                       r"away|set aside)(?: (?:each|a|per|every) month)? (?:to (?:buy|get|afford)|for) (?:a |an |the |"
                       r"some |my |our )?(?P<what>[a-z][a-z0-9' -]{1,40}?)(?: (?:by|before|in) (?P<when>(?:" +
                       "|".join(_MONTH_NAMES) + r")|(?:next )?(?:spring|summer|fall|winter)|next year|a year|(?P<n>"
                       r"\d{1,2}|six|three|two|nine|twelve) months|(?P<y>\d|two|three|four|five) years|(?P<year>20\d\d)))?"
                       r"(?: (?:each|a|per|every) month)?\s*[?.!]*\s*$", re.I)
_YEARS = {"two": 2, "three": 3, "four": 4, "five": 5}
_WORD_N = {"two": 2, "three": 3, "six": 6, "nine": 9, "twelve": 12}
_SEASON = {"spring": 3, "summer": 6, "fall": 9, "winter": 12}


def save_monthly(context, words: str, today=None) -> Optional[str]:
    """For "how much do I need to save each month to buy a tractor?" (a whole-turn sweep, 2026-12-03: it went to the
    model): the thing's usual price (`PRICES`, its first and most usual kind), spread over the months until the day
    he names (a month, the coming season, so many months or years, a year's start; a year when none), as a range a
    month; "save up for that"
    after it makes the goal (core/follow_on.savings_args). None when his words don't ask it or name nothing priced
    here (the model's)."""
    from datetime import date

    found = _SAVE_FOR.match(str(words or "").replace("’", "'"))
    if not found:
        return None
    what = found.group("what")
    row = next(((name, ranges) for pattern, name, ranges, _note in PRICES if re.search(pattern, what, re.I)), None)
    if row is None:
        return None
    name, ranges = row
    kind, low, high = ranges[0]
    today = today or date.today()
    when = (found.group("when") or "").lower()
    if found.group("y"):  # "in two years" (the review)
        years = int(found.group("y")) if found.group("y").isdigit() else _YEARS.get(found.group("y").lower(), 1)
        months, by = 12 * years, f"in {years} year{'s' if years != 1 else ''}"
    elif found.group("year"):  # "by 2028": to the start of that year
        months = (int(found.group("year")) - today.year) * 12 - today.month + 1
        by = f"by {found.group('year')}"
    elif found.group("n"):
        months = int(found.group("n")) if found.group("n").isdigit() else _WORD_N.get(found.group("n").lower(), 12)
        by = f"in {months} months"
    elif when in _MONTH_NAMES:
        target = _MONTH_NAMES.index(when) + 1
        months = (target - today.month) % 12 or 12
        by = f"by {when.title()}"
    elif when and when.split()[-1] in _SEASON:  # the coming one, "next" or not (the review: "next fall" in March is 6 months)
        months = (_SEASON[when.split()[-1]] - today.month) % 12 or 12
        by = f"by {when}"
    elif when == "next year":
        months, by = 12, "by next year"
    else:
        months, by = 12, "in a year"
    if not 1 <= months <= 60:
        return None
    span = "" if by.startswith("in ") else f" ({months} month{'s' if months != 1 else ''})"
    # said as her price table is ("For a tractor: ..."), so "save up for that" reads it (core/follow_on.savings_args)
    return (f"For {name}: {kind} {_m(context, low)} to {_m(context, high)}. To have it {by}{span}: about "
            f"{_m(context, low / months)} to "
            f"{_m(context, high / months)} a month. Say \"save up for that\" and I'll make it a savings goal; the price "
            "of the one you want is the real figure.")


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
