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
is left to the Maintenance screen. And (the eighty-fifth) "remind me when it's time" after a planting date
(`planting_reminder`): that crop's next step on his calendar on its day. And (the eighty-sixth) "add that to my
shopping list" after a feed, hay or seed amount (`shopping_items`): what to buy, onto the grocery list. And (the
eighty-seventh) "save up for that" after something she priced (`savings_args`): a savings goal at its dearer end,
only for a figure the answer marks as the whole (`priced_total`). "Remind me when it's time" also takes garlic from
his first frost and a tree's pruning window from his last (`prune_reminder`).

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
# "what will it need?" after a build's cost (a whole-turn sweep, 2026-12-03: it went to the model, though the cost's
# own answer says to ask for its materials)
MATERIALS_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |so )?(?:what (?:will|would|does) (?:it|that|that build|it all) "
                           r"(?:need|take)|what (?:materials|lumber|supplies) (?:will|would|does) (?:it|that) (?:need|take)|"
                           r"what (?:will|would|do) (?:i|we) need (?:for it|for that|to build (?:it|that))|what(?:'s| is) "
                           r"(?:the|its) (?:materials? list|cut list))\s*[?.!]*\s*$", re.I)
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
SCHEDULE_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |great,? |good,? |yes,? |yeah,? |sure,? )?(?:hey mia,? )?"
                          r"(?:please |can you |could you )?(?:add|put|schedule|track) (?:that|it|this)"
                          r"(?: (?:to|on|in|into|as) (?:my |the )?(?:maintenance(?: schedule| list| tasks?)?|schedule|"
                          r"garage))?(?: (?:for|to) (?:my |the |our )?(?P<asset>[a-z0-9'/&.,() -]{2,40}?)"
                          r"(?:'s? (?:maintenance(?: schedule| list)?|list|schedule))?)?(?: too| as well)?(?: please)?"
                          r"\s*[?.!]*\s*$", re.I)
# a day or time in it is a one-time job on a day, or something else entirely: never a repeating task
_SCHEDULE_NOT = re.compile(r"\b(?:me|us|him|her|them|now|later|today|tonight|tomorrow|morning|afternoon|evening|"
                           r"weekend|next|this|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{1,2} ?(?:am|"
                           r"pm)|\d{1,2}:\d\d|noon|midnight|hold|fire|shelf)\b", re.I)
# "remind me when it's time" after a planting date she said (the eighty-fifth sweep, 2026-12-02: a date answered,
# then nothing kept of it)
WHEN_TIME_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |great,? |yes,? |sure,? )?(?:hey mia,? )?(?:please |can you |could you )?"
                           r"(?:(?:remind me|let me know|give me a heads up)(?: (?:when it's|when its|when it is) "
                           r"(?:time|due)| then| on that day| that day| when to)|tell me when it's time|tell me when to "
                           r"(?:plant|start|sow|transplant|set out|put out) (?:it|them))"
                           r"(?: (?:to )?(?:do (?:it|that)|(?:plant|start|sow|transplant|set out|put out|prune)(?: (?:it|"
                           r"them|the (?:seeds?|plants?|trees?)))?))?(?:,? (?:thanks|thank you|please))?\s*[?.!]*\s*$",
                           re.I)
# "add that to my shopping list" after a feed, hay or seed amount she worked out (the eighty-sixth sweep, 2026-12-02)
SHOP_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |great,? |yes,? |yeah,? |sure,? )?(?:hey mia,? )?(?:please |can you |"
                      r"could you )?(?:add|put) (?:that|it|this|them|those|the (?:feed|hay|bales|bags|seed(?: potatoes)?))"
                      r" (?:to|on|onto) (?:my|the|our) (?:shopping|grocery|buying) list(?: please)?\s*[?.!]*\s*$", re.I)
