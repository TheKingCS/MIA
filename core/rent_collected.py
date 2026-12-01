"""
core.rent_collected
=====================

"How much rent did I collect this month?" (Jarvis brainstorm, round 12; his rentals): his rental income by property
from his records (core/real_estate_manager.py income_for_property), for this month, last month, this year or a month
he names (`span_of`, a follow-up's own words first), with the total, and the properties that paid in the months
before but have nothing logged yet in this one. Read-only; nothing guessed. Before, only recording rent had a tool,
and "how much rent did I collect?" went to the month's money plan, which said it didn't know (live check through the
whole turn, 2026-11-24). `quiet_this_month` names the properties with no rent logged yet this month that paid
before, for "who owes me?" (core/receivables).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december")


def span_of(words: str, today: date) -> tuple:
    """Pure logic. (label, first day, last day) his words ask about: last month, this year, last year, a month by name
    (the latest one not after today; "may" and "march" only with "in", "for"... or a year), else this month; only a follow-up's own words count (before its " (after: ...)")."""
    own = str(words or "").lower().split(" (after:")[0]
    first_of_month = today.replace(day=1)
    if "last month" in own:
        end = first_of_month - timedelta(days=1)
        return f"in {end:%B}", end.replace(day=1), end
    if "this year" in own or "so far this year" in own:
        return f"so far in {today.year}", date(today.year, 1, 1), today
    if "last year" in own:
        return f"in {today.year - 1}", date(today.year - 1, 1, 1), date(today.year - 1, 12, 31)
    for n, name in enumerate(MONTHS, 1):
        # "may" and "march" are verbs too ("some tenants may be late"): only "in may", "for may", "may 2026"
        pattern = (rf"\b(?:in|for|during|of|since) {name}\b|\b{name} (?:19|20)\d\d\b" if name in ("may", "march")
                   else rf"\b{name}\b")
        if re.search(pattern, own):
            year = today.year if n <= today.month else today.year - 1
            start = date(year, n, 1)
            end = (date(year + (n == 12), n % 12 + 1, 1) - timedelta(days=1))
            return f"in {start:%B %Y}", start, min(end, today)
    return "so far this month", first_of_month, today


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """The answer (see the module's opening); the quiet properties are `quiet_this_month`'s, the same rule as "who
    owes me?"."""
    from core.region import money

    today = today or date.today()
    estate = getattr(context, "real_estate", None)
    props = list(estate.all_properties()) if estate is not None else []
    if not props:
        return "No properties in MIA yet: add one in Real Estate and log its rent as it comes in."
    label, first, last = span_of(words, today)
    lines, total, quiet = [], 0.0, []
    for p in props:
        got = sum(float(e.amount or 0) for e in estate.income_for_property(p.property_id, first.isoformat(),
                                                                            last.isoformat()))
        if got:
            lines.append(f"{p.name} {money(got)}")
            total += got
    if label == "so far this month":
        quiet = quiet_this_month(context, today)  # one rule with "who owes me?"
    if not lines:
        out = f"No rent logged {label}."
    else:
        out = f"Rent collected {label}: {money(total)}" + (f" ({'; '.join(lines)})" if len(lines) > 1 else
                                                         f", from {lines[0]}") + "."
    if quiet:
        out += f" Nothing logged yet this month from {', '.join(quiet)}, which paid in the months before."
    return out


def quiet_this_month(context, today: Optional[date] = None) -> list[str]:
    """The properties still rented out (never sold, vacant, for sale or lived in) that paid rent in the three months
    before this one but have nothing logged since the last days of last month (rent paid a few days early counts for
    this one), by name; only entries with money in them count; [] without Real Estate."""
    today = today or date.today()
    estate = getattr(context, "real_estate", None)
    first = today.replace(day=1)

    def paid(p, start: date, end: date) -> bool:
        """Whether rent with money in it was logged for the property between the days."""
        return any(float(getattr(e, "amount", 0) or 0) > 0
                   for e in estate.income_for_property(p.property_id, start.isoformat(), end.isoformat()))

    out = []
    for p in (list(estate.all_properties()) if estate is not None else []):
        if getattr(p, "sale_date", "") or getattr(p, "status", "") in ("Sold", "Vacant", "For Sale", "Owner Occupied",
                                                                      "Under Contract"):  # real_estate_manager.is_sold
            continue
        if paid(p, first - timedelta(days=5), today):
            continue
        if paid(p, first - timedelta(days=92), first - timedelta(days=6)):
            out.append(p.name)
    return out


def _tool(context, arguments: dict) -> str:
    """Tool rent_collected: `say` on his words."""
    return say(context, str(arguments.get("question", "") or ""))


def register_rent_collected_actions(registry) -> None:
    """Registers rent_collected (its words its prompt_arg, so it's answered in code).
    Its triggers say collected or paid, never "what's a fair rent this month?"."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="rent_collected", domain="real_estate",
        description="How much rent he collected from his rentals this month, last month, this year or in a month he "
                    "names, by property, and which haven't paid yet this month. Logging rent is record_rental_income.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_tool, prompt_arg="question",
        trigger_phrases=("rent did i collect", "rent have i collected", "rent came in", "rent collected",
                         "rental income this", "rental income last", "how much rent did", "how much rent have",
                         "who paid rent", "paid their rent", "paid rent this", "rent come in"),
        subjects=("rent", "rental"),
    ))
