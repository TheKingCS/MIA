"""
core.paycheck_plan
====================

A plan for his next paycheck (the house plan's step 5, docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac,
2026-11-28: "smart suggestions for me to be able to save each paycheck, monthly, etc and make investing and saving for
those goals smooth and part of the routine"). Worked out in code from his own (personal, not a business's) budget
records; the model only says it:

1. **The paycheck**: the next day his salary income sources pay (every job paying that day, summed), and the payday
   after it, which ends the stretch this one has to cover. A paycheck expected on an earlier day and not marked
   received counts today, said as not marked yet.
2. **What comes out of it**: the bills and debt minimums due from its day to the day before the next payday
   (core/money_ahead.flows, so a bill and a debt's minimum are counted the way the 13 weeks count them), and what's
   overdue now. Bills due before the paycheck comes are said apart: they come from what he has now.
3. **Day to day**: each monthly budget's share of the stretch, less what that category's own bills already take each
   month (a $15 streaming bill takes $15 from an Entertainment budget, not all of it).
4. **His goals**: each savings goal's share of a paycheck to make its date (core/savings_goals.plan_for); a goal due
   before this paycheck, one with no date, or one past its date is said, not silently left out.
5. **What's left free**, or how far short it comes, and only the fixes that apply.

Nothing moves: MIA says the plan and he moves the money (no bank link; Q-0021 asks Zac about transfers once there is
one). `plan(context, today)` is the numbers, `say(context)` the words, `reply(context, words)` the code route for "plan
my paycheck" and "what should I do with my next paycheck?".
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

PAYCHECK_CATEGORY = "Salary"


def _personal(records) -> list:
    """The records that are his own, not a business's (no entity_id)."""
    return [r for r in records or () if not getattr(r, "entity_id", "")]


def _paydays(sources, today: date, end: date) -> list[tuple[date, object, Optional[date]]]:
    """Pure logic. Every salary payday from today to `end` as (day, source, expected), soonest first: `expected` is
    the earlier day a paycheck not yet marked received was due (it counts today, once), else None. One entry a source
    a day."""
    from core.budget_manager import next_income_due_date
    from core.money_ahead import _dates

    out, seen = [], set()
    for source in sources or ():
        if getattr(source, "category", "") != PAYCHECK_CATEGORY:
            continue
        for index, day in enumerate(_dates(next_income_due_date(source), source.next_date, source.recurrence, end)):
            if day < today and index:
                continue  # only the first late one counts (today)
            when = max(day, today)
            if (when, id(source)) in seen:
                continue  # a late one and today's own: one paycheck today, not two
            seen.add((when, id(source)))
            out.append((when, source, day if day < today else None))
    return sorted(out, key=lambda entry: entry[0])


