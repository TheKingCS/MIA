"""
core.follow_on
================

What comes after one of her code answers, from that answer (an eleventh live sweep, 2026-12-01, in one conversation:
after the hay a goat herd takes, "how much would that cost?" got the product-pricing template; after the rabbits for
a family, "what would that cost to set up?" the running costs; after a coop's cost, "make it a project" an electrical
course). Each follow-on uses the question that was answered, never a guess at what "that" meant:

- **Its cost** (`cost`): the hay in bales at a typical bale price, the meat rabbits' breeding stock, cages, feeders and
  waterers, the fruit trees bare-root, the hives with their bees; each figure said as typical late-2026 US prices.
- **A build made a project** (`project_args`): a structure's cost answer (one core/assistant_plan_actions.cost_reply
  really priced: never an iPad, a recipe or a repair), as the start_plan_project tool's arguments at the size he gave
  (its materials onto the project's needs list, his buying list for it). Each cost is read from the answer it follows
  (its own pounds of hay, its own does and bucks), so the two never disagree.

- **More** (the twelfth sweep): a generator's and a solar array's cost from their sized answers; "how much should I
  sell it for?" after a part she made (`print_price`); "what should I preserve from that?" after the food plan; and
  "remind me to do that Saturday", titled from the question it follows.

- **The thirteenth sweep's**: a winter's heat after the heat comparison (`heat_winter`), "how many 55 gallon
  barrels is that?" after any answer in gallons (`containers`), and "what if I paid $200 more a month?" after a debt
  question (core/debt_math.say_debt_free).

And "send them a reminder" after "who owes me?" (core/receivables.chase: invoice drafts for his yes), and "make
more of those" after his best seller (core/money_periods.make_more: a build of its recipe for his yes). The
fourteenth sweep's: "what about next month?" after what to plant (core/planting_now a month on), "how can I cut that?"
after his biggest loads or a load's cost (core/utility_bills.cut), and a coop's cost after how big a coop is, for the
hens the conversation named (`coop_cost`). And (the eighty-fourth sweep) "add that to my maintenance schedule" after
an upkeep interval she said (`schedule_args`): a repeating task on the thing he named, by days; one by miles or hours
is left to the Maintenance screen.

`kind(prompt)` reads which follow-on his words ask for ("cost", "project", "list", "price", "preserve", "remind",
"winter", "containers", "debt_extra", "chase", "more", "next_month", "cut", "schedule"); core/assistant_turn._then_reply
finds the question it follows and runs it.
"""

from __future__ import annotations

import math
import re
from typing import Optional

COST_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |so )?(?:how much (?:would|will|does|did|is) (?:that|it|those|this|they) "
                      r"(?:cost|run(?: me)?|be)|what (?:would|will|does) (?:that|it|those|they) (?:cost|run me)|what(?:'s| is| would "
                      r"be) the cost(?: of that)?|what(?:'s| is) (?:that|it) going to cost)(?: to (?:set up|start|get "
                      r"started|buy|build))?(?: me)?\s*[?.!]*\s*$", re.I)
PROJECT_ASK = re.compile(r"^\s*(?:ok,? |okay,? |great,? |good,? |let'?s )?(?:make (?:it|that|this) (?:a|my|into a) project|"
                         r"start (?:it|that|this) as a project|start (?:that|the|this) project|let'?s (?:build|do) (?:it|"
                         r"that))\s*[.!]?\s*$", re.I)
LIST_ASK = re.compile(r"^\s*(?:ok,? |okay,? |great,? )?(?:add|put) (?:those|the|these|that|all (?:those|the|that)) "
                      r"(?:materials|supplies|things|items|stuff|lumber)? ?(?:to|on) (?:my|the|a) (?:shopping|buying|"
                      r"hardware|materials)? ?list\s*[.!]?\s*$", re.I)

PRICE_ASK = re.compile(r"^\s*(?:and |ok,? |so )?(?:how much should (?:i|we) (?:sell|charge for) (?:it|that|them|those|one)"
                       r"(?: for)?|what should (?:i|we) (?:charge|sell (?:it|them|that) for)|what(?:'s| is) a good price "
                       r"for (?:it|that|them|one))\s*[?.!]*\s*$", re.I)
PRESERVE_ASK = re.compile(r"^\s*(?:and |ok,? |so )?what (?:should|do) (?:i|we) (?:preserve|can|put (?:up|by)) (?:from|of|out of) "
                          r"(?:that|it|this|those)\s*[?.!]*\s*$", re.I)