# "save up for that" after something she priced (the eighty-seventh sweep, 2026-12-02: a price said, then no way on
# to it)
SAVE_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |great,? |yes,? |yeah,? |sure,? |alright,? )?(?:hey mia,? )?(?:let'?s |"
                      r"i (?:want|need|'d like|would like) to |help me |(?:can|could|would) you (?:help me )?|please )?"
                      r"(?:save (?:up )?for (?:that|it|this|one)|start saving (?:up )?for (?:that|it|this|one)|make (?:that|"
                      r"it|this) a savings goal|(?:set up|start|make) a savings goal for (?:that|it|this))"
                      r"(?P<by>,? (?:by|in|before|within|over|this|next) [a-z0-9 ,/.-]+?)?(?: instead)?(?: please)?"
                      r"\s*[?.!]*\s*$", re.I)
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
    """Pure logic. Which follow-on his words ask for: "cost", "materials", "project", "list", "price", "preserve", "remind",
    "winter", "containers", "debt_extra", "chase", "more", "next_month", "cut", "source", "ready", "week", "schedule", "when_time", "shop", "save", or "". "schedule" never with a day, a time or
    someone in it ("schedule it for Saturday", "add it for me": `_SCHEDULE_NOT`). "remind me to do it when it's time"
    is "when_time", never a reminder with "when it's time" for its day; a phone's curly apostrophe is read as one.
    "shop" before "schedule": "add it to my grocery list" is never a machine named "grocery list"."""
    said = str(prompt or "").replace("\u2019", "'")  # a phone's curly apostrophe ("it\u2019s time")
    if COST_ASK.match(said):
        return "cost"
    if MATERIALS_ASK.match(said):
        return "materials"
    if PROJECT_ASK.match(said):
        return "project"
    if LIST_ASK.match(said):
        return "list"
    if PRICE_ASK.match(said):
        return "price"
    if PRESERVE_ASK.match(said):
        return "preserve"
    remind = REMIND_ASK.match(said)
    if remind and re.fullmatch(r"(?:when it'?s time|then|when it'?s due)", remind.group("when").strip(), re.I):
        return "when_time"  # "remind me to do it when it's time": the day is the answer's, never words to read
    if remind:
        return "remind"
    if SAVE_ASK.match(said):
        return "save"
    if SHOP_ASK.match(said):  # before the schedule's: "add it to my grocery list" is never a machine named "grocery list"
        return "shop"
    if SCHEDULE_ASK.match(said) and not _SCHEDULE_NOT.search(said) and not re.search(r"\b(?:shopping|grocery|buying) list\b", said, re.I):
        return "schedule"
    if WHEN_TIME_ASK.match(said):
        return "when_time"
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
# "twice a year", "every month"; or by a meter or by use ("every 5,000 to 7,500 miles", "every 50 hours", "every day
# it cuts", "every tank"), which no calendar keeps (the review: "every day it cuts" had been a task every day)
_INTERVAL = re.compile(r"\bevery (?P<use>(?:day|time) (?:it|you|they) \w+|tank|fill|use|few fills|tank or two)\b|"
                       r"\bevery (?P<n>\d+(?:\.\d+)?)(?: to \d+(?:\.\d+)?)? (?P<unit>day|week|month|year)s?\b|"
                       r"\bevery (?P<one>day|week|month|season|year)\b|"
                       r"\b(?P<times>once|twice) a (?P<per>week|month|season|year)\b|"
                       r"\bevery [\d,]+(?: to [\d,]+)? (?P<meter>miles|hours)\b", re.I)
# the job's verb as her answer says it ("flushed every 2 to 3 years"), as a title says it ("Flush")
_DONE_AS = {"swept": "Sweep", "done": "Do", "rotated": "Rotate", "replaced": "Replace", "serviced": "Service",
            "changed": "Change", "drained": "Drain"}


def _job_title(answer: str, at: int) -> str:
    """Pure logic. The task's title from her answer: the job's verb just before the interval at `at` and the thing
    the answer is about ("Brake fluid: flushed every 2 to 3 years" is Flush brake fluid, "A septic tank: pumped every
    3 to 5 years" Pump septic tank); the thing alone when no verb is said there."""
    subject = re.split(r"[:(]", answer, maxsplit=1)[0].strip().rstrip(".")
    subject = re.sub(r"^(?:A|An|The)\s+", "", subject)[:40].strip() or "Upkeep"
    verb = re.search(r"\b([a-z]+ed|swept|done)\s*$", answer[:at], re.I)
    if verb is None:
        return subject[0].upper() + subject[1:]
    word = verb.group(1).lower()
    said = _DONE_AS.get(word) or (word[:-2] if re.search(r"(?:sh|ch|mp|ck|ct|st|nk|ll|rt|ain|ean)ed$", word)
                                  else word[:-1]).capitalize()
    return f"{said} {subject[0].lower() + subject[1:]}"


