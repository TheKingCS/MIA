"""
core.debt_math
================

Pure logic (DEC-0052, the "debts" question plan): when each debt is paid
off at the current payments, the interest it costs, and what an extra
amount a month changes. MIA never asks the model to do this arithmetic.

The month-by-month rule, the usual one: interest is added each month at
the rate in effect (a promotional rate until its end date); every debt
gets its minimum; the extra, and every paid-off debt's minimum after it
(the "rollover"), goes to the first debt in the payoff order that still
has a balance. A debt whose minimum doesn't cover its interest never
gets paid off by the minimum alone: that's reported, not looped forever.

`month_said` says a payoff month in words ("September 2030", sweep 317).
`say_debt_free` answers "how close am I to being debt free?" and "what if I paid $200 more a month?" in code;
`say_one_paid_off` "when will my truck be paid off?", one debt at its own minimum.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from datetime import date
from typing import Optional

MAX_MONTHS = 600  # 50 years: past this, "not at these payments"


@dataclass
class DebtResult:
    """One debt's payoff: its name and balance, months until paid (None when these payments never pay it), the year-month it's paid off, and the interest paid until then."""
    name: str
    balance: float
    months: Optional[int]  # None: not paid off at these payments
    paid_off: Optional[str]  # "2027-08" (year-month), or None
    interest: float  # interest paid until then (or over MAX_MONTHS)


@dataclass
class Payoff:
    """A whole payoff plan: each debt's result in payoff order, months until debt-free (or None), that year-month, total interest, and what goes to debts each month (minimums plus extra)."""
    debts: list  # DebtResult, in payoff order
    months: Optional[int]  # until every debt is paid, or None
    debt_free: Optional[str]
    interest: float
    monthly: float  # minimums + extra: what goes to debts each month


def _add_months(day: date, months: int) -> str:
    """Pure logic. The year-month ("2027-08") a number of months after a day."""
    total = day.year * 12 + day.month - 1 + months
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def _rate_on(debt, day: date) -> float:
    """The APR in effect in the month starting `day` (percent)."""
    promo, ends = getattr(debt, "promo_apr", None), getattr(debt, "promo_expires_date", None)
    if promo is not None and ends:
        try:
            if day.isoformat() < str(ends)[:10]:
                return float(promo)
        except (TypeError, ValueError):
            pass
    return float(getattr(debt, "interest_rate", 0) or 0)


def simulate(debts: list, extra: float = 0.0, today: Optional[date] = None) -> Payoff:
    """`debts` in payoff order (the first gets the extra). Each needs
    name, balance, interest_rate, minimum_payment (promo_apr and
    promo_expires_date optional)."""
    today = today or date.today()
    start = today.replace(day=1)
    open_ = [d for d in debts if float(d.balance or 0) > 0]
    balances = [float(d.balance) for d in open_]
    interest = [0.0] * len(open_)
    done: list[Optional[int]] = [None] * len(open_)
    monthly = sum(float(d.minimum_payment or 0) for d in open_) + max(0.0, float(extra or 0))
    for month in range(1, MAX_MONTHS + 1):
        if all(b <= 0.005 for b in balances):
            break
        first = start.replace(year=start.year + (start.month - 1 + month - 1) // 12,
                              month=(start.month - 1 + month - 1) % 12 + 1)
        budget = monthly
        for i, d in enumerate(open_):  # interest, then minimums
            if balances[i] <= 0.005:
                continue
            charge = balances[i] * _rate_on(d, first) / 100 / 12
            interest[i] += charge
            balances[i] += charge
            pay = min(balances[i], float(d.minimum_payment or 0), budget)
            balances[i] -= pay
            budget -= pay
        for i in range(len(open_)):  # the extra and the rollover, in order
            if budget <= 0.005:
                break
            if balances[i] > 0.005:
                pay = min(balances[i], budget)
                balances[i] -= pay
                budget -= pay
        for i in range(len(open_)):
            if done[i] is None and balances[i] <= 0.005:
                done[i] = month
    results = [DebtResult(d.name, round(float(d.balance), 2), done[i],
                          _add_months(start, done[i] - 1) if done[i] else None, round(interest[i], 2))
               for i, d in enumerate(open_)]
    last = max(done) if open_ and all(m is not None for m in done) else None
    return Payoff(results, last, _add_months(start, last - 1) if last else None,
                  round(sum(interest), 2), round(monthly, 2))


_PLAIN = {"loan", "the", "my", "our", "card", "debt", "account", "payment", "bill", "note"}


def debt_named(debts: list, words: str):
    """Pure logic. His one debt his words name: a word of its name (past "loan", "card" and the like) said, else its
    kind ("my credit card", "the car loan", "student loan", `_KINDS`) when only one debt is that kind; None when
    none or two are named. Words of two letters or more only (the "s" of "truck's" is never "Lowe's")."""
    import re

    text = str(words or "").lower()
    said = set(re.findall(r"[a-z]{2,}", text))  # never the s of "truck's" against "Lowe's" (the review)
    named = [d for d in debts if set(re.findall(r"[a-z]{2,}", str(getattr(d, "name", "")).lower())) - _PLAIN & said]
    if not named:
        kind = next((k for k, pattern in _KINDS.items() if re.search(pattern, text)), None)
        named = [d for d in debts if kind and getattr(d, "debt_type", "") == kind]
    return named[0] if len(named) == 1 else None


