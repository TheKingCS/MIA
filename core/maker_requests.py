"""
core.maker_requests
=====================

The customer requests log (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Making"): "someone asked for a dragon
staff" is demand. Each thing asked for is one record with every ask (when, who if he said, where it came from); the
same thing asked again adds an ask, so the counts add up. At `WORTH_MAKING` asks it's worth making, said once through
the gate.

**What it does.** `add(context, thing, ...)` logs an ask he said or typed (action `request.add`); `add_from(context,
items)` takes asks from elsewhere (the engagement inbox, later: comments and messages that ask for a piece), skipping
any already logged. A request links to his recipe when one's name matches (core/craft_recipes.py), so "worth making"
can say he already knows how. `request.made` closes it when he's made it; `request.dismiss` when it's not for him.

**How.** The household's `maker_requests.json` (core/maker_store.py, undoable). The same thing is found by its key
(`key_of`: lower case, no articles, a trailing plural s dropped). `thing_in(words)` reads "asked for a dragon staff"
from his words. `say(context, words)` answers "what have people asked for?"; `offer(context, now)` is the daily check.
Nothing is guessed: counts are only the asks logged.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, store_for

log = get_logger(__name__)

WORTH_MAKING = 3  # asks before it's worth making (the plan's rule of thumb)
OPEN, MADE, DISMISSED = "open", "made", "dismissed"
_ARTICLES = {"a", "an", "the", "some", "any", "another", "more"}
_ASKED = re.compile(r"\b(?:(?:asked|asking|asks|requested|looking)\s+(?:me\s+)?(?:for|about)|(?:wanted|wants)"
                    r"(?:\s+(?:me\s+)?(?:for|about))?|requests?\s+for)\s+(.+)", re.I)


class RequestBook(MakerStore):
    """The household's customer requests (`maker_requests.json`): `requests`, each {id, thing, key, status, recipe_id,
    asks [{date, who, source, note}]}."""

    FILE = "maker_requests.json"
    ATTR = "maker_requests"
    LISTS = ("requests",)


def book(context) -> RequestBook:
    """The household's RequestBook, kept on the context."""
    return store_for(context, RequestBook)


def key_of(thing: str) -> str:
    """Pure logic. What makes two asks the same thing: lower case, no articles or punctuation, a plural s dropped from
    the last word ("Dragon Staffs" and "a dragon staff" match)."""
    words = [w for w in re.sub(r"[^a-z0-9 ]+", " ", str(thing or "").lower()).split() if w not in _ARTICLES]
    if words and len(words[-1]) > 3 and words[-1].endswith("s") and not words[-1].endswith("ss"):
        words[-1] = words[-1][:-1]
    return " ".join(words)


def thing_in(words: str) -> str:
    """Pure logic. The thing asked for in his words ("someone asked for a dragon staff" → "dragon staff", a "too" or
    "as well" at the end left off), else the words themselves trimmed."""
    text = str(words or "").strip()
    found = _ASKED.search(text)
    if found:
        text = found.group(1)
    text = re.split(r"[.,;!?]| at the | today| yesterday| last ", text, maxsplit=1)[0]
    words = text.split()
    while words and words[0].lower() in _ARTICLES:
        words = words[1:]
    while words and words[-1].lower() in ("too", "also", "again", "please"):  # "...spoon too" (H-0105)
        words = words[:-1]
    if len(words) > 2 and " ".join(words[-2:]).lower() == "as well":
        words = words[:-2]
    return " ".join(words)


def recipe_for(context, key: str) -> str:
    """The id of his recipe whose name matches the thing (same key, or one holds the other), else ""."""
    recipes = getattr(context, "craft_recipes", None)
    if recipes is None or not key:
        return ""
    for recipe in recipes.all_recipes():
        rk = key_of(recipe.name)
        if rk and (rk == key or rk in key or key in rk):
            return recipe.recipe_id
    return ""


def add(context, thing: str, who: str = "", source: str = "said", on: str = "", note: str = "") -> dict:
    """An ask logged: onto the open request for the same thing, else a new one (linked to a matching recipe)."""
    thing = thing_in(thing) if _ASKED.search(str(thing or "")) else str(thing or "").strip()
    key = key_of(thing)
    if not key:
        raise ValueError("What did they ask for?")
    ask = {"date": (day(on) or date.today()).isoformat(), "who": str(who or "").strip(), "source": source or "said",
           "note": str(note or "").strip()}
    store = book(context)
    found = next((r for r in store.items("requests") if r["key"] == key and r["status"] == OPEN), None)
    if found is None:
        return store.add("requests", {"thing": thing, "key": key, "status": OPEN, "recipe_id": recipe_for(context, key),
                                      "asks": [ask]})
    return store.update("requests", found["id"], asks=found["asks"] + [ask],
                        recipe_id=found.get("recipe_id") or recipe_for(context, key))


