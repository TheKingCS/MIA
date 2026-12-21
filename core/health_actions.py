"""
core.health_actions
=====================

Every change to Health (core/health_manager.py) as an action, so the page,
the phone, the glasses and voice agree and undo takes each one back, and
the Health page's data (`health_page`) with its forms.

Kinds: `sleep.log`, `sleep.delete`; `water.log`, `steps.log` (DEC-0302); `visit.add`, `visit.edit`,
`visit.delete`; `med.add`, `med.edit` (also stop and restart), `med.take`,
`med.delete`; `record.add`, `record.delete`. Health is the person's own:
none of these are open to a child account, and none of it goes into a
prompt beyond the turn that asked.
"""

from __future__ import annotations

import re

from datetime import date
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.health_manager import RECORD_KINDS, VISIT_KINDS


def _store(context):
    """The person's health store; ActionError without one."""
    return _need(context, "health")


def _call(fn, *args, **kwargs):
    """Runs a store change, turning its ValueError or KeyError into the ActionError a person reads.
    Python's own words for a date or time that didn't read are said plainly instead."""
    try:
        return fn(*args, **kwargs)
    except (ValueError, KeyError) as problem:
        said = str(problem).strip("'\"")
        if re.search(r"isoformat|time data|invalid literal|does not match format|could not convert", said, re.I):
            said = "A date or a time didn't read: say it like 2026-12-01, or 8:00 or 8 pm."  # never Python's words
        raise ActionError(said) from None


def _num(value, kind=float) -> Optional[float]:
    """A number from a form or a tool ("" and None are None)."""
    if value in (None, ""):
        return None
    try:
        return kind(float(value))
    except (TypeError, ValueError):
        raise ActionError(f"{value} isn't a number.") from None


def _row(rows: list, item_id: str, what: str) -> dict:
    """The row with this id; ActionError when it's gone."""
    found = next((r for r in rows if r["id"] == str(item_id or "")), None)
    if found is None:
        raise ActionError(f"That {what} isn't there anymore.")
    return found


def _fields(params: dict, names: tuple) -> dict:
    """The params a change gives, by name (leaving out ones not sent)."""
    return {k: params[k] for k in names if k in params and params[k] is not None}


# ---------------------------------------------------------------- sleep
def _sleep_log(context, params) -> str:
    """Does sleep.log; no hours said asks, never 0 hours logged (the Fable audit). The night is said in words: "last
    night (Sunday, Dec 20)", or "the night of Friday, Dec 18" (sweep 269: it had been "the night of 2026-12-20")."""
    hours = _num(params.get("hours"))
    if not hours or hours <= 0:
        raise ActionError("How many hours did you sleep?")
    entry = _call(_store(context).log_sleep, hours, _num(params.get("rested"), int),
                  params.get("night") or None, str(params.get("note") or ""))
    rested = f", rested {entry['rested']} of 5" if entry["rested"] else ""
    return f"Logged {entry['hours']:g} hours for {_night_said(entry['night'])}{rested}."


def _night_said(night) -> str:
    """A slept night in words, from its YYYY-MM-DD (sweep 269): "last night (Sunday, Dec 20)" for yesterday's,
    otherwise "the night of Friday, Dec 18"; a night that isn't a real date is said as given."""
    from datetime import date

    from core.calendar_move import day_said

    try:
        day = date.fromisoformat(str(night)[:10])
    except ValueError:
        return f"the night of {night}"
    said = day_said(day)  # "yesterday (Sunday, Dec 20)", "today (...)" or "Friday, Dec 18"
    if said.startswith("yesterday ("):
        return "last night" + said[len("yesterday"):]
    return "the night of " + (said.split("(", 1)[1].rstrip(")") if "(" in said else said)


# a drink said in his words, as fluid ounces (DEC-0302)
OZ_PER = {"glass": 8, "glasses": 8, "cup": 8, "cups": 8, "oz": 1, "ounce": 1, "ounces": 1, "bottle": 16.9,
          "bottles": 16.9, "liter": 33.8, "liters": 33.8, "litre": 33.8, "litres": 33.8, "l": 33.8, "ml": 0.0338,
          "quart": 32, "quarts": 32, "pint": 16, "pints": 16, "gallon": 128, "gallons": 128}


