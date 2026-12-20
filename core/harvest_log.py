"""
core.harvest_log
==================

Harvests by voice, and what the garden has produced (Jarvis brainstorm round 7, 2026-11-24; one intelligence: the
garden, the grow lab and his price book read together). The grow lab already keeps harvests on its batches
(core/grow_lab.py, the action `batch.harvest`); until now only its screen could log one.

**Logging** (`log`, the tool `log_harvest`): "I harvested 5 pounds of tomatoes" finds his growing batch of that crop
(by its words, a plural the same as one: `_same_crop`) and logs it through `batch.harvest`, as the Greenhouse page
does, undoable. Two batches of it: which one, by where it's growing, else he's asked. None: a batch of it is added
first (`batch.add`, the place he names or "garden"), then the harvest, so a garden that was never set up in the grow
lab still keeps its harvests, once he says roughly when it was planted (never dated by a guess).

**This year** (`year`, `say_year`, the tool `harvest_this_year`): every harvest this calendar year, by crop and unit
(units read alike: "lbs" and "pounds" are pounds, `unit_of`), and what it would have cost at the cheapest price he's
recorded for that crop in the same unit in the last year (core/price_book.py), said beside what its plantings cost
(the batches' seeds and starts), so it's never called savings it isn't. A crop with no such price is said as not
valued, never guessed. The greenhouse node's harvests MIA kept (`greenhouse_harvest` life events,
core/greenhouse_link.keep_harvests) are in it too, its produce beside the garden's and its fish said on their own.

**Buy or grow** (`buy_or_grow`, the tool `buy_or_grow`): that worth against the garden's costs this year (its
plantings' seeds and starts, and the expenses naming the garden's things, `garden_spent`), and which crops usually
pay (a sweep, 2026-12-01: it went to the model).

**One crop** (`crop_said`, sweep 165): "how many tomatoes did we get this year?" that crop's row of `year`, and "when
did I plant the tomatoes?" his batches of it with their dates and places; honey and milk say where they're kept.
**What's growing** (`growing_said`, sweep 238): his batches still growing, else what he said he planted this year.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_UNITS = {"lb": ("lb", "lbs", "pound", "pounds"), "oz": ("oz", "ounce", "ounces"), "kg": ("kg", "kgs", "kilo", "kilos",
          "kilogram", "kilograms"), "g": ("g", "gr", "gram", "grams"), "head": ("head", "heads"), "bunch": ("bunch", "bunches"), "quart": ("quart", "quarts",
          "qt"), "bushel": ("bushel", "bushels"), "dozen": ("dozen",), "each": ("", "each", "piece", "pieces", "whole")}


def unit_of(text: str) -> str:
    """Pure logic. A unit as one name ("Pounds" and "lbs" are "lb"); a unit not known is kept as said, lower case."""
    said = str(text or "").strip().lower().rstrip(".")
    return next((name for name, forms in _UNITS.items() if said in forms), said)


def _same_crop(a: str, b: str) -> bool:
    """Pure logic. Whether two crop names are the same crop: alike as one of each (`singular`: "tomatoes" and
    "Tomato", "strawberries" and "Strawberry", "green beans" and "Green bean")."""
    return bool(singular(a)) and singular(a) == singular(b)


def _one(word: str) -> str:
    """Pure logic. A word as one of it: "tomatoes" tomato, "radishes" radish, "peas" pea, "strawberries" strawberry,
    "leaves" leaf."""
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("ves") and len(word) > 4:
        return word[:-3] + "f"
    if word.endswith(("oes", "shes", "ches", "xes", "zes", "sses")):
        return word[:-2]
    return word[:-1] if word.endswith("s") and not word.endswith("ss") else word


def singular(crop: str) -> str:
    """Pure logic. A crop's name as one of it, lower case ("Green Beans" is "green bean"): how harvests of one crop
    are kept together whatever it was called."""
    return " ".join(_one(w) for w in re.findall(r"[a-z]+", str(crop or "").lower()))


# Not a crop: what the grow lab doesn't keep, and where it goes instead
NOT_CROPS = {"egg": "Eggs go to the Chickens: say \"log 12 eggs\".",
             "honey": "Honey isn't a garden crop: it goes in the pantry (\"add 3 quarts of honey to the pantry\").",
             "milk": "Milk isn't a garden crop: it goes in the pantry.",
             "meat": "Meat isn't a garden crop: it goes in the pantry or the freezer."}


def growing(context, crop: str) -> list:
    """His grow lab's batches of this crop still growing (not harvested out or lost), newest first."""
    lab = getattr(context, "grow_lab", None)
    batches = [b for b in (lab.batches if lab is not None else []) if _same_crop(b.crop, crop)
               and b.status not in ("Harvested", "Lost")]
    return sorted(batches, key=lambda b: b.planted or "", reverse=True)