def add_from_engagement(context) -> int:
    """Custom requests customers wrote in comments, reviews and emails (core/engagement.py) put in the log, each thing
    asked for once per person a day; how many were added."""
    from core import engagement

    names = engagement._names(context)
    items = []
    for item in engagement.store_for(context).all():
        if engagement.CUSTOM not in item.get("topics", []):
            continue
        for words in engagement.asked_for(item.get("text", "") + " " + item.get("subject", ""), names):
            items.append({"thing": words, "who": item.get("author", ""), "date": str(item.get("when", ""))[:10],
                          "source": engagement.SOURCE_NAMES.get(item["source"], item["source"]),
                          "note": str(item.get("text", ""))[:200]})
    return add_from(context, items)


def add_from(context, items: list) -> int:
    """Asks from elsewhere (engagement: comments and messages asking for a piece), each {thing, who, source, date,
    note}; one already logged (same thing, who, source and day) is skipped. How many were added."""
    added = 0
    for item in items or []:
        key = key_of(item.get("thing", ""))
        if not key:
            continue
        when = (day(item.get("date")) or date.today()).isoformat()
        who, source = str(item.get("who") or "").strip(), item.get("source") or "engagement"
        seen = any(r["key"] == key and any(a["date"] == when and a["who"] == who and a["source"] == source
                                           for a in r["asks"]) for r in book(context).items("requests"))
        if seen:
            continue
        add(context, item["thing"], who=who, source=source, on=when, note=item.get("note", ""))
        added += 1
    return added


def request_named(context, request_id: str = "", thing: str = "") -> dict:
    """An open request by id, else by the thing's key; ValueError when it isn't there."""
    store = book(context)
    found = store.get("requests", request_id) if request_id else next(
        (r for r in store.items("requests") if r["key"] == key_of(thing) and r["status"] == OPEN), None)
    if found is None:
        raise ValueError("That request isn't on the list.")
    return found


def close(context, request_id: str = "", thing: str = "", made: bool = True) -> dict:
    """A request closed: made, or dismissed."""
    found = request_named(context, request_id, thing)
    return book(context).update("requests", found["id"], status=MADE if made else DISMISSED,
                                closed_on=date.today().isoformat())


def ranked(context) -> list:
    """The open requests, the most asked first."""
    return sorted((r for r in book(context).items("requests") if r["status"] == OPEN),
                  key=lambda r: (-len(r["asks"]), r["thing"]))


def worth_making(context) -> list:
    """The open requests asked for `WORTH_MAKING` times or more."""
    return [r for r in ranked(context) if len(r["asks"]) >= WORTH_MAKING]


def _line(context, r: dict) -> str:
    """One request in words: the thing, its asks, and the recipe when he has one."""
    n = len(r["asks"])
    text = f"{r['thing']} ({n} ask{'s' if n != 1 else ''})"
    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(r["recipe_id"]) if recipes is not None and r.get("recipe_id") else None
    return text + (f", you have the recipe ({recipe.name})" if recipe else "")


def say(context, words: str = "") -> str:
    """What people have asked for, the most asked first, and which are worth making; with none, how asks get in
    (comments, reviews and emails by themselves, in person by his words)."""
    found = ranked(context)
    if not found:
        return ("No requests logged. When someone asks for a piece in a comment, a review or an email, I log it; "
                "when they ask you in person, say \"someone asked for a dragon staff\". Three asks and it's worth "
                "making.")
    worth = [r for r in found if len(r["asks"]) >= WORTH_MAKING]
    parts = ["Asked for: " + "; ".join(_line(context, r) for r in found[:8]) + "."]
    if worth:
        parts.append("Worth making (" + f"{WORTH_MAKING}+ asks): " + ", ".join(r["thing"] for r in worth) + ".")
    return " ".join(parts)


def offer(context, now: datetime) -> list:
    """The daily check: a request that reached `WORTH_MAKING` asks (one message per request and count)."""
    from core.communication_gate import AMBIENT, Candidate

    try:
        worth = worth_making(context)
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Requests: the log couldn't be read")
        return []
    return [Candidate(topic="maker_request_worth", title=f"Worth making: {r['thing']}",
                      message=f"People have asked for {_line(context, r)}. That's demand: worth making one?",
                      urgency=AMBIENT, fingerprint=f"request-{r['id']}-{len(r['asks'])}") for r in worth[:3]]
