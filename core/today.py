"""
core.today
============

"Today" (2026-10-01): one list of what needs you today, from every app,
so nobody has to open eight screens to find out. Shown at the top of
Home (gui/home_dashboard.py), on the phone (`/api/today`), and by the
Assistant ("what's on today?"). `week_days` is the Dashboard's Your Week
(DEC-0153): today, then what falls due on each of the next six days, from
the dated sources only (`WEEK_SOURCES`).

What it gathers, for the signed-in person (their household's things and
their own):
- **Overdue** first: bills past due, maintenance overdue, tasks past
  their date.
`is_alarm(item)` tells an alarm from something due (by its detail: tasks share the toolbox with alarms).

- **Today**: calendar events (in time order), alarms, bills and
  maintenance due today, tasks due today, paydays, birthdays (People &
  Pets), pantry items expiring.
- **Waiting on you**: documents in the inbox to file, email drafts not
  sent yet.

A project's own steps are never here (Zac, 2026-11-09): the greenhouse
setup and a Trade Master job are missions, in Missions and on their own
app's page, so Today stays what's due in the day.
- **Soon** (the next 3 days): bills, maintenance, birthdays.

Maintenance on something that belongs to someone else in the household
(core/ownership.py) is theirs, so it's left off your list.

Facts only, assembled in code; the Assistant only phrases them. Every
source is optional, so a store this MIA doesn't have is just left out.
`overdue_said` is "what's overdue?": everything overdue on the list, and an overdue filing from Compliance;
`due_today_said` is "what's due today?": today's things, then what's overdue; `due_tomorrow_said` is "what's due
tomorrow?": tomorrow's things with their times, and how much is already overdue (sweep 269).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

OVERDUE, TODAY, WAITING, SOON = "overdue", "today", "waiting", "soon"
_ORDER = {OVERDUE: 0, TODAY: 1, WAITING: 2, SOON: 3}
SOON_DAYS = 3


def is_alarm(item) -> bool:
    """Pure logic. Whether a list item (a TodayItem or its dict) is an alarm: never something due, so the week said by
    voice, the evening wrap and the morning briefing leave it out. By its detail, never its app: tasks share the
    toolbox with alarms (the thirteenth review: filtering on the app had dropped every task)."""
    detail = item.get("detail") if isinstance(item, dict) else getattr(item, "detail", "")
    return detail == "alarm"


@dataclass
class TodayItem:
    """One thing on today's list: when it is (overdue, today, waiting, soon), what, a detail, a time for timed things,
    the app to act on it in and its record, an icon, and the action a surface can propose for it.
    """
    when: str  # overdue | today | waiting | soon
    title: str
    detail: str = ""
    time: str = ""  # "HH:MM" for timed things today
    module_id: str = ""  # where to go to act on it
    record_id: Optional[str] = None
    icon: str = "•"
    # What a surface can propose for it (core/actions.py), e.g.
    # {"kind": "bill.pay", "label": "Mark paid", "params": {"bill_id": ...}}.
    action: Optional[dict] = None

    def as_dict(self) -> dict:
        """The item as a plain dict for /api/today."""
        return dict(self.__dict__)


def _act(kind: str, **params) -> dict:
    """The action a surface can propose for an item (core/actions.suggested)."""
    from core.actions import suggested

    return suggested(kind, **params)


def _days(n: int) -> str:
    """"tomorrow" or "in N days"."""
    return "tomorrow" if n == 1 else f"in {n} days"


def _late(n: int) -> str:
    """"1 day late" or "N days late"."""
    return "1 day late" if n == 1 else f"{n} days late"


def _safe(source: str, gather) -> list[TodayItem]:
    """One source's items; a source that fails is logged and left out, never hiding the rest of the day."""
    try:
        return list(gather())
    except Exception:  # one broken source never hides the rest of the day
        log.exception("Today: couldn't read %s.", source)
        return []


# ------------------------------------------------------------------ sources