def log(context, crop: str, amount, unit: str = "", where: str = "", last: bool = False, planted: str = "") -> str:
    """Logs a harvest through the grow lab's own actions (see the module's opening); returns what happened, or what
    it needs (how much, which batch, when a crop not in the grow lab was planted: its batch is never dated by a
    guess). Eggs, honey and the like aren't crops (`NOT_CROPS`): it says where they go. A place named that none of
    its batches is in is a new batch there."""
    from core.actions import run_as_tool

    lab = getattr(context, "grow_lab", None)
    crop = str(crop or "").strip()
    if lab is None:
        return "The grow lab isn't on this MIA, so I can't keep harvests here."
    if not crop:
        return "What did you harvest?"
    for word in singular(crop).split():
        if word in NOT_CROPS:
            return NOT_CROPS[word]
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return f"How much {crop} did you harvest?"
    if amount <= 0:
        return f"How much {crop} did you harvest?"
    batches = growing(context, crop)
    if where:  # the place he named: its batch, or none (a new one there)
        batches = [b for b in batches if where.lower() in lab.place_name(b.asset_id or b.system).lower()]
    if len(batches) > 1:
        return (f"You have {len(batches)} batches of {crop} growing: "
                + ", ".join(f"{b.crop} in {lab.place_name(b.asset_id or b.system) or 'no place set'}" for b in batches)
                + ". Which one was it?")
    added = ""
    if not batches:
        if not str(planted or "").strip():
            return (f"There's no {crop} growing in the grow lab" + (f" in {where}" if where else "") + ". When did you "
                    "plant it, roughly? I'll add it with that date and log this harvest.")
        said = run_as_tool(context, "batch.add", {"crop": crop, "asset_id": where, "planted": planted,
                                                  "notes": "Added when a harvest was logged."})
        batches = growing(context, crop)
        if not batches:
            return said
        added = f"No {crop} was in the grow lab, so I added a batch of it. "
    return added + run_as_tool(context, "batch.harvest", {"batch_id": batches[0].batch_id, "amount": amount,
                                                         "unit": unit_of(unit) if unit else "",
                                                         "done": "yes" if last else ""})


