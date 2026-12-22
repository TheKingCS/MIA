"""
core.bills_said
=================

His own bills asked plainly, in code (a money sweep, 2026-12-01: "how much is my car payment?", "what subscriptions
do I have?", "how much do I pay for insurance?", "what's my biggest bill?" and "what's my hourly rate?" went to the
model, which had none of his figures). Read from his records only:

- **One bill or payment by name** (`named`): the bills (core/budget_manager.Bill) and the debts' minimum payments
  whose name or category his words say ("car" finds a Truck Loan and an Auto Insurance bill; "insurance" every
  insurance bill), each with its amount, how often, and the month's equivalent.
- **Subscriptions** (core/subscriptions.is_subscription): each with its amount and their month's total.
- **The biggest bill**: by the month's equivalent, so a yearly bill isn't taken for a monthly one.
- **Whether one is paid** (`paid`, sweep 180: "did I pay the water bill?"): when it was last marked paid and when
  it's next due.
- **What one was a past month** (`was`, sweep 242: "how much was the electric bill last month?"): what was paid
  on it that month, from the expenses marking it paid recorded.
- **The month's bills paid and his bills' total** (`paid_this_month`, `monthly_total`, sweep 295): each marked
  paid since the 1st and what's still due this month; what they come to a month.
- **His hourly rate**: `workshop.labor_rate_per_hour`, as goods pricing reads it; asked for when unset, and kept
  from "my rate is $35 an hour" (`set_rate`, the tool set_hourly_rate: there was no other way to set it).

A month's equivalent: weekly 52/12, every two weeks 26/12, monthly as it is, yearly a twelfth. Read only, but
for his rate kept from his own words.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

A_MONTH = {"weekly": 52 / 12, "biweekly": 26 / 12, "monthly": 1.0, "yearly": 1 / 12, None: 1.0, "": 1.0}
# the words for a kind of bill, each with the names and categories it finds
KINDS = {
    "car": r"car|auto|truck|vehicle",
    "insurance": r"insurance|insur",
    "phone": r"phone|cell|mobile|wireless",
    "internet": r"internet|broadband|wifi|isp",
    "electric": r"electric|power|energy",
    "rent": r"rent",
    "mortgage": r"mortgage|home loan",
    "water": r"water|sewer",
    "propane": r"propane|lp",  # never "gas" (gasoline for the truck)
}


def a_month(amount: float, recurrence: Optional[str]) -> float:
    """Pure logic. A bill's amount as a month's equivalent."""
    return float(amount or 0) * A_MONTH.get(recurrence, 1.0)


def _how_often(recurrence: Optional[str]) -> str:
    """Pure logic. "a month", "a year", "every two weeks", "a week"."""
    return {"weekly": "a week", "biweekly": "every two weeks", "yearly": "a year"}.get(recurrence or "", "a month")


def named(context, words: str) -> Optional[str]:
    """The bills and debt payments his words name, by whole words ("car" never Carpet or a Credit Card, "rent" never a
    Rental), or None when his words name no kind it knows."""
    from core.region import money

    said = str(words or "").lower()
    kind = next((k for k, pattern in KINDS.items() if re.search(rf"\b(?:{pattern})\b", said)), None)
    if kind is None:
        return None
    # whole words, a plural allowed: "car" never "Carpet" or "Credit Card", "rent" never "Rental" (the review)
    pattern = re.compile(rf"\b(?:{KINDS[kind]})(?:s|es)?\b", re.I)
    budget = getattr(context, "budget", None)
    rows = []
    for bill in (budget.all_bills() if budget is not None else []):
        if pattern.search(f"{bill.name} {bill.category}"):
            rows.append(f"{bill.name}: {money(bill.amount)} {_how_often(bill.recurrence)}" +
                        (f" (about {money(a_month(bill.amount, bill.recurrence))} a month)"
                         if bill.recurrence in ("yearly", "weekly", "biweekly") else ""))
    for debt in (budget.all_debts() if budget is not None and hasattr(budget, "all_debts") else []):
        if pattern.search(debt.name) and float(debt.minimum_payment or 0) > 0:
            rows.append(f"{debt.name}: {money(debt.minimum_payment)} a month minimum, {money(debt.balance)} left at "
                        f"{debt.interest_rate:g}%")
    if not rows:
        article = "an" if kind[0] in "aeiou" else "a"
        return (f"I don't have {article} {kind} bill or payment in your records. Add it in Money (\"add a bill: {kind} "
                f"{money(120)} a month\") and I'll keep it with the rest.")
    return "; ".join(rows) + "."


def subscriptions(context) -> str:
    """His subscriptions, dearest first, with the month's total."""
    from core import subscriptions as subs
    from core.region import money

    budget = getattr(context, "budget", None)
    mine = [b for b in (budget.all_bills() if budget is not None else []) if subs.is_subscription(b)]
    if not mine:
        return ("No subscriptions in your records: a repeating bill in Entertainment, or one named a subscription, "
                "membership or streaming plan, counts as one.")
    mine.sort(key=lambda b: -a_month(b.amount, b.recurrence))
    total = sum(a_month(b.amount, b.recurrence) for b in mine)
    listed = "; ".join(f"{b.name} {money(b.amount)} {_how_often(b.recurrence)}" for b in mine)
    return (f"{len(mine)} subscription{'s' if len(mine) != 1 else ''}, about {money(total)} a month together: {listed}. "
            "Say \"I still use Netflix\" for the ones you do, and I'll leave those alone.")


