"""
core.festival_actions
=======================

The festival finder's actions (core/festival_finder.py) on the action contract in core/actions.py: proposed in plain
words, approved, run, undoable (each writes festivals.json, the obligations, the business book, the calendar or his
settings through the atomic write).

- `festival.switch`: the finder on or off (`festival.on`; DEC-0053: switching it on is the asking). On again lets the
  sources that turned the reader away be tried again.
- `festival.interested`: he's interested in a find: its application deadline is watched (14 and 3 days ahead).
- `festival.applied`: he applied. The event's vendor rules become an obligation from the `event_vendor` starter
  (core/obligations.py), unverified ("to verify"), due by the event's first day, with the booth fee when it's listed.
- `festival.accepted`: he was accepted. A calendar entry for each of its days (at most `MAX_DAYS`) and a planned market
  day (core/business_book.MarketDay, status "planned", its place the event's name so its sales are counted as that
  event's by core/sales_insights) are made; `festival.open_day` opens that market day when he sets up.
- `festival.dismiss`: not for him (or, with `declined: yes`, they turned him down).
- `festival.radius`: how far he'll drive, in miles (`festival.radius`, his setting).
- `festival.add`: an event he shares by its link (a Facebook event, an organizer's page), with its name and date when
  the page can't be read (core/festival_finder.add_shared).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core import festival_finder as ff

MAX_DAYS = 7  # calendar entries made for one event at most
MAX_RADIUS = 1000  # miles


def _book(context):
    """The household's festival finds, or ActionError."""
    return _need(context, "festivals")


def _yes(value) -> bool:
    """A yes from a form or a tool: yes, true, on, 1."""
    return str(value or "").strip().lower() in ("yes", "true", "on", "1")


def _festival(context, params):
    """The find the params name (`festival_id`, its id or its name), or ActionError."""
    found = _book(context).find(str(params.get("festival_id") or params.get("festival") or ""))
    if found is None:
        raise ActionError("Which event? I couldn't find that one in your finds.")
    return found


# ------------------------------------------------------------------ on and off


def _switch_describe(context, params) -> str:
    """The approval sentence for `festival.switch`."""
    if _yes(params.get("on")):
        return ("Turn on the festival finder: once a day MIA reads event listings and vendor calls, sending only "
                "event words and your town and state")
    return "Turn off the festival finder (your finds stay)"


def _switch(context, params) -> str:
    """Does `festival.switch`."""
    from core import person_settings

    on = _yes(params.get("on"))
    person_settings.put(context, "festival.on", on)
    book = getattr(context, "festivals", None)
    if on and book is not None and book.refused:
        book.refused = []
        book._save()
    return "The festival finder is on." if on else "The festival finder is off. Your finds are kept."


# ------------------------------------------------------------------ statuses


def _interested_describe(context, params) -> str:
    """The approval sentence for `festival.interested`."""
    f = _festival(context, params)
    watch = f" I'll remind you 14 and 3 days before applications close ({f.deadline})" if f.deadline else \
        " (no application deadline is listed: check its page)"
    return f"Mark {f.name} as interested.{watch}"


def _interested(context, params) -> str:
    """Does `festival.interested`."""
    f = _festival(context, params)
    _book(context).set_status(f.festival_id, "interested")
    return f"{f.name} is on your interested list."


def _obligation_fields(f) -> dict:
    """The obligation for an event's vendor rules: the `event_vendor` starter, titled for the event, due by its first
    day, with its booth fee and where it was found; to verify."""
    from core.obligations import starter_fields

    year = (ff._date(f.start) or date.today()).year
    fields = starter_fields("event_vendor", year)
    fields.pop("title", None)
    if f.start:
        fields["due_date"] = f.start
    if f.fee is not None:
        fields["fee"] = f.fee
    fields["applies_to"] = f.name
    fields["notes"] = (f"Applied {date.today().isoformat()}. {f.apply_link or f.link} (found on {f.source_name})."
                       ).strip()
    return fields


def _applied_describe(context, params) -> str:
    """The approval sentence for `festival.applied`."""
    f = _festival(context, params)
    _need(context, "obligations")
    due = f", due by {f.start}" if f.start else ""
    return (f"Mark {f.name} as applied, and add its vendor rules (application, sales tax number, insurance, permits, "
            f"food rules) to your obligations to verify{due}")


def _applied(context, params) -> str:
    """Does `festival.applied`: the status, and the event_vendor obligation (unverified)."""
    f = _festival(context, params)
    book = _need(context, "obligations")
    made = book.add(f"Vendor rules: {f.name}", **_obligation_fields(f)) if not f.obligation_id or \
        book.get(f.obligation_id) is None else book.get(f.obligation_id)
    _book(context).set_status(f.festival_id, "applied", obligation_id=made.obligation_id)
    return f"Applied to {f.name}. Its vendor rules are in your obligations to check."


def _days(f) -> list[str]:
    """Pure logic. The event's days, first to last, at most MAX_DAYS ([] when its dates aren't known)."""
    start = ff._date(f.start)
    if start is None:
        return []
    end = ff._date(f.end) or start
    return [(start + timedelta(days=n)).isoformat() for n in range(min(MAX_DAYS, max(0, (end - start).days) + 1))]


def market_place(f) -> str:
    """Pure logic. The market day's place for an event: its name without the year, so each year's sales are counted
    as the same event's (core/sales_insights.by_place, core/festival_finder.series)."""
    import re

    name = re.sub(r"\b(?:19|20)\d{2}\b", "", f.name)
    return " ".join(name.split()) or f.name


