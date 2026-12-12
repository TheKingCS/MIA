"""
core.event_debrief
====================

A two-minute debrief after each market day or event (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Him" and
"Booth memory"), kept as lessons she uses next time he's there.

**What's kept** (`debrief.add`): his words, said or typed, beside the day's numbers from his records: the sales tagged
to that market day (core/goods.market_tag), money per booth hour when he says how long the booth was open, what sold
out and what didn't move (from what he brought, core/business_book.MarketDay.brought, against what sold), the weather
when MIA knows it for today (core/weather.card, never fetched for this) or he says it, and a booth layout photo's path.

**Lessons.** `lessons_in(words)` picks out the sentences that read as a lesson ("next time bring more wands", "should
have come earlier", "forgot the tablecloth") as short notes; they're offered, never kept on their own. He keeps the
ones he wants (`lesson.keep`, or types his own), filed under the place. `lessons_for(context, place)` hands them back
before the next time there: `offer(context, now)` says them the day before a market day at that place, and asks for a
debrief once after a market day that closed without one.

**How.** The household's `event_debriefs.json` (core/maker_store.py, undoable): `debriefs` and `lessons`.
`say(context, words)` answers "what did I learn at the fair?".
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, money, number, store_for

log = get_logger(__name__)

ASK_WITHIN_DAYS = 3  # a closed market day this recent without a debrief gets one gentle ask
_LESSON = re.compile(r"\b(next time|should(?:'ve| have)?|shouldn't|forgot|remember|don't|do not|bring (?:more|less)|"
                     r"need(?:ed)? (?:to|more|a)|too (?:many|much|few|early|late|hot|cold)|better|never again|"
                     r"must|lesson)\b", re.I)


class DebriefBook(MakerStore):
    """The household's debriefs (`debriefs`: {id, market_id, place, date, words, numbers, weather, photo,
    suggested}) and kept lessons (`lessons`: {id, place, place_key, text, debrief_id, kept_on})."""

    FILE = "event_debriefs.json"
    ATTR = "event_debriefs"
    LISTS = ("debriefs", "lessons")


def book(context) -> DebriefBook:
    """The household's DebriefBook, kept on the context."""
    return store_for(context, DebriefBook)


def place_key(place: str) -> str:
    """Pure logic. A place's key: lower case, single spaces."""
    return " ".join(str(place or "").lower().split())


def lessons_in(words: str) -> list:
    """Pure logic. The sentences of his words that read as lessons, trimmed to short notes (at most 6)."""
    sentences = [s.strip(" -") for s in re.split(r"(?<=[.!?])\s+|\n+|;\s*", str(words or "")) if s.strip()]
    out = []
    for s in sentences:
        if _LESSON.search(s):
            note = s.rstrip(".!")
            note = note[0].upper() + note[1:] if note else note
            out.append(note if len(note) <= 140 else note[:137].rsplit(" ", 1)[0] + "...")
    return out[:6]


def day_numbers(context, market) -> dict:
    """The market day's numbers: {sales, money, pieces, booth_hours (None), per_hour (None), sold_out, didnt_move}."""
    from core.goods import market_tag

    ledger = getattr(context, "ledger", None)
    tag = market_tag(market.market_id)
    entries = [e for e in (ledger.all_revenue() if ledger is not None else []) if str(e.notes or "") == tag]
    by_job_recipe: dict = {}
    jobs = getattr(context, "jobs", None)
    recipes = getattr(context, "craft_recipes", None)
    for e in entries:
        job = jobs.get_job(e.job_id) if jobs is not None and e.job_id else None
        if job is not None and job.recipe_id:
            by_job_recipe[job.recipe_id] = by_job_recipe.get(job.recipe_id, 0.0) + float(e.quantity_sold or 0)
    sold_out, didnt_move = [], []
    for recipe_id, brought in (market.brought or {}).items():
        recipe = recipes.get_recipe(recipe_id) if recipes is not None else None
        name = recipe.name if recipe is not None else recipe_id
        sold = by_job_recipe.get(recipe_id, 0.0)
        if brought and sold >= float(brought):
            sold_out.append(name)
        elif not sold:
            didnt_move.append(name)
    return {"sales": len(entries), "money": round(sum(float(e.amount or 0) for e in entries), 2),
            "pieces": sum(float(e.quantity_sold or 0) or 1.0 for e in entries), "booth_hours": None, "per_hour": None,
            "sold_out": sold_out, "didnt_move": didnt_move}


def _market(context, market_id: str = ""):
    """The market day named, else the latest one closed (or the open one today); ValueError when there's none."""
    business = getattr(context, "business", None)
    markets = list(getattr(business, "markets", []) or [])
    if market_id:
        found = next((m for m in markets if m.market_id == market_id), None)
        if found is None:
            raise ValueError("That market day isn't there anymore.")
        return found
    today = date.today().isoformat()
    done = sorted((m for m in markets if m.status == "closed" or m.date == today), key=lambda m: m.date)
    if not done:
        raise ValueError("Which market day? There's none closed yet.")
    return done[-1]