def plan(context, today: Optional[date] = None) -> Optional[dict]:
    """The next paycheck's plan: {payday, sources, amount, late_from, next_payday, until, before, overdue, bills,
    bills_total, overdue_total, spending, spending_total, goals, goals_total, goals_said, free}; None without a budget
    or a personal salary income source with a payday ahead. `until` is the day before the next payday (or 13 days on
    when there's none: `next_payday` None); `free` can be negative (short)."""
    from core.context_assembler import monthly_equivalent
    from core.money_ahead import flows
    from core.savings_goals import plan_for

    budget = getattr(context, "budget", None)
    if budget is None:
        return None
    today = today or datetime.now().date()
    sources = _personal(budget.all_income_sources())
    days = _paydays(sources, today, today + timedelta(days=70))
    if not days:
        return None
    payday = days[0][0]
    paying = [(source, late) for day, source, late in days if day == payday]
    later = [day for day, _, _ in days if day > payday]
    next_payday = later[0] if later else None
    until = (next_payday - timedelta(days=1)) if next_payday else payday + timedelta(days=13)
    amount = sum(float(source.expected_amount or 0) for source, _ in paying)
    bills_list = _personal(budget.all_bills())
    moves = [m for m in flows(bills_list, sources, _personal(budget.all_debts()), today, weeks=11) if m["amount"] < 0]
    overdue = [m for m in moves if m["note"] == "overdue"]
    current = [m for m in moves if m["note"] != "overdue"]
    before = [m for m in current if m["day"] < payday]
    bills = [m for m in current if payday <= m["day"] <= until]
    stretch = (until - payday).days + 1
    billed: dict = {}
    for bill in bills_list:
        billed[bill.category] = billed.get(bill.category, 0.0) + monthly_equivalent(bill.amount, bill.recurrence)
    spending = []
    for target in budget.all_budget_targets():
        if target.entity_id or target.monthly_amount <= 0:
            continue
        left = float(target.monthly_amount) - billed.get(target.category, 0.0)
        if left > 0:
            spending.append((target.category, left * stretch / 30.44))
    goals, said = [], []
    for goal in budget.all_savings_goals():
        found = plan_for(goal, sources, today)
        if found["left"] <= 0:
            continue
        if found["per_paycheck"] and found["paydays"]:
            goals.append((goal.name, found["per_paycheck"]))
        elif not goal.target_date:
            said.append(f"{goal.name} has no date, so it isn't in the plan")
        elif found["past"] or found["months"] is None:
            said.append(f"{goal.name}'s date has passed (or is today)")
        else:
            said.append(f"{goal.name} is due before this paycheck comes")
    bills_total = sum(-m["amount"] for m in bills)
    overdue_total = sum(-m["amount"] for m in overdue)
    spending_total = sum(v for _, v in spending)
    goals_total = sum(v for _, v in goals)
    return {"payday": payday, "sources": [s.name for s, _ in paying], "amount": amount,
            "late_from": next((late for _, late in paying if late), None), "next_payday": next_payday,
            "until": until, "before": [(m["what"], -m["amount"], m["day"]) for m in before],
            "overdue": [(m["what"], -m["amount"]) for m in overdue], "overdue_total": round(overdue_total, 2),
            "bills": [(m["what"], -m["amount"], m["day"], m["note"]) for m in bills],
            "bills_total": round(bills_total, 2), "spending": spending, "spending_total": round(spending_total, 2),
            "goals": goals, "goals_total": round(goals_total, 2), "goals_said": said,
            "free": round(amount - overdue_total - bills_total - spending_total - goals_total, 2)}


def _day(day: date, today: date) -> str:
    """A day as "today", "Friday, December 4", or with its year when it isn't this year's."""
    if day == today:
        return "today"
    return f"{day:%A}, {day:%B} {day.day}" + (f", {day.year}" if day.year != today.year else "")


def _short(day: date) -> str:
    """A day as "Dec 10"."""
    return f"{day:%b} {day.day}"