def _calendar(context, today: date):
    """Today's calendar: today's events not checked off yet, with their time and the first line of
    their notes.
    """
    from core.daily_occasions import calendar_events_today

    calendar = getattr(context, "calendar", None)
    if calendar is None:
        return
    for event in calendar_events_today(calendar.all_events(), today.isoformat()):
        if today.isoformat() in getattr(event, "done_on", ()):
            continue  # checked off on Home (core/day_line.py)
        yield TodayItem(TODAY, event.title, event.notes.splitlines()[0] if event.notes else "", event.time or "",
                        "calendar", event.event_id, "\U0001F4C5",
                        _act("event.done", event_id=event.event_id, date=today.isoformat()))


def _alarms(context, today: date):
    """Today's alarms: every enabled alarm that rings today."""
    alarms = getattr(context, "alarms", None)
    if alarms is None:
        return
    for alarm in alarms.all_alarms():
        if alarm.enabled and (not alarm.days or today.weekday() in alarm.days):
            yield TodayItem(TODAY, alarm.label or "Alarm", "alarm", alarm.time, "toolbox", None, "⏰")


def _bills(context, today: date):
    """Today's bills: overdue bills, bills due today and in the next 3 days (each offering Mark paid), and
    paydays today (offering Mark received).
    """
    from core.budget_manager import days_until_bill_due, days_until_income_due
    from core.region import money

    budget = getattr(context, "budget", None)
    if budget is None:
        return
    for bill in budget.all_bills():
        left = days_until_bill_due(bill, today)
        if left is None:
            continue
        amount = money(bill.amount)
        if left < 0:
            yield TodayItem(OVERDUE, f"Pay {bill.name}", f"{amount}, {_late(-left)}", "", "budget", bill.bill_id, "\U0001F4B8",
                            _act("bill.pay", bill_id=bill.bill_id))
        elif left == 0:
            yield TodayItem(TODAY, f"Pay {bill.name}", f"{amount}, due today", "", "budget", bill.bill_id, "\U0001F4B8",
                            _act("bill.pay", bill_id=bill.bill_id))
        elif left <= SOON_DAYS:
            yield TodayItem(SOON, f"{bill.name} is due {_days(left)}", amount, "", "budget", bill.bill_id, "\U0001F4B8",
                            _act("bill.pay", bill_id=bill.bill_id))
    for source in budget.all_income_sources():
        if days_until_income_due(source, today) == 0:
            yield TodayItem(TODAY, f"Payday: {source.name}", money(source.expected_amount), "", "budget",
                            source.source_id, "\U0001F4B0", _act("income.receive", source_id=source.source_id))


def _maintenance(context, today: date):
    """Today's upkeep: overdue tasks, tasks due today and soon (each offering Done); something that belongs to
    someone else in the household is left off.
    """
    from core.maintenance_manager import days_until_due, task_urgency

    maintenance = getattr(context, "maintenance", None)
    if maintenance is None:
        return
    from core.ownership import is_for_me

    assets = {a.asset_id: a for a in maintenance.all_assets()}
    names = {a.asset_id: a.name for a in assets.values()}
    for task in maintenance.all_tasks():
        asset = assets.get(task.asset_id)
        if asset is not None and not is_for_me(context, asset.owner_profile_id):
            continue  # someone else's truck (core/ownership.py)
        readings = [] if task.trigger_type == "calendar" else (maintenance.readings_for_task(task.task_id) or [])
        urgency = task_urgency(task, readings, today)
        title = f"{task.title}: {names.get(task.asset_id, 'maintenance')}"
        if urgency == "overdue":
            left = days_until_due(task, today) if task.trigger_type == "calendar" else None
            yield TodayItem(OVERDUE, title, _late(-left) if left is not None and left < 0 else "due now",
                            "", "maintenance", task.task_id, "\U0001F527", _act("maintenance.done", task_id=task.task_id))
        elif urgency == "due_soon":
            left = days_until_due(task, today) if task.trigger_type == "calendar" else None
            if left == 0:
                yield TodayItem(TODAY, title, "due today", "", "maintenance", task.task_id, "\U0001F527",
                                _act("maintenance.done", task_id=task.task_id))
            else:
                yield TodayItem(SOON, title, f"due {_days(left)}" if left else "due soon", "", "maintenance",
                                task.task_id, "\U0001F527", _act("maintenance.done", task_id=task.task_id))


