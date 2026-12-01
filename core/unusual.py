"""
core.unusual
==============

Noticing what's unusual (Jarvis brainstorm 2.3; Zac, 2026-11-23: "aware"): a change from his own normal is worth a
word, with what it may mean and what to check first. Each check here is pure logic over his own records, its normal
learned from his history, never a fixed number from somewhere else; the daily check `unusual` offers what it finds
through the communication gate, once per finding.

**Eggs** (`egg_drop`): the hens laying far less than they were. Judged only on days he logged eggs (a day without
an entry isn't a day of zero eggs, and today's count isn't finished): the last three logged days before today, all
within the last five, against the logged days of
the two weeks before (at least five of them). A fall of 40% or more is said, with the causes worth checking in the
order they're most often the answer (the shorter days of fall and winter, a molt, heat, a scare from a predator or a
change, eggs laid somewhere new, short on water, feed or protein, an illness) and, when he logged a bird lost or
added in those weeks, that first.

**Spending** (`spending_over`): a category whose spending this month so far is already half again past its usual
whole month (the average of the last three full months it had spending in, at least two of them), and at least
SPEND_MARGIN over in money; so a month half gone is never compared with a whole one. Said with the amounts.

**Feed** (core/feed_runway.py): a flock down to its last few days of feed, from the last bag and how fast his
flock eats, once for each bag.

**Builds** (core/project_ripple.gone_short): a confirmed build's material that was fully on hand and isn't any more
(used on something else), while it's short; the gate says each shortage once.

**A bill that didn't come** (`missing_bills`): a payee paid in each of the last three months, a week past the latest
day it's come, with nothing this month: missed, or moved to another card? Once a month for each.

**A mission stalled** (`stalled_missions`): one he ticks by hand, untouched three weeks with steps left: its next
step, or to let it go; once a fortnight. One counted from his records moves by itself and is never called stalled.

**His inventions** (core/inventions.findings): a tank low, a system he built gone quiet, a coop door still open at
night.

**The business's money** (core/business_cash.py): a business charge far past its category's usual, money owed
on a delivered order two weeks on, a month's revenue heading well short of usual.

More checks belong here as their records allow: each its own pure function, its own
fingerprint.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DROP = 0.4  # a fall this large from his own normal is worth a word
RECENT_DAYS = 3
RECENT_WITHIN = 5
BASELINE_DAYS = 14
BASELINE_MIN = 5
CAUSES = ("the shorter days of fall and winter (hens slow down under about 14 hours of light)",
          "a molt (feathers dropping, usually late summer or fall)",
          "heat", "a scare: a predator, a new bird, a move or a change in the coop",
          "eggs laid somewhere new (check under bushes and corners)",
          "too little water, feed or protein (layer feed about 16% protein; treats under a tenth of what they eat)",
          "an illness or mites (look for a pale comb, a dirty vent, lethargy)")


def egg_drop(entries: list, flock_id: str, today: date) -> Optional[dict]:
    """Pure logic. {recent, usual, fall, birds_changed} when this flock's laying fell by DROP or more from its own
    normal over the logged days before today (see the module docstring), else None. `entries` are core/flock.py Entry records."""
    days: dict[date, float] = {}
    birds_changed = False
    for e in entries:
        if e.flock_id != flock_id:
            continue
        try:
            day = date.fromisoformat(str(e.date)[:10])
        except ValueError:
            continue
        if e.kind == "eggs":
            days[day] = days.get(day, 0.0) + float(e.count or 0)
        elif e.kind == "birds" and today - timedelta(days=RECENT_WITHIN + BASELINE_DAYS) <= day <= today:
            birds_changed = True
    logged = sorted((d for d in days if d < today), reverse=True)  # today's count is still coming in
    recent = logged[:RECENT_DAYS]
    if len(recent) < RECENT_DAYS or (today - recent[-1]).days >= RECENT_WITHIN:
        return None
    start = recent[-1] - timedelta(days=BASELINE_DAYS)
    base = [d for d in logged[RECENT_DAYS:] if d >= start]
    if len(base) < BASELINE_MIN:
        return None
    usual = sum(days[d] for d in base) / len(base)
    now = sum(days[d] for d in recent) / len(recent)
    if usual <= 0 or now > usual * (1 - DROP):
        return None
    return {"recent": round(now, 1), "usual": round(usual, 1), "fall": round(1 - now / usual, 2),
            "birds_changed": birds_changed}


SPEND_OVER = 1.5
SPEND_MARGIN = 50.0
SPEND_MONTHS = 3


def _month_bounds(day: date, back: int) -> tuple[date, date]:
    """Pure logic. The first and last day of the month `back` months before the one `day` is in."""
    year, month = day.year, day.month - back
    while month < 1:
        year, month = year - 1, month + 12
    start = date(year, month, 1)
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    return start, nxt - timedelta(days=1)


def spending_over(by_month: list, this_month: dict) -> list[dict]:
    """Pure logic. The categories already far past their usual month: each {category, so_far, usual}, the largest
    overrun first. `by_month` holds the last full months' {category: total}, newest first; `this_month` the month so
    far's."""
    out = []
    for category, so_far in this_month.items():
        past = [m[category] for m in by_month[:SPEND_MONTHS] if m.get(category, 0) > 0]
        if len(past) < 2:
            continue
        usual = sum(past) / len(past)
        if so_far >= usual * SPEND_OVER and so_far - usual >= SPEND_MARGIN:
            out.append({"category": category, "so_far": round(so_far, 2), "usual": round(usual, 2)})
    return sorted(out, key=lambda f: f["usual"] - f["so_far"])


