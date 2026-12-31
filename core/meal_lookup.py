"""
core.meal_lookup
==================

A meal out, said in his words, logged item by item with its nutrition looked up (Zac, 2026-12-30: "if I said I ordered
the 6 tenders meal with fried okra, hashbrown casserole, and dumplings from cracker barrel she should be able to find
out the protein, calories, etc").

- **Read in code** (`meal_out`): the restaurant (one of `PLACES`, so "I ordered a saw from Lowe's" is never a meal),
  each thing eaten and how many (`items_of`), and the meal, by the clock when he didn't say (`meal_for`).
- **Each item's numbers** (`look_up`), the first that has them:
  1. what he's logged for the same thing at the same place before (his own numbers, or ones found then);
  2. online, through his own search engine (core/online_lookup.py, DEC-0053): only the restaurant and the food leave
     the computer. The model picks the numbers out of the results, and code keeps one only when it's written in the
     result it names, about that food at that place, and adds up (`checked`);
  3. the built-in USDA table's own rows for that restaurant (core/food_table.py), an older sample, said as an estimate.
  An item nobody has numbers for is logged without any: unknown is never counted as zero, and never made up.
- **Logged** by the action `fitness.meal` (one entry per item, one undo), which records the place and where each number
  came from; `fitness.food_edit` puts in or corrects an entry's numbers, and the next time uses those.

The lookup runs before the action, never inside it, so nothing waits on the network while a change is being recorded.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

FACTS = ("kcal", "protein_g", "carbs_g", "fat_g")
MAX_ITEMS = 10
RESULTS_READ = 3  # results shown to the model for each item
PAGE_CHARS = 900  # of a result's page, around the food's name

# Restaurants he might name: the big US chains. A meal from anywhere else is typed in the Meal Log.
PLACES = (
    "Applebee's", "Arby's", "Auntie Anne's", "Baskin Robbins", "BJ's Restaurant", "Bob Evans", "Bojangles",
    "Bonefish Grill", "Boston Market", "Buffalo Wild Wings", "Burger King", "California Pizza Kitchen", "Captain D's",
    "Carl's Jr", "Carrabba's", "Checkers", "Cheddar's", "Cheesecake Factory", "Chick-fil-A", "Chili's", "Chipotle",
    "Chuck E Cheese", "Church's Chicken", "Cook Out", "Cracker Barrel", "Culver's", "Dairy Queen", "Del Taco", "Denny's",
    "Dickey's", "Domino's", "Dunkin Donuts", "Dunkin", "Einstein Bros", "El Pollo Loco", "Famous Dave's",
    "Firehouse Subs", "Five Guys", "Golden Corral", "Hardee's", "Hooters", "Huddle House", "IHOP", "In-N-Out",
    "Jack in the Box", "Jason's Deli", "Jersey Mike's", "Jimmy John's", "KFC", "Krispy Kreme", "Krystal",
    "Little Caesars", "Logan's Roadhouse", "Long John Silver's", "LongHorn Steakhouse", "LongHorn", "Marco's Pizza",
    "McAlister's Deli", "McDonald's", "Moe's Southwest Grill", "Moe's", "Noodles & Company", "O'Charley's",
    "Olive Garden", "On the Border", "Outback Steakhouse", "Outback", "Panda Express", "Panera Bread", "Panera",
    "Papa John's", "Papa Murphy's", "Perkins", "PF Chang's", "Pizza Hut", "Popeyes", "Potbelly", "Qdoba", "Quiznos",
    "Raising Cane's", "Red Lobster", "Red Robin", "Ruby Tuesday", "Shake Shack", "Sonic", "Starbucks", "Steak 'n Shake",
    "Subway", "Taco Bell", "Texas Roadhouse", "TGI Friday's", "Tim Hortons", "Waffle House", "Wendy's", "Whataburger",
    "White Castle", "Wingstop", "Zaxby's")

_MEALS = {"breakfast": "breakfast", "lunch": "lunch", "dinner": "dinner", "supper": "dinner", "a snack": "snack",
          "snack": "snack"}
_FOR_MEAL = re.compile(r",?\s*\bfor (?P<meal>breakfast|lunch|dinner|supper|a snack|snack)\b", re.I)
_WHEN = re.compile(r",?\s*\b(?P<when>today|tonight|yesterday|last night|this (?:morning|afternoon|evening)|earlier)\b", re.I)
_LEAD = re.compile(r"^\s*(?:hey mia,? )?(?:so )?(?:(?:i|we)\b)?\s*(?:just |also )?(?P<verb>had|ate|got|ordered|picked up|"
                   r"grabbed|have had|'ve had)\s+(?P<what>[^?]+)$", re.I)
_LOOK_IT_UP = re.compile(r"[,.;]?\s*(?:(?:and|can you|could you|please)\s+)*(?:look (?:it|that|them) up|log (?:it|that)|"
                         r"look up (?:the |its |their )?(?:nutrition|calories|macros|protein)[^,.]*)\s*(?:for me)?\s*$", re.I)
_PLATE = re.compile(r"\s+(?:meal|platter|plate|combo|basket|dinner)$", re.I)
_TOGETHER = re.compile(r"\b(mac(?:aroni)?|biscuits?|fish|ham|chips|peanut butter|rice|beans|red beans|chicken|cookies|salt|"
                       r"bacon|eggs?|sausage|pork|liver|half|sweet) (?:and|n'?|&) (cheese|gravy|chips|salsa|"
                       r"jelly|beans|rice|dumplin\w*|waffles?|cream|vinegar|onions?|half|sour(?: \w+)?)\b", re.I)
_COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10,
           "twelve": 12, "a dozen": 12, "half a dozen": 6, "a couple": 2, "a couple of": 2}
_COUNT = re.compile(r"^(?:(?:an?\s+)?(?P<n>\d{1,2})(?:[- ]?(?:piece|pc|count|ct)s?\b)?|(?P<w>half a dozen|a dozen|"
                    r"a couple(?: of)?|an?|one|two|three|four|five|six|eight|ten|twelve))\s+"
                    r"(?!(?:oz|ounces?|inch|in|lb|pounds?|percent)\b)(?=\S)", re.I)
# got sick / a job / gas at a restaurant: never eaten (beside core/meals_said's own words)
_NOT_EATEN = re.compile(r"\b(?:sick|job|hired|fired|gas|gift|card|check|paycheck|coupon|receipt|refund|seat|table|ticket|"
                        r"hurt|lost|shirt|toy|parking|wifi|directions|there|home|stuck|rid)\b", re.I)
_NOISE = {"fried", "breaded", "hand", "homemade", "side", "of", "the", "a", "an", "some", "and", "with", "piece", "large",
          "small", "medium", "regular", "order", "chicken"}
_SAME = {"tenderloin": "tender", "strip": "tender", "finger": "tender", "dumplin": "dumpling", "hashbrown": "hash",
         "fry": "fries", "frie": "fries", "mac": "macaroni"}


def _plain(text: str) -> str:
    """Pure logic. Lowercase letters, numbers and single spaces: "Chick-fil-A" and "CHICK-FIL-A" are "chick fil a",
    "Wendy's" and "wendys" are "wendys"."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", re.sub(r"['’]", "", str(text or "").lower())).split())