def _tasks(context, today: date):
    """Today's tasks: tasks past their date and due today (each offering Done)."""
    tasks = getattr(context, "tasks", None)
    if tasks is None:
        return
    for task in tasks.all_tasks():
        if task.done or not task.due_date:
            continue
        try:
            due = date.fromisoformat(task.due_date[:10])
        except ValueError:
            continue
        if due < today:
            yield TodayItem(OVERDUE, task.title, _late((today - due).days), "", "toolbox", task.task_id, "✅",
                            _act("task.done", task_id=task.task_id))
        elif due == today:
            yield TodayItem(TODAY, task.title, "due today", "", "toolbox", task.task_id, "✅",
                            _act("task.done", task_id=task.task_id))


def _birthdays(context, today: date):
    """Today's birthdays: birthdays today and in the next 3 days."""
    relationships = getattr(context, "relationships", None)
    if relationships is None:
        return
    for person in relationships.all_people():
        if not person.birthday:
            continue
        try:
            born = date.fromisoformat(person.birthday)
        except ValueError:
            continue
        for ahead in range(SOON_DAYS + 1):
            day = today + timedelta(days=ahead)
            if (born.month, born.day) == (day.month, day.day):
                if ahead == 0:
                    yield TodayItem(TODAY, f"{person.name}'s birthday", "today", "", "relationships", person.person_id,
                                    "\U0001F382")
                else:
                    yield TodayItem(SOON, f"{person.name}'s birthday", _days(ahead), "", "relationships",
                                    person.person_id, "\U0001F382")
                break


def _pantry(context, today: date):
    """Today's pantry: what expires today or tomorrow, in one "Use up soon" line."""
    from core.kitchen_manager import days_until_expiration

    kitchen = getattr(context, "kitchen", None)
    if kitchen is None:
        return
    expiring = []
    for item in kitchen.all_pantry_items():
        left = days_until_expiration(item, today)
        if left is not None and left <= 1:
            expiring.append(item)
    if expiring:
        names = ", ".join(i.name for i in expiring[:4]) + (" and more" if len(expiring) > 4 else "")
        yield TodayItem(TODAY, "Use up soon", names, "", "kitchen", None, "\U0001F96C")


def _waiting(context, today: date):
    """Today's waiting on you: documents in the inbox to file and email drafts not sent yet."""
    inbox = getattr(context, "inbox", None)
    pending = inbox.pending() if inbox is not None else []
    if pending:
        yield TodayItem(WAITING, f"{len(pending)} document{'s' if len(pending) != 1 else ''} to file",
                        "in your inbox", "", "inbox", None, "\U0001F4E5")
    drafts = getattr(context, "email_drafts", None)
    waiting = drafts.open_drafts() if drafts is not None else []
    if waiting:
        yield TodayItem(WAITING, f"{len(waiting)} email draft{'s' if len(waiting) != 1 else ''} not sent",
                        waiting[0].subject or "", "", "", waiting[0].draft_id, "✉")


def _health(context, today: date):
    """Today's health (DEC-0129): a visit or a refill coming due within three days, or past due. The person's own list:
    the shared alarms only ever say "Medication time"."""
    store = getattr(context, "health", None)
    if store is None:
        return
    for d in store.due(today):
        when = OVERDUE if d["days"] < 0 else TODAY if d["days"] == 0 else SOON
        detail = _late(-d["days"]) if d["days"] < 0 else "today" if d["days"] == 0 else _days(d["days"])
        yield TodayItem(when, d["title"], detail, "", "health", d["id"], "\U0001FA7A" if d["what"] == "visit" else "\U0001F48A")


def _wallet(context, today: date):
    """Today's wallet: a card to renew (expired, or within the wallet's renewal window). Its name only, never a
    number."""
    wallet = getattr(context, "id_wallet", None)
    if wallet is None:
        return
    for d in wallet.due(today):
        if d["days"] < 0:
            yield TodayItem(OVERDUE, d["title"], _late(-d["days"]), "", "id_wallet", d["id"], "\U0001FAAA")
        elif d["days"] <= SOON_DAYS:
            yield TodayItem(TODAY if d["days"] == 0 else SOON, d["title"], "today" if d["days"] == 0 else _days(d["days"]),
                            "", "id_wallet", d["id"], "\U0001FAAA")
        else:
            yield TodayItem(WAITING, d["title"], _days(d["days"]) + ": time to renew", "", "id_wallet", d["id"], "\U0001FAAA")


