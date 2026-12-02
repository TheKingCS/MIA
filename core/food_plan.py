"""
core.food_plan
================

Grow a year's food (Zac's goal, 2026-12-01: self-sufficiency; the self-reliance layer's Grow food area): for the
people he feeds, how many plants of each staple to grow for eating fresh and for putting by, the square feet and 4 by
8 beds that takes at each crop's own spacing (core/garden_plans.CROPS), what it should yield, and the jars it puts up.

**The figures** (`PER_PERSON`): plants a person for a year, fresh and to put by, and a plant's usual yield, as
typical US extension planting guides give them, each a starting point, said as one: a garden's first year is the
test, and his own weighed harvests by crop (core/life_milestones, the grow lab's harvest log) are what to trust after
it. Jars are worked out from the put-by share at the USDA's figures for a quart (about 3 lb of tomatoes, 2 lb of
green beans), never guessed.

`plan(people)` is the plan (pure logic); `say(context)` answers "how much should I plant to feed my family?",
for the people he set (`prepared.people`) or the number he says; `garden_params` lays it out as a draft garden plan
for the Planner (its beds and dates, then the rotation, follow from there), on his "make it my garden plan"; `why`
answers his "why?" after it with where each number came from. `preserve` and `say_preserve` answer "what should I
preserve this fall?": the plan's put-by share in quarts to can and pounds to freeze, store or ferment; one crop's
alone when his words name it (`crop_row`, "how many jars of tomatoes do I need for a year?"), with its jars on hand.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Optional

from core.garden_plans import CROPS
from core.logger import get_logger

log = get_logger(__name__)

BED_SQFT = 32  # a 4 by 8 foot bed


@dataclass(frozen=True)
class Staple:
    """A staple crop's plants a person for a year (fresh, put by), a plant's usual yield in lb, how it's put by, and
    the lb a quart jar takes (0: not canned)."""
    crop: str
    fresh: int
    put_by: int
    yield_lb: float
    how: str = ""
    lb_per_quart: float = 0.0


PER_PERSON: tuple[Staple, ...] = (
    Staple("tomato", 3, 6, 10.0, "canned", 3.0),
    Staple("pepper", 3, 2, 2.0, "frozen"),
    Staple("bean_bush", 30, 50, 0.25, "canned", 2.0),
    Staple("potato", 50, 0, 2.0, "stored cool and dark"),
    Staple("onion", 50, 0, 0.3, "cured and stored"),
    Staple("carrot", 80, 80, 0.15, "stored in damp sand"),
    Staple("winter_squash", 3, 0, 10.0, "cured and stored"),
    Staple("zucchini", 1, 0, 6.0),
    Staple("cucumber", 2, 3, 5.0, "pickled"),
    Staple("cabbage", 3, 3, 3.0, "made into kraut"),
    Staple("corn", 30, 30, 0.5, "frozen"),
    Staple("peas", 40, 40, 0.1, "frozen"),
    Staple("lettuce", 12, 0, 0.5),
)


def plan(people: int) -> dict:
    """Pure logic. {rows [{crop, name, plants, fresh, put_by, sqft, lb, jars, how}], sqft, beds, lb, jars} for that
    many people for a year."""
    people = max(1, min(30, int(people or 1)))
    rows = []
    for s in PER_PERSON:
        crop = CROPS[s.crop]
        plants = (s.fresh + s.put_by) * people
        sqft = math.ceil(plants / max(0.01, crop.per_sqft))
        lb = round(plants * s.yield_lb)
        jars = math.floor(s.put_by * people * s.yield_lb / s.lb_per_quart) if s.lb_per_quart else 0
        rows.append({"crop": s.crop, "name": crop.name, "plants": plants, "fresh": s.fresh * people,
                     "put_by": s.put_by * people, "sqft": sqft, "lb": lb, "jars": jars, "how": s.how})
    total = sum(r["sqft"] for r in rows)
    return {"people": people, "rows": rows, "sqft": total, "beds": math.ceil(total / BED_SQFT),
            "lb": sum(r["lb"] for r in rows), "jars": sum(r["jars"] for r in rows)}


_NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                 "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
                 "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}



def people_in(words: str) -> Optional[int]:
    """Pure logic. How many people his words say ("for 4 people", "a family of five", "the two of us", "just me",
    "me and my wife" is two), or None; a number that isn't said as people (a date's "April 20") never counts."""
    import re

    text = str(words or "").lower()
    partner = r"(?:wife|husband|partner|spouse|girlfriend|boyfriend|fianc[eé]e?)"
    if re.search(r"\b(?:me|myself|i) and my " + partner + r"\b|\bmy " + partner + r" and (?:me|myself|i)\b", text):
        return 2  # a couple ("for me and my wife", "my husband and I"), never one for the "me" in it
    if re.search(r"\bjust (?:me|myself)\b|\bfor me\b|\bmyself\b", text):
        return 1
    # only a number said as people: never a date's ("last frost April 20" isn't twenty people)
    found = re.search(r"\b(\d{1,2}|" + "|".join(_NUMBER_WORDS) + r")(?= (?:people|of us|persons?|adults|mouths)\b)|"
                      r"\bfamily of (\d{1,2}|" + "|".join(_NUMBER_WORDS) + r")\b|\bthe (\w+) of us\b", text)
    if not found:
        return None
    said = next(g for g in found.groups() if g)
    return int(said) if said.isdigit() else _NUMBER_WORDS.get(said)


def garden_params(got: dict) -> dict:
    """Pure logic. The plan as a draft garden plan's params for the Planner (projectplan.draft): its 4 by 8 beds, and
    each crop packed into them in order, a big one (200 sq ft of potatoes) spread across as many beds as it takes."""
    beds = [{"name": f"Bed {n}", "length_ft": 8, "width_ft": 4} for n in range(1, got["beds"] + 1)]
    crops, bed, room = [], 0, float(BED_SQFT)
    for row in sorted(got["rows"], key=lambda r: -r["sqft"]):
        left = float(row["sqft"])
        while left > 0 and bed < len(beds):
            take = min(left, room)
            crops.append({"crop": row["crop"], "bed": beds[bed]["name"], "sqft": round(take, 1)})
            left -= take
            room -= take
            if room <= 0.5:
                bed, room = bed + 1, float(BED_SQFT)
    who = "1 person" if got["people"] == 1 else f"{got['people']} people"
    return {"kind": "garden", "title": f"A year's vegetables for {who}", "beds": beds, "crops": crops,
            "notes": "From the food plan (core/food_plan.py): typical planting-guide figures, a starting point."}


def _people(context, said: Optional[int]) -> int:
    """The people he named, else the household he set (`prepared.people`), else 1."""
    if said:
        return int(said)
    try:
        from core import person_settings

        return int(float(person_settings.get(context, "prepared.people", 1) or 1))
    except (TypeError, ValueError, AttributeError):
        return 1


def say(context, people: Optional[int] = None) -> str:
    """For "how much should I plant to feed my family?": the plan in a few sentences, the biggest plantings first,
    ending with the offer to lay it out on the Planner ("make it my garden plan")."""
    got = plan(_people(context, people))
    who = "you" if got["people"] == 1 else f"{got['people']} people"
    big = sorted(got["rows"], key=lambda r: -r["sqft"])[:6]
    said = (f"To grow most of a year's vegetables for {who}: about {got['sqft']:,} square feet, {got['beds']} beds of "
            f"4 by 8 planted square-foot style (paths between them on top), for about {got['lb']:,} lb. The biggest: " +
            "; ".join(f"{r['name'].lower()} {r['plants']} plants ({r['sqft']} sq ft)" for r in big) + ".")
    canned = [r for r in got["rows"] if r["jars"]]
    if canned:
        said += " Put up: " + ", ".join(f"about {r['jars']} quarts of {r['name'].lower()}" for r in canned) + "."
    said += (" These are typical planting-guide figures, a starting point: weigh what each crop gives this year and "
             "I'll plan next year from your own harvests. Say \"make it my garden plan\" and I'll lay it out on the "
             "Planner with its planting dates.")
    return said


def preserve(people: int) -> list[dict]:
    """Pure logic. What a year's food plan puts by for that many people, by how it keeps: [{name, how, lb, jars}],
    the most first (the plan's own rows with plants to put by)."""
    rows = [r for r in plan(people)["rows"] if r["put_by"] and r["how"]]
    by_crop = {s.crop: s for s in PER_PERSON}
    out = [{"name": r["name"].split(" (")[0].lower(), "how": r["how"], "jars": r["jars"],
            "lb": round(r["put_by"] * by_crop[r["crop"]].yield_lb)} for r in rows]
    return sorted(out, key=lambda r: -r["lb"])


def _singular(word: str) -> str:
    """Pure logic. "tomatoes" -> "tomato", "beans" -> "bean", "peas" -> "pea"; short words as they are."""
    if word.endswith("oes") and len(word) > 4:
        return word[:-2]
    return word[:-1] if word.endswith("s") and len(word) > 3 and not word.endswith("ss") else word


def crop_row(rows: list, question: str) -> Optional[dict]:
    """Pure logic. The one row of `preserve` his words name ("how many jars of tomatoes...": tomatoes; "green beans":
    bush beans), by a whole word of its name, else None (none, or more than one named). Asked "jars of X" or "how much
    X should I...", X itself must be the crop, every word of it: "pea soup", "carrot cake", "pepper jelly", "baked
    beans" and "coffee beans" are never the crop."""
    text = str(question or "").lower()
    asked = re.search(r"\b(?:jars|quarts|pints) of ([a-z ]+?) (?:do|should|would)\b|\bhow much ([a-z ]+?) "
                      r"(?:do|should|would)\b", text)
    if asked:
        phrase = re.sub(r"^(?:(?:my|our|the|green|sweet|fresh|garden) )+", "", (asked.group(1) or asked.group(2)).strip())
        said = [_singular(w) for w in phrase.split()]
        found = [r for r in rows if said and all(w in {_singular(n) for n in r["name"].split()} for w in said)]
    else:
        said = {_singular(w) for w in re.findall(r"[a-z]+", text)}
        found = [r for r in rows if any(_singular(w) in said for w in r["name"].split() if len(w) > 3 and w != "sweet")]
    return found[0] if len(found) == 1 else None


def _say_one(context, row: dict, who: str) -> str:
    """One crop's year put by for his household, and the jars of it already on his canning shelf
    (core/canning_shelf.shelf)."""
    if row["jars"]:
        said = f"For a year's {row['name']} for {who}: about {row['jars']} quarts {row['how']} (about {row['lb']} lb fresh)."
    else:
        said = f"For a year's {row['name']} for {who}: about {row['lb']} lb {row['how']}."
    kitchen = getattr(context, "kitchen", None)
    if kitchen is not None and row["jars"]:  # a canned crop's jars only, matched as a whole word ("peas", never Peaches)
        try:
            from datetime import date

            from core.canning_shelf import shelf

            stem = re.escape(_singular(row["name"].split()[-1]))
            have = sum(float(b["jars"]) for b in shelf(kitchen.all_pantry_items(), date.today())
                       if re.search(rf"\b{stem}(?:e?s)?\b", b["name"], re.I))
            if have:
                said += f" You have {have:g} jars of it on the shelf."
        except Exception:  # noqa: BLE001 - the shelf line is one part
            log.exception("Preserve: the canning shelf couldn't be read")
    source = " (the USDA's pounds a quart)" if row["jars"] else ""
    return said + f" From the food plan's figures a person{source}; say \"why?\" for where they come from."


def say_preserve(context, question: str = "") -> str:
    """For "what should I preserve this fall?": a year's putting-by for his household from the food plan (quarts to
    can, pounds to freeze, store or ferment), with how much he's harvested this year when he logs it; one crop's alone
    when his words name it (`crop_row`: "how many jars of tomatoes do I need for a year?"), with its jars on hand."""
    from datetime import date

    people = _people(context, people_in(question))
    who = "you" if people == 1 else f"{people} people"
    rows = preserve(people)
    one = crop_row(rows, question)
    if one is not None:
        return _say_one(context, one, who)
    said = (f"To put by a year's worth for {who}: " + "; ".join(
        f"{r['name']} {r['jars']} quarts {r['how']}" if r["jars"] else f"{r['name']} about {r['lb']} lb {r['how']}"
        for r in rows) + ".")
    try:
        from core import life_milestones as lm

        today = date.today()
        lb = round(float(lm.produce_pounds(context, date(today.year, 1, 1).isoformat()) or 0), 1)
        if lb:
            said += f" You've logged {lb:g} lb harvested this year."
    except Exception:  # noqa: BLE001 - the harvest line is one part
        log.exception("Preserve: the harvest couldn't be read")
    return said + (" Ask \"how long do I process quarts of green beans?\" for a canning time, tested figures only.")


def why(context, question: str = "") -> str:
    """For "why?" after the food plan: where each number came from (the figures a person, the spacing, the yields,
    the USDA's pounds a quart, the people counted), never a new estimate."""
    people = _people(context, people_in(question))
    rows = ", ".join(f"{CROPS[s.crop].name.lower().split(' (')[0]} {s.fresh}+{s.put_by} at about {s.yield_lb:g} lb a "
                     f"plant" for s in PER_PERSON[:4])
    return (f"It's worked out for {people} {'person' if people == 1 else 'people'} ({'what you said' if people_in(question) else 'your household setting'}). "
            f"Each crop's plants a person for a year, fresh plus put by, are typical extension planting-guide figures "
            f"({rows}, and so on), times the people. The space is each crop's own square-foot spacing (a tomato takes "
            f"a square foot, carrots 16 to the square foot), added up and split into 4 by 8 beds. The yield is the "
            f"plants times a typical yield a plant, and the jars are the put-by share at the USDA's figures: about 3 lb "
            f"of tomatoes and 2 lb of green beans a quart. It's a starting point: your own weighed harvests replace "
            f"the yields next year.")