# "did I pay the water bill?", "have I paid the electric yet", "is the phone bill paid"
_PAID_ASK = re.compile(r"^\s*(?:hey mia,?\s*)?(?:did|have) (?:i|we) (?:pay|paid) (?:the |my |our )?(?P<what>[a-z ]{2,30}?)"
                       r"(?: bill)?(?: yet| this month)?\s*[?.!]*\s*$|^\s*(?:is|was) (?:the |my |our )?(?P<what2>[a-z ]{2,30}?)"
                       r" bill paid(?: yet| this month)?\s*[?.!]*\s*$", re.I)


def paid(context, words: str) -> Optional[str]:
    """For "did I pay the water bill?": each bill his words name (by `KINDS` or the bill's own name, whole words),
    when it was last marked paid and when it's next due (core/budget_manager.next_bill_due_date); None when his
    words aren't that question."""
    from core.budget_manager import next_bill_due_date

    found = _PAID_ASK.match(str(words or "").replace("’", "'"))
    if not found:
        return None
    what = (found.group("what") or found.group("what2") or "").strip().lower()
    what = re.sub(r"\s+bill$", "", what)
    kind = next((k for k, pattern in KINDS.items() if re.search(rf"\b(?:{pattern})\b", what)), None)
    pattern = re.compile(rf"\b(?:{KINDS[kind] if kind else re.escape(what)})(?:s|es)?\b", re.I)
    budget = getattr(context, "budget", None)
    bills = [b for b in (budget.all_bills() if budget is not None else []) if pattern.search(f"{b.name} {b.category}")]
    if not bills:
        return (f"I don't have a {what} bill in your records, so I can't say. Add it in Money (\"add a bill: {what} "
                "$60 a month\") and I'll keep track of when it's paid.").replace("$60", _sixty())
    lines = []
    for bill in bills:
        nxt = next_bill_due_date(bill)
        due = f"next due {nxt:%B} {nxt.day}" if nxt else "nothing more due"
        if bill.last_paid_date:
            from datetime import date as _date

            last = _date.fromisoformat(bill.last_paid_date)
            lines.append(f"{bill.name}: last paid {last:%B} {last.day}, {due}")
        else:
            lines.append(f"{bill.name}: not marked paid yet, {due}")
    return "; ".join(lines) + ". Say \"I paid the " + (kind or what) + " bill\" when you pay it and I'll mark it."


def _sixty() -> str:
    """The example amount in his currency."""
    from core.region import money

    return money(60, ",.0f")


def biggest(context) -> str:
    """His biggest bill by its month's equivalent."""
    from core.region import money

    budget = getattr(context, "budget", None)
    bills = budget.all_bills() if budget is not None else []
    if not bills:
        return "No bills in your records yet."
    top = sorted(bills, key=lambda b: -a_month(b.amount, b.recurrence))[:3]
    first = top[0]
    out = f"{first.name}, {money(first.amount)} {_how_often(first.recurrence)}"
    if first.recurrence in ("yearly", "weekly", "biweekly"):
        out += f" (about {money(a_month(first.amount, first.recurrence))} a month)"
    if len(top) > 1:
        out += ". Then " + ", ".join(f"{b.name} {money(a_month(b.amount, b.recurrence))} a month" for b in top[1:])
    return out + "."