def _stems(text: str) -> set:
    """Pure logic. A title's words by their first five letters, small words left out ("Flush water heater")."""
    return {w[:5] for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in ("the", "and", "for")}


def _asset_in(assets, said: str):
    """Pure logic. His thing these words name: by its whole name, else by its name's last word after "my", "the" or
    "our" when only one name ends that way ("the truck" is his Ford Truck); None otherwise."""
    said = said.lower()
    found = next((a for a in assets if a.name and re.search(rf"\b{re.escape(a.name.lower())}\b", said)), None)
    if found is None:
        ends = [a for a in assets if a.name and
                re.search(rf"\b(?:my|the|our) {re.escape(a.name.lower().split()[-1])}\b", said)]
        found = ends[0] if len(ends) == 1 else None
    return found


def schedule_args(context, asked: str, answer: str, prompt: str):
    """Pure logic but for his maintenance. For "add that to my maintenance schedule" after the usual interval she said
    for `asked` (`answer`, core/maintenance_said.typical: "Brake fluid: flushed every 2 to 3 years ..."): the
    add_maintenance_task arguments (the thing his follow-up names, else the one the question named; the job and the
    thing as the title; its first interval, the shorter end, in days), or a sentence to say instead: an interval by
    miles, hours or use (the Maintenance screen keeps a meter), a task he already has on that thing (by its words,
    "Flush water heater" being Flush tank water heater), which of his things it's for, or a thing he named that
    he hasn't. None when the answer says no interval."""
    found = _INTERVAL.search(answer or "")
    if found is None:
        return None
    if found.group("meter") or found.group("use"):
        return ("That one goes by miles, engine hours or use: set it on the Maintenance screen, which keeps the "
                "meter's reading and says when it's due.")
    if found.group("n"):
        days = float(found.group("n")) * _DAYS_A[found.group("unit").lower()]
    elif found.group("one"):
        days = _DAYS_A[found.group("one").lower()]
    else:
        days = _DAYS_A[found.group("per").lower()] / (2 if found.group("times").lower() == "twice" else 1)
    days = max(1, round(days))
    title = _job_title(answer, found.start())
    book = getattr(context, "maintenance", None)
    assets = list(book.all_assets()) if book is not None else []
    named = SCHEDULE_ASK.match(prompt or "")
    named = named.group("asset") if named else None
    if named and not re.fullmatch(r"\s*(?:it|that|this|them)\s*", named, re.I):
        asset = _asset_in(assets, f"the {named}")  # his follow-up's thing first, never the question's
        if asset is None:
            have = ", ".join(a.name for a in assets[:6])
            return (f"I don't see {named.strip()} among your things" + (f" (you have {have})" if have else "")
                    + ". Add it in the Garage, then ask again.")
    else:
        asset = _asset_in(assets, asked)
    if asset is None:
        if assets:
            names = ", ".join(a.name for a in assets[:6])
            return f"Which of your things is it for? You have {names}. Say \"add that for the {assets[0].name}\"."
        return ("Add the thing it's for in the Garage first (your truck, the tractor...), then say \"add that for the "
                "truck\".")
    mine = _stems(title)
    for task in book.all_tasks():
        theirs = _stems(task.title)
        if task.asset_id == asset.asset_id and theirs and (theirs <= mine or mine <= theirs):
            return f"That's already on your maintenance: {task.title} on the {asset.name}."
    return {"asset_name": asset.name, "title": title, "interval_days": days}