def _water_log(context, params) -> str:
    """Does water.log: an amount in a unit (glasses, cups, bottles, ounces, liters...) added to the day's water, said back
    as the day's ounces and about how many glasses ("about 8", never "8.0": sweep 244)."""
    amount = _num(params.get("amount"))
    unit = str(params.get("unit") or "glass").strip().lower()
    if not amount or amount <= 0 or unit not in OZ_PER:
        raise ActionError("How much water, in glasses, cups, bottles, ounces or liters?")
    _call(_store(context).log_water, amount * OZ_PER[unit], params.get("day") or None)
    total = _store(context).water_on(params.get("day") or None)
    return f"Logged. {total:g} oz of water today (about {round(total / 8, 1):g} glasses)." if not params.get("day") else \
        f"Logged. {total:g} oz of water on {params['day']}."


def _steps_log(context, params) -> str:
    """Does steps.log: the day's steps (a day said again is replaced)."""
    steps = _num(params.get("steps"))
    if not steps or steps <= 0:
        raise ActionError("How many steps?")
    entry = _call(_store(context).log_steps, steps, params.get("day") or None)
    return f"Logged {entry['steps']:,} steps for {'today' if not params.get('day') else entry['day']}."


def _sleep_delete(context, params) -> str:
    """Does sleep.delete."""
    entry = _call(_store(context).remove, "sleep", str(params.get("sleep_id") or ""))
    return f"Took out the night of {entry['night']}."


# ---------------------------------------------------------------- visits
VISIT_FIELDS = ("kind", "when", "who", "what_for", "notes", "next_due")


def _visit_add(context, params) -> str:
    """Does visit.add."""
    v = _call(_store(context).add_visit, str(params.get("kind") or "Doctor"), str(params.get("when") or ""),
              str(params.get("who") or ""), str(params.get("what_for") or ""), str(params.get("notes") or ""),
              str(params.get("next_due") or ""))
    nxt = f" Next one due {v['next_due']}." if v["next_due"] else ""
    return f"Saved the {v['kind'].lower()} visit on {v['when']}.{nxt}"


def _visit_edit(context, params) -> str:
    """Does visit.edit."""
    v = _call(_store(context).update_visit, str(params.get("visit_id") or ""), **_fields(params, VISIT_FIELDS))
    return f"Updated the {v['kind'].lower()} visit on {v['when']}."


def _visit_delete(context, params) -> str:
    """Does visit.delete."""
    v = _call(_store(context).remove, "visits", str(params.get("visit_id") or ""))
    return f"Took out the {v['kind'].lower()} visit on {v['when']}."


# ---------------------------------------------------------------- medications
def _med_add(context, params) -> str:
    """Does med.add; its times read the common ways ("8am", "20:00", "8 in the evening"), and one that doesn't
    asks (the Fable re-audit); the reminder times are said back as a clock says them ("8 AM", sweep 301)."""
    times = params.get("times") or ""
    if times:
        from core.tool_args import a_time

        said = [t.strip() for t in (times if isinstance(times, list) else re.split(r"\s*(?:,|\band\b)\s*", str(times)))
                if str(t).strip()]
        tidy = [a_time(t) for t in said]
        if any(t is None for t in tidy):
            raise ActionError("Which times? Say them like 8:00 and 20:00, or 8 am and 8 pm.")
        times = tidy
    m = _call(_store(context).add_med, str(params.get("name") or ""), str(params.get("dose") or ""),
              times, str(params.get("kind") or "Medication"), _num(params.get("refills"), int),
              str(params.get("refill_on") or ""), str(params.get("notes") or ""))
    from core.calendar_move import clock_said  # "8 AM", not "08:00" (sweep 301)

    times = (" Reminders at " + ", ".join(clock_said(t) for t in m["times"]) + ".") if m["times"] else ""
    return f"Added {m['name']}{' (' + m['dose'] + ')' if m['dose'] else ''}.{times}"