def say(context, today: Optional[date] = None) -> str:
    """The next paycheck's plan in words, from `plan`; what to set up when there's no paycheck to plan."""
    from core.savings_goals import _up, _whole

    if getattr(context, "budget", None) is None:
        return "Your paycheck plan comes from the Money app, which isn't set up here."
    today = today or datetime.now().date()
    found = plan(context, today)
    if found is None:
        return ("I don't know your paycheck yet: add it as an income source (Money, Income: what it is, the amount, "
                "the next payday and how often, as Salary) and I'll plan each one.")
    names = " and ".join(found["sources"])
    said = [f"Your next paycheck: {names}, {_whole(found['amount'])}, {_day(found['payday'], today)}."]
    if found["late_from"]:
        said.append(f"(It was due {_short(found['late_from'])} and isn't marked received; if it came, mark it in "
                    f"Money, Income.)")
    if found["before"]:
        said.append("Before it comes, from what you have now: "
                    + ", ".join(f"{w} {_whole(a)} ({_short(d)})" for w, a, d in found["before"]) + ".")
    if found["overdue"]:
        said.append("Overdue now, taken from it first: " + ", ".join(f"{w} {_whole(a)}" for w, a in found["overdue"])
                    + ".")
    stretch = (f"before the next one ({_short(found['next_payday'])})" if found["next_payday"]
               else "in the two weeks after it")
    if found["bills"]:
        said.append(f"Due {stretch}: " + ", ".join(
            f"{w} {_whole(a)} ({_short(d)}{', its day a guess' if note.startswith('on the 1st') else ''})"
            for w, a, d, note in found["bills"]) + f": {_whole(found['bills_total'])}.")
    else:
        said.append(f"No bills or debt minimums are due {stretch}.")
    days = (found["until"] - found["payday"]).days + 1
    if found["spending"]:
        said.append(f"Your budgets' share for those {days} day{'s' if days != 1 else ''} ("
                    + ", ".join(c for c, _ in found["spending"]) + f"): about {_up(found['spending_total'])}.")
    if found["goals"]:
        said.append("Your goals' share: " + ", ".join(f"{n} {_up(v)}" for n, v in found["goals"])
                    + (f": {_up(found['goals_total'])}" if len(found["goals"]) > 1 else "") + ".")
    if found["goals_said"]:
        said.append("; ".join(found["goals_said"]) + ".")
    if found["free"] >= 0:
        said.append(f"That leaves about {_whole(found['free'])} free.")
    else:
        if found["overdue_total"] + found["bills_total"] > found["amount"]:
            fix = "the bills alone are more than it brings"
        else:
            fixes = [f for f, on in (("pushing a goal's date out", found["goals"]),
                                     ("trimming a budget", found["spending"])) if on]
            fix = " or ".join(fixes) + " would close it"
        said.append(f"That's {_whole(-found['free'])} more than the paycheck: {fix}.")
    if not found["spending"]:
        said.append("Day-to-day spending (groceries, gas) isn't in it: set a monthly budget for those and it will be.")
    said.append("Nothing moves until you move it.")
    return " ".join(said)


_PAY = r"(?:my |this |the )?(?:next )?(?:paychecks?|pay checks?|pay|check)"
_ASKS = re.compile(
    r"(?:(?:can|could) you (?:help me )?|help me |please |let's |let us )?(?:plan|split|divide|break down|budget)(?: out)? "
    + _PAY + r"(?: for me)?(?: please)?"
    r"|(?:what should|what do|what can) i do with " + _PAY +
    r"|i (?:just )?got paid,? (?:so )?what should i do with it"
    r"|how should i (?:split|divide|use|spend|break up|allocate|budget) " + _PAY +
    r"|where should " + _PAY + r" go"
    r"|(?:(?:can you )?(?:make|give) me |what's |what is |show me )?(?:a |my |the )?(?:next )?paycheck plan(?: please)?"
    r"|(?:(?:can you )?make |what's |what is |show me )?(?:a |my |the )plan for " + _PAY +
    r"|how much of " + _PAY + r" (?:can i save|is free|is left|will be left)"
    r"|what's left (?:of|from) " + _PAY + r"(?: after (?:the )?bills)?")


def reply(context, said: str) -> Optional[str]:
    """For "plan my paycheck", "what should I do with my next paycheck?", "how much of my paycheck can I save?",
    "I just got paid, what should I do with it?": `say`; None for other words ("when's my next paycheck?" is a
    date), or without the budget store."""
    if getattr(context, "budget", None) is None:
        return None
    text = re.sub(r"^\s*(?:hey\s+|ok\s+|okay\s+)?mia[,:]?\s+", "", (said or "").lower().replace("’", "'")).strip()
    text = re.sub(r"\s*[?.!]+$", "", text)
    return say(context) if _ASKS.fullmatch(text) else None


def action_plan(context, arguments: dict) -> str:
    """Assistant tool `get_paycheck_plan`: the next paycheck's plan, said."""
    return say(context)


def screen(context, today: date) -> Optional[dict]:
    """The Money screen's next-paycheck card: the plan in words, with its figures; None without a paycheck to plan."""
    found = plan(context, today)
    if found is None:
        return None
    return {"payday": found["payday"].isoformat(), "source": " and ".join(found["sources"]),
            "amount": round(found["amount"], 2), "bills": round(found["bills_total"] + found["overdue_total"], 2),
            "spending": found["spending_total"], "goals": found["goals_total"], "free": found["free"],
            "said": say(context, today)}