def year(context, today: Optional[date] = None) -> list[dict]:
    """This calendar year's harvests, by crop (`singular`: "Tomato" and "tomatoes" together) and unit, heaviest
    first: each {crop, unit, amount, times, cost (what its batches cost: seeds, starts), value (None without a price,
    never for fish), price_from, fish}. Read from the grow lab and the greenhouse node's kept harvests
    (`_node_harvests`); prices from his price book, the cheapest per
    unit for that crop (by `_same_crop`) in the same unit, each store's latest in the last year.
    The garden's and the greenhouse's rows of a crop are one (both keyed with fish False), and a node's count is
    said as each."""
    today = today or date.today()
    lab = getattr(context, "grow_lab", None)
    totals: dict = {}
    for b in (lab.batches if lab is not None else []):
        for h in b.harvests or []:
            if not str(h.get("date", "")).startswith(str(today.year)):
                continue
            key = (singular(b.crop), unit_of(h.get("unit", "")), False)
            row = totals.setdefault(key, {"crop": key[0].capitalize(), "unit": key[1], "amount": 0.0, "times": 0,
                                          "batches": set(), "fish": False})
            row["amount"] += float(h.get("amount") or 0)
            row["times"] += 1
            row["batches"].add(b.batch_id)
    for e in _node_harvests(context, today):
        fish = e.payload.get("kind") == "harvest_fish"
        unit = unit_of(str(e.payload.get("unit") or ""))
        key = (singular(str(e.payload.get("item") or "produce")), "each" if unit in ("count", "counts") else unit,
               fish)
        row = totals.setdefault(key, {"crop": key[0].capitalize(), "unit": key[1], "amount": 0.0, "times": 0,
                                      "batches": set(), "fish": fish})
        try:
            row["amount"] += float(e.payload.get("quantity") or 0)
        except (TypeError, ValueError):
            continue
        row["times"] += 1
    costs = {b.batch_id: float(b.cost or 0) for b in (lab.batches if lab is not None else [])}
    book = getattr(context, "prices", None)
    for row in totals.values():
        row["cost"] = round(sum(costs.get(i, 0.0) for i in row.pop("batches")), 2)
        row["value"], row["price_from"] = None, ""
        row.setdefault("fish", False)
        if book is None or row["fish"]:
            continue
        try:
            since = (today - timedelta(days=365)).isoformat()
            latest = {}  # each store's latest price for it, in its unit
            for o in sorted(book.observations, key=lambda o: o.at):
                if o.at[:10] >= since and _same_crop(o.item, row["crop"]) and unit_of(o.unit) == row["unit"]:
                    latest[o.store.lower()] = o
            seen = sorted(latest.values(), key=lambda o: o.unit_price())
        except Exception:  # noqa: BLE001 - a price book that can't be read leaves it unvalued
            log.exception("Couldn't read the prices for %s", row["crop"])
            seen = []
        if seen:
            row["value"] = round(row["amount"] * seen[0].unit_price(), 2)
            row["price_from"] = seen[0].store
    return sorted(totals.values(), key=lambda r: -r["amount"])


def _node_harvests(context, today: date) -> list:
    """This calendar year's greenhouse harvests MIA kept from the node (`greenhouse_harvest` life events), dated by
    the node's own time, else when she kept it; [] when none or the history can't be read."""
    from core import life_events

    try:
        found = life_events.events_for(context, types=("greenhouse_harvest",))
    except Exception:  # noqa: BLE001 - a history that can't be read leaves the node's part out
        log.exception("Couldn't read the greenhouse harvests")
        return []
    return [e for e in found if str(e.payload.get("at") or e.at).startswith(str(today.year))]


def _amount(row: dict) -> str:
    """Pure logic. "12.5 lb", "3 heads", "2 cups", "3 dozen", "4" for a count (a unit already ending in s, or dozen,
    never gets another)."""
    unit = row["unit"]
    if unit == "each":
        return f"{row['amount']:g}"
    plural = row["amount"] != 1 and unit not in ("lb", "oz", "kg", "dozen") and not unit.endswith("s")
    return f"{row['amount']:g} {unit}{'es' if plural and unit.endswith('h') else 's' if plural else ''}"