REMIND_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? )?(?:hey mia,? )?(?:please |can you |could you )?remind me (?:to )?(?:do (?:that|it|this)|about (?:that|it|this)|(?:look "
                        r"into|check on|deal with|get to|work on|start on) (?:that|it|this)) (?P<when>.+?)\s*[.!]?\s*$",
                        re.I)
# "add that to my maintenance schedule" after an interval she said (a sweep, 2026-12-02: an interval answered, then
# nothing done with it)
SCHEDULE_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |great,? |good,? )?(?:hey mia,? )?(?:please |can you |could you )?"
                          r"(?:add|put|set|schedule|track) (?:that|it|this)(?: up)?(?: (?:to|on|in|into|as) (?:my |the )?"
                          r"(?:maintenance(?: schedule| list| tasks?)?|schedule|garage|calendar))?(?: (?:for|on) (?:my |the |"
                          r"our )?(?P<asset>[a-z0-9' -]{2,30}?))?(?: please)?\s*[?.!]*\s*$", re.I)
NEXT_MONTH_ASK = re.compile(r"^\s*(?:and |ok,? |so )?(?:what about|and|how about) next month\s*[?.!]*\s*$", re.I)
CUT_ASK = re.compile(r"^\s*(?:and |ok,? |so )?how (?:can|do|could|should) (?:i|we) (?:cut|lower|reduce|bring down) "
                     r"(?:that|it|those|them|the bill|my bill)(?: down)?\s*[?.!]*\s*$", re.I)
MORE_ASK = re.compile(r"^\s*(?:ok,? |okay,? |then |great,? )?(?:make|build) (?:more|another batch|some more|a batch|"
                      r"another)(?: of (?:those|them|that|it))?\s*[.!]?\s*$", re.I)
CHASE_ASK = re.compile(r"^\s*(?:ok,? |okay,? |then )?(?:send (?:them|him|her|those|each of them) (?:a |an )?(?:reminders?|"
                       r"invoices?|a nudge|a note)|remind (?:them|him|her)(?: to pay)?|chase (?:them|him|her) (?:up|"
                       r"down)?|send (?:out )?(?:the )?(?:reminders|invoices))\s*[.!]?\s*$", re.I)
WINTER_ASK = re.compile(r"^\s*(?:and |so )?(?:how much (?:would|will) (?:that|it) (?:be|cost|run me) (?:for|over|in) (?:the |a )?"
                        r"(?:winter|heating season)|what would (?:a|the) winter cost)\s*[?.!]*\s*$", re.I)
CONTAINERS_ASK = re.compile(r"^\s*(?:and |so )?how many (?P<n>\d+(?:\.\d+)?)[- ]?(?:gallon|gal) (?:barrels|drums|totes|jugs|"
                            r"containers|tanks|cans|buckets)(?: (?:is that|would that be|do i need|would i need|"
                            r"will it take|does that take))?\s*[?.!]*\s*$", re.I)
# more a month on all his debts only: never a lump sum ("put 1000 on the loan"), a whole payment ("500 a month"), or
# one debt named ("on the card": the debts plan puts it on that one)
DEBT_EXTRA_ASK = re.compile(r"^\s*(?:and |so )?what if (?:i|we) (?:paid|put|pay|added) (?:(?:an extra|another) \$?\s?"
                            r"(?P<n>\d[\d,]*(?:\.\d+)?)(?: dollars| bucks)?|\$?\s?(?P<n2>\d[\d,]*(?:\.\d+)?)(?: dollars| "
                            r"bucks)? (?:more|extra))(?: (?:a|per|each) month)?(?: (?:on|to|toward|towards) (?:my |"
                            r"the )?debts)?\s*[?.!]*\s*$", re.I)
GENERATOR = {"portable": (400.0, 1100.0), "large": (700.0, 1500.0), "switch": (150.0, 500.0)}  # to ~4,500 W,
# to ~10,000 W, and an interlock kit or a manual transfer switch with its inlet
STANDBY = ((3500.0, 7000.0), (8000.0, 15000.0))  # a 10 to 26 kW standby: the unit, then installed with its switch
SOLAR_WATT = {"diy": (1.0, 1.75), "installed": (2.5, 3.5)}  # panels and inverter a watt, typical late 2026
HAY_BALE = {"small": (8.0, 15.0), "round": (60.0, 100.0)}  # a typical late-2026 bale, varies a lot by region
RABBIT = {"breeder": (40.0, 75.0), "cage": (60.0, 120.0), "feeder_waterer": 25.0}
TREE_BAREROOT = (35.0, 60.0)
HIVE_FIRST_YEAR = (500.0, 700.0)  # the first hive: boxes and frames, a package of bees (dearer since 2025), the gear
HIVE_MORE = (350.0, 500.0)  # each hive after it: the gear (veil, smoker, tool) is bought once