def _med_edit(context, params) -> str:
    """Does med.edit (and stopping or restarting one: active "no" / "yes")."""
    fields = _fields(params, ("name", "dose", "times", "refill_on", "notes"))
    if params.get("refills") not in (None, ""):
        fields["refills"] = _num(params.get("refills"), int)
    if params.get("active") not in (None, ""):
        fields["active"] = str(params["active"]).lower() in ("yes", "true", "1", "on")
    m = _call(_store(context).update_med, str(params.get("med_id") or ""), **fields)
    if "active" in fields:
        return f"{'Restarted' if m['active'] else 'Stopped'} {m['name']}" + ("." if m["active"] else "; its reminders are off.")
    return f"Updated {m['name']}."


def _med_take(context, params) -> str:
    """Does med.take."""
    store = _store(context)
    med = _row(store.meds, params.get("med_id"), "medication")
    _call(store.take, med["id"])
    n = store.taken_today(med["id"])
    return f"Logged {med['name']}: {n} today."


def _med_delete(context, params) -> str:
    """Does med.delete."""
    m = _call(_store(context).remove_med, str(params.get("med_id") or ""))
    return f"Removed {m['name']} and its reminders."


# ---------------------------------------------------------------- records
def _record_add(context, params) -> str:
    """Does record.add."""
    r = _call(_store(context).add_record, str(params.get("kind") or "Other"), str(params.get("name") or ""),
              str(params.get("when") or ""), str(params.get("value") or ""), str(params.get("notes") or ""))
    return f"Saved {r['kind'].lower()}: {r['name']}."


def _record_delete(context, params) -> str:
    """Does record.delete."""
    r = _call(_store(context).remove, "records", str(params.get("record_id") or ""))
    return f"Took out {r['name']}."


def _named(section: str, key: str, what: str):
    """An approval sentence maker for a change to one existing row: "<verb> <its name>"."""
    def describe(verb: str):
        """The describe function for this verb."""
        def inner(context, params) -> str:
            """The approval sentence (ActionError when the row is gone)."""
            row = _row(getattr(_store(context), section), params.get(key), what)
            return f"{verb} {row.get('name') or row.get('night') or (row.get('kind', '') + ' visit on ' + row.get('when', ''))}"
        return inner
    return describe


_sleep_d, _visit_d, _med_d, _rec_d = (_named("sleep", "sleep_id", "night"), _named("visits", "visit_id", "visit"),
                                      _named("meds", "med_id", "medication"), _named("records", "record_id", "record"))

HEALTH_ACTIONS = {a.kind: a for a in (
    ActionType("sleep.log", "Log Sleep", {"hours": "hours slept", "rested": "1 to 5", "night": "the date", "note": "a note"},
               lambda c, p: f"Log {p.get('hours')} hours of sleep", _sleep_log),
    ActionType("sleep.delete", "Delete", {"sleep_id": "the night"}, _sleep_d("Take out the night of"), _sleep_delete),
    ActionType("water.log", "Log Water", {"amount": "how much", "unit": "glasses, cups, bottles, oz, liters", "day": "the date"},
               lambda c, p: f"Log {p.get('amount')} {p.get('unit') or 'glass'} of water", _water_log),
    ActionType("steps.log", "Log Steps", {"steps": "the day's steps", "day": "the date"},
               lambda c, p: f"Log {p.get('steps')} steps", _steps_log),
    ActionType("visit.add", "Add Visit", {"kind": "doctor, dentist...", "when": "the date", "who": "who",
                                          "what_for": "what for", "notes": "notes", "next_due": "next due"},
               lambda c, p: f"Save a {str(p.get('kind') or 'doctor').lower()} visit on {p.get('when')}", _visit_add),
    ActionType("visit.edit", "Save", {"visit_id": "the visit", **{f: f for f in VISIT_FIELDS}},
               _visit_d("Update the"), _visit_edit),
    ActionType("visit.delete", "Delete", {"visit_id": "the visit"}, _visit_d("Take out the"), _visit_delete),
    ActionType("med.add", "Add", {"name": "the name", "dose": "the dose", "times": "times to take it",
                                  "kind": "Medication or Supplement", "refills": "refills left",
                                  "refill_on": "next refill", "notes": "notes"},
               lambda c, p: f"Add {p.get('name')}" + (f", reminders at {p.get('times')}" if p.get("times") else ""),
               _med_add),
    ActionType("med.edit", "Save", {"med_id": "the medication", "name": "", "dose": "", "times": "", "refills": "",
                                    "refill_on": "", "notes": "", "active": "yes or no"}, _med_d("Update"), _med_edit),
    ActionType("med.take", "Taken", {"med_id": "the medication"}, _med_d("Log a dose of"), _med_take),
    ActionType("med.delete", "Delete", {"med_id": "the medication"}, _med_d("Remove"), _med_delete),
    ActionType("record.add", "Add Record", {"kind": "result, vaccination...", "name": "what", "when": "the date",
                                            "value": "the value", "notes": "notes"},
               lambda c, p: f"Save {str(p.get('kind') or 'a record').lower()}: {p.get('name')}", _record_add),
    ActionType("record.delete", "Delete", {"record_id": "the record"}, _rec_d("Take out"), _record_delete),
)}
ACTION_TYPES.update(HEALTH_ACTIONS)