def _words(text: str) -> set[str]:
    """Pure logic. The words that say which food it is, singular, a food's other names as one ("tenderloin" is a
    tender, "dumplins" are dumplings)."""
    out = set()
    for word in _plain(text).split():
        word = word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word
        out.add(_SAME.get(word, word))
    return out - {"brown", "n"}  # "hash brown" and "hashbrown" are both hash; "macaroni n' cheese"


def _telling(text: str) -> set[str]:
    """Pure logic. A food's words without the ones that don't tell it apart ("fried okra" is okra); all of them when
    that's all there is ("fried chicken")."""
    words = _words(text)
    return (words - _NOISE) or words


def place_in(text: str) -> Optional[tuple[str, str]]:
    """Pure logic. (the restaurant, his words without it) when he names one of `PLACES` as where the food was from
    ("from cracker barrel", "at Wendy's"); None otherwise."""
    for place in sorted(PLACES, key=len, reverse=True):
        name = r"[\s'’.-]*".join(re.escape(c) for c in re.sub(r"[^a-z0-9&]", "", place.lower()))
        found = re.search(rf",?\s*\b(?:from|at)\s+(?:the\s+)?{name}(?:['’]?s)?(?![a-z0-9]),?", str(text or ""), re.I)
        if found:
            return place, " ".join((text[:found.start()] + " " + text[found.end():]).split())
    return None


