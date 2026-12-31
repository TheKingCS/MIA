"""
core.flock
============

Chickens (DEC-0037): a flock log that turns eggs into money you can see.

- **Flocks**: a name, the breed, how many hens (and roosters), when they
  came. Birds added or lost change the count and are kept as a log.
- **Eggs**: how many were collected, day by day. Loose eggs on hand are
  what was collected minus what went into cartons, into the bakery or
  onto the table.
- **Feed**: what was bought (pounds and cost). With the eggs, the feed
  cost per dozen over the last 30 days.
- **Where the eggs go**: **Carton** puts dozens into goods on hand (a
  recipe for the eggs, with their date and sell-by; core/goods_actions.py
  add_to_stock) at the feed cost per dozen; **For baking** puts eggs into
  Materials at the feed cost per egg, so the banana bread's cost is real;
  **Eaten at home** just takes them off the count.
- **What feeding them costs** (`say_feed_cost`): each flock's feed over the last 90 days as a month's cost, a hen's
  share and a dozen eggs' feed against his store price, for "how much does it cost to feed my chickens?".
- **His hens asked plainly** (`hens_said`): "how many hens do I have?" each flock's count, "how old are my
  chickens?" when each came (never an age it doesn't know).

The numbers are worked out from the log (pure functions below), never
kept twice. A household store, written through atomic_write_text so
every change can be undone; eggs collected are a life event.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_FILE = "flock.json"

USES = ("carton", "baking", "home")  # where loose eggs go



# Asked about a flock MIA has no record of: what isn't there first, then how to start one (the C06-T03 and C01-T04
# live runs, 2026-12-30, D-027: "No flock in MIA yet" read as an offer, not as "I don't have that")
NO_FLOCK = ("I don't have a flock in your records yet, so I can't tell. Tell me how many hens you have "
            "(\"I have 6 hens\") and I'll start one.")

def _now() -> str:
    """Now, as an ISO timestamp to the second."""
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class Flock:
    """A flock of chickens: breed, hens and roosters, when they came, the good its egg cartons go into, notes."""
    flock_id: str
    name: str
    breed: str = ""
    hens: int = 0
    roosters: int = 0
    started: str = ""  # when they came, YYYY-MM-DD
    egg_recipe_id: str = ""  # the good its cartons go into (a Workshop recipe)
    notes: str = ""
    created_at: str = ""


@dataclass
class Entry:
    """One line of the log. kind: eggs (count), feed (pounds, cost), birds
    (count: + added, − lost; note why), use (count of eggs; use: carton,
    baking or home)."""
    entry_id: str
    flock_id: str
    kind: str
    date: str
    count: float = 0.0
    pounds: float = 0.0
    cost: float = 0.0
    use: str = ""
    note: str = ""


def _day(text: str) -> Optional[date]:
    """A date from text (its first ten characters), or None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def figures(flock: Flock, entries: list[Entry], today: date) -> dict:
    """Pure logic. A flock's numbers from its log: eggs today, this week
    (the last 7 days), the lay rate (eggs a hen a day over those days),
    loose eggs on hand, feed cost per dozen (last 30 days), and where the
    eggs went."""
    mine = [e for e in entries if e.flock_id == flock.flock_id]
    week = today - timedelta(days=6)
    month = today - timedelta(days=29)

    def total(kind: str, since: Optional[date] = None, use: str = "") -> float:
        return sum(e.count for e in mine if e.kind == kind and (not use or e.use == use)
                   and (since is None or (_day(e.date) or today) >= since))

    collected = total("eggs")
    used = {u: total("use", use=u) for u in USES}
    week_eggs = total("eggs", week)
    days = min(7, max(1, (today - (_day(flock.started) or week)).days + 1)) if flock.started else 7
    hens = max(0, int(flock.hens))
    month_eggs = total("eggs", month)
    feed_cost = sum(e.cost for e in mine if e.kind == "feed" and (_day(e.date) or today) >= month)
    per_dozen = round(feed_cost / (month_eggs / 12), 2) if month_eggs and feed_cost else 0.0
    return {
        "today": total("eggs", today), "week": week_eggs, "month": month_eggs, "collected": collected,
        "lay_rate": round(week_eggs / (hens * days), 2) if hens else None,
        "loose": round(max(0.0, collected - sum(used.values()) * 1.0), 2),
        "feed_cost_month": round(feed_cost, 2), "feed_per_dozen": per_dozen,
        "feed_per_egg": round(per_dozen / 12, 4) if per_dozen else 0.0,
        "used": used,
    }


def week_series(flock_id: str, entries: list[Entry], today: date, days: int = 14) -> list[dict]:
    """Pure logic. Eggs per day for the last `days` days, oldest first."""
    counts: dict[str, float] = {}
    for e in entries:
        if e.flock_id == flock_id and e.kind == "eggs":
            counts[e.date[:10]] = counts.get(e.date[:10], 0.0) + e.count
    return [{"date": d, "eggs": counts.get(d, 0.0)}
            for d in ((today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1))]