def say_year(context, today: Optional[date] = None) -> str:
    """This year's harvest in words, with what it would cost at his recorded store prices beside what its plantings
    cost (never called savings when their cost isn't recorded), and what isn't valued; the greenhouse's fish said on
    their own, never as produce or priced. With no grow lab, what he told her he harvested this year (core/did_it,
    sweep 262). With none logged, an example to say, worded so a bare "ok" never logs it."""
    from core.region import money

    today = today or date.today()
    if getattr(context, "grow_lab", None) is None and not _node_harvests(context, today):
        from core.did_it import what_did

        said = what_did(context, "what did I harvest this year", today)  # sweep 262: what he told her he harvested
        return said or "The grow lab isn't on this MIA, so there are no harvests to add up."
    every = year(context, today)
    rows = [r for r in every if not r["fish"]]
    fish = [r for r in every if r["fish"]]
    if fish and not rows:
        return (f"So far in {today.year} the greenhouse has given you " + "; ".join(
            f"{r['crop']}: {_amount(r)}" for r in fish) + " of fish, and no produce is logged yet.")
    if not rows:
        return (f"No harvests logged in {today.year} yet. Say one, like \"I harvested 3 pounds of beans\", to keep "
                "it with that crop.")
    said = "; ".join(f"{r['crop']}: {_amount(r)}" + (f" (about {money(r['value'])} at {r['price_from']}'s price)"
                                                    if r["value"] is not None else "") for r in rows)
    valued = [r for r in rows if r["value"] is not None]
    out = f"So far in {today.year} the garden has given you {said}."
    if valued:
        spent = sum(r["cost"] for r in valued)
        out += (f" What's priced would cost about {money(sum(r['value'] for r in valued))} at store prices you "
                "recorded" + (f", before the {money(spent)} its plantings cost in seeds and starts." if spent else
                              "; no cost for their seeds or starts is recorded, so that isn't what it saved."))
    unvalued = [r["crop"] for r in rows if r["value"] is None]
    if unvalued:
        out += (" No store price recorded in the same unit for " + ", ".join(unvalued) + ": record one and I'll "
                "count it.")
    if fish:
        out += " The greenhouse's fish: " + "; ".join(f"{r['crop']}: {_amount(r)}" for r in fish) + "."
    return out


_GARDEN_SPEND = re.compile(r"\b(?:garden|gardening|seeds?|seedlings?|starts|transplants|potting|soil|compost|mulch|"
                           r"fertili[sz]er|raised beds?|drip (?:line|tape|irrigation|kit|emitter)s?|irrigation|row "
                           r"covers?|trellis)\b", re.I)
# never the lawn's, the birds' or the kitchen's: "bird seed", "grass seed", "lawn fertilizer", "a drip coffee maker"
_NOT_GARDEN = re.compile(r"\b(?:bird|grass|lawn|turf|coffee|front yard|flower bed|houseplants?)\b", re.I)


def plantings_cost(context, today: Optional[date] = None) -> float:
    """What this year's plantings cost in seeds and starts: each grow-lab batch once (never once a unit it was
    harvested in), planted this year or harvested this year, a failed one's too."""
    today = today or date.today()
    lab = getattr(context, "grow_lab", None)
    year_said = str(today.year)
    return round(sum(float(b.cost or 0) for b in (lab.batches if lab is not None else [])
                     if str(b.planted or "").startswith(year_said)
                     or any(str(h.get("date", "")).startswith(year_said) for h in b.harvests or [])), 2)


def garden_spent(context, today: Optional[date] = None) -> tuple[float, int]:
    """(what his household's expenses this year whose description names the garden's things came to, how many):
    "garden", seeds, soil, compost, mulch, fertilizer, raised beds, drip lines, row covers, a trellis; never the lawn's,
    the birds' or the kitchen's (`_NOT_GARDEN`: "bird seed", "lawn fertilizer", "a drip coffee maker")."""
    today = today or date.today()
    budget = getattr(context, "budget", None)
    hits = [e for e in (budget.all_expenses() if budget is not None else [])
            if not getattr(e, "entity_id", "") and str(e.date or "")[:4] == str(today.year)
            and _GARDEN_SPEND.search(str(getattr(e, "description", "") or ""))
            and not _NOT_GARDEN.search(str(getattr(e, "description", "") or ""))]
    return round(sum(float(e.amount or 0) for e in hits), 2), len(hits)