# "where did it come from?" after what he took in (the eighteenth sweep: the plan said "it's not available")
SOURCE_ASK = re.compile(r"^\s*(?:and |ok,? |so )?(?:where did (?:it|that|that money|the money|all that) come from|what (?:was|"
                        r"is) (?:it|that) from|break (?:it|that) down(?: for me)?|what were the sources)\s*[?.!]*\s*$",
                        re.I)


# "when are they ready?" after the animals he's raising (the nineteenth sweep: pigs had got the "coming up" plan)
READY_ASK = re.compile(r"^\s*(?:and |ok,? |so )?(?:when (?:are|will) (?:they|those|it|them) (?:be )?ready(?: to (?:butcher|"
                       r"process|eat))?|how long (?:until|till|before) (?:they'?re|they are|it'?s) ready)\s*[?.!]*\s*$",
                       re.I)


# "how much a week is that?" after a savings goal (the twentieth sweep: it had been the month's money sheet)
WEEK_ASK = re.compile(r"^\s*(?:and |ok,? |so )?(?:how much (?:is that |would that be |is it )?(?:a|per|each) week(?: is "
                      r"that| would that be)?|what(?:'s| is) that (?:a|per) week|and (?:a|per) week)\s*[?.!]*\s*$", re.I)


def kind(prompt: str) -> str:
    """Pure logic. Which follow-on his words ask for: "cost", "project", "list", "price", "preserve", "remind",
    "winter", "containers", "debt_extra", "chase", "more", "next_month", "cut", "source", "ready", "week", "schedule", or ""."""
    said = str(prompt or "")
    if COST_ASK.match(said):
        return "cost"
    if PROJECT_ASK.match(said):
        return "project"
    if LIST_ASK.match(said):
        return "list"
    if PRICE_ASK.match(said):
        return "price"
    if PRESERVE_ASK.match(said):
        return "preserve"
    if REMIND_ASK.match(said):
        return "remind"
    if SCHEDULE_ASK.match(said):
        return "schedule"
    if WINTER_ASK.match(said):
        return "winter"
    if CHASE_ASK.match(said):
        return "chase"
    if MORE_ASK.match(said):
        return "more"
    if NEXT_MONTH_ASK.match(said):
        return "next_month"
    if CUT_ASK.match(said):
        return "cut"
    if CONTAINERS_ASK.match(said):
        return "containers"
    if DEBT_EXTRA_ASK.match(said):
        return "debt_extra"
    if SOURCE_ASK.match(said):
        return "source"
    if READY_ASK.match(said):
        return "ready"
    if WEEK_ASK.match(said):
        return "week"
    return ""


_DAYS_A = {"day": 1, "week": 7, "month": 30, "season": 365, "year": 365}
# The intervals an upkeep answer says, the first said being the one it's about: "every 2 to 3 years", "once a year",
# "twice a year", "every month", or by a meter ("every 5,000 to 7,500 miles", "every 50 hours")
_INTERVAL = re.compile(r"\bevery (?P<n>\d+(?:\.\d+)?)(?: to \d+(?:\.\d+)?)? (?P<unit>day|week|month|year)s?\b|"
                       r"\bevery (?P<one>day|week|month|season|year)\b|"
                       r"\b(?P<times>once|twice) a (?P<per>week|month|season|year)\b|"
                       r"\bevery [\d,]+(?: to [\d,]+)? (?P<meter>miles|hours)\b", re.I)