FORMS = {
    "sleep": [{"name": "hours", "label": "Hours slept", "type": "number", "required": True},
              {"name": "rested", "label": "How rested, 1 (not at all) to 5 (fully)", "type": "int"},
              {"name": "night", "label": "The night of", "type": "date"},
              {"name": "note", "label": "Note", "type": "text"}],
    "visit": [{"name": "kind", "label": "Kind", "type": "choice", "options": list(VISIT_KINDS)},
              {"name": "when", "label": "When", "type": "date", "required": True},
              {"name": "who", "label": "Who (doctor or office)", "type": "text"},
              {"name": "what_for", "label": "What for", "type": "text"},
              {"name": "next_due", "label": "Next one due", "type": "date"},
              {"name": "notes", "label": "Notes", "type": "textarea"}],
    "med": [{"name": "name", "label": "Name", "type": "text", "required": True},
            {"name": "kind", "label": "Kind", "type": "choice", "options": ["Medication", "Supplement"]},
            {"name": "dose", "label": "Dose, as written on the label", "type": "text"},
            {"name": "times", "label": "Times to take it, like 8:00, 20:00 (each gets a reminder)", "type": "text"},
            {"name": "refills", "label": "Refills left", "type": "int"},
            {"name": "refill_on", "label": "Next refill", "type": "date"},
            {"name": "notes", "label": "Notes", "type": "textarea"}],
    "record": [{"name": "kind", "label": "Kind", "type": "choice", "options": list(RECORD_KINDS)},
               {"name": "name", "label": "What (a test, a vaccine, an allergy...)", "type": "text", "required": True},
               {"name": "when", "label": "Date", "type": "date"},
               {"name": "value", "label": "Result or value (with units)", "type": "text"},
               {"name": "notes", "label": "Notes", "type": "textarea"}],
}


def health_page(context, today: Optional[date] = None) -> dict:
    """The Health page: the week's sleep and its average, visits (next due first, then latest), medications (active
    first, each with today's doses and times), records by kind, what's coming up, and the forms. Not available without
    the store."""
    store = getattr(context, "health", None)
    if store is None:
        return {"available": False}
    today = today or date.today()
    visits = sorted(store.visits, key=lambda v: v.get("when", ""), reverse=True)
    meds = sorted(store.meds, key=lambda m: (not m.get("active", True), m["name"].lower()))
    return {
        "available": True,
        "sleep": store.sleep_week(today),
        "visits": [{**v, "upcoming": v["when"] >= today.isoformat()} for v in visits],
        "meds": [{**{k: v for k, v in m.items() if k != "alarm_ids"}, "taken_today": store.taken_today(m["id"], today),
                  "reminders": bool(m.get("alarm_ids"))} for m in meds],
        "records": sorted(store.records, key=lambda r: (RECORD_KINDS.index(r["kind"]) if r["kind"] in RECORD_KINDS
                                                         else 99, r.get("when", "")), reverse=False),
        "due": store.due(today),
        "forms": FORMS,
    }