def hourly_rate(context) -> str:
    """His hourly rate for his own work, or how to set it."""
    from core.region import money

    rate = None
    try:
        from core.print_shop import _number, _setting

        rate = _number(_setting(context, "workshop.labor_rate_per_hour")) or None
    except Exception:  # noqa: BLE001 - asked for instead
        log.exception("Hourly rate: the setting couldn't be read")
    if rate:
        return (f"Your rate is {money(rate)} an hour, the one you set; I price your builds and goods with it. Say "
                f"\"my rate is {money(rate + 5)} an hour\" to change it.")
    return (f"You haven't set an hourly rate yet. Say \"my rate is {money(25)} an hour\" and I'll keep it and price your "
            "builds, goods and quotes with it: what a local handyman or maker charges is a fair start.")


_RATE_SAID = re.compile(r"\b(?:my|our) (?:hourly |labor |labour |shop )?rate is \$?\s?(\d{1,4}(?:\.\d{1,2})?)\s*"
                        r"(?:dollars?|bucks)?\s*(?:an|per|a|/)\s*(?:hour|hr)\b", re.I)


def set_rate(context, words: str = "") -> str:
    """"My rate is $35 an hour": kept as his labor rate (`workshop.labor_rate_per_hour`, which goods pricing, quotes
    and his hours read), said back; asks for the figure when his words have none."""
    from core import person_settings
    from core.region import money

    found = _RATE_SAID.search(str(words or ""))
    if not found:
        return f"What's your rate? Say it like \"my rate is {money(35)} an hour\"."
    rate = float(found.group(1))
    person_settings.put(context, "workshop.labor_rate_per_hour", rate)
    return f"Kept: your rate is {money(rate)} an hour. I'll price your builds, goods and quotes with it."


_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")
_WAS_ASK = re.compile(r"^\s*(?:hey mia,?\s*)?how much (?:was|did (?:i|we) pay (?:for|on)) (?:the |my |our )?"
                      r"(?P<what>[a-z ]{2,30}?)(?: bill)? (?:last month|in (?P<month>" + "|".join(_MONTHS) + r"))"
                      r"\s*[?.!]*\s*$", re.I)


def was(context, words: str, today=None) -> Optional[str]:
    """For "how much was the electric bill last month?" (or "in November", sweep 242: it went to the model): what
    was paid on each bill his words name in that month, from the expenses marking it paid recorded (`bill_id`, or
    the bill's name as the expense's description); that nothing was when none was. None when his words aren't
    that question or name no bill of his."""
    from datetime import date as _date

    found = _WAS_ASK.match(str(words or "").replace("’", "'"))
    if not found:
        return None
    today = today or _date.today()
    if found.group("month"):
        month = _MONTHS.index(found.group("month").lower()) + 1
        year = today.year if month <= today.month else today.year - 1
    else:
        month, year = (12, today.year - 1) if today.month == 1 else (today.month - 1, today.year)
    what = found.group("what").strip().lower()
    kind = next((k for k, pattern in KINDS.items() if re.search(rf"\b(?:{pattern})\b", what)), None)
    pattern = re.compile(rf"\b(?:{KINDS[kind] if kind else re.escape(what)})(?:s|es)?\b", re.I)
    budget = getattr(context, "budget", None)
    bills = [b for b in (budget.all_bills() if budget is not None else []) if pattern.search(f"{b.name} {b.category}")]
    if not bills:
        return None
    from core.region import money

    span = f"{_date(year, month, 1):%B}"
    lines = []
    for bill in bills:
        paid_then = [e for e in budget.all_expenses()
                     if (e.bill_id == bill.bill_id or (not e.bill_id and e.description.strip().lower() == bill.name.lower()))
                     and str(e.date)[:7] == f"{year:04d}-{month:02d}"]
        if paid_then:
            lines.append(f"{bill.name} in {span}: {money(sum(e.amount for e in paid_then))}")
        else:
            lines.append(f"Nothing paid on {bill.name} in {span} in your records")
    return "; ".join(lines) + "."