def schedule_args(context, asked: str, answer: str, prompt: str):
    """Pure logic but for his assets. For "add that to my maintenance schedule" after an interval she said ("Brake
    fluid: flushed every 2 to 3 years ..."): the add_maintenance_task arguments (the asset his words name, here or in
    the question, by its name or its name's last words: "the truck" is his Ford Truck; the answer's subject as the
    title; its first interval, the shorter end, in days), or a sentence to say instead: an interval by miles or hours
    (the Maintenance screen keeps a meter), a task he already has, or which of his things it's for. None when the
    answer says no interval."""
    found = _INTERVAL.search(answer)
    if found is None:
        return None
    if found.group("meter"):
        return ("That one goes by miles or engine hours: set it on the Maintenance screen, which keeps the meter's "
                "reading and says when it's due.")
    if found.group("n"):
        days = float(found.group("n")) * _DAYS_A[found.group("unit").lower()]
    elif found.group("one"):
        days = _DAYS_A[found.group("one").lower()]
    else:
        days = _DAYS_A[found.group("per").lower()] / (2 if found.group("times").lower() == "twice" else 1)
    days = max(1, round(days))
    title = re.split(r"[:(]", answer, maxsplit=1)[0].strip().rstrip(".")
    title = re.sub(r"^(?:A|An|The)\s+", "", title)[:40].strip() or "Upkeep"
    title = title[0].upper() + title[1:]
    book = getattr(context, "maintenance", None)
    assets = list(book.all_assets()) if book is not None else []
    said = f"{prompt} {asked}".lower()
    asset = next((a for a in assets if a.name and re.search(rf"\b{re.escape(a.name.lower())}\b", said)), None)
    if asset is None:  # "the truck" is his Ford Truck, only when one name ends that way
        ends = [a for a in assets if a.name and re.search(rf"\b(?:my|the|our) {re.escape(a.name.lower().split()[-1])}\b",
                                                          said)]
        asset = ends[0] if len(ends) == 1 else None
    if asset is None:
        if assets:
            names = ", ".join(a.name for a in assets[:6])
            return f"Which of your things is it for? You have {names}. Say \"add that for the {assets[0].name}\"."
        return ("Add the thing it's for in the Garage first (your truck, the tractor...), then say \"add that for the "
                "truck\".")
    for task in book.all_tasks():
        if task.asset_id == asset.asset_id and task.title.lower() == title.lower():
            return f"That's already on your maintenance: {task.title} on the {asset.name}."
    return {"asset_name": asset.name, "title": title, "interval_days": days}


def _money(value: float) -> str:
    """Whole money in his currency."""
    from core.region import money

    return money(round(value)).replace(".00", "")