def items_of(what: str) -> list[dict]:
    """Pure logic. "the 6 tenders meal with fried okra, hashbrown casserole, and dumplings" as [{name, count}]: a list
    split at its commas and "and"s (never inside "mac and cheese"), a meal's sides at its "with", each one's number."""
    said = _TOGETHER.sub(lambda m: m.group(0).replace(" ", "\x00"), " ".join(str(what or "").split()).strip(" .!,"))
    head, sides, rest = said.partition(" with ")
    if sides and (_PLATE.search(head) or re.search(r",| and |^(?:a )?sides? of |\bfries\b", rest, re.I)):
        said = head + ", " + rest
    out = []
    for part in re.split(r"\s*,\s*(?:and\s+|with\s+)?|\s+and\s+|\s+plus\s+|\s*\+\s*", said):
        part = part.replace("\x00", " ").strip(" .!")
        part = re.sub(r"^(?:(?:the|some|my|sides? of|a side of|an order of|a bowl of|a plate of)\s+)+", "", part, flags=re.I)
        count = _COUNT.match(part)
        many = 1
        if count:
            word = " ".join((count.group("w") or "").lower().split())
            many = int(count.group("n")) if count.group("n") else _COUNTS.get(word, 1)
            part = part[count.end():]
        part = _PLATE.sub("", part).strip()
        if re.search(r"[a-z]{2,}", part, re.I) and many > 0:
            out.append({"name": part[:60], "count": many})
    return out[:MAX_ITEMS]


def meal_for(now: datetime) -> str:
    """Pure logic. The meal a time of day is, when he didn't say: breakfast before 10:30, lunch to 3, a snack to
    4:30, dinner to 10, a snack after."""
    at = now.hour + now.minute / 60
    return ("snack" if at < 4 else "breakfast" if at < 10.5 else "lunch" if at < 15 else "snack" if at < 16.5
            else "dinner" if at < 22 else "snack")


def meal_out(text: str, now: Optional[datetime] = None) -> Optional[dict]:
    """Pure logic. {place, meal, date, items} from "I ordered the 6 tenders meal with fried okra from Cracker Barrel";
    None when it isn't a meal from a restaurant she knows, or when he gives the calories himself
    (core/meals_said.py logs those as said)."""
    from core.meals_said import _NOT_FOOD

    now = now or datetime.now()
    text = str(text or "").strip()
    found = place_in(text)
    if found is None or "?" in text or re.search(r"\d\s*(?:calories|kcal|cals)\b", text, re.I):
        return None
    place, rest = found
    rest = _LOOK_IT_UP.sub("", rest)
    meal = _FOR_MEAL.search(rest)
    rest = _FOR_MEAL.sub("", rest)
    when = _WHEN.search(rest)
    rest = _WHEN.sub("", rest).strip(" ,.!")
    lead = _LEAD.match(rest)
    if lead is None:
        return None
    items = items_of(lead.group("what"))
    if not items or any(_NOT_FOOD.search(i["name"]) or _NOT_EATEN.search(i["name"]) for i in items):
        return None  # "I had a meeting at Panera", "I got a job at Subway"
    said_when = when.group("when").lower() if when else ""
    slot = (_MEALS[meal.group("meal").lower()] if meal else "breakfast" if said_when == "this morning"
            else "dinner" if said_when in ("tonight", "last night", "this evening", "yesterday")
            else "lunch" if said_when == "this afternoon" else meal_for(now))
    day = now.date() - timedelta(days=1 if said_when in ("yesterday", "last night") else 0)
    return {"place": place, "meal": slot, "date": day.isoformat(), "items": items}


# ------------------------------------------------------------------ where the numbers come from


def _times(facts: dict, by: float) -> dict:
    """Pure logic. Each known number times `by`; an unknown one stays unknown."""
    return {n: round(float(facts[n]) * by, 1) if facts.get(n) is not None else None for n in FACTS}


def _servings(count: int) -> tuple[int, str]:
    """Pure logic. (how many servings, said) when only a serving's numbers are known: two or three of something are
    that many servings ("2 biscuits"), but four or more are pieces of one ("6 tenders")."""
    return (count, f"{count} servings") if 1 < count <= 3 else (1, "one serving")


def from_before(entries: list[dict], place: str, item: dict) -> Optional[dict]:
    """Pure logic. His newest entry for the same food at the same place that has calories, scaled to how many he had
    now; None when there's none."""
    want = _words(item["name"])
    for entry in reversed(entries or []):
        if entry.get("kcal") is None or _plain(entry.get("place")) != _plain(place) or entry.get("recipe_id"):
            continue
        if _words(entry.get("item") or entry.get("name")) == want:
            by = item["count"] / float(entry.get("count") or 1)
            return {**_times(entry, by), "from": entry.get("from") or "you logged it before"}
    return None