_PAID_THIS_MONTH = re.compile(r"\b(?:what|which) bills (?:have|did) (?:i|we) (?:paid|pay)\b", re.I)
_BILLS_TOTAL = re.compile(r"\b(?:spend|pay) (?:on|for) bills\b|\bbills (?:come to|add up to|cost)\b|\bhow much are "
                          r"(?:my|our) bills\b|\btotal (?:for|of|on) (?:my |our )?bills\b", re.I)  # "my total for bills"
                          # (sweep 329)


def paid_this_month(context, today=None) -> str:
    """For "what bills have I paid this month?" (sweep 295: the model's): each bill marked paid since the 1st, with
    its amount and day, and what's still to pay this month."""
    from datetime import date as _date

    from core.budget_manager import next_bill_due_date
    from core.region import money

    today = today or _date.today()
    budget = getattr(context, "budget", None)
    bills = budget.all_bills() if budget is not None else []
    if not bills:
        return "No bills in your records yet."
    first = today.replace(day=1).isoformat()
    done = sorted((b for b in bills if (b.last_paid_date or "") >= first), key=lambda b: b.last_paid_date)
    left = [b for b in bills if b not in done and (nxt := next_bill_due_date(b)) is not None
            and nxt.year == today.year and nxt.month == today.month]
    out = ("Paid this month: " + "; ".join(
        f"{b.name} {money(b.amount)} ({_date.fromisoformat(b.last_paid_date):%b} "
        f"{_date.fromisoformat(b.last_paid_date).day})" for b in done) + "."
           if done else "No bills marked paid this month yet.")
    if left:
        out += " Still to pay this month: " + ", ".join(f"{b.name} {money(b.amount)}" for b in left) + "."
    return out


def monthly_total(context) -> str:
    """For "how much do I spend on bills a month?" (sweep 295: the model's): his bills' month's equivalent added up
    (`a_month`: a yearly one a twelfth, a weekly one about 4.3), with the biggest; one bill said as itself (sweep
    329)."""
    from core.region import money

    budget = getattr(context, "budget", None)
    bills = budget.all_bills() if budget is not None else []
    if not bills:
        return "No bills in your records yet."
    total = sum(a_month(b.amount, b.recurrence) for b in bills)
    top = max(bills, key=lambda b: a_month(b.amount, b.recurrence))
    if len(bills) == 1:  # "Your 1 bill come to" (sweep 329): one bill said as itself
        return f"Your one bill is {top.name}, about {money(total)} a month."
    return (f"Your {len(bills)} bills come to about {money(total)} a month; the "
            f"biggest is {top.name} ({money(a_month(top.amount, top.recurrence))} a month).")


def say(context, words: str = "") -> str:
    """Whichever his words ask (see the module's opening): whether a bill is paid, what one was a past month (`was`), the month's bills paid
    (`paid_this_month`) or what his bills come to a month (`monthly_total`, sweep 295), his subscriptions, his biggest
    bill, his rate ("how much do I charge an hour?"), or a bill by name."""
    said = str(words or "")
    answered = paid(context, said) or was(context, said)
    if answered:
        return answered
    if _PAID_THIS_MONTH.search(said):  # sweep 295
        return paid_this_month(context)
    if _BILLS_TOTAL.search(said):
        return monthly_total(context)
    if re.search(r"\bsubscriptions?\b", said, re.I):
        return subscriptions(context)
    if re.search(r"\b(?:biggest|largest|highest|most expensive)\b[^?]*\bbills?\b", said, re.I):
        return biggest(context)
    if re.search(r"\b(?:hourly|labor|labour) rate\b|\brate (?:per|an|a) hour\b|\bcharge (?:an|per|a) hour\b", said,
                 re.I):
        return hourly_rate(context)
    return named(context, said) or "Which bill? Like \"how much is my car payment?\""


def register_bills_said_actions(registry) -> None:
    """Registers bills_said (read only) and set_hourly_rate (his own words, kept)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="bills_said", domain="budget",
        description="One of his bills or payments by name (car, insurance, phone...), his subscriptions, his biggest "
                    "bill, or his hourly rate, from his own records.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("car payment", "what subscriptions", "biggest bill", "pay for insurance", "hourly rate")))
    registry.register(AssistantAction(
        name="set_hourly_rate", domain="budget",
        description="Keep his own hourly rate for his work (\"my rate is $35 an hour\"), which prices his builds, "
                    "goods and quotes.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: set_rate(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("my rate is", "my hourly rate is", "i charge an hour")))