BILL_GRACE = 7  # days past a bill's usual day before its not coming is said
BILL_MONTHS = 3  # a payee paid in each of the last this-many months is a monthly bill
BILL_CATEGORIES = ("Utilities", "Mortgage/Rent", "Insurance", "Bank Fees")  # a description alone counts only in these


def _norm(text: str) -> str:
    """Pure logic. A name lowercase with digits and punctuation dropped ("Electric Co-op #4471" is "electric co op")."""
    import re

    return " ".join(re.sub(r"[^a-z ]+", " ", str(text or "").lower()).split())


def _bill_key(e) -> str:
    """Pure logic. What a payment is to: its payee, else its description, normalized (`_norm`), so "Electric Co-op
    #4471" and "electric co-op" are one bill."""
    return _norm(getattr(e, "payee", "") or getattr(e, "description", "") or "")


def missing_bills(expenses: list, today: date) -> list[dict]:
    """Pure logic. Monthly bills that haven't come this month: a payee paid in each of the last `BILL_MONTHS` full
    months, now `BILL_GRACE` days past the latest day of the month it usually came (or the month's last day, for a
    bill late in the month), with nothing this month: each {name, usual_day, last_amount}. The day is the latest it's
    come, so one that drifts later is never called missing early. Without a payee, only an expense in a bill's
    category (`BILL_CATEGORIES`) counts, so the groceries bought every month are never a missing bill."""
    months = [_month_bounds(today, back) for back in range(1, BILL_MONTHS + 1)]
    start, _end = _month_bounds(today, 0)
    seen: dict = {}
    for e in expenses:
        if not getattr(e, "payee", "") and str(getattr(e, "category", "") or "") not in BILL_CATEGORIES:
            continue  # without a payee, only a bill's category counts: never the groceries bought each month
        key = _bill_key(e)
        when = str(getattr(e, "date", "") or "")[:10]
        if not key or len(when) < 10:
            continue
        try:
            day = date.fromisoformat(when)
        except ValueError:
            continue
        seen.setdefault(key, []).append((day, e))
    out = []
    for key, paid in seen.items():
        if any(start <= d <= today for d, _e in paid):
            continue  # it came this month
        last = [[(d, e) for d, e in paid if m0 <= d <= m1] for m0, m1 in months]
        if not all(last):
            continue  # not every month: not a monthly bill
        usual = max(d.day for month in last for d, _e in month)
        import calendar

        month_end = calendar.monthrange(today.year, today.month)[1]
        if today.day < min(usual + BILL_GRACE, month_end):  # one due on the 25th is said on the month's last day
            continue
        newest = max((pair for month in last for pair in month), key=lambda pair: pair[0])[1]
        name = str(getattr(newest, "payee", "") or getattr(newest, "description", "") or key)
        out.append({"name": name, "usual_day": usual, "last_amount": round(float(newest.amount or 0), 2)})
    return sorted(out, key=lambda b: b["name"].lower())


