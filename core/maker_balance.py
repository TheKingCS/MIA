"""
core.maker_balance
====================

The burnout guard (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Him": "his hours against what he wants, so it
stays a joy"): his business hours a week against a weekly target he sets, and a gentle word when he's over it two
weeks running.

**His hours a week** (`week_hours`), only from what's recorded:
- builds finished that week: their labor hours (core/job_manager.Job.labor_hours, by `finished_at`);
- market days that week: the booth hours from his debrief (core/event_debrief.py) or, for its place, his booth hours
  setting (core/channel_profit.py); a market day with neither is counted as unknown and said so, never guessed;
- what he logs himself (`balance.log`: hours, a day, what for): packing, posting, the books, anything else.

**The target** (`balance.target`): his own hours a week. Without one, nothing is judged.

**How.** The household's `maker_balance.json` (core/maker_store.py, undoable): `logs` and the target in its settings.
`offer(context, now)` is the daily check: when the last two full weeks (Monday to Sunday) were both over the target,
one gentle message through the gate, at most once a week (AMBIENT, topic `maker_balance`). `say(context, words)`
answers "how many hours did I put in this week?".
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, number, store_for

log = get_logger(__name__)


class BalanceBook(MakerStore):
    """His hours (`maker_balance.json`): `logs` {id, date, hours, what} and `settings.weekly_target`."""

    FILE = "maker_balance.json"
    ATTR = "maker_balance"
    LISTS = ("logs",)


def book(context) -> BalanceBook:
    """The household's BalanceBook, kept on the context."""
    return store_for(context, BalanceBook)


def monday_of(when: date) -> date:
    """Pure logic. The Monday starting the week a day is in."""
    return when - timedelta(days=when.weekday())


def set_target(context, hours) -> dict:
    """His weekly target in hours (blank or 0 clears it)."""
    value = number(hours, "The hours a week")
    return book(context).set_settings(weekly_target=value if value else None)


def log_hours(context, hours, on: str = "", what: str = "") -> dict:
    """Business hours he logs himself (today when no day)."""
    value = number(hours, "The hours")
    if not value:
        raise ValueError("How many hours?")
    if value > 24:
        raise ValueError("That's more than a day.")
    return book(context).add("logs", {"date": (day(on) or date.today()).isoformat(), "hours": value,
                                      "what": str(what or "").strip()})


def week_hours(context, monday: date) -> dict:
    """{builds, markets, logged, total, unknown_markets} hours in the week starting `monday`."""
    sunday = monday + timedelta(days=6)

    def inside(text) -> bool:
        """Whether a stamp falls in the week."""
        when = day(text)
        return bool(when and monday <= when <= sunday)

    jobs = getattr(context, "jobs", None)
    builds = sum(float(j.labor_hours or 0) for j in (jobs.all_jobs() if jobs is not None else []) if inside(j.finished_at))
    markets, unknown = 0.0, 0
    business = getattr(context, "business", None)
    week_markets = [m for m in getattr(business, "markets", []) or [] if inside(m.date)]
    if week_markets:
        from core.channel_profit import place_key, settings_book
        from core.event_debrief import book as debriefs

        told = {d["market_id"]: (d.get("numbers") or {}).get("booth_hours") for d in debriefs(context).items("debriefs")}
        per_place = settings_book(context).settings.get("booth_hours") or {}
        for m in week_markets:
            hours = told.get(m.market_id) or per_place.get(place_key(m.place))
            if hours:
                markets += float(hours)
            else:
                unknown += 1
    logged = sum(float(x["hours"]) for x in book(context).items("logs") if inside(x["date"]))
    return {"builds": round(builds, 2), "markets": round(markets, 2), "logged": round(logged, 2),
            "total": round(builds + markets + logged, 2), "unknown_markets": unknown}


def over_two_weeks(context, today: date) -> Optional[tuple]:
    """(last week's hours, the week before's, the target) when both full weeks before this one were over his target,
    else None."""
    target = book(context).settings.get("weekly_target")
    if not target:
        return None
    this = monday_of(today)
    last, before = week_hours(context, this - timedelta(days=7)), week_hours(context, this - timedelta(days=14))
    if last["total"] > target and before["total"] > target:
        return last["total"], before["total"], float(target)
    return None


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """This week's business hours so far and last week's, against his target."""
    today = today or date.today()
    this = monday_of(today)
    now, last = week_hours(context, this), week_hours(context, this - timedelta(days=7))
    target = book(context).settings.get("weekly_target")

    def text(w: dict) -> str:
        """A week's hours in words."""
        parts = [f"{w['total']:g} hours"]
        bits = [f"{w[k]:g} {label}" for k, label in (("builds", "building"), ("markets", "at markets"),
                                                     ("logged", "logged")) if w[k]]
        if bits:
            parts.append("(" + ", ".join(bits) + ")")
        if w["unknown_markets"]:
            parts.append(f"plus {w['unknown_markets']} market day{'s' if w['unknown_markets'] != 1 else ''} without "
                         "hours")
        return " ".join(parts)

    said = f"This week so far: {text(now)}. Last week: {text(last)}."
    if target:
        said += f" Your target is {float(target):g} a week."
    else:
        said += " Set a weekly target (\"I want to keep the business to 25 hours a week\") and I'll keep an eye on it."
    return said


def offer(context, now: datetime) -> list:
    """The daily check: two full weeks over his target, gently, at most once a week."""
    from core.communication_gate import AMBIENT, Candidate

    try:
        found = over_two_weeks(context, now.date())
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Balance: hours couldn't be read")
        return []
    if found is None:
        return []
    last, before, target = found
    week = now.date().isocalendar()
    return [Candidate(topic="maker_balance", title="Two big weeks",
                      message=f"The business took {before:g} and then {last:g} hours, over the {target:g} you wanted. "
                              "Worth a lighter week? It should stay a joy.",
                      urgency=AMBIENT, fingerprint=f"balance-{week[0]}-{week[1]}")]