_SOURCES = (("calendar", _calendar), ("alarms", _alarms), ("bills", _bills), ("maintenance", _maintenance),
            ("tasks", _tasks), ("birthdays", _birthdays), ("pantry", _pantry), ("waiting", _waiting),
            ("health", _health), ("wallet", _wallet))
# Not here on purpose (Zac, 2026-11-09): the greenhouse setup and a Trade Master job are missions (Missions, and the
# Greenhouse page's What's Next), not today's items: Today is what's due in the day.


def today_items(context, today: Optional[date] = None) -> list[TodayItem]:
    """The signed-in person's day from every source: overdue first, then today (timed things in time order first),
    what's waiting, then soon. A child's list leaves out bills, upkeep and the inbox.
    """
    today = today or date.today()
    items: list[TodayItem] = []
    from core.child_accounts import is_child

    child = getattr(context, "config", None) is not None and is_child(context)
    for name, gather in _SOURCES:
        if child and name in ("bills", "maintenance", "waiting"):
            continue  # grown-up things (core/child_accounts.py)
        items += _safe(name, lambda g=gather: g(context, today))
    # Overdue, then today (timed things in time order first), waiting, soon.
    return sorted(items, key=lambda i: (_ORDER[i.when], i.time == "" if i.when == TODAY else 0, i.time))


# Your Week (DEC-0153): the sources with dated things. Alarms ring every day, the pantry and the inbox aren't dated, and
# the wallet's renewals are months out: those stay on Today only.
WEEK_SOURCES = ("calendar", "bills", "maintenance", "tasks", "birthdays", "health")


def week_days(context, today: Optional[date] = None, days: int = 7) -> list[dict]:
    """The Dashboard's Your Week (DEC-0153, Zac 2026-11-11: "what is due this week"): today (everything overdue,
    today's and waiting, as on Today), then each of the next days with what falls due on it, from the same sources as
    Today (WEEK_SOURCES), each item once (over more than a week, once on each day it falls due).
    [{date, items: [TodayItem as dict]}], a day with nothing left in."""
    today = today or date.today()
    out = [{"date": today.isoformat(), "items": [i.as_dict() for i in today_items(context, today) if i.when != SOON]}]
    seen = {(i["module_id"], i["record_id"], i["title"]) for i in out[0]["items"]}
    sources = [(n, g) for n, g in _SOURCES if n in WEEK_SOURCES]
    for n in range(1, days):
        day = today + timedelta(days=n)
        found = []
        for name, gather in sources:
            found += [i for i in _safe(name, lambda g=gather: g(context, day)) if i.when == TODAY]
        found.sort(key=lambda i: (i.time == "", i.time))
        items = []
        for i in found:
            # over a month a weekly reminder or a bill comes round again: each of its days is its own (the Fable review)
            mark = (i.module_id, i.record_id, i.title) + ((day.isoformat(),) if days > 7 else ())
            if mark not in seen:
                seen.add(mark)
                items.append(i.as_dict())
        out.append({"date": day.isoformat(), "items": items})
    return [d for d in out if d["items"] or d["date"] == today.isoformat()]


def due_today_said(context, today: Optional[date] = None) -> str:
    """For "what's due today?" (the automation conversation check, 2026-11-26: a daily report of it couldn't be kept,
    no code answered it): today's things (timed ones first, as the list orders them), then what's overdue; else that
    nothing is."""
    items = today_items(context, today)
    due = [i for i in items if i.when == TODAY and not is_alarm(i)]
    late = [i for i in items if i.when == OVERDUE]
    parts = []
    if due:
        parts.append("Due today: " + "; ".join(f"{i.title} at {i.time}" if i.time else i.title for i in due[:8]) + ".")
    if late:
        parts.append("Overdue: " + "; ".join(f"{i.title} ({i.detail})" if i.detail else i.title for i in late[:6]) + ".")
    return " ".join(parts) if parts else "Nothing's due today, and nothing's overdue."