def _missing_bills(context, today: date) -> list[dict]:
    """His household's monthly bills that haven't come this month (`missing_bills`; a business's are its own)."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return []
    return missing_bills([e for e in budget.all_expenses() if not getattr(e, "entity_id", "")], today)


STALL_DAYS = 21  # a mission he ticks by hand, untouched this long, is said once a fortnight


def stalled_missions(missions, today: date) -> list[dict]:
    """Missions that have stalled: active, not recurring, every objective his to tick (a "tally": one counted from his
    records moves by itself, and a quiet date there isn't a stall), some left, and untouched `STALL_DAYS` or more:
    each {mission, days, next}, the longest first."""
    out = []
    for m in missions.all_missions():
        if m.status != "active" or getattr(m, "recurring_kind", None) or not m.objectives:
            continue
        if any(o.metric_type != "tally" for o in m.objectives):
            continue
        try:
            touched = datetime.fromisoformat(str(m.updated_at or m.created_at or "")[:19]).date()
        except ValueError:
            continue
        days = (today - touched).days
        left = [o for i, o in enumerate(m.objectives) if not missions.is_objective_complete(m.mission_id, i)]
        if days >= STALL_DAYS and left:
            out.append({"mission": m, "days": days, "next": left[0].description})
    return sorted(out, key=lambda s: -s["days"])


def _spending(context, today: date) -> list[dict]:
    """His budget's categories already far past their usual month, from his own household expenses (a business's
    are its own)."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return []
    months = []
    for back in range(1, SPEND_MONTHS + 1):
        start, end = _month_bounds(today, back)
        months.append(budget.total_expenses_by_category(start.isoformat(), end.isoformat(), entity_id=""))
    start, _end = _month_bounds(today, 0)
    return spending_over(months, budget.total_expenses_by_category(start.isoformat(), today.isoformat(),
                                                                   entity_id=""))


def _egg_words(name: str, found: dict) -> str:
    """Pure logic. The egg drop in her words, with what to check."""
    first = "You logged birds lost or added lately: that alone can do it. Otherwise, " if found["birds_changed"] else ""
    return (f"{name} have been laying about {found['recent']:g} eggs a day lately, down from their usual "
            f"{found['usual']:g} ({round(found['fall'] * 100)}% fewer). {first}the usual reasons, most likely first: "
            + "; ".join(CAUSES) + ".")