def cost(context, tool: str, asked: str) -> Optional[str]:
    """The cost of what one of her code answers worked out (`tool` answered `asked`: the hay, the rabbits, the fruit
    trees, the hives, a generator or a solar array, each read from that answer's own figures), or None when it has
    none here (a solar answer that asked for his usage first has nothing to price)."""
    if tool == "hay_needed":
        from core import homestead_sums

        answer = homestead_sums.hay_needed(context, asked)  # its own figures, his rate included
        found = re.search(r"about ([\d,]+) lb of hay", answer)
        if not found:
            return None
        lb = float(found.group(1).replace(",", ""))
        small, rnd = round(lb / 50), lb / 1000
        lo, hi = HAY_BALE["small"]
        rlo, rhi = HAY_BALE["round"]
        return (f"The {lb:,.0f} lb of hay: {small} small squares at about {_money(lo)} to {_money(hi)} each is "
                f"{_money(small * lo)} to {_money(small * hi)}; in round bales, about {_money(rnd * rlo)} to "
                f"{_money(rnd * rhi)}. Typical late-2026 prices: hay swings with the year's weather and your region, so "
                "ask a local grower, and buy in summer off the field when it's cheapest.")
    if tool == "meat_animals" and "rabbit" in asked.lower():
        from core import homestead_sums

        answer = homestead_sums.meat_animals(context, asked)  # its own does and bucks, his household included
        found = re.search(r"takes (\d+) does? and (\d+) bucks?", answer)
        if not found:
            return None
        does, bucks = int(found.group(1)) + 1, int(found.group(2))  # one more doe, as it says
        stock = does + bucks
        lo = stock * RABBIT["breeder"][0] + stock * RABBIT["cage"][0] + stock * RABBIT["feeder_waterer"]
        hi = stock * RABBIT["breeder"][1] + stock * RABBIT["cage"][1] + stock * RABBIT["feeder_waterer"]
        return (f"Setting up {does} does (one spare) and {bucks} buck{'s' if bucks != 1 else ''}: the rabbits about {_money(RABBIT['breeder'][0])} to "
                f"{_money(RABBIT['breeder'][1])} each from a breeder, a cage each about {_money(RABBIT['cage'][0])} to "
                f"{_money(RABBIT['cage'][1])} (less if you build them), and a feeder and waterer each: about "
                f"{_money(lo)} to {_money(hi)} to start, typical late-2026 prices. Then feed: a doe and her litters eat "
                "about 400 to 500 lb of pellets a year.")
    if tool == "fruit_trees":
        from core import more_sums

        said = more_sums.fruit_trees(context, asked)
        found = re.search(r"about (\d+) fruit trees", said)
        if not found:
            return None
        n = int(found.group(1))
        return (f"{n} fruit trees bare-root at about {_money(TREE_BAREROOT[0])} to {_money(TREE_BAREROOT[1])} each: "
                f"{_money(n * TREE_BAREROOT[0])} to {_money(n * TREE_BAREROOT[1])}, typical late-2026 nursery prices, "
                "plus stakes, trunk guards and mulch. A nursery's potted trees cost more; bare-root goes in early "
                "spring.")
    if tool == "generator_size":
        from core import homestead_estimates

        answer = homestead_estimates.generator_size(context, asked)
        found = re.search(r"rated about ([\d,]+) running", answer)
        if not found:
            return None
        watts = float(found.group(1).replace(",", ""))
        slo, shi = GENERATOR["switch"]
        switch = (f", plus an interlock kit or a transfer switch, about {_money(slo)} to {_money(shi)}, and an "
                  "electrician's time to put it in")
        if watts > 10000:
            (ulo, uhi), (ilo, ihi) = STANDBY
            return (f"A {watts / 1000:g} kW standby generator: about {_money(ulo)} to {_money(uhi)} for the unit, about "
                    f"{_money(ilo)} to {_money(ihi)} installed with its automatic transfer switch and fuel line. Typical "
                    "late-2026 prices; a large portable and an interlock costs a fraction of that.")
        lo, hi = GENERATOR["portable" if watts <= 4500 else "large"]
        return (f"A portable generator around {watts:,.0f} running watts: about {_money(lo)} to {_money(hi)} "
                f"(inverter models cost more and run quieter and cleaner for electronics){switch}. Typical late-2026 "
                "prices. Never a backfeed cord.")
    if tool == "size_solar":
        from core import solar_size

        try:
            answer = solar_size.say(context, asked)
        except Exception:  # noqa: BLE001 - its own words differ: the model has it
            return None
        found = re.search(r"about ([\d.]+) kW of panels", answer)
        if not found:
            return None  # she asked for his usage first: nothing sized to price yet
        watts = float(found.group(1)) * 1000
        dlo, dhi = SOLAR_WATT["diy"]
        ilo, ihi = SOLAR_WATT["installed"]
        return (f"For about {watts / 1000:g} kW of panels: about {_money(watts * dlo)} to {_money(watts * dhi)} for the "
                f"panels, inverter and mounts if you put them up yourself, or about {_money(watts * ilo)} to "
                f"{_money(watts * ihi)} installed; check what credits or utility rebates apply where you are. A "
                "battery is on top of that: ask \"how much battery storage do I need?\". Typical late-2026 prices.")
    if tool == "hives_for_honey":
        from core import more_sums

        said = more_sums.hives_for_honey(context, asked)
        found = re.search(r"\b(\d+) hives", said)
        n = int(found.group(1)) if found else more_sums.MIN_HIVES
        lo = HIVE_FIRST_YEAR[0] + (n - 1) * HIVE_MORE[0]
        hi = HIVE_FIRST_YEAR[1] + (n - 1) * HIVE_MORE[1]
        return (f"{n} hives the first year, each its boxes and frames and a package or nucleus of bees, and the gear "
                f"once (veil, smoker, hive tool): about {_money(lo)} to {_money(hi)}, typical late-2026 prices (bees "
                "have cost more since the 2025 losses). Later years cost far less: mostly replacing bees that didn't "
                "winter.")
    return None


def project_args(asked: str) -> Optional[dict]:
    """A structure's cost or materials question as start_plan_project's arguments (its name and his sizes), or
    None when it names no structure the calculator works out."""
    from core.assistant_plan_actions import structure_for

    calc = structure_for(asked)
    if not calc or calc == "house":
        return None
    return {"name": calc.replace("_", " "), "size": asked, "structure": asked}


