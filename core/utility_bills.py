"""
core.utility_bills
====================

"Why was power so high this month?" (Jarvis brainstorm, round 10), answered from his own records: each energy bill
(electric, propane, natural gas, heating oil) said against the same month last year and his last three months'
average, and, when one of his energy sources has a kWh meter he logs, whether it was more use or a higher rate.

**The bills** (`KINDS`, `monthly`): his expenses whose description, payee or category say the kind ("Electric Co-op",
"propane fill", "gas bill"; never "gas" for the truck: `_NOT`), totalled by month. The month asked about is the
latest month with that bill, or the one he names.

**The meter** (`kwh_used`): an energy source's meter logged in kWh (core/energy_manager.py, a running total), its rise
over the month; with the bill, the cost a kWh. Without a meter, the answer says so: what changed can't be told apart.

**What it usually runs** (`usual`, a sweep 2026-12-03): his last twelve months' average, lowest and highest.

**Cutting it** (`cut`, a live sweep 2026-12-01: "how can I cut my electric bill?" got generic tips): his bill (the
last three months' average) and his rate a kWh (the bill over the meter's kWh, else a typical rate said as typical),
then his biggest loads (core/power_picture.loads) each priced a month at that rate, most first, with what an hour a
day less of each saves (never for one that runs all day: its fix is the saving), and the fixes for the loads that have a known one (`FIXES`: a freezer's seal and setting, a
well pump's leaks, a space heater, a dehumidifier, a water heater's temperature, lights).

Read only; every number from his records, never a guess at the weather or the rate.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

KINDS = {
    "electric": ("electric", r"electric|electricity|power bill|power company|co-?op|kwh|energy co"),
    "propane": ("propane", r"propane|\blp\b|lp gas"),
    "natural gas": ("natural gas", r"natural gas|gas bill|gas company|gas utility"),
    "heating oil": ("heating oil", r"heating oil|fuel oil|oil delivery"),
}
_NOT = re.compile(r"\b(?:gas station|gasoline|fuel for the|truck|car|diesel|mower|chainsaw)\b", re.I)


def kind_of(text: str) -> Optional[str]:
    """Pure logic. The energy bill a description or payee names, or None."""
    text = str(text or "")
    if _NOT.search(text):
        return None
    for kind, (_name, words) in KINDS.items():
        if re.search(words, text, re.I):
            return kind
    return None


def monthly(expenses: list, kind: str) -> dict:
    """Pure logic. {"YYYY-MM": total} of one kind's bills."""
    out: dict = {}
    for e in expenses:
        words = " ".join(str(getattr(e, a, "") or "") for a in ("description", "payee", "category", "notes"))
        if kind_of(words) != kind or not str(getattr(e, "date", "") or "")[:7]:
            continue
        month = str(e.date)[:7]
        out[month] = round(out.get(month, 0.0) + float(e.amount or 0), 2)
    return out


def _a(name: str) -> str:
    """Pure logic. A bill's kind with its article: "an electric", "a propane"."""
    return ("an " if name[:1].lower() in "aeiou" else "a ") + name


def _back(month: str, n: int) -> str:
    """Pure logic. "2026-11" minus n months."""
    y, m = int(month[:4]), int(month[5:7]) - n
    while m < 1:
        y, m = y - 1, m + 12
    return f"{y:04d}-{m:02d}"


def kwh_used(context, month: str) -> Optional[float]:
    """The rise of a kWh meter over the month (the first and last reading in it), or None without one."""
    energy = getattr(context, "energy", None)
    if energy is None:
        return None
    for source in energy.all_energy_sources():
        for meter in energy.energy_source_meter_names(source.source_id):
            readings = [r for r in energy.energy_source_readings(source.source_id, meter)
                        if str(r.unit or "").lower() == "kwh" and str(r.timestamp)[:7] == month]
            if len(readings) >= 2:
                readings.sort(key=lambda r: str(r.timestamp))
                rise = float(readings[-1].value) - float(readings[0].value)
                if rise > 0:
                    return rise
    return None


def _month_name(month: str) -> str:
    """Pure logic. "2026-11" -> "November 2026"."""
    return date(int(month[:4]), int(month[5:7]), 1).strftime("%B %Y")