def from_table(place: str, item: dict, foods: Optional[list] = None) -> Optional[dict]:
    """The built-in USDA table's row for this food at this restaurant, for as many pieces as he had when the table
    gives a piece's weight, else one serving; None when it has no such row. A kid's portion only when he said so."""
    from core import food_table

    chain = _plain(place)
    want = _telling(item["name"])
    rows = [f for f in (food_table.load() if foods is None else foods)
            if _plain(f.name).startswith(chain + " ") and want <= _words(f.name)]
    kids = [f for f in rows if re.search(r"\bkid", f.name, re.I)]
    main = rows if re.search(r"\bkid", item["name"], re.I) else [f for f in rows if f not in kids]
    if not main:
        return None
    food = min(main, key=lambda f: (len(_words(f.name)), f.name))
    serving = next((w for n, w in food.portions.items() if n.split()[0] == "serving"), None)
    piece = next((w for f in [food, *rows] for n, w in f.portions.items() if n.split()[0] == "piece"), None)
    if item["count"] > 1 and piece:
        weight, basis = item["count"] * piece, f"{item['count']} pieces"
    elif serving:
        by, basis = _servings(item["count"])
        weight = by * serving
    elif piece:
        weight, basis = piece, "one piece"
    else:
        return None
    found = food_table.nutrients(food, weight)
    if found.get("kcal") is None:
        return None
    return {**_times(found, 1), "from": f"an estimate from the USDA table, {basis}"}


# A whole plate's numbers, never one thing on it (unless that's what he had)
_WHOLE = re.compile(r"\b(?:platter|combo|entr[eé]e|basket|meal|dinner|tray|catering|family[- ]size|party)\b", re.I)


def _label(number: float, text: str) -> str:
    """Pure logic. The words just before a number in the text, back to the sentence or row before: whose number it is."""
    at = re.search(rf"(?<![\d.]){re.escape(f'{number:g}')}(?!\d|\.\d)", text.replace(",", ""))
    before = text.replace(",", "")[max(0, at.start() - 90):at.start()] if at else ""
    return re.split(r"[;|\n]|\.\s|\d\s*(?:g|mg|cal\w*|kcal)\b", before)[-1]


ASK = (
    "You read nutrition numbers out of web search results. For each numbered food, find the result that gives the "
    "calories of that food at that restaurant. Answer with JSON only: {\"foods\": [{\"food\": its number, \"result\": "
    "the result's number, \"pieces\": how many pieces those numbers are for or null if they're for a serving, \"kcal\": "
    "..., \"protein_g\": ..., \"carbs_g\": ..., \"fat_g\": ...}]}. Copy numbers exactly as the result writes them; null "
    "for one it doesn't give. Never work a number out and never use what you know: leave a food out when no result "
    "gives its calories. Numbers must be for that food itself, not a whole platter or another size. When it's sold "
    "both grilled and fried and the food doesn't say which, give a row for each.")


def _written(number, text: str) -> bool:
    """Pure logic. Whether a number stands in the text as written (1,140 or 1140; 12 or 12.0, never inside 120)."""
    try:
        shown = f"{float(number):g}"
    except (TypeError, ValueError):
        return False
    return re.search(rf"(?<![\d.]){re.escape(shown)}(?:\.0+)?(?!\d|\.\d)", text.replace(",", "")) is not None


def checked(row: dict, item: dict, place: str, results: list[dict]) -> Optional[dict]:
    """Pure logic. What the model read, kept only as far as its result bears it out: the result names the place and the
    food, the calories are written in it (another nutrient that isn't is dropped), and calories from the protein, carbs
    and fat come near the calories given; a whole platter's are never one side's. Scaled to how many he had when the result's numbers are for pieces. None
    when it doesn't hold."""
    try:
        number = int(row.get("result"))
        source = results[number - 1]
    except (TypeError, ValueError, IndexError):
        return None
    if number < 1:
        return None
    text = " ".join(str(source.get(k) or "") for k in ("title", "snippet", "page"))
    if _plain(place).replace(" ", "") not in _plain(text).replace(" ", ""):
        return None
    if not _telling(item["name"]) <= _words(text):
        return None
    kept = {n: float(row[n]) if row.get(n) is not None and _written(row[n], text) else None for n in FACTS}
    if kept["kcal"] is None or not 0 <= kept["kcal"] <= 3000:
        return None
    label = _label(kept["kcal"], text)
    if _WHOLE.search(label) and not _WHOLE.search(item["name"]):
        return None  # the chicken and dumplings platter, never the side of dumplings
    if all(kept[n] is not None for n in FACTS):
        worked = 4 * kept["protein_g"] + 4 * kept["carbs_g"] + 9 * kept["fat_g"]
        if abs(worked - kept["kcal"]) > 0.25 * kept["kcal"] + 30:
            return None  # numbers from two different foods, or misread
    pieces, (by, basis) = row.get("pieces"), _servings(item["count"])
    if pieces is not None and _written(pieces, text) and 0 < float(pieces) <= 50:
        by, basis = item["count"] / float(pieces), f"{item['count']} of them"
    return {**_times(kept, by), "from": f"{source.get('source') or 'the web'}, {basis}"}