def print_price(context, said_before: str) -> Optional[str]:
    """For "how much should I sell it for?" after a catalog part was made (her own words for it: its grams and its
    print time): the plastic at a typical spool price, the printer's time at a typical rate, and the price that
    covers them with packaging at his margin, in person and on Etsy (core/print_shop.price_for)."""
    from core import print_shop

    grams = re.search(r"about (\d+(?:\.\d+)?) g of filament", said_before) or \
        re.search(r"\((\d+(?:\.\d+)?) g (?:of \w+ )?solid", said_before)
    if not grams:
        return None
    minutes = 0.0
    hours = re.search(r"about (?:(\d+)h ?)?(\d+)m to print", said_before)
    if hours:
        minutes = float(hours.group(1) or 0) * 60 + float(hours.group(2))
    grams_n = float(grams.group(1))
    plastic = grams_n / 1000 * 20.0
    rate = print_shop._number(print_shop._setting(context, "printshop.machine_rate"))  # his own figures first
    machine = minutes / 60 * (0.30 if rate is None else rate)
    packaging = print_shop._number(print_shop._setting(context, "printshop.packaging"))
    packaging = 0.50 if packaging is None else packaging
    cost = plastic + machine + packaging
    margin = print_shop._number(print_shop._setting(context, "printshop.margin"))
    margin = print_shop.DEFAULT_MARGIN if margin is None else margin
    local = print_shop.price_for(cost, "local", margin)
    etsy = print_shop.price_for(cost, "etsy", margin)
    parts = [f"{_money_cents(plastic)} of plastic (a typical spool price)"]
    if machine:
        parts.append(f"{_money_cents(machine)} of printer time")
    parts.append(f"{_money_cents(packaging)} packaging")
    return (f"It costs about {_money_cents(cost)} to make: " + ", ".join(parts) + ". Your own spool and time go in "
            f"once you choose what the file makes on the Printer page. At your {margin:g}% margin: "
            f"{_money_cents(local)} in person, {_money_cents(etsy)} on Etsy after its fees."
            + (" Small parts sell best in sets: price a pack of 6 or 12." if grams_n < 60 else ""))


def _money_cents(value: float) -> str:
    """Money with its cents (a small part's price)."""
    from core.region import money

    return money(value)


def heat_winter(context) -> str:
    """For "how much would that be for the winter?" after the heat comparison: a house's winter (40 to 80 million
    BTU) at the three cheapest ways to heat, at his prices or typical ones."""
    from core import heat_cost

    rows = heat_cost.rows(context)[:3]
    parts = [f"{r['name'].split(' (')[0]} about {_money(40 * r['per_mmbtu'])} to {_money(80 * r['per_mmbtu'])}"
             for r in rows]
    return ("A winter's heat, for a house using 40 to 80 million BTU: " + "; ".join(parts) + ". A small tight house is "
            "at the low end, a big drafty one past the high; your own fuel bills say which you are.")


def containers(said_before: str, size: float) -> Optional[str]:
    """For "how many 55 gallon barrels is that?" after an answer about water to store (never fuel or a pond): the
    gallons to store it gave ("Store 120 gallons"), in containers of that size."""
    if not re.search(r"\bwater\b", said_before, re.I) or re.search(r"\b(?:propane|gasoline|diesel|fuel|pond)\b",
                                                                  said_before, re.I):
        return None
    found = re.search(r"\bstore (\d[\d,]*(?:\.\d+)?) gallons\b", said_before, re.I)
    if not found or size <= 0:
        return None
    gallons = float(found.group(1).replace(",", ""))
    n = math.ceil(gallons / size)
    return (f"{gallons:,.10g} gallons is {n} container{'s' if n != 1 else ''} of {size:g} gallons"
            + (" (the last one part full)" if gallons % size and n > 1 else "") + ". Food-grade only for drinking water, "
            "and full ones are heavy: a 55-gallon drum of water weighs about 460 lb.")


def coop_cost(context, hens: int) -> Optional[str]:
    """A coop's materials cost for that many hens (core/plan_library.calculate's chicken coop at its size for them,
    priced by core/build_cost), or None when it can't be worked out."""
    try:
        from core import build_cost
        from core.plan_library import calculate

        if not 0 < int(hens) <= 200:
            return None  # past a backyard flock, a calculator coop isn't the answer
        result = calculate("chicken_coop", hens=int(hens))
        return build_cost.say(context, result) + " Say \"make it a project\" to start it."
    except Exception:  # noqa: BLE001 - the model has it
        return None