def _garlic_reminder(context, today):
    """Garlic's reminder (core/planting_now.say_garlic's window: his first fall frost to four weeks after): on his
    first frost while it's ahead, "it's time now" inside the window, next fall's first frost once it's gone by; his
    first frost asked for when he hasn't said it."""
    from datetime import timedelta

    from core import planting_now

    first = planting_now._first_frost(context, today)
    if first is None:
        return ("Tell me your first fall frost (\"my first frost is October 15\") and I'll put garlic on your calendar "
                "for it.")
    end = first + timedelta(days=28)
    if first <= today <= end:
        return f"It's time now: garlic goes in until about {end:%b} {end.day}, before the ground freezes."
    if today > end:
        try:
            first = first.replace(year=first.year + 1)
        except ValueError:  # Feb 29 never is a frost date here, but a date saved oddly is never a crash
            first = first + timedelta(days=365)
    return {"title": "Garlic: plant the cloves (until about 4 weeks after your first frost)", "date": first.isoformat()}


def prune_reminder(context, asked: str, today=None):
    """For "remind me when it's time" after "when should I prune my apple trees?": a list of add_calendar_event
    arguments, one for the start of each kind's pruning window from his last frost, as core/orchard.prune_when says
    it (pome fruit 8 to 4 weeks before it, stone fruit 2 weeks either side; "my fruit trees" his own trees' kinds, as
    prune_when takes them), or a sentence instead: his last frost asked for, "it's time now" when every window is open,
    which trees when none is named or his. Raspberries and blackberries (no frost-dated window) are None, the
    model's. A window gone by this year is worked out again from next year's frost (never a Feb 29 replaced into a
    year without one: the review)."""
    from datetime import date as _date, timedelta

    from core import orchard

    today = today or _date.today()
    if re.search(r"\b(?:raspberr\w*|blackberr\w*|brambles?)\b", asked or "", re.I):
        return None
    kind = orchard.kind_in(orchard.without_prune(asked))
    kinds = [kind] if kind is not None else list(dict.fromkeys(t["kind"] for t in orchard.trees(context)))
    if not kinds:
        return "Which trees? Ask me \"when should I prune my apple trees?\" and then say \"remind me when it's time\"."
    frost = orchard._last_frost(context, today)
    if frost is None:
        return ("Tell me your last spring frost (\"my last frost is April 20\") and I'll put the pruning on your "
                "calendar.")

    def window(k, last_frost):
        """The kind's pruning window from that last frost."""
        return ((last_frost - timedelta(weeks=2), last_frost + timedelta(weeks=2)) if k.stone else
                (last_frost - timedelta(weeks=8), last_frost - timedelta(weeks=4)))

    events, now = [], []
    for k in kinds:
        start, end = window(k, frost)
        if start <= today <= end:
            now.append(f"prune the {k.name} trees until about {end:%b} {end.day}")
            continue
        if today > end:  # next year's frost, the window worked out again from it
            try:
                start, end = window(k, frost.replace(year=frost.year + 1))
            except ValueError:  # a frost on Feb 29
                start, end = window(k, frost + timedelta(days=365))
        events.append({"title": f"Prune the {k.name} trees (until about {end:%b} {end.day})",
                       "date": start.isoformat()})
    if now and not events:
        return "It's time now: " + "; ".join(now) + "."
    return events


def planting_reminder(context, crop_words: str, today=None):
    """For "remind me when it's time" after "when should I start my tomato seeds?" (`crop_words`, what came after the
    verb): the add_calendar_event arguments for that crop's next step on its day, from his last frost
    (core/planting_now.window: "Tomatoes: start indoors" on its date), or a sentence to say instead: his frost date
    asked for, its window gone by, a step due today or gone by within its window (do it now; one a day or two ahead
    goes on the calendar), or one sown again and again that can still be sown, as she said. Garlic is fall's, from
    his first frost as core/planting_now.say_garlic says it (`_garlic_reminder`). A crop she has no dates for is None
    (the model's)."""
    from datetime import date as _date

    from core import planting_now

    today = today or _date.today()
    if re.search(r"\bgarlic\b(?!\s+(?:chives|mustard))", crop_words, re.I):
        return _garlic_reminder(context, today)
    crop = planting_now.crop_named(crop_words)
    if crop is None:
        return None
    frost = planting_now._frost(context, today)
    if frost is None:
        return planting_now._ASK
    if frost.year > today.year and crop.again_days:  # sown again and again: still sowable this summer, as she said
        said = planting_now.say_crop(context, crop_words, today)
        if "can still" in said:
            return "It's time now: " + said[0].lower() + said[1:]
    w = planting_now.window(crop, frost, today)
    if w["step"] == "past":
        return f"The spring window for {crop.name.lower()} has passed: it was {w['on']:%b} {w['on'].day}."
    if w["days"] <= 0:  # due today or gone by within LATE_DAYS (one ahead goes on the calendar: the review)
        return f"It's time now: {crop.name.lower()}, {w['step']} (it was due {w['on']:%b} {w['on'].day})."
    return {"title": f"{crop.name}: {w['step']}", "date": w["on"].isoformat()}