def one_of(answers: list[dict]) -> Optional[dict]:
    """Pure logic. The one answer for a food from those that held up: when they say about the same (within a tenth), the
    one that says the most; when they don't (grilled tenders and fried), none, rather than a guess."""
    if not answers:
        return None
    calories = [a["kcal"] for a in answers]
    if max(calories) - min(calories) > 0.1 * max(calories):
        return None
    return max(answers, key=lambda a: sum(a[n] is not None for n in FACTS))


def _around(page: str, item: dict) -> str:
    """Pure logic. The part of a page's text around the food's name, where its numbers are."""
    word = max(sorted(_telling(item["name"])), key=len)
    at = page.lower().find(word[:6])
    start = max(0, at - 150) if at >= 0 else 0
    return page[start:start + PAGE_CHARS]


def _read_page(url: str) -> str:
    """A result's page as text (core/connectors.fetch_link, its limits and checks); "" when it won't open or it turns
    readers away: that's its answer, and nothing works around it."""
    from core.connectors import fetch_link
    from core.event_intake import page_text

    try:
        return page_text(fetch_link(url))
    except Exception as problem:  # noqa: BLE001 - one page that won't open never stops the lookup
        log.info("Meal lookup: a result's page didn't open (%s)", type(problem).__name__)
        return ""


def _asked(messages: list[dict], context, ask: Optional[Callable]) -> list:
    """The model's rows for the question (`ask` in a test); [] when it's away or its answer isn't the JSON asked for."""
    if ask is None:
        llm = getattr(context, "llm", None)
        reply = llm.chat_with_tools(messages, tools=[]) if llm is not None else None
        said = getattr(reply, "content", "") or ""
    else:
        said = ask(messages) or ""
    match = re.search(r"\{.*\}", said, re.S)
    try:
        rows = json.loads(match.group(0)).get("foods") if match else []
    except (ValueError, AttributeError):
        rows = []
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def from_web(context, place: str, items: list[dict], search: Optional[Callable] = None, ask: Optional[Callable] = None,
             read: Optional[Callable] = None) -> tuple[dict, str]:
    """({item's index: facts}, why not) for the items his own search engine's results give numbers for: one search an
    item, a result's page read when its snippet has no protein, one question to the model for all of them, each answer
    `checked`. The second is her sentence when no search could run, "" otherwise."""
    from core.browser_safety import untrusted
    from core.online_lookup import LookupUnavailable
    from core.online_lookup import search as own_search

    found: dict[int, list[dict]] = {}
    for i, item in enumerate(items):
        try:
            got = (search or own_search)(context, f"{place} {item['name']} nutrition calories protein carbs fat".strip())
        except LookupUnavailable as why:
            return {}, str(why)
        results = [dict(r) for r in (got.get("results") or [])[:RESULTS_READ]]
        for r in results:
            if r.get("url") and not re.search(r"\d\s*g?\s*(?:of )?protein|protein\W{0,3}\d", str(r.get("snippet") or ""), re.I):
                r["page"] = _around((read or _read_page)(r["url"]), item)
        if results:
            found[i] = results
    if not found:
        return {}, ""
    asked = []
    for i, results in found.items():
        asked.append(f"FOOD {i + 1}: {items[i]['name']}" + (f" from {place}" if place else ""))
        for n, r in enumerate(results, 1):
            asked.append(f"Result {n}: " + untrusted(f"{r.get('title') or ''}\n{r.get('snippet') or ''} {r.get('page') or ''}",
                                                     r.get("url", ""), limit=1800))
    held: dict[int, list[dict]] = {}
    for row in _asked([{"role": "system", "content": ASK}, {"role": "user", "content": "\n".join(asked)}], context, ask):
        try:
            i = int(row.get("food")) - 1
        except (TypeError, ValueError):
            continue
        facts = checked(row, items[i], place, found[i]) if i in found else None
        if facts is not None:
            held.setdefault(i, []).append(facts)
    return {i: facts for i, answers in held.items() if (facts := one_of(answers)) is not None}, ""