class FlockBook:
    """The household's chickens (flock.json, written through atomic_write_text so undo can restore it): the flocks
    and their log (eggs collected, feed bought, birds added or lost, eggs used). Every figure is worked out from the
    log.
    """
    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (data/ by default) and loads it."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._file = self.data_dir / _FILE
        self._load()

    def _load(self) -> None:
        """Reads the flocks and the log, keeping only fields each knows; an unreadable file is logged, reported and starts
        empty.
        . Sealed at rest: read through open_text (WP-04)."""
        self.flocks: list[Flock] = []
        self.entries: list[Entry] = []
        if not self._file.exists():
            return
        try:
            raw = json.loads(open_text(self._file))
            pick = lambda cls, d: cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})  # noqa: E731
            self.flocks = [pick(Flock, d) for d in raw.get("flocks", [])]
            self.entries = [pick(Entry, d) for d in raw.get("entries", [])]
        except (ValueError, OSError, TypeError, AttributeError):
            log.exception("flock.json unreadable — starting empty.")
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again (after undo restored it)."""
        self._load()

    def _save(self) -> None:
        """Writes everything atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._file, json.dumps({"flocks": [asdict(f) for f in self.flocks],
                                                  "entries": [asdict(e) for e in self.entries]}, indent=2))

    # ---------------------------------------------------------------- flocks

    def get_flock(self, flock_id: str) -> Optional[Flock]:
        """The flock with this id, or None."""
        return next((f for f in self.flocks if f.flock_id == flock_id), None)

    def add_flock(self, name: str, **fields) -> Flock:
        """Adds a flock (a name is required)."""
        if not str(name or "").strip():
            raise ValueError("A flock needs a name.")
        f = Flock(flock_id=uuid.uuid4().hex[:10], name=name.strip(), created_at=_now())
        self._apply(f, fields)
        self.flocks.append(f)
        self._save()
        return f

    def update_flock(self, flock_id: str, **fields) -> Flock:
        """Changes a flock's fields (ValueError when it's gone)."""
        f = self.get_flock(flock_id)
        if f is None:
            raise ValueError("That flock isn't there anymore.")
        self._apply(f, fields)
        self._save()
        return f

    def delete_flock(self, flock_id: str) -> None:
        """Deletes a flock and its log."""
        self.flocks = [f for f in self.flocks if f.flock_id != flock_id]
        self.entries = [e for e in self.entries if e.flock_id != flock_id]
        self._save()

    @staticmethod
    def _apply(f: Flock, fields: dict) -> None:
        """Sets a flock's fields; hens and roosters are whole and never negative."""
        for name, value in fields.items():
            if name in ("flock_id", "created_at") or not hasattr(f, name):
                raise ValueError(f"A flock has no '{name}'.")
            if name in ("hens", "roosters"):
                value = max(0, int(float(value or 0)))
            setattr(f, name, value if value is not None else "")

    # ---------------------------------------------------------------- the log

    def log(self, flock_id: str, kind: str, on: str = "", **fields) -> Entry:
        """Adds a line to a flock's log (eggs, feed, birds or use; today unless a day is given). Birds change the hen count;
        eggs are recorded in the history, and said as activity.logged so an egg achievement crossed unlocks at once.
        """
        if self.get_flock(flock_id) is None:
            raise ValueError("That flock isn't there anymore.")
        if kind not in ("eggs", "feed", "birds", "use"):
            raise ValueError("Unknown kind.")
        if kind == "use" and fields.get("use") not in USES:
            raise ValueError("Eggs go into a carton, the bakery or the kitchen.")
        entry = Entry(entry_id=uuid.uuid4().hex[:10], flock_id=flock_id, kind=kind,
                      date=(on or date.today().isoformat())[:10],
                      **{k: v for k, v in fields.items() if k in ("count", "pounds", "cost", "use", "note")})
        self.entries.append(entry)
        if kind == "birds":
            f = self.get_flock(flock_id)
            f.hens = max(0, f.hens + int(entry.count))
        self._save()
        if kind == "eggs":
            from core import life_events

            life_events.record(self, "eggs_collected", f"Collected {entry.count:g} eggs",
                               [f"flock:{flock_id}"], {"eggs": entry.count})
            events = getattr(self.context, "events", None)
            if events is not None:  # the egg achievements (core/life_milestones.py) count it at once
                events.publish("activity.logged", source="flock", category="eggs")
        return entry

    def delete_entry(self, entry_id: str) -> None:
        """Takes back a log line (birds put the hen count back)."""
        entry = next((e for e in self.entries if e.entry_id == entry_id), None)
        if entry is None:
            raise ValueError("That entry isn't there anymore.")
        if entry.kind == "birds":
            f = self.get_flock(entry.flock_id)
            if f is not None:
                f.hens = max(0, f.hens - int(entry.count))
        self.entries = [e for e in self.entries if e.entry_id != entry_id]
        self._save()

    def entries_for(self, flock_id: str) -> list[Entry]:
        """One flock's log, by date (lines on the same day as logged)."""
        return sorted((e for e in self.entries if e.flock_id == flock_id), key=lambda e: e.date)  # stable: as logged