def buy_or_grow(context, today: Optional[date] = None) -> str:
    """For "is it cheaper to buy or grow my own food?": this year's harvest at his recorded store prices against what
    the garden cost (its plantings' seeds and starts, and the expenses that name the garden's things), the difference
    said either way; then which crops usually pay and which rarely do (extension budgets), so the answer stands with
    nothing logged too."""
    from core.region import money

    today = today or date.today()
    rows = [r for r in year(context, today) if not r["fish"]]
    valued = [r for r in rows if r["value"] is not None]
    worth = sum(r["value"] for r in valued)
    seeds = plantings_cost(context, today)
    bought, n = garden_spent(context, today)
    cost = seeds + bought
    rule = (" As a rule, growing beats buying for tomatoes, peppers, herbs, salad greens, berries, garlic and squash "
            "(dear at the store, heavy for their space), and rarely for potatoes, onions, dry beans, grain or cabbage "
            "(cheap to buy). A garden's first year costs most (beds, soil, tools); after that it's seed, water and "
            "your hours.")
    if not valued:
        unpriced = (" You've logged harvests, but no store price in the same unit for them: record what they cost at the "
                    "store and I'll weigh it." if rows else
                    " Log your harvests (\"I harvested 3 pounds of beans\") and what they cost at the store, and I'll "
                    "weigh your own garden.")
        spent = f" This year the garden's spending I can see is {money(cost)}." if cost else ""
        return "I can't weigh yours yet." + unpriced + spent + rule
    out = (f"This year your harvest would cost about {money(worth)} at store prices you recorded ({len(valued)} "
           f"crop{'s' if len(valued) != 1 else ''})")
    if cost:
        parts = ([f"{money(seeds)} in seeds and starts"] if seeds else []) + (
            [f"{money(bought)} in {n} garden purchase{'s' if n != 1 else ''}"] if bought else [])
        diff = worth - cost
        out += (f", against {' and '.join(parts)}: growing it came out about {money(abs(diff))} "
                + ("ahead" if diff >= 0 else "behind") + ", before your hours and water.")
    else:
        out += "; no garden costs are logged this year, so that's its worth, not what it saved."
    unvalued = [r["crop"] for r in rows if r["value"] is None]
    if unvalued:
        out += (f" Not priced: {', '.join(unvalued[:5])}, so its worth is missing from that"
                + (" and the garden did better than it says." if cost else "."))
    return out + rule