def _accepted_describe(context, params) -> str:
    """The approval sentence for `festival.accepted`."""
    f = _festival(context, params)
    days = _days(f)
    if not days:
        return f"Mark {f.name} as accepted (its dates aren't listed, so nothing goes on the calendar yet)"
    _need(context, "calendar")
    span = days[0] + (f" to {days[-1]}" if len(days) > 1 else "")
    market = " and plan its market day" if getattr(context, "business", None) is not None else ""
    return f"Mark {f.name} as accepted: put it on the calendar ({span}){market}"


def _accepted(context, params) -> str:
    """Does `festival.accepted`: the status, a calendar entry a day, and the planned market day."""
    from core.business_book import MarketDay

    f = _festival(context, params)
    days = _days(f)
    ids = list(f.calendar_ids)
    if days and not ids:
        calendar = _need(context, "calendar")
        where = ", ".join(x for x in (f.venue, f.town, f.state) if x)
        for n, day in enumerate(days, 1):
            label = f" (day {n} of {len(days)})" if len(days) > 1 else ""
            ids.append(calendar.add_event(f"Vending: {f.name}{label}", day,
                                          notes=f"{where}. {f.link}".strip(" .")).event_id)
    market_id = f.market_id
    business = getattr(context, "business", None)
    if days and business is not None and not (market_id and business.get_market(market_id)):
        day = MarketDay(market_id=uuid.uuid4().hex[:10], place=market_place(f), date=days[0], brought={},
                        status="planned", notes=f"festival:{f.festival_id}",
                        created_at=datetime.now().isoformat(timespec="seconds"))
        business.markets.append(day)
        business._save()
        market_id = day.market_id
    _book(context).set_status(f.festival_id, "accepted", calendar_ids=ids, market_id=market_id)
    return f"Accepted at {f.name}." + (" It's on the calendar and its market day is planned." if days else
                                       " Add its dates when you know them.")


def _open_day_describe(context, params) -> str:
    """The approval sentence for `festival.open_day`."""
    f = _festival(context, params)
    business = _need(context, "business")
    day = business.get_market(f.market_id) if f.market_id else None
    if day is None or day.status != "planned":
        raise ActionError(f"{f.name} has no planned market day to open.")
    if business.open_market() is not None:
        raise ActionError("A market day is already open: close it first.")
    return f"Open the market day at {day.place}"


def _open_day(context, params) -> str:
    """Does `festival.open_day`: the planned market day opened, so the day's sales are its own."""
    f = _festival(context, params)
    _open_day_describe(context, params)
    _need(context, "business").update_market(f.market_id, status="open", date=date.today().isoformat())
    return f"Market day open at {market_place(f)}. Tap what sells."


def _dismiss_describe(context, params) -> str:
    """The approval sentence for `festival.dismiss`."""
    f = _festival(context, params)
    return f"{f.name}: they turned you down" if _yes(params.get("declined")) else f"{f.name}: not for you"


def _dismiss(context, params) -> str:
    """Does `festival.dismiss`: not for him, or declined by them."""
    f = _festival(context, params)
    declined = _yes(params.get("declined"))
    _book(context).set_status(f.festival_id, "declined" if declined else "not_for_me")
    return f"Noted: {f.name} declined you." if declined else f"Set aside {f.name}."


# ------------------------------------------------------------------ settings and sharing


def _radius_value(params) -> float:
    """The radius in miles from the params, or ActionError."""
    try:
        value = float(params.get("miles"))
    except (TypeError, ValueError):
        raise ActionError("How many miles will you drive?") from None
    if not 1 <= value <= MAX_RADIUS:
        raise ActionError(f"Somewhere from 1 to {MAX_RADIUS} miles.")
    return value


def _radius_describe(context, params) -> str:
    """The approval sentence for `festival.radius`."""
    return f"Look for selling events within {_radius_value(params):g} miles of home"


def _radius(context, params) -> str:
    """Does `festival.radius`."""
    from core import person_settings

    value = _radius_value(params)
    person_settings.put(context, "festival.radius", value)
    return f"I'll look within {value:g} miles."


def _add_describe(context, params) -> str:
    """The approval sentence for `festival.add`."""
    _book(context)
    link = ff._web(params.get("link"))
    if not link:
        raise ActionError("Share the event's web link (https://...).")
    name = str(params.get("name") or "").strip()
    return f"Add {name or 'the event at ' + link} to your finds (MIA reads its page if it can)"


def _add(context, params) -> str:
    """Does `festival.add`."""
    try:
        f = ff.add_shared(context, str(params.get("link") or ""), str(params.get("name") or ""),
                          str(params.get("date") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    return f"Added {ff.line_for(f)}."


def _register() -> None:
    """Puts the festival finder's action kinds on the contract (runs once, when this module is imported)."""
    the = {"festival_id": "the event (its id or name)"}
    for kind in (
        ActionType("festival.switch", "Festival Finder", {"on": "yes or no"}, _switch_describe, _switch),
        ActionType("festival.interested", "Interested", the, _interested_describe, _interested),
        ActionType("festival.applied", "Applied", the, _applied_describe, _applied),
        ActionType("festival.accepted", "Accepted", the, _accepted_describe, _accepted),
        ActionType("festival.open_day", "Open Market Day", the, _open_day_describe, _open_day),
        ActionType("festival.dismiss", "Not For Me", {**the, "declined": "yes when they turned you down"},
                   _dismiss_describe, _dismiss),
        ActionType("festival.radius", "Save", {"miles": "how far you'll drive"}, _radius_describe, _radius),
        ActionType("festival.add", "Add Event", {"link": "the event's web link", "name": "its name (optional)",
                                                 "date": "its first day (optional)"}, _add_describe, _add),
    ):
        ACTION_TYPES[kind.kind] = kind


_register()