def _number(said: str) -> float:
    """Pure logic. "1,725" or "52.5" as a number."""
    return float(said.replace(",", ""))


def shopping_items(answer: str, asked: str = ""):
    """Pure logic. What to buy from one of her worked-out amounts (`answer`, her reply to the question it follows),
    as grocery-list phrases: a flock's month of layer feed (core/animal_facts.feed_for) and pigs' feed to butcher
    weight (core/homestead_estimates.pig_plan) in whole 50 lb bags, the hay's small square bales (core/livestock_sums), seed potatoes' pounds; None for
    an answer with no amount to buy, or an amount of 0. After a day's hay asked (`asked`: "how much hay does a cow eat
    a day?"), a sentence asking how long, never the winter's bales her answer also gave (the review)."""
    said = str(answer or "")
    found = re.search(r"of layer feed a day, ([\d,]+(?:\.\d+)?) lb a month\b", said)
    if found:  # the month's pounds in whole bags, rounded up (8 hens' 60 lb is 2 bags: the review)
        month = _number(found.group(1))
        n = max(1, math.ceil(month / 50 - 1e-9))
        return [f"{n} bag{'s' if n > 1 else ''} of layer feed (50 lb" + (", a month's)" if month >= 50 else ")")]
    found = re.search(r"\beats? about ([\d,]+) lb of hog feed in all\b", said)  # core/homestead_estimates.pig_plan
    if found and _number(found.group(1)) > 0:
        n = math.ceil(_number(found.group(1)) / 50)
        return [f"{n} bag{'s' if n > 1 else ''} of hog feed (50 lb)"]
    found = re.search(r"\b([\d,]+) small square bales at 50 lb\b", said)  # "1,725" whole (the review)
    if found and re.search(r"\b(?:a|per|each) day\b|\bdaily\b", asked, re.I) and not re.search(
            r"\bwinter|\bseason|\byear|\bmonths?\b|\b\d+ (?:days|weeks)\b", asked, re.I):
        return ("That was a day's hay. Say for how long (\"hay for 2 cows for the winter\") and I'll put the bales "
                "on the list.")
    if found and re.search(r"\bhay\b", said, re.I) and _number(found.group(1)) > 0:
        return [f"{found.group(1)} small square bales of hay"]
    found = re.search(r"\babout ([\d,]+(?:\.\d+)?) lb of seed potatoes\b", said)
    if found and _number(found.group(1)) > 0:
        return [f"{found.group(1)} lb seed potatoes"]
    return None  # an amount of 0 is nothing to buy


_C = r"(?:US)?[$\u00a3\u20ac]"  # a currency sign money() writes ($, pound, euro), or a US figure's "US$"
_RANGE = _C + r"\s?(?P<low>\d[\d,]*(?:\.\d\d)?)(?:\s?(?:to|-|\u2013)\s?" + _C + r"?\s?(?P<high>\d[\d,]*(?:\.\d\d)?))?"
# what he'd charge, sell for or earn: no savings goal ("make" alone is spending too: "make a raised bed")
_NOT_SPENDING = re.compile(r"\b(?:charge|sell|selling|sold|earn|earning|pay me|bring in|profit|make (?:money|a profit|"
                           r"a living))\b", re.I)


def _top(found) -> float:
    """Pure logic. The dearer end of a price range found by `_RANGE` (its only figure when it's one)."""
    return float((found.group("high") or found.group("low")).replace(",", ""))


