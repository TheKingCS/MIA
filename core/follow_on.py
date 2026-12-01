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

`kind(prompt)` reads which follow-on his words ask for ("cost", "project", "list"); core/assistant_turn._then_reply
finds the question it follows and runs it.
"""

from __future__ import annotations

import math
import re
from typing import Optional

COST_ASK = re.compile(r"^\s*(?:and |ok,? |okay,? |so )?(?:how much (?:would|will|does|did|is) (?:that|it|those|this|they) "
                      r"(?:cost|run(?: me)?|be)|what would (?:that|it|those|they) (?:cost|run me)|what(?:'s| is| would "
                      r"be) the cost(?: of that)?|what(?:'s| is) (?:that|it) going to cost)(?: to (?:set up|start|get "
                      r"started|buy|build))?(?: me)?\s*[?.!]*\s*$", re.I)
PROJECT_ASK = re.compile(r"^\s*(?:ok,? |okay,? |great,? |good,? |let'?s )?(?:make (?:it|that|this) (?:a|my|into a) project|"
                         r"start (?:it|that|this) as a project|start (?:that|the|this) project|let'?s (?:build|do) (?:it|"
                         r"that))\s*[.!]?\s*$", re.I)
LIST_ASK = re.compile(r"^\s*(?:ok,? |okay,? |great,? )?(?:add|put) (?:those|the|these|that|all (?:those|the|that)) "
                      r"(?:materials|supplies|things|items|stuff|lumber)? ?(?:to|on) (?:my|the|a) (?:shopping|buying|"
                      r"hardware|materials)? ?list\s*[.!]?\s*$", re.I)

HAY_BALE = {"small": (8.0, 15.0), "round": (60.0, 100.0)}  # a typical late-2026 bale, varies a lot by region
RABBIT = {"breeder": (40.0, 75.0), "cage": (60.0, 120.0), "feeder_waterer": 25.0}
TREE_BAREROOT = (35.0, 60.0)
HIVE_FIRST_YEAR = (500.0, 700.0)  # the first hive: boxes and frames, a package of bees (dearer since 2025), the gear
HIVE_MORE = (350.0, 500.0)  # each hive after it: the gear (veil, smoker, tool) is bought once


def kind(prompt: str) -> str:
    """Pure logic. Which follow-on his words ask for: "cost", "project", "list", or ""."""
    said = str(prompt or "")
    if COST_ASK.match(said):
        return "cost"
    if PROJECT_ASK.match(said):
        return "project"
    if LIST_ASK.match(said):
        return "list"
    return ""


def _money(value: float) -> str:
    """Whole money in his currency."""
    from core.region import money

    return money(round(value)).replace(".00", "")


def cost(context, tool: str, asked: str) -> Optional[str]:
    """The cost of what one of her code answers worked out (`tool` answered `asked`), or None when it has none here."""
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