def look_up(context, place: str, items: list[dict], **web) -> dict:
    """Each item with its numbers from the first place that has them (see the module's opening): {items [{name, count,
    kcal, protein_g, carbs_g, fat_g, from}], problem (why nothing was looked up online, or "")}."""
    fit = getattr(context, "fitness", None)
    before = fit.food_entries() if fit is not None else []
    facts = {i: from_before(before, place, item) for i, item in enumerate(items)}
    left = [i for i, f in facts.items() if f is None]
    problem = ""
    if left:
        try:
            found, problem = from_web(context, place, [items[i] for i in left], **web)
        except Exception:  # noqa: BLE001 - the meal is still logged
            log.exception("Meal lookup: the online part failed")
            found, problem = {}, "The online lookup didn't work this time."
        for n, i in enumerate(left):
            facts[i] = found.get(n) or (from_table(place, items[i]) if place else None)
    blank = {**{n: None for n in FACTS}, "from": ""}
    return {"items": [{**item, **(facts[i] or blank)} for i, item in enumerate(items)], "problem": problem}


# ------------------------------------------------------------------ said, and logged


def shown(item: dict) -> str:
    """Pure logic. An item as its entry is named: "6 tenders", "Fried okra"."""
    name = str(item["name"])
    return f"{item['count']:g} {name}" if item["count"] != 1 else name[:1].upper() + name[1:]


def _listed(names: list[str]) -> str:
    """Pure logic. "a", "a and b", "a, b and c"."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def told(meal: dict, found: dict) -> str:
    """Pure logic. What she says once it's logged: each item's calories and protein and where they came from, the
    total (said as partial when something has no numbers), and what to do about the rest."""
    known = [i for i in found["items"] if i.get("kcal") is not None]
    missing = [i["name"] for i in found["items"] if i.get("kcal") is None]
    out = [f"Logged {meal['meal']} from {meal['place']}."]
    for i in known:
        protein = f", {i['protein_g']:g} g protein" if i.get("protein_g") is not None else ""
        out.append(f"{shown(i)}: {round(i['kcal']):,} calories{protein} ({i['from']}).")
    if len(known) > 1:
        protein = [i["protein_g"] for i in known if i.get("protein_g") is not None]
        out.append(f"That's {round(sum(i['kcal'] for i in known)):,} calories"
                   + (f" and {sum(protein):g} g protein" if len(protein) == len(known) else "")
                   + (" for the ones I found." if missing else " in all."))
    if missing:
        out.append(f"I have no numbers for the {_listed(missing)}, so "
                   + ("that isn't counted." if len(missing) == 1 else "those aren't counted."))
        if found.get("problem"):
            out.append(found["problem"])
        out.append("Add them in Kitchen, Meal Log, and I'll know them next time.")
    return " ".join(out)


def log_out(context, text: str, now: Optional[datetime] = None, **web) -> Optional[str]:
    """For "I ordered the 6 tenders meal with fried okra from Cracker Barrel": looked up, logged (fitness.meal, one
    undo) and said back; None when his words aren't a meal from a restaurant."""
    meal = meal_out(text, now)
    if meal is None:
        return None
    if getattr(context, "fitness", None) is None:
        return "Fitness isn't on this MIA."
    from core.assistant_correction_actions import _run

    found = look_up(context, meal["place"], meal["items"], **web)
    done = _run(context, "fitness.meal", {"meal": meal["meal"], "place": meal["place"], "date": meal["date"],
                                          "items": found["items"]})
    if not done.startswith("Logged"):
        return done
    undo = done.partition(" (Say")[2]
    return told(meal, found) + (" (Say" + undo if undo else "")


def for_screen(context, words: str, place: str = "", **web) -> dict:
    """The Meal Log's Log a Meal: what he typed ("6 tenders, fried okra" and where) as items with their numbers, to
    check and log; {place, items, problem}. Nothing is logged here."""
    out = meal_out(words)
    items = out["items"] if out else items_of(re.sub(r"^\s*(?:i\s+)?(?:had|ate|ordered|got)\s+", "", words, flags=re.I))
    place = " ".join(str(place or (out or {}).get("place") or "").split())[:60]
    if not items:
        return {"place": place, "items": [], "problem": "Tell me what you ate, like \"6 tenders, fried okra\"."}
    return {"place": place, **look_up(context, place, items, **web)}