def _goal_name(asked: str) -> str:
    """Pure logic. What a savings goal is for, from the question she priced when her answer names nothing better
    ("how many rabbits do I need to feed a family of 4?" is "rabbits to feed a family of 4"); the question words, "do
    I need", a second question after "and how" left out, cut at a whole word; "" when nothing's left."""
    said = str(asked or "").strip().rstrip("?.! ")
    said = re.sub(r",? and (?:how|what|when|where|why|is|are|can|should|will)\b.*$", "", said, flags=re.I)
    said = re.sub(r"^(?:hey mia,? )?(?:so |and |ok,? )?(?:(?:how (?:much|many)|what(?: size| kind of)?|which)\s+)?"
                  r"(?:(?:would|will|does|do|is|are|should|did|'s)\s+)?", "", said, flags=re.I)
    said = re.sub(r"^(?:it )?(?:cost|costs) (?:me |us )?(?:to )?", "", said, flags=re.I)
    said = re.sub(r"\s+(?:cost|costs|run|be)(?: (?:me|us))?(?: to (?:build|buy|get|make|set up|put in|install|run))?$",
                  "", said, flags=re.I)
    said = re.sub(r"\b(?:do|will|would|should) (?:i|we) (?:need|get|buy|start with|have)\b", "", said, flags=re.I)
    said = re.sub(r"^(?:the )?(?:cost|price) of\s+", "", " ".join(said.split()), flags=re.I)
    said = re.sub(r"^(?:to )?(?:build|buy|get|make|set up|put in|install)\s+", "", said, flags=re.I)
    said = re.sub(r"^(?:a|an|the|my|our)\s+", "", " ".join(said.split()), flags=re.I)
    if len(said) > 50:
        said = said[:50].rsplit(" ", 1)[0]
    return said.strip(" ,")


def priced_total(text: str):
    """Pure logic. The whole cost one of her priced answers gives, and what it's for when the answer names it: (amount,
    name or "") or None. Only a figure the answer marks as the whole is taken, its dearer end: a build's figure with
    its contingency ("Materials for the 10 x 12 ft gable shed: ... or $2,300 with a 10% contingency"; never a build
    with "No price for:" in it, which is only part priced), an installed price ("about $24,675 to $34,545 installed"),
    a start-up's ("$625 to $1,100 to start"), a generator from the purchase table with its switch, a total after a unit's price ("$35 to $60 each: $140 to $240",
    "$8 to $15 each is $224 to $420"), a generator with its transfer switch added (the review, 2026-12-02: a cage's
    $120 had been the rabbits' goal, a greenhouse's bows unpriced, a standby's unit without its install)."""
    said = str(text or "")
    build = re.match(r"Materials for (?:the |a |an )?(?P<what>[^:]+):", said)
    if build:
        if "No price for:" in said:
            return None
        found = re.search(r"\bor (" + _C + r"\s?\d[\d,]*(?:\.\d\d)?) with a \d+% contingency", said)
        if not found:
            return None
        return float(re.sub(r"[^\d.]", "", found.group(1))), build.group("what").strip()
    found = re.search(_RANGE + r" installed\b", said)
    if found:
        kw = re.search(r"\bFor about ([\d.]+ kW) of panels\b", said)
        kind = re.search(r"\b(standby|portable) generator\b", said, re.I)
        return _top(found), (f"{kw.group(1)} of solar panels, installed" if kw else
                             f"a {kind.group(1).lower()} generator, installed" if kind else "")
    gen = re.match(r"A (?P<kind>portable|standby) generator around (?P<w>[\d,]+) running watts: about " + _RANGE, said)
    if gen:
        total = _top(gen)
        switch = re.search(r"\binterlock kit or a transfer switch, about " + _RANGE, said)
        total += _top(switch) if switch else 0
        return total, (f"a {gen.group('kind')} generator ({gen.group('w')} W) and its transfer switch" if switch else
                       f"a {gen.group('kind')} generator ({gen.group('w')} W)")
    # a purchase's generator (core/buying_prices): standby installed with its switch, a portable with its switch added
    found = re.search(r"\bInstalled with its automatic transfer switch, about " + _RANGE, said)
    if found and re.match(r"A standby generator\b", said):
        return _top(found), "a standby generator, installed"
    bought = re.match(r"(?P<what>An? (?:inverter|portable|large portable) generator), (?P<size>[\d,]+ to [\d,]+ watts): "
                      r"about " + _RANGE, said)
    if bought:
        switch = re.search(r"\btransfer switch \(about " + _RANGE, said)
        return (_top(bought) + (_top(switch) if switch else 0),
                f"{bought.group('what')[0].lower()}{bought.group('what')[1:]} ({bought.group('size')})"
                + (" and its transfer switch" if switch else ""))
    found = re.search(_RANGE + r" to start\b", said) or re.search(r"\beach(?::| is) " + _RANGE, said)
    if found:
        return _top(found), ""
    return None


