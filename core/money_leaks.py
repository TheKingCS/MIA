"""
core.money_leaks
==================

"Where am I losing money?", "what's my biggest waste of money?" from his own records (a live sweep, 2026-12-01: the
model guessed his product materials, then "you can't say for sure"; Zac's goal: money and his position). Built on
core/money_periods.cut_back (his spending against its usual by this day of the month, and his recurring bills), never
beside it: this adds only the leaks that answer doesn't show, in a fixed order, nothing guessed:

1. **Late bills** (core/today.today_items, a bill overdue from his budget): late fees and interest are money for
   nothing, so they come first.
2. **Subscriptions he hasn't said he uses** (core/subscriptions.unconfirmed), dearest a month first, each said by its
   own period ("$120 a year").
3. **Selling under cost** (core/product_pricing.checked): a product priced under its materials and his time.

Then where his money goes that he chooses (money_periods.cut_back). With nothing recorded to read, it says what to log.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

PERIOD = {"weekly": ("a week", 52 / 12), "biweekly": ("every two weeks", 26 / 12), "monthly": ("a month", 1.0),
          "quarterly": ("a quarter", 1 / 3), "yearly": ("a year", 1 / 12)}


def leaks(context, today: Optional[date] = None) -> list[str]:
    """The leaks his records show that cut_back doesn't, late bills first, then unused subscriptions (dearest a month
    first), then products under cost: one sentence each."""
    from core.region import money

    today = today or date.today()
    out: list[str] = []
    late_bills: set = set()
    try:
        from core.today import OVERDUE, today_items

        for item in today_items(context, today):
            if item.when == OVERDUE and item.module_id == "budget" and item.title.lower().startswith("pay "):
                late_bills.add(item.record_id)
                out.append(f"{item.title[4:]} is overdue ({item.detail}): late fees and interest are money for "
                           "nothing, pay it first")
    except Exception:  # noqa: BLE001 - one leak that can't be read leaves the rest
        log.exception("Money leaks: the bills couldn't be read")
    try:
        from core import subscriptions

        subs = [b for b in subscriptions.unconfirmed(context, today) if b.bill_id not in late_bills]
        subs.sort(key=lambda b: -float(b.amount or 0) * PERIOD.get(str(b.recurrence or "").lower(), ("", 1.0))[1])
        for bill in subs[:4]:
            per = PERIOD.get(str(bill.recurrence or "").lower(), ("a month", 1.0))[0]
            out.append(f"{bill.name}, {money(float(bill.amount or 0))} {per}, a subscription you haven't said you "
                       "still use (say \"I still use it\" or cancel it)")
    except Exception:  # noqa: BLE001
        log.exception("Money leaks: the subscriptions couldn't be read")
    try:
        from core import product_pricing

        for row in product_pricing.checked(context):
            if row["gap"] and row["gap"] > 0:
                out.append(f"{row['name']} sells at {money(row['price'])} but costs you {money(row['floor'])} in "
                           f"materials and time: each one loses {money(row['gap'])}")
    except Exception:  # noqa: BLE001
        log.exception("Money leaks: the products couldn't be read")
    return out


def say(context, today: Optional[date] = None) -> str:
    """For "where am I losing money?": the leaks his records show (late bills first), then where his money goes that
    he chooses against its usual (core/money_periods.cut_back)."""
    found = leaks(context, today)
    spending = ""
    try:
        from core import money_periods

        if getattr(context, "budget", None) is not None:
            spending = money_periods.cut_back(context, today)
    except Exception:  # noqa: BLE001
        log.exception("Money leaks: the spending couldn't be read")
    if not found and not spending:
        return ("Not enough in your records to say: log your spending in Money (or connect your bank), mark your "
                "subscriptions, and give your products their materials and your time, and I'll show where it leaks.")
    head = ("Where it's leaking, the most urgent first: " + "; ".join(found[:5]) + "." if found else
            "No late bills, unused subscriptions or products under cost in your records.")
    return head + (" " + spending if spending else "")


def _tool(context, arguments: dict) -> str:
    """Tool money_leaks."""
    return say(context)


def register_money_leak_actions(registry) -> None:
    """Registers money_leaks: where his money leaks, from his records (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="money_leaks", domain="budget",
        description="Where he's losing money, from his records: late bills, subscriptions he may not use, products "
                    "priced under cost, then his spending against its usual.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_tool,
        trigger_phrases=("losing money", "waste of money", "wasting money on", "money leaks"),
    ))