def say_feed_cost(context, today: Optional[date] = None) -> str:
    """For "how much does it cost to feed my chickens?": each flock's feed over the last 90 days (a bag or two in a
    month is lumpy) as a month's cost and a hen's share, and the feed in a dozen eggs over the same days, against his
    store price for eggs when he's said it (core/production.prices); with no feed logged, how to log it."""
    from core.region import money

    today = today or date.today()
    book = getattr(context, "flock", None)
    flocks = list(getattr(book, "flocks", []) or [])
    if not flocks:
        return "No flock in your records yet: add your hens on the Flock page and log the feed you buy, with its price."
    since = today - timedelta(days=89)
    store = None
    try:
        from core import production

        store = production.prices(context).get("eggs")
    except Exception:  # noqa: BLE001 - the comparison is one part
        pass
    lines = []
    for f in flocks:
        mine = [e for e in book.entries_for(f.flock_id) if (_day(e.date) or today) >= since]
        feed = [e for e in mine if e.kind == "feed" and e.cost]
        if not feed:
            continue
        first = min((_day(e.date) or today) for e in feed)
        span = max(30, (today - first).days + 1)  # a bag bought yesterday is a month's, never a day's
        cost = sum(e.cost for e in feed)
        a_month = cost * 30 / span
        eggs = sum(e.count for e in mine if e.kind == "eggs")
        line = f"{f.name}: about {money(a_month)} of feed a month"
        if f.hens:
            line += f", {money(a_month / f.hens)} a hen"
        if eggs >= 24 and span >= 30:
            dozen = cost / (eggs / 12)
            line += f"; {money(dozen)} of feed in a dozen eggs"
            if store:
                line += f" against {money(float(store))} at the store"
        lines.append(line)
    if not lines:
        return ("No feed with a price in the last 90 days: log a bag when you buy it (\"bought a 50 lb bag of layer "
                "feed for $22\") and I'll say what they cost to feed and what a dozen costs you.")
    tail = "" if store else (" Tell me what eggs cost at the store (\"eggs are $4.50 a dozen at the store\") and "
                             "I'll set yours against them.")
    return ". ".join(lines) + "." + tail



HENS_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:(?P<count>how many (?:hens|chickens|layers|birds|roosters) (?:do|have) (?:i|we) "
                      r"(?:have|got)(?: now| left| right now)?)|(?P<age>how old (?:are|is) (?:my|our|the) (?:hens|chickens|"
                      r"layers|flock|birds|girls)))\s*[?.!]*\s*$", re.I)


def _ago(then: date, today: date) -> str:
    """How long ago in plain words: days under two months, then months, then years and months."""
    days = (today - then).days
    if days < 60:
        return f"{days} day{'s' if days != 1 else ''}"
    months = (today.year - then.year) * 12 + today.month - then.month - (today.day < then.day)
    if months < 24:
        return f"{months} months"
    return f"{months // 12} years" + (f" and {months % 12} month{'s' if months % 12 != 1 else ''}" if months % 12 else "")


def hens_said(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "how many hens do I have?" and "how old are my chickens?" (sweep 165, 2026-12-07: both went to the model):
    each flock's hens and roosters from his Chickens page, or when it came to him and how long ago. A flock's
    `started` is when it came, not when it hatched, so its age is never claimed; with no flock, that there's none in his
    records first, then how to start one (`NO_FLOCK`: "I have 6 hens", sweep 262; D-027). None when the words ask
    neither."""
    asked = HENS_ASK.match(text or "")
    if not asked:
        return None
    today = today or date.today()
    book = getattr(context, "flock", None)
    flocks = list(getattr(book, "flocks", None) or [])
    if not flocks:
        return NO_FLOCK
    if asked.group("count"):
        rows = [f"{f.name}: {f.hens} hen{'s' if f.hens != 1 else ''}" + (
            f" and {f.roosters} rooster{'s' if f.roosters != 1 else ''}" if f.roosters else "") +
            (f" ({f.breed})" if f.breed else "") for f in flocks]
        hens = sum(max(0, int(f.hens)) for f in flocks)
        lead = f"{hens} hen{'s' if hens != 1 else ''}" if len(flocks) > 1 else ""
        return (f"{lead} in all. " if lead else "") + "; ".join(rows) + "."
    rows = []
    for f in flocks:
        came = _day(f.started)
        rows.append(f"{f.name}: came to you {came:%B} {came.day}, {came.year}, {_ago(came, today)} ago" if came
                    else f"{f.name}: no date they came is recorded")
    return ("; ".join(rows) + ". That's when they came, not when they hatched; add their hatch age to the flock's "
            "notes and I'll count from it.")
