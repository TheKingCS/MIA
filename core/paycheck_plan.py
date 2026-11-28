"""
core.paycheck_plan
====================

A plan for his next paycheck (the house plan's step 5, docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac,
2026-11-28: "smart suggestions for me to be able to save each paycheck, monthly, etc and make investing and saving for
those goals smooth and part of the routine"). Worked out in code from his budget; the model only says it:

1. **The paycheck**: the next one his salary income sources expect (a late one counts today), and the payday after
   it, which ends the stretch this one has to cover.
2. **What comes out of it**: the bills and debt minimums due from its day to the day before the next payday
   (core/money_ahead.flows, so a bill and a debt's minimum are counted the way the 13 weeks count them). Anything
   already overdue is said first, apart.
3. **Day to day**: his monthly budgets for categories no bill covers (groceries, gas...), their share of the stretch.
4. **His goals**: each savings goal's share of a paycheck to make its date (core/savings_goals.plan_for).
5. **What's left free**, or how far short it comes, and what would close it.

Nothing moves: MIA says the plan and he moves the money (no bank link; Q-0021 asks Zac about transfers once there is
one). `plan(context, today)` is the numbers, `say(context)` the words, `reply(context, words)` the code route for "plan
my paycheck" and "what should I do with my next paycheck?".
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

PAYCHECK_CATEGORY = "Salary"


def _paydays(sources, today: date, end: date) -> list[tuple[date, object]]:
    """Pure logic. Every salary payday from today to `end` as (day, source), a late one on today, soonest first."""
    from core.budget_manager import next_income_due_date
    from core.money_ahead import _dates

    out = []
    for source in sources or ():
        if getattr(source, "category", "") != PAYCHECK_CATEGORY:
            continue
        for index, day in enumerate(_dates(next_income_due_date(source), source.next_date, source.recurrence, end)):
            if day < today and index:
                continue  # only the first late one counts (today); a missed one before it isn't a paycheck ahead
            out.append((max(day, today), source))
    return sorted(out, key=lambda pair: pair[0])


def plan(context, today: Optional[date] = None) -> Optional[dict]:
    """The next paycheck's plan: {payday, source, amount, until, overdue, bills, bills_total, spending, spending_total,
    goals, goals_total, free}; None without a budget or a salary income source with a payday ahead. `until` is the
    day before the next payday (or 14 days on when there isn't one); `free` can be negative (short)."""
    from core.money_ahead import flows
    from core.savings_goals import plan_for

    budget = getattr(context, "budget", None)
    if budget is None:
        return None
    today = today or datetime.now().date()
    sources = list(budget.all_income_sources())
    days = _paydays(sources, today, today + timedelta(days=70))
    if not days:
        return None
    payday, source = days[0]
    later = [day for day, _ in days if day > payday]
    until = (later[0] - timedelta(days=1)) if later else payday + timedelta(days=13)
    amount = float(source.expected_amount or 0)
    moves = [m for m in flows(budget.all_bills(), sources, budget.all_debts(), today, weeks=11) if m["amount"] < 0]
    overdue = [m for m in moves if m["note"] == "overdue"]
    bills = [m for m in moves if m["note"] != "overdue" and payday <= m["day"] <= until]
    billed = {b.category for b in budget.all_bills()}
    stretch = (until - payday).days + 1
    spending = [(t.category, float(t.monthly_amount) * stretch / 30.44) for t in budget.all_budget_targets()
                if t.category not in billed and t.monthly_amount > 0 and not t.entity_id]
    goals = []
    for goal in budget.all_savings_goals():
        share = plan_for(goal, sources, today)["per_paycheck"]
        if share:
            goals.append((goal.name, share))
    bills_total = sum(-m["amount"] for m in bills)
    spending_total = sum(v for _, v in spending)
    goals_total = sum(v for _, v in goals)
    return {"payday": payday, "source": source.name, "amount": amount, "until": until,
            "overdue": [(m["what"], -m["amount"]) for m in overdue],
            "bills": [(m["what"], -m["amount"], m["day"]) for m in bills], "bills_total": round(bills_total, 2),
            "spending": spending, "spending_total": round(spending_total, 2),
            "goals": goals, "goals_total": round(goals_total, 2),
            "free": round(amount - bills_total - spending_total - goals_total, 2)}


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
    said = [f"Your next paycheck: {found['source']}, {_whole(found['amount'])}, {_day(found['payday'], today)}."]
    if found["overdue"]:
        said.append("First, overdue now: " + ", ".join(f"{w} {_whole(a)}" for w, a in found["overdue"]) + ".")
    stretch = f"before the next one ({_short(found['until'] + timedelta(days=1))})"
    if found["bills"]:
        said.append(f"Due {stretch}: " + ", ".join(f"{w} {_whole(a)} ({_short(d)})" for w, a, d in found["bills"])
                    + f": {_whole(found['bills_total'])}.")
    else:
        said.append(f"No bills or debt minimums are due {stretch}.")
    if found["spending"]:
        said.append(f"Your budgets' share for those {(found['until'] - found['payday']).days + 1} days ("
                    + ", ".join(c for c, _ in found["spending"]) + f"): about {_up(found['spending_total'])}.")
    if found["goals"]:
        said.append("Your goals' share: " + ", ".join(f"{n} {_up(v)}" for n, v in found["goals"])
                    + (f": {_up(found['goals_total'])}" if len(found["goals"]) > 1 else "") + ".")
    if found["free"] >= 0:
        said.append(f"That leaves about {_whole(found['free'])} free.")
    else:
        fixes = "pushing a goal's date out, or trimming a budget, would close it" if found["goals"] or found["spending"] \
            else "the bills due before your next paycheck are more than it brings"
        said.append(f"That's {_whole(-found['free'])} more than the paycheck: {fixes}.")
    if not found["spending"]:
        said.append("Day-to-day spending (groceries, gas) isn't in it: set a monthly budget for those and it will be.")
    said.append("Nothing moves until you move it.")
    return " ".join(said)


_ASKS = re.compile(
    r"(?:can you |could you |help me |please )?(?:plan|split|divide|break down|budget)(?: out)? my (?:next )?"
    r"(?:paycheck|pay check|pay)(?: for me)?"
    r"|(?:what should|what do|what can) i do with my (?:next )?(?:paycheck|pay check|pay)"
    r"|how should i (?:split|divide|use|spend|break up|allocate) my (?:next )?(?:paycheck|pay check|pay)"
    r"|where should my (?:next )?(?:paycheck|pay check|pay) go"
    r"|(?:what's |what is |show me )?(?:my|the) (?:next )?paycheck plan"
    r"|(?:what's |what is |show me )?(?:my|the) plan for my (?:next )?(?:paycheck|pay check|pay)")


def reply(context, said: str) -> Optional[str]:
    """For "plan my paycheck", "what should I do with my next paycheck?", "how should I split my paycheck?": `say`;
    None for other words, or without the budget store."""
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
    return {"payday": found["payday"].isoformat(), "source": found["source"], "amount": round(found["amount"], 2),
            "bills": found["bills_total"], "spending": found["spending_total"], "goals": found["goals_total"],
            "free": found["free"], "said": say(context, today)}