def due_tomorrow_said(context, today: Optional[date] = None) -> str:
    """For "what's due tomorrow?" and "what do I have to do tomorrow?" (sweep 269: both went to the model): what falls
    due tomorrow from the same sources as Your Week (WEEK_SOURCES), timed things first with their time, and how much is
    already overdue so it isn't forgotten; else that nothing is."""
    from core.calendar_move import clock_said, day_said

    today = today or date.today()
    day = today + timedelta(days=1)
    found = []
    for name, gather in _SOURCES:
        if name in WEEK_SOURCES:
            found += [i for i in _safe(name, lambda g=gather: g(context, day)) if i.when == TODAY]
    found.sort(key=lambda i: (i.time == "", i.time))
    seen, due = set(), []
    for i in found:
        if (i.module_id, i.record_id, i.title) not in seen:
            seen.add((i.module_id, i.record_id, i.title))
            due.append(i)
    when = day_said(day, today)
    said = (f"Due {when}: " + "; ".join(f"{i.title} at {clock_said(i.time)}" if i.time else i.title
                                       for i in due[:8]) + ".") if due else f"Nothing's due {when}."
    late = [i for i in today_items(context, today) if i.when == OVERDUE]
    if late:
        said += f" {len(late)} thing{'s are' if len(late) != 1 else ' is'} overdue already: " + "; ".join(
            i.title for i in late[:3]) + ("..." if len(late) > 3 else ".")
    return said


def overdue_said(context, today: Optional[date] = None) -> str:
    """For "what's overdue?" (the live sweep, 2026-11-26: it went to the tax deadlines): everything overdue on his
    list (bills, upkeep, tasks, from `today_items`), the most overdue first as the list orders it, and an overdue
    filing from Compliance when that's kept (said as days late, like the rest); else that nothing is, with what's due today."""
    items = today_items(context, today)
    late = [i for i in items if i.when == OVERDUE]
    parts = []
    if late:
        parts.append(f"Overdue ({len(late)}): " + "; ".join(f"{i.title} ({i.detail})" if i.detail else i.title
                                                            for i in late[:8])
                     + (f"; and {len(late) - 8} more" if len(late) > 8 else "") + ".")
    try:
        from core.web_compliance import compliance_page

        page = compliance_page(context, today) if today else compliance_page(context)
        filings = page.get("groups", {}).get("overdue", []) if page.get("available") else []
        if filings:
            parts.append("Filings overdue: " + "; ".join(
                f"{c['title']} ({_late(abs(int(c['days'])))})" if isinstance(c.get("days"), (int, float))
                else f"{c['title']} (due {c['due']})" for c in filings[:4]) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Couldn't read the overdue filings")
    if parts:
        return " ".join(parts)
    due = [i for i in items if i.when == TODAY]
    return "Nothing's overdue." + (f" Due today: {'; '.join(i.title for i in due[:5])}." if due else "")


def describe(items: list[TodayItem], limit: int = 8) -> str:
    """Pure logic. What MIA says for "what's on today?": overdue, today's (a time said as "7 AM", sweep 269), what's
    waiting."""
    if not items:
        return "Nothing needs you today. Enjoy it."
    parts = []
    overdue = [i for i in items if i.when == OVERDUE]
    if overdue:
        parts.append("Overdue: " + "; ".join(f"{i.title} ({i.detail})" for i in overdue[:limit]) + ".")
    today = [i for i in items if i.when == TODAY]
    if today:
        from core.calendar_move import clock_said  # "7 AM Wake Up", not "07:00 Wake Up" (sweep 269)

        parts.append("Today: " + "; ".join((f"{clock_said(i.time)} " if i.time else "") + i.title + (f" ({i.detail})" if i.detail and i.when == TODAY and not i.time else "")
                                           for i in today[:limit]) + ".")
    waiting = [i for i in items if i.when == WAITING]
    if waiting:
        parts.append("Waiting on you: " + "; ".join(i.title for i in waiting) + ".")
    soon = [i for i in items if i.when == SOON]
    if soon:
        parts.append("Coming up: " + "; ".join(f"{i.title} ({i.detail})" for i in soon[:limit]) + ".")
    return " ".join(parts)