def findings(context, today: date) -> list[dict]:
    """Every unusual thing found in his records today, spending first, then a monthly bill that hasn't come
    (`missing_bills`), a mission stalled (`stalled_missions`), then the business's money
    (core/business_cash.py: a charge out of pattern, a payment late, a month heading short) after his inventions'
    needs (core/inventions.findings), then feed running low
    (core/feed_runway.py),
    a confirmed build's materials gone short (core/project_ripple.gone_short), then each flock's eggs: each {kind, title, text, key (naming the period it's said once in)}; a record that can't be
    read leaves its check out."""
    from core.region import money

    out = []
    try:
        for f in _spending(context, today):
            out.append({"kind": "spending", "title": f"{f['category']}: more than usual",
                        "text": (f"You've spent {money(f['so_far'])} on {f['category']} so far this month; a usual "
                                 f"whole month is about {money(f['usual'])}. Worth a look at what's different."),
                        "key": f"spend-{f['category'].lower()}-{today:%Y-%m}"})  # once a month
    except Exception:  # noqa: BLE001 - the budget that can't be read never stops the rest
        log.exception("Unusual: the budget couldn't be read")
    try:  # a monthly bill that hasn't come (`missing_bills`): once a month for each
        for b in _missing_bills(context, today):
            out.append({"kind": "bill", "title": f"{b['name']}: no bill this month",
                        "text": (f"No {b['name']} payment yet this month; it's usually in by the {_nth(b['usual_day'])} "
                                 f"(last time {money(b['last_amount'])}). Worth checking it wasn't missed, or moved to "
                                 "another card."),
                        "key": f"bill-{_norm(b['name'])}-{today:%Y-%m}"})
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the bills couldn't be read")
    try:  # a mission he ticks by hand, untouched three weeks: its next step, once a fortnight
        missions = getattr(context, "missions", None)
        for s in stalled_missions(missions, today) if missions is not None else []:
            m = s["mission"]
            fortnight = today.toordinal() // 14
            out.append({"kind": "mission", "title": f"{m.name}: stalled",
                        "text": (f"\"{m.name}\" hasn't moved in {s['days'] // 7} weeks. The next step is: "
                                 f"{s['next']}. Do that one thing, or let it go in Missions if it's not for now."),
                        "key": f"mission-stalled-{m.mission_id}-{fortnight}"})
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the missions couldn't be read")
    try:  # his inventions (core/inventions.findings): a tank low, a system gone quiet, a coop door open at night
        from core import inventions

        from core import clock

        out.extend(inventions.findings(context, datetime.combine(today, clock.now(context).time())))
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the inventions couldn't be read")
    try:  # the business's money (core/business_cash.py): odd charges, payments late, a month heading short
        from core import business_cash

        out.extend(business_cash.findings(context, today))
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the business's money couldn't be read")
    try:  # feed running low (core/feed_runway.py): once for each bag bought
        from core import feed_runway

        out.extend(feed_runway.soon(context, today))
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the feed couldn't be worked out")
    try:  # a confirmed build's materials used on something else (core/project_ripple.py)
        from core import project_ripple

        out.extend(project_ripple.gone_short(context, today))
    except Exception:  # noqa: BLE001
        log.exception("Unusual: the builds' materials couldn't be read")
    book = getattr(context, "flock", None)
    for flock in getattr(book, "flocks", []) or []:
        if max(0, flock.hens) == 0:
            continue
        try:
            found = egg_drop(book.entries, flock.flock_id, today)
        except Exception:  # noqa: BLE001 - one flock that can't be read never stops the rest
            log.exception("Unusual: the flock log couldn't be read")
            continue
        if found:
            year, week, _ = today.isocalendar()
            out.append({"kind": "eggs", "title": f"{flock.name}: fewer eggs", "text": _egg_words(flock.name, found),
                        "key": f"eggs-{flock.flock_id}-{year}-W{week:02d}"})  # once a week
    return out


def _nth(n: int) -> str:
    """Pure logic. 1st, 2nd, 3rd, 4th ... 21st, 22nd."""
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def offer(context, now: datetime) -> list:
    """The daily check's messages through the gate: AMBIENT (worth knowing, never urgent), each once in its own
    period (its key names it: an egg drop's week, a spending overrun's month), so what lasts isn't said every day."""
    from core.communication_gate import AMBIENT, Candidate

    return [Candidate(topic="unusual", title=f["title"], message=f["text"], urgency=AMBIENT, source="system",
                      fingerprint=f["key"]) for f in findings(context, now.date())]


def say(context) -> str:
    """For "anything unusual?": what she found, or that nothing in his records looks off."""
    found = findings(context, date.today())
    if not found:
        return "Nothing in your records looks off from your usual right now."
    return " ".join(f["text"] for f in found)