def savings_args(asked: str, answers: list, prompt: str):
    """Pure logic. For "save up for that" after something she priced in code (`answers`, the priced text worked out
    again: core/assistant_turn._then_reply): the add_savings_goal arguments (what it's for, from her answer when it
    names it, else his question; the whole cost `priced_total` reads, its dearer end; the date his words add, "by
    June"), or a sentence to say instead (no whole cost in it, or a build only part priced: how much, in his
    currency; after a table of choices, core/buying_prices's, which one, the row his question named, else the first,
    its top as the example, and a few dollars each a flock's worth; a yearly running cost said as that, never a goal;
    a US figure outside the US said in US dollars and his own amount asked, never a goal); None when his question
    was what he'd charge, sell for or earn (no goal)."""
    from core.region import money

    if _NOT_SPENDING.search(asked or ""):
        return None
    found = next((t for a in reversed(answers) for t in [priced_total(a)] if t), None)
    name = (found[1] if found and found[1] else _goal_name(asked)) or "that"
    if found and any("US$" in (a or "") for a in answers):  # a US figure outside the US: his own amount, asked
        return (f"That was a US figure (about US${found[0]:,.0f} for {name}); say what it costs where you are, like "
                f"\"I want to save [the amount] for {name}\".")
    if found is None:
        # a yearly running cost (core/buying_prices.keep_hens) is no savings goal (the review)
        running = next((m for a in answers for m in [re.search(_RANGE + r" a year\b", a or "")]
                        if m and (a or "").startswith("Keeping ")), None)
        if running:
            return (f"That's a yearly running cost, about {running.group(0).split(' to ')[-1].replace(' a year', '')} "
                    "a year, rather than something to save up for: put it in your budget as a yearly cost.")
        # a table of choices (core/buying_prices: "For a tractor: a new subcompact $15,000 to $25,000; ..."): which
        # one, the row his question named (else the first), its top as the example
        table = next((a for a in answers if re.match(r"For [^:]+: ", a or "")), None)
        if table:
            head = re.match(r"For (?P<name>[^:]+): ", table)
            body = table[head.end():].split("; typical")[0]
            rows = list(re.finditer(r"(?:^|; )(?P<what>[^;]+?) " + _RANGE, body))
            said = set(re.findall(r"[a-z]{4,}", (asked or "").lower())) - {"much", "does", "cost", "would", "what"}
            row = next((r for r in rows if said & set(re.findall(r"[a-z]{4,}", r.group("what").lower()))),
                       rows[0] if rows else None)
            if row is not None:
                if "US$" in body:  # US figures outside the US: never his own sign on them (the review)
                    return (f"Those were US figures (about {row.group(0).split(' to ')[-1].strip()} for "
                            f"{row.group('what').strip()}); say what it costs where you are, like \"I want to save "
                            f"[the amount] for {row.group('what').strip()}\".")
                top = _top(row)
                if top < 100:  # a few dollars each: a flock's worth, never a goal of $5 (the review)
                    return (f"Those are a few dollars each; for 25, say \"I want to save {money(top * 25, ',.0f')} "
                            f"for 25 {head.group('name')}\".")
                return (f"Which one? Say it with its amount, like \"I want to save {money(top, ',.0f')} for "
                        f"{row.group('what').strip()}\".")
        return (f"I didn't work out a whole price for {name}, so say how much (\"I want to save "
                f"{money(1500, ',.0f')} for {name}\").")
    if found[0] < 1:
        return None
    args = {"name": name, "amount": found[0]}
    by = SAVE_ASK.match(prompt or "")
    if by and by.group("by"):
        args["by"] = re.sub(r"^over\b", "in", by.group("by").strip(" ,"))  # "over 6 months" is in 6 months
    return args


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