_KINDS = {"Credit Card": r"\bcredit cards?\b", "Auto Loan": r"\b(?:car|truck|auto|vehicle) (?:loan|payment|note)\b",
          "Student Loan": r"\bstudent loans?\b", "Medical Debt": r"\bmedical (?:debt|bills?)\b"}


def month_said(year_month: Optional[str]) -> str:
    """A payoff month as said aloud: "2030-09" is "September 2030" (sweep 317: answers read "paid off in 2030-09");
    anything that isn't a year-month comes back as it was."""
    import calendar

    found = re.fullmatch(r"(\d{4})-(\d{2})", str(year_month or ""))
    if not found or not 1 <= int(found.group(2)) <= 12:
        return str(year_month or "")
    return f"{calendar.month_name[int(found.group(2))]} {found.group(1)}"


def say_one_paid_off(context, words: str, today: Optional[date] = None, extra: float = 0.0) -> Optional[str]:
    """For "when will my truck be paid off?" (a whole-turn sweep, 2026-12-03: it went to the model): the one debt his
    words name (`debt_named`), on its own minimum at its rate (`simulate` of it alone): the month it's paid off, how
    many months that is and the interest till then; that the other debts' minimums rolled onto it would bring it
    sooner; with `extra` a month said, how much sooner that brings it and the interest it saves (the review). None
    when his words name none of his debts (the model's, or all of them: say_debt_free). Months said in words
    ("September 2030", `month_said`, sweep 317)."""
    from core.region import money

    budget = getattr(context, "budget", None)
    debts = [p.debt for p in budget.debt_payoff_priority()] if budget is not None else []
    debt = debt_named(debts, words)
    if debt is None:
        return None
    if not (debt.minimum_payment or 0):
        return f"{debt.name} has no minimum payment recorded: add it under Money and I'll say when it's paid off."
    one = simulate([debt], 0, today or date.today())
    if one.months is None:
        return (f"{debt.name}'s {money(debt.minimum_payment)} minimum doesn't cover its interest, so it's never paid off "
                "at that: anything more a month starts bringing it down.")
    said = (f"{debt.name}: paid off in {month_said(one.debt_free)}, {one.months} months from now at its "
            f"{money(debt.minimum_payment)} minimum, with about {money(one.interest)} in interest till then.")
    more = simulate([debt], extra, today or date.today()) if extra else None
    if more is not None and more.months is not None and more.months < one.months:
        said += (f" With {money(extra)} more a month: paid off in {month_said(more.debt_free)}, {one.months - more.months} months "
                 f"sooner, saving about {money(one.interest - more.interest)} in interest.")
    return said + (" Sooner once your other debts are paid and their payments go to it." if len(debts) > 1 else "")


def say_debt_free(context, extra: float = 0.0, today: Optional[date] = None) -> str:
    """For "how close am I to being debt free?" and "what if I paid $200 more a month?": at the minimums, when he's
    debt-free, how many months that is and the interest; with extra a month to the first debt in his payoff order,
    how much sooner and the interest saved. Worked out in code (a live sweep, 2026-12-01: the model phrased the plan's
    sheet and called the months saved the months left). Its months said in words (`month_said`, sweep 317)."""
    from core.region import money

    budget = getattr(context, "budget", None)
    ranked = [p.debt for p in budget.debt_payoff_priority()] if budget is not None else []
    if not ranked:
        return "No debts in your records: you're debt-free, or add them under Money and I'll work out the payoff."
    today = today or date.today()
    missing = [d.name for d in ranked if not (d.minimum_payment or 0)]
    if len(missing) == len(ranked):
        return ("No minimum payments recorded for your debts (" + ", ".join(missing) + "), so I can't work out a "
                "payoff: add each one's minimum under Money.")
    now = simulate(ranked, 0, today)
    if now.months is None:
        said = (f"At the minimums ({money(now.monthly)} a month), you'd never get there: "
                + ("some debts have no minimum recorded" if missing else "some debt's minimum doesn't cover its "
                                                                          "interest") + ".")
    else:
        said = (f"At the minimums ({money(now.monthly)} a month): debt-free in {month_said(now.debt_free)}, {now.months} months "
                f"from now, with about {money(now.interest)} in interest.")
    extra = extra or 200.0
    more = simulate(ranked, extra, today)
    if more.months is not None and (now.months is None or more.months < now.months):
        if now.months is None:  # never at the minimums: no interest "saved" against an endless run
            said += f" With {money(extra)} more a month to {ranked[0].name} first: debt-free in {month_said(more.debt_free)}."
        else:
            said += (f" With {money(extra)} more a month to {ranked[0].name} first: debt-free in {month_said(more.debt_free)}, "
                     f"{now.months - more.months} months sooner, about {money(max(0.0, now.interest - more.interest))} "
                     "less interest.")
    if missing:
        said += " Minimum payments missing for " + ", ".join(missing) + ": those dates assume nothing is paid on them."
    return said