def say(context, kind: str = "electric", month: str = "") -> str:
    """The answer (see the module's opening) for one kind of bill; none logged, the ask, said with its kind's
    article and in his currency."""
    from core.region import money

    kind = kind if kind in KINDS else (kind_of(kind) or "electric")
    budget = getattr(context, "budget", None)
    bills = monthly(budget.all_expenses() if budget is not None else [], kind)
    if not bills:
        return (f"I don't see {_a(KINDS[kind][0])} bill in your expenses. Log it in Money (\"{KINDS[kind][0]} bill {money(182)}\") and "
                "next month I can say how it compares.")
    month = month if month in bills else max(bills)
    amount = bills[month]
    parts = [f"Your {KINDS[kind][0]} bill was {money(amount)} for {_month_name(month)}."]
    last_year = bills.get(_back(month, 12))
    if last_year:
        diff = amount - last_year
        parts.append(f"That's {money(abs(diff))} {'more' if diff > 0 else 'less'} than {_month_name(_back(month, 12))} "
                     f"({money(last_year)}).")
    prior = [bills[m] for m in (_back(month, 1), _back(month, 2), _back(month, 3)) if m in bills]
    if prior:
        avg = sum(prior) / len(prior)
        parts.append(f"Your {len(prior)}-month average before it was {money(avg)}"
                     + (f", so it ran {money(amount - avg)} over." if amount > avg else "."))
    if not last_year and not prior:
        parts.append("It's the only month I have, so there's nothing to compare yet.")
    if kind == "electric":
        used, before = kwh_used(context, month), kwh_used(context, _back(month, 1))
        if used:
            rate = amount / used
            parts.append(f"Your meter shows {used:,.0f} kWh this month, about {money(rate)} a kWh"
                         + (f", against {before:,.0f} kWh the month before." if before else "."))
        else:
            parts.append("Without a kWh meter logged, I can't tell more use from a higher rate: log the meter's "
                         "reading on the Power page at the start and end of a month.")
    return " ".join(parts)


RATE_SENSE = (0.05, 0.60)  # a kWh rate outside this is a meter logged for part of the month, not his rate
TYPICAL_RATE = 0.17  # a US residential kWh, late 2026 (EIA's average runs about 17 cents)
# a load's known fixes, by a word in its name
FIXES = (
    (r"freezer", "check the door seal (a dollar bill shut in it should drag), set it to 0°F, keep it full"),
    (r"fridge|refrigerator", "check the door seal, set it to 37°F, and give the coils room to breathe (vacuum them)"),
    (r"water heater|hot water", "set it to 120°F and wrap the first few feet of pipe"),
    (r"heat lamp|brooder", "a radiant brooder plate uses a fraction of a heat lamp's watts, and is no fire risk"),
    (r"stock tank|waterer|de-?icer", "use a thermostatic de-icer that only runs below freezing, and insulate the tank"),
    (r"\bwell\b", "fix any leak or running toilet, and check the pressure tank's air charge: a waterlogged tank "
                  "cycles the pump on every glass"),
    (r"aquaponics|\bpond\b|fish tank", "size the pump to the flow the system needs: an oversized pump runs all day for "
                              "nothing, and a timer on a flood-and-drain bed cuts its hours"),
    (r"space heater|\bheaters?\b", "heat the room you're in, not the house, and seal the drafts around it first"),
    (r"dehumidifier", "set it to 50% and close the room it's in"),
    (r"\blights?\b|\blamps?\b|bulb", "LEDs use about a sixth of what old bulbs did"),
    (r"dryer", "dry on a line when the weather lets you"),
)


def cut(context, today: Optional[date] = None) -> str:
    """For "how can I cut my electric bill?": his bill and rate, his biggest loads priced a month at it with what an
    hour a day less saves, and the known fixes for them (see the module's opening). A fridge's or a freezer's hours are its thermostat's, never offered as an hour less."""
    from core import power_picture
    from core.region import money

    budget = getattr(context, "budget", None)
    bills = monthly(budget.all_expenses() if budget is not None else [], "electric")
    parts = []
    rate, mine = TYPICAL_RATE, False
    if bills:
        latest = max(bills)
        recent = [bills[m] for m in (latest, _back(latest, 1), _back(latest, 2)) if m in bills]
        avg = sum(recent) / len(recent)
        parts.append(f"Your electric bill was {money(avg)} last month." if len(recent) == 1 else
                     f"Your electric bill averages {money(avg)} a month over your last {len(recent)}.")
        used = kwh_used(context, latest)
        if used and RATE_SENSE[0] <= bills[latest] / used <= RATE_SENSE[1]:  # a part month's meter isn't a rate
            rate, mine = bills[latest] / used, True
    rows, his_loads = power_picture.loads(context)
    rows = sorted(rows, key=lambda r: -r["kwh_day"])[:4]
    say_rate = f"{money(rate)} a kWh" + ("" if mine else " (a typical rate: log your meter for yours)")
    if rows:
        priced = []
        for r in rows:
            month_cost = r["kwh_day"] * 30 * rate
            hour = r["watts"] / 1000 * 30 * rate
            from core.power_picture import cycles as _cycles

            less = (f" (an hour a day less saves {money(hour)})" if r["hours"] < 20 and not _cycles(r["name"])
                    else "")  # one always on, or a thermostat's (a fridge: the review): its
            priced.append(f"{r['name']} about {money(month_cost)} a month{less}")             # fix is the saving
        parts.append(("Your" if his_loads else "A typical homestead's") + f" biggest loads at {say_rate}: "
                     + "; ".join(priced) + ".")
        import re as _re

        fixes = []
        for r in rows:
            for pattern, fix in FIXES:
                if _re.search(pattern, r["name"], _re.I):
                    fixes.append(f"{r['name']}: {fix}")
                    break
        if fixes:
            parts.append("What to do first: " + "; ".join(fixes[:3]) + ".")
    if not his_loads:
        parts.append("Tell me your own (\"the freezer draws 150 watts for 8 hours a day\"), or plug each into a "
                     "watt meter for a day, and these become yours.")
    if not bills:
        parts.append("Log your electric bill in Money (\"electric bill $182\") and I'll watch it month to month.")
    return " ".join(parts)