# one crop asked plainly (sweep 165, 2026-12-07: both went to the model)
CROP_YEAR_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:much|many)(?: pounds of)? (?P<a>[a-z][a-z' -]{1,30}?) (?:did|have) (?:i|we) "
                           r"(?:get|got(?:ten)?|harvest(?:ed)?|pick(?:ed)?|grow|grown|put up)|how much (?:did|has) "
                           r"(?:the|my|our) (?P<b>[a-z][a-z' -]{1,30}?) (?:give|given|produce[d]?|yield(?:ed)?) (?:me|us)?)"
                           r"(?: (?:this year|so far(?: this year)?|this season))?\s*[?.!]*\s*$", re.I)
PLANTED_ASK = re.compile(r"^\s*(?:hey mia,? )?when did (?:i|we) (?:plant|put in|sow|seed|start) (?:the |my |our )?"
                         r"(?P<crop>[a-z][a-z' -]{1,30}?)(?: in)?\s*[?.!]*\s*$", re.I)


def _his_crop(context, words: str):
    """The crop his words name: one of his grow lab's batches (its own name, a plural the same), else one MIA's
    garden tables know (core/planting_now.crop_named, garlic too); None for anything else ("money", "the mail")."""
    from core.garden_facts import names_garlic
    from core.planting_now import crop_named

    lab = getattr(context, "grow_lab", None)
    for b in (lab.batches if lab is not None else []):
        if _same_crop(b.crop, words):
            return b.crop
    crop = crop_named(words)
    if crop is not None:
        return crop.name
    return "Garlic" if names_garlic(words) else None


GROWING_ASK = re.compile(r"^\s*(?:hey mia,?\s+)?(?:what(?:'s| is) (?:growing|planted|in the ground|coming up)|what do (?:i|we) "
                         r"have (?:growing|planted|in the ground)|what(?:'s| is) in (?:the|my|our) (?:garden|greenhouse|"
                         r"beds?))(?: (?:in|out in) (?:the|my|our) (?:garden|greenhouse|beds?|yard|[a-z]+ (?:bed|row|patch|plot)))?"
                         r"(?: right now| now)?"
                         r"\s*[?.!]*\s*$", re.I)


def growing_said(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """"What's growing in the garden?" (sweep 238: the model's): his batches still growing, each with its place and
    how long since it went in, newest first; with none kept, what he said he planted this year (core/did_it.what_did);
    with neither, how to keep them. None for other words."""
    if not GROWING_ASK.match(str(text or "").replace("’", "'")):
        return None
    today = today or date.today()
    lab = getattr(context, "grow_lab", None)
    growing = sorted((b for b in (lab.batches if lab is not None else []) if (b.status or "Growing") == "Growing"),
                     key=lambda b: b.planted or "", reverse=True)
    if growing:
        rows = []
        for b in growing[:8]:
            place = lab.place_name(b.asset_id or b.system) if (b.asset_id or b.system) else ""
            when = date.fromisoformat(b.planted[:10]) if b.planted else None
            rows.append((b.variety + " " if b.variety else "") + b.crop.lower() + (f" in {place}" if place else "")
                        + (f" ({(today - when).days} days in)" if when else ""))
        more = f", and {len(growing) - 8} more" if len(growing) > 8 else ""
        return f"Growing now: {'; '.join(rows)}{more}."
    from core import did_it

    said = did_it.what_did(context, "what did I plant this year", today)
    if said and not said.lower().startswith("no"):
        return said + " (None of it is in the Greenhouse records, so I can't say what's still in the ground.)"
    return ("Nothing growing is in your records. Say \"I planted tomatoes\" as you plant, or add each planting in the "
            "Greenhouse with its day, and I'll keep track.")


def crop_said(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "how many tomatoes did we get this year?" (this year's harvest of that crop, from `year`) and "when did I
    plant the tomatoes?" (his batches of it, each with its date and place, newest first; none, the day he said he
    planted it, sweep 238). Honey, eggs, milk and meat
    aren't crops: honey's and milk's say where they're kept, eggs and meat are left to their own answers. None when
    the words name no crop of his or MIA's."""
    today = today or date.today()
    asked = CROP_YEAR_ASK.match(text or "")
    planted = PLANTED_ASK.match(text or "") if asked is None else None
    if asked is None and planted is None:
        return None
    words = (asked.group("a") or asked.group("b")) if asked else planted.group("crop")
    for word in singular(words).split():
        if word in ("egg", "meat"):
            return None  # the flock's and the freezer's own answers
        if word in NOT_CROPS:
            return NOT_CROPS[word] + " So there's no year's total of it."
    crop = _his_crop(context, words)
    if crop is None:
        return None
    lab = getattr(context, "grow_lab", None)
    if planted:
        batches = sorted((b for b in (lab.batches if lab is not None else []) if _same_crop(b.crop, crop)),
                         key=lambda b: b.planted or "", reverse=True)
        if not batches:
            from core import did_it

            said = did_it.last_did(context, f"when did I last plant {words}", today)  # "I planted tomatoes" (sweep 238)
            if said:
                return said
            return (f"No {singular(crop)} planting is in your records. Add it in the Greenhouse with the day it went in, "
                    "or log a harvest of it and I'll ask when it was planted.")
        rows = []
        for b in batches[:4]:
            when = date.fromisoformat(b.planted[:10]) if b.planted else None
            place = lab.place_name(b.asset_id or b.system) if lab is not None else ""
            rows.append((b.variety + " " if b.variety else "") + b.crop.lower() + (
                f" on {when:%B} {when.day}, {when.year} ({(today - when).days} days ago)" if when else
                ", no date recorded") + (f" in {place}" if place else "") + (f" ({b.status.lower()})" if b.status
                                                                              else ""))
        return "You planted " + "; ".join(rows) + "."
    rows = [r for r in year(context, today) if _same_crop(r["crop"], crop)]
    if not rows:
        return (f"No {singular(crop)} harvest logged in {today.year}. Say one as you pick, like \"I harvested 3 pounds "
                f"of {crop.lower()}\", and I'll keep the year's total.")
    from core.region import money

    said = "; ".join(_amount(r) + (f" (about {money(r['value'])} at {r['price_from']}'s price)"
                                   if r["value"] is not None else "") for r in rows)
    times = sum(r["times"] for r in rows)
    return f"{crop} so far in {today.year}: {said}, over {times} picking{'s' if times != 1 else ''}."