def add(context, words: str, market_id: str = "", booth_hours=None, weather: str = "", photo: str = "") -> dict:
    """A debrief kept with the day's numbers; its suggested lessons are on it for him to keep."""
    words = str(words or "").strip()
    if not words:
        raise ValueError("How did it go? Say a few words.")
    market = _market(context, market_id)
    numbers = day_numbers(context, market)
    hours = number(booth_hours, "The booth hours")
    if hours:
        numbers.update(booth_hours=hours, per_hour=round(numbers["money"] / hours, 2))
    if not weather and market.date == date.today().isoformat():
        try:
            from core.weather import card

            weather = card(context).get("text") or ""
        except Exception:  # noqa: BLE001 - no weather is fine
            weather = ""
    return book(context).add("debriefs", {"market_id": market.market_id, "place": market.place, "date": market.date,
                                          "words": words, "numbers": numbers, "weather": str(weather or ""),
                                          "photo": str(photo or "").strip(), "suggested": lessons_in(words)})


def keep_lesson(context, text: str = "", debrief_id: str = "", index=None, place: str = "") -> dict:
    """A lesson kept under its place: one of a debrief's suggestions (by number, from 1), or his own words."""
    store = book(context)
    debrief = store.get("debriefs", debrief_id) if debrief_id else None
    if debrief_id and debrief is None:
        raise ValueError("That debrief isn't there anymore.")
    if not text and debrief is not None and index not in (None, ""):
        n = int(number(index, "The lesson's number"))
        if not 1 <= n <= len(debrief["suggested"]):
            raise ValueError(f"That debrief has {len(debrief['suggested'])} suggested lessons.")
        text = debrief["suggested"][n - 1]
    text = str(text or "").strip()
    where = place or (debrief["place"] if debrief else "")
    if not text or not where:
        raise ValueError("A lesson needs its words and the place it's for.")
    same = next((x for x in store.items("lessons") if x["place_key"] == place_key(where)
                 and x["text"].lower() == text.lower()), None)
    if same is not None:
        return same
    return store.add("lessons", {"place": where, "place_key": place_key(where), "text": text,
                                 "debrief_id": debrief["id"] if debrief else "", "kept_on": date.today().isoformat()})


def lessons_for(context, place: str) -> list:
    """The lessons he kept for a place (its words), oldest first."""
    key = place_key(place)
    return [x["text"] for x in book(context).items("lessons") if key and x["place_key"] == key]


def numbers_text(d: dict) -> str:
    """Pure logic. A debrief's numbers in a sentence."""
    n = d["numbers"]
    text = f"{n['sales']} sales, {money(n['money'])}"
    if n.get("per_hour") is not None:
        text += f" ({money(n['per_hour'])} a booth hour)"
    if n.get("sold_out"):
        text += "; sold out: " + ", ".join(n["sold_out"])
    if n.get("didnt_move"):
        text += "; didn't move: " + ", ".join(n["didnt_move"])
    return text


def say(context, words: str = "") -> str:
    """The lessons for the place his words name, else the latest debrief and its numbers."""
    store = book(context)
    said = place_key(words)
    places = {x["place_key"]: x["place"] for x in store.items("lessons")}
    places.update({place_key(d["place"]): d["place"] for d in store.items("debriefs")})
    named = next((k for k in sorted(places, key=len, reverse=True) if k and k in said), "")
    if named:
        kept = lessons_for(context, named)
        last = [d for d in store.items("debriefs") if place_key(d["place"]) == named]
        parts = [f"At {places[named]}: " + ("; ".join(kept) + "." if kept else "no lessons kept yet.")]
        if last:
            parts.append(f"Last time ({last[-1]['date']}): {numbers_text(last[-1])}.")
        return " ".join(parts)
    debriefs = store.items("debriefs")
    if not debriefs:
        return ("No debriefs yet. After a market day, tell me how it went in a few words and I'll keep it with the "
                "day's numbers, and the lessons for next time.")
    d = debriefs[-1]
    said_lessons = (" Lessons to keep? " + " | ".join(f"{i}. {t}" for i, t in enumerate(d["suggested"], 1))
                    if d["suggested"] else "")
    return f"{d['place']} on {d['date']}: {numbers_text(d)}. You said: \"{d['words'][:200]}\".{said_lessons}"


def offer(context, now: datetime) -> list:
    """The daily check: tomorrow's market day's kept lessons (TIMELY), and one ask for a debrief after a recent
    market day that closed without one (AMBIENT)."""
    from core.communication_gate import AMBIENT, TIMELY, Candidate

    out = []
    try:
        today = now.date()
        store = book(context)
        markets = list(getattr(getattr(context, "business", None), "markets", []) or [])
        tomorrow = (today + timedelta(days=1)).isoformat()
        for m in markets:
            if m.date == tomorrow:
                kept = lessons_for(context, m.place)
                if kept:
                    out.append(Candidate(topic="event_lessons", title=f"From last time at {m.place}",
                                         message="; ".join(kept[:5]) + ".", urgency=TIMELY,
                                         fingerprint=f"lessons-{m.market_id}"))
        debriefed = {d["market_id"] for d in store.items("debriefs")}
        for m in markets:
            when = day(m.date)
            if (m.status == "closed" and when and 0 <= (today - when).days <= ASK_WITHIN_DAYS
                    and m.market_id not in debriefed):
                out.append(Candidate(topic="event_debrief", title=f"How did {m.place or 'the market'} go?",
                                     message="Two minutes while it's fresh: what worked, what didn't, what to change "
                                             "next time. I'll keep it with the day's numbers.",
                                     urgency=AMBIENT, fingerprint=f"debrief-{m.market_id}"))
                break
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Debriefs: couldn't be read")
    return out