def _cut_tool(context, arguments: dict) -> str:
    """Tool cut_electric_bill."""
    return cut(context)


def usual(context, kind: str = "electric") -> str:
    """For "how much is my electric bill usually?" (a whole-turn sweep, 2026-12-03: it went to the model): his last
    twelve months of one kind's bills, their average, and the lowest and highest month; asks him to log it when
    there's none."""
    from core.region import money

    budget = getattr(context, "budget", None)
    bills = monthly(budget.all_expenses() if budget is not None else [], kind)
    if not bills:
        return (f"I don't see {_a(KINDS[kind][0])} bill in your expenses. Log it in Money (\"{KINDS[kind][0]} bill "
                f"{money(182)}\") each month and I'll say what it usually runs.")
    recent = sorted(bills)[-12:]
    amounts = [bills[m] for m in recent]
    if len(recent) == 1:
        return (f"Your {KINDS[kind][0]} bill was {money(amounts[0])} for {_month_name(recent[0])}, the only month I "
                "have; log the next ones and I'll say what it usually runs.")
    low = min(recent, key=lambda m: bills[m])
    high = max(recent, key=lambda m: bills[m])
    return (f"Your {KINDS[kind][0]} bill averages {money(sum(amounts) / len(amounts))} over your last {len(recent)} "
            f"months, from {money(bills[low])} ({_month_name(low)}) to {money(bills[high])} ({_month_name(high)}).")


def _tool(context, arguments: dict) -> str:
    """Tool why_bill_high: one kind's bill against last year and his recent average, and the meter. A month that
    isn't one (the model sometimes sends "YYYY-MM" itself) is the latest. His own words asking what it usually runs
    ("how much is my electric bill usually?") are `usual`'s."""
    asked = str(arguments.get("question", "") or "")
    if re.search(r"\b(?:usually|usual|normally|normal|on average|average|typically|typical)\b", asked, re.I):
        return usual(context, kind_of(asked) or "electric")
    month = str(arguments.get("month", "") or "")[:7]
    return say(context, str(arguments.get("kind", "") or "electric"),
               month if re.fullmatch(r"\d{4}-\d{2}", month) else "")


def register_utility_bill_actions(registry) -> None:
    """Registers why_bill_high (reached by asking why a bill was high, never by logging one: that's add_expense) and
    cut_electric_bill (`cut`)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="cut_electric_bill", domain="budget",
        description="How to cut his electric bill: his bill and rate, his biggest loads priced a month with what an "
                    "hour a day less saves, and the fixes to make first.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_cut_tool,
        trigger_phrases=("cut my electric bill", "lower my electric bill", "save on electricity", "reduce my power bill",
                         "lower my power bill", "use less electricity"),
    ))
    registry.register(AssistantAction(
        name="why_bill_high", domain="budget",
        description="Why an energy bill (electric, propane, natural gas, heating oil) was high: this month's against "
                    "the same month last year and his recent average, and his kWh meter if he logs one. Logging a "
                    "bill he paid is add_expense.",
        parameters={"type": "object", "properties": {
            "kind": {"type": "string", "description": "electric, propane, natural gas or heating oil"},
            "month": {"type": "string", "description": "YYYY-MM, only if he named a month"}}},
        handler=_tool, trigger_phrases=("bill so high", "bill was so high", "bill so expensive", "bill go up",
                                        "bill went up", "bill higher", "bill this high", "why was power",
                                        "why was my electric", "why was my propane", "compare my electric",
                                        "power cost so much", "electric cost so much"),
    ))
