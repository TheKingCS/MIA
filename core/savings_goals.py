"""
core.savings_goals
====================

Savings goals: what's saved toward each, and what that means a month and a paycheck (the house plan's step 4,
docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac, 2026-11-28: "help me have savings goals for builds", and "smart
suggestions for me to be able to save each paycheck, monthly"). The goals live in the budget store
(core/budget_manager.SavingsGoal, savings_goals.json); this is the arithmetic and the words:

- `read_target_date`: "June 2028", "in 18 months", "2028", or any date the budget reads;
- `paydays_between`: his paydays to a date, from the budget's salary income sources and how they repeat;
- `plan_for`: what's left, a month and a paycheck to make the date, and how far behind an even pace it is;
- the tools `add_savings_goal` (with a house's size and no amount, the target is that house's materials estimate
  with its contingency, core/build_cost), `add_to_savings_goal` and `get_savings_goals`; `reply` for "how are my
  savings goals?" and "how much should I save each paycheck for the house?" ("I want to save $5000 by summer", a
  date and no name, starts one named by its date, "Savings by August 31, 2027"; "in my emergency fund by June" the
  emergency fund); `per_week` for "how much a week is that?" after one; `save_for` for "how much should I save
  each month for a $3,000 tractor by June?" and "how long will it take to save $5,000 at $300 a month?", worked out
  whether or not it's a goal yet (a sweep, 2026-12-01); `screen_rows` for the Money screen's Goals tab.

MIA only keeps the count: money moves when he moves it. There's no bank link, and nothing here would move money with
one.
"""

from __future__ import annotations

import calendar
import math
import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
                 "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "eighteen": 18,
                 "twenty": 20, "twenty-four": 24, "thirty": 30, "ninety": 90}
_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_SEASON_END = {"spring": (5, 31), "summer": (8, 31), "fall": (11, 30), "autumn": (11, 30), "winter": (2, 28)}
_HOLIDAYS = {"christmas": (12, 25), "new year": (12, 31), "new year's": (12, 31), "thanksgiving": (11, 22),
             "halloween": (10, 31), "the fourth of july": (7, 4), "july 4th": (7, 4)}
_NO_STORE = "Savings goals live in the Money app, which isn't set up here."


def _month_end(year: int, month: int) -> date:
    """The last day of a month."""
    return date(year, month, calendar.monthrange(year, month)[1])


def _add_months(day: date, months: int) -> date:
    """A date some months on (the month's last day when the day doesn't exist in it)."""
    index = day.month - 1 + months
    year, month = day.year + index // 12, index % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def read_target_date(text, today: Optional[date] = None) -> Optional[str]:
    """Pure logic. When he'd like a goal by, as YYYY-MM-DD: "June 2028" or "in May 2027" (the month's last day), "by
    June" (the next June's), "in 18 months", "in two weeks", "in 90 days", "next month", "2028" or "end of 2028" (Dec
    31), "next year", "next summer" (its end), "before Christmas", "by Friday" (the next one), or any date
    core/budget_manager.read_date reads (a day without a year that's already gone this year is next year's); None
    when it can't be read."""
    from core.budget_manager import read_date

    today = today or datetime.now().date()
    words = " ".join(str(text or "").lower().replace(",", " ").split())
    words = re.sub(r"^(?:by|before|around|about|for|till|until)\s+", "", words)
    words = re.sub(r"^(?:in|on)\s+(?=[a-z]+\.?\s+\d{4}$|\d{4}$)", "", words)  # "in May 2027", "in 2028"
    if not words:
        return None
    ahead = re.fullmatch(r"(?:in\s+|within\s+)?(\d+|[a-z-]+)\s+(day|week|month|year)s?(?:\s+from\s+now)?", words)
    if ahead:
        count = int(ahead.group(1)) if ahead.group(1).isdigit() else _NUMBER_WORDS.get(ahead.group(1))
        if count:
            unit = ahead.group(2)
            if unit in ("day", "week"):
                return (today + timedelta(days=count * (7 if unit == "week" else 1))).isoformat()
            return _add_months(today, count * (12 if unit == "year" else 1)).isoformat()
    if words in ("next year", "end of next year", "the end of next year"):
        return date(today.year + 1, 12, 31).isoformat()
    if words in ("next month", "the end of next month", "end of next month"):
        return (_month_end(today.year + 1, 1) if today.month == 12 else _month_end(today.year, today.month + 1)).isoformat()
    season = re.fullmatch(r"(?:next|this|the end of|end of)?\s*(spring|summer|fall|autumn|winter)", words)
    if season:
        month, day = _SEASON_END[season.group(1)]
        year = today.year + (1 if season.group(1) == "winter" and today.month > 2 else 0)
        end = date(year, month, 29 if (month, day) == (2, 28) and calendar.isleap(year) else day)
        if end <= today or (words.startswith("next") and (end - today).days < 270):
            end = date(end.year + 1, month, 29 if (month, day) == (2, 28) and calendar.isleap(end.year + 1) else day)
        return end.isoformat()
    if words in _HOLIDAYS:
        month, day = _HOLIDAYS[words]
        end = date(today.year, month, day)
        return (end if end > today else date(today.year + 1, month, day)).isoformat()
    if words.removeprefix("next ") in _WEEKDAYS:
        ahead_days = (_WEEKDAYS.index(words.removeprefix("next ")) - today.weekday()) % 7 or 7
        return (today + timedelta(days=ahead_days)).isoformat()
    alone = re.fullmatch(r"([a-z]+)", words)
    if alone:
        for form in ("%B", "%b"):
            try:
                month = datetime.strptime(alone.group(1) if form == "%B" else alone.group(1)[:3], form).month
            except ValueError:
                continue
            end = _month_end(today.year, month)
            return (end if end > today else _month_end(today.year + 1, month)).isoformat()
    year = re.fullmatch(r"(?:(?:the\s+)?end\s+of\s+)?(\d{4})", words)
    if year:
        return date(int(year.group(1)), 12, 31).isoformat()
    named = re.fullmatch(r"(?:(?:the\s+)?end\s+of\s+)?([a-z]+)\.?\s+(\d{4})", words)
    if named:
        for form in ("%B", "%b"):
            try:
                month = datetime.strptime(named.group(1)[:3] if form == "%b" else named.group(1), form).month
            except ValueError:
                continue
            return _month_end(int(named.group(2)), month).isoformat()
    found = read_date(words)
    if found and found < today.isoformat() and not re.search(r"\d{4}|\d+[/-]\d+[/-]\d+", words):
        try:  # "by March 3" said in November is next March
            return date.fromisoformat(found).replace(year=today.year + 1).isoformat()
        except ValueError:
            return None
    return found


def paydays_between(sources, start: date, end: date) -> int:
    """Pure logic. How many paydays fall from `start` to `end` (both counted), across the salary income sources that
    repeat; 0 without one. Looks at most thirty years ahead."""
    from core.budget_manager import next_income_due_date
    from core.calendar_manager import date_recurs_on

    count = 0
    stop = min(end, start + timedelta(days=11000))
    for source in sources or ():
        if getattr(source, "category", "") != "Salary" or not getattr(source, "recurrence", None):
            continue
        first = next_income_due_date(source)
        try:
            anchor = date.fromisoformat(source.next_date)
        except (TypeError, ValueError):
            continue
        if first is None:
            continue
        day = max(first, start)
        while day <= stop:
            if date_recurs_on(anchor, source.recurrence, day):
                count += 1
            day += timedelta(days=1)
    return count


def plan_for(goal, sources, today: date) -> dict:
    """Pure logic. Where a goal stands: {left, percent, months, per_month, paydays, per_paycheck, past, behind}. The
    month and paycheck figures are None without a date (or once it's reached, or its date is today or gone; `months`
    can be under 1, while `per_month` is never more than what's left); `behind` is
    how far what's saved trails an even pace from the day the goal was made to its date (0 in its first two
    weeks)."""
    target, saved = float(goal.target_amount or 0), float(goal.saved or 0)  # a blank in the file reads as 0
    left = max(0.0, target - saved)
    out = {"left": round(left, 2), "percent": int(min(100, 100 * saved / target)) if target else 0, "months": None,
           "per_month": None, "paydays": 0, "per_paycheck": None, "past": False, "behind": 0.0}
    if left <= 0 or not goal.target_date:
        return out
    try:
        end = date.fromisoformat(goal.target_date)
    except ValueError:
        return out
    if end < today:
        out["past"] = True
        return out
    if end == today:
        return out  # months stays None: describe says its date is today
    months = (end - today).days / 30.44
    out["months"], out["per_month"] = months, left / max(1.0, months)
    paydays = paydays_between(sources, today, end)
    out["paydays"], out["per_paycheck"] = paydays, (left / paydays if paydays else None)
    try:
        began = date.fromisoformat(str(goal.created_at)[:10])
    except ValueError:
        began = None
    if began and (today - began).days >= 14 and end > began:
        expected = target * (today - began).days / (end - began).days
        out["behind"] = round(max(0.0, expected - saved), 2)
    return out


def _whole(amount: float) -> str:
    """Whole dollars in his currency."""
    from core.region import money

    return money(round(amount), ",.0f")


def _up(amount: float) -> str:
    """Whole dollars rounded up: a month's or a paycheck's share never comes out short."""
    from core.region import money

    return money(math.ceil(amount - 0.005), ",.0f")


def when(iso: str) -> str:
    """A date as "June 30, 2028"."""
    day = date.fromisoformat(iso)
    return f"{day:%B} {day.day}, {day.year}"


def describe(goal, plan: dict) -> str:
    """One goal in words: saved (rounded down, so it never looks reached) of target, to go (rounded up), and by its
    date a month and a paycheck ("all of it before then" inside a month, "your one paycheck" for one), its date today
    or gone said as such, and if it's behind an even pace."""
    from core.region import money

    saved = money(math.floor(float(goal.saved or 0) + 0.005), ",.0f")  # never rounded up to look reached
    head = f"{goal.name}: {saved} of {_whole(goal.target_amount or 0)} ({plan['percent']}%)"
    if plan["left"] <= 0:
        return head + ", reached."
    head += f", {_up(plan['left'])} to go"
    if not goal.target_date:
        return head + "; no date yet, so say when you'd like it by and I'll work out a month and a paycheck."
    if plan["past"]:
        return head + f"; its date ({when(goal.target_date)}) has passed, so a new date?"
    if plan["months"] is None:
        return head + "; its date is today, so a new date?"
    if plan["months"] <= 1.0:
        said = head + f" by {when(goal.target_date)}: all of it before then"
    else:
        said = head + f" by {when(goal.target_date)}: about {_up(plan['per_month'])} a month"
    if plan["per_paycheck"] and plan["paydays"] > 1:
        said += f", or {_up(plan['per_paycheck'])} from each of your {plan['paydays']} paychecks till then"
    elif plan["per_paycheck"]:
        said += ", from your one paycheck till then"
    said += "."
    if plan["behind"] > 0.05 * float(goal.target_amount or 0):
        said += f" That's {_whole(plan['behind'])} behind an even pace from when you started it."
    return said


def _today() -> date:
    """Today's date."""
    return datetime.now().date()


def _sources(budget) -> list:
    """The budget's income sources, or []."""
    try:
        return list(budget.all_income_sources())
    except Exception:
        return []


def _clean_goal_words(words: str) -> str:
    """A goal named in speech, as compared with his goals' names: no "the", "my", "fund", "goal" or "savings"."""
    text = " ".join(str(words or "").lower().split())
    text = re.sub(r"\b(?:the|my|a|an|savings?|fund|goal|account|pot)\b", " ", text)
    return " ".join(text.split())


def find(goals: list, words: str):
    """(the goal his words name, None) or (None, a question). With no words and one goal, that one."""
    from core.assistant_lookup import resolve_by_name

    if not goals:
        return None, ("You don't have a savings goal yet. Start one like 'a savings goal for a 24 by 32 house by June "
                      "2028'.")
    wanted = _clean_goal_words(words)
    if not wanted and len(goals) == 1:
        return goals[0], None
    exact = [g for g in goals if _clean_goal_words(g.name) == wanted]
    if len(exact) == 1:
        return exact[0], None
    inside = [g for g in goals if wanted and (wanted in _clean_goal_words(g.name)
                                              or _clean_goal_words(g.name) in wanted)]
    if len(inside) == 1:
        return inside[0], None
    return resolve_by_name(goals, wanted, lambda g: g.name, "savings goal")


def say_all(context, words: str = "") -> str:
    """His goals in words (or the one his words name), with a month and a paycheck for all of them together."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return _NO_STORE
    goals, today = budget.all_savings_goals(), _today()
    if words and _clean_goal_words(words):
        goal, question = find(goals, words)
        if goal is None:
            return question
        goals = [goal]
    if not goals:
        return find([], "")[1]
    sources = _sources(budget)
    plans = [(g, plan_for(g, sources, today)) for g in goals]
    said = " ".join(describe(g, p) for g, p in plans)
    going = [p for _, p in plans if p["per_month"]]
    if len(going) > 1:
        said += f" Together: about {_up(sum(p['per_month'] for p in going))} a month"
        if all(p["per_paycheck"] for p in going):
            said += f", {_up(sum(p['per_paycheck'] for p in going))} a paycheck"
        said += "."
    if going and not any(p["per_paycheck"] for p in going):
        said += " Add your paycheck as an income source (Money, Income) and I'll say it a paycheck too."
    return said


_ASKS = (
    re.compile(r"how(?:'s| is| are)(?: my)? savings? goals?(?: (?:doing|going|coming along))?"),
    re.compile(r"how am i doing (?:on|with)(?: my)? (?:savings?(?: goals?)?|saving)"),
    re.compile(r"(?:what are|show me|list|read me|tell me)(?: all)? my savings goals"),
    re.compile(r"(?:am i|are we) on (?:pace|track)(?P<saving> to save| with (?:my |the )?(?:savings?(?: goals?)?"
               r"|saving))?(?: for (?P<what>.+))?"),
    re.compile(r"how much (?:should|do|would|must) i (?:need to )?(?:save|put (?:away|aside|back))"
               r" (?:each|a|every|per|from (?:each|every|my)) (?:paycheck|pay ?day|pay check|month)(?: for (?P<what>.+))?"),
    re.compile(r"how(?:'s| is) (?:my |the )?(?P<what>.+?) (?P<saving>savings? )?(?:fund|goal)"
               r"(?: (?:doing|going|coming along))?"),
    # "how much do I have saved", "how much is in my emergency fund" (sweep 195: both went to the model)
    re.compile(r"how much (?:money )?(?:do|have) (?:i|we) (?:got |have )?saved(?: up)?(?: so far)?"),
    re.compile(r"how much (?:money )?(?:is|do i have|have i got) (?:in|saved in|put in) (?:my |our |the )?"
               r"(?P<what>.+?) (?P<saving>savings? )?(?:fund|goal|savings)"),
    re.compile(r"how much (?:money )?(?:is|do i have) in (?:my |our )?savings(?: account)?"),
)


_AMOUNT = r"\$?(?P<amount>\d[\d,]*(?:\.\d+)?k?)(?: dollars| bucks)?"
_START = re.compile(r"(?:can you |please |let's |i want to |i'd like to )?(?:start|make|set up|create|add|open)(?: me)?"
                    r" (?:a |an )?(?:new )?savings goal (?:for|called|named) (?P<rest>.+)")
_WANT = re.compile(r"(?:i (?:want|need|would like|'d like|wanna) to |help me |let's |i'm going to |i'm gonna )"
                   r"(?:start )?sav(?:e|ing)(?: up)? " + _AMOUNT + r" (?:for|toward|towards) (?P<rest>.+)")
# "I want to save $5000 by summer": a goal with only a date said (the twentieth live sweep: the money plan had answered)
_WANT_BY = re.compile(r"(?:i (?:want|need|would like|'d like|wanna) to |help me |let's |i'm going to |i'm gonna )"
                      r"(?:start )?sav(?:e|ing)(?: up)? " + _AMOUNT + r" (?P<rest>(?:by|before|in|within) .+)")
_PUT = re.compile(r"(?:i (?:just )?)?(?:put|added|moved|saved|transferred|stuck|set aside|add) " + _AMOUNT +
                  r" (?:in|into|toward|towards|to|for) (?P<name>.+)")
_TOOK = re.compile(r"i (?:just )?(?:took|pulled|moved|spent) " + _AMOUNT + r" (?:out of|from) (?P<name>.+)")


def _amount(text: Optional[str]) -> Optional[float]:
    """An amount said as "9000", "9,000", "$9,000.50" or "9k"."""
    if not text:
        return None
    raw = text.replace(",", "").lower()
    try:
        return float(raw[:-1]) * 1000 if raw.endswith("k") else float(raw)
    except ValueError:
        return None


def _name_and_date(rest: str, today: date) -> tuple[str, Optional[str]]:
    """Pure logic but for today. A goal's name and the date said after it: the last "by ...", "in ...",
    "before ..." or "within ..." that reads as a date ("the 24 by 32 house by June 2028" is the house, by June
    30, 2028), else all of it is the name."""
    for found in reversed(list(re.finditer(r"\b(?:by|before|in|within)\b", rest))):
        when = read_target_date(re.sub(r"^within\b", "in", rest[found.start():]), today)
        if when is not None:
            return rest[:found.start()].strip(" ,"), when
    return rest.strip(" ,"), None


_SAVINGS_WORD = re.compile(r"\b(?:fund|goal|savings?|account|pot)\b")


def _named_goal(goals: list, words: str, said_as_savings: bool = False):
    """The goal his words name, else None, so "I put $80 for house insurance" or "I put $40 into gas" is no goal's:
    the words must say fund, goal or savings ("the house fund"; `said_as_savings` when the sentence already did) and
    then name the goal by its whole name or its last words ("house" for "24 by 32 house"), or be only that word with
    a single goal ("my savings"). A goal whose name is only such words is matched by nothing else."""
    if not (said_as_savings or _SAVINGS_WORD.search((words or "").lower())):
        return None
    wanted = _clean_goal_words(words)
    if not wanted:
        return goals[0] if len(goals) == 1 else None
    named = [g for g in goals if _clean_goal_words(g.name)
             and (_clean_goal_words(g.name) == wanted or _clean_goal_words(g.name).endswith(" " + wanted))]
    return named[0] if len(named) == 1 else None


_SAVE_FOR = re.compile(r"how much (?:should|do|would|must|will) (?:i|we) (?:need to )?(?:save|put (?:away|aside|back))"
                       r"(?: (?:each|a|every|per) (?:week|month|paycheck|pay ?day))? (?:for|toward|towards|to (?:get|buy|"
                       r"afford)) (?P<rest>.+)")
_HOW_LONG = re.compile(r"how long (?:will|would|does) it take (?:me |us )?to save (?:up )?(?P<rest>.+)")
_PACE = re.compile(r"(?:at|putting away|saving|if i save|with) \$?(?P<pace>\d[\d,]*(?:\.\d+)?)(?: dollars| bucks)? "
                   r"(?:a|per|each|every) (?P<unit>week|month|paycheck)")


def _thing(words: str) -> str:
    """Pure logic. What the money is for, from his words with the amount taken out ("a 3000 dollar tractor" -> "a
    tractor"), or "" when only the amount was said."""
    left = re.sub(_AMOUNT + r"(?:\s*dollars?|\s*bucks?)?", " ", str(words or ""))
    left = re.sub(r"\b(?:for|toward|towards|to get|to buy|to afford|worth of)\b", " ", left)
    left = " ".join(left.split()).strip(" ,")
    return "" if re.fullmatch(r"(?:a|an|the|my|our)?", left) else left


def save_for(text: str, today: Optional[date] = None) -> Optional[str]:
    """Pure logic. "How much should I save each month for a $3,000 tractor by June?" (a month and a week to its date)
    and "how long will it take to save $5,000 at $300 a month?" (the months and the day), from the amount, the date
    or the pace his words say; None when they don't say one (his goals answer: `reply`). With no pace for how long, it
    asks for one."""
    from core.region import money

    today = today or _today()
    asked = _SAVE_FOR.fullmatch(text) or _HOW_LONG.fullmatch(text)
    if not asked:
        return None
    rest = asked.group("rest")
    found = re.search(_AMOUNT, rest)
    amount = _amount(found.group("amount")) if found else None
    if not amount or amount < 50:
        return None
    if asked.re is _HOW_LONG:
        pace = _PACE.search(rest)
        if not pace:
            return (f"At what pace? Say it with what you can put away, like \"how long to save {money(amount, ',.0f')} "
                    f"at {money(300, ',.0f')} a month?\"")
        per = float(pace.group("pace").replace(",", ""))
        unit = pace.group("unit")
        if per <= 0:
            return None
        count = math.ceil(amount / per)
        step = {"week": 7, "month": 30.44, "paycheck": 14}[unit]
        done = today + timedelta(days=round(count * step))
        thing = _thing(rest[:pace.start()])
        keep = f"I want to save {money(amount, ',.0f')} by {when(done.isoformat())}" + (f" for {thing}" if thing else "")
        return (f"{money(amount, ',.0f')} at {money(per, ',.0f')} a {unit}: {count} {unit}s, about {when(done.isoformat())}"
                f". Say \"{keep}\" and I'll keep its count as a savings goal.")
    phrase = re.search(r"\b(?:by|before|in|within)\s+(?!(?:a|the|my)\b).+$", rest)  # "a $3,000 tractor by june": "by june"
    by = read_target_date(re.sub(r"^within\b", "in", phrase.group(0)), today) if phrase else None
    if by is None:
        return None
    end = date.fromisoformat(by)
    days = (end - today).days
    if days <= 0:
        return f"{when(by)} has already passed: give me a later date."
    months = max(days / 30.44, 1 / 30.44)
    weeks = max(days / 7, 1 / 7)
    thing = _thing(rest[:phrase.start()])
    keep = f"I want to save {money(amount, ',.0f')} by {when(by)}" + (f" for {thing}" if thing else "")
    return (f"{money(amount, ',.0f')} by {when(by)} ({days} days): about {_up(amount / months)} a month, {_up(amount / weeks)}"
            f" a week. Say \"{keep}\" and I'll keep its count as a savings goal.")


def reply(context, said: str) -> Optional[str]:
    """For "how are my savings goals?", "am I on track for the house?" or "how much should I save each paycheck for
    the house?": the goals said (or the one named). "Start a savings goal for a 24 by 32 house by June 2028" and "I
    want to save 9k for a truck in 18 months" start one (under $100 with no date isn't one: "save 20 for lunch"), and
    "I want to save $5000 by summer" one named by its date (a date it reads and $100 or more; "in my emergency fund
    by June" names it);
    "I put $300 into the house fund" (or "took ... out of") counts it, only for a goal his words name as savings
    (`_named_goal`: never "for house insurance"), or "put 200 toward the tractor" with a goal's whole name after
    "toward" (sweep 316); "put $50 in savings" with no goal named says there's none yet, or
    asks which (sweep 195), and "how much do I have saved" or "how much is in my emergency fund" are asked questions.
    "On track" and "<x> goal" questions need a savings word or a goal's
    own name ("am I on track for my guitar practice?" isn't one). An amount with a date or a pace said is worked out
    first (`save_for`) when it names none of his goals and asks no paycheck. None for other words, or without the
    budget store."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return None
    text = re.sub(r"^\s*(?:hey\s+|ok\s+|okay\s+)?mia[,:]?\s+", "", (said or "").lower().replace("’", "'")).strip()
    text = re.sub(r"\s*[?.!]+$", "", text)
    # an amount and a date (or a pace) said: worked out, unless it's a goal of his (what it holds counts) or it's asked
    # a paycheck (his paydays are his goals' answer)
    named = _named_goal(budget.all_savings_goals(), text, said_as_savings=True)
    worked = None if (named is not None or "paycheck" in text) else save_for(text)
    if worked is not None:
        return worked
    for pattern in _ASKS:
        found = pattern.fullmatch(text)
        if found:
            what = found.groupdict().get("what") or ""
            needs_name = "saving" in found.groupdict() and not found.groupdict().get("saving") and "fund" not in text
            if needs_name and not _clean_goal_words(what):
                continue  # a bare "am I on track?" is no savings question
            if needs_name and _named_goal(budget.all_savings_goals(), what, said_as_savings=True) is None:
                continue  # "am I on track for my guitar practice?", "how's my fitness goal?": not a savings goal's
            return say_all(context, what)
    today = _today()
    start = _START.fullmatch(text) or _WANT.fullmatch(text)
    by_only = _WANT_BY.fullmatch(text) if start is None else None
    if by_only:
        rest = by_only.group("rest")
        named = ""
        found_for = re.search(r"\s+for (?P<name>.+)$", rest)  # "by june for a truck": a truck, by June
        if found_for:
            named, rest = found_for.group("name"), rest[:found_for.start()]
        lead, by = _name_and_date(rest, today)  # "in my emergency fund by june": the emergency fund, by June
        if by is None:
            by = read_target_date(re.sub(r"^within\b", "in", rest), today)
        named = named or re.sub(r"^(?:in|into|to|toward|towards)\s+(?:my|our|the|a)?\s*", "", lead).strip()
        amount = _amount(by_only.group("amount"))
        if by is not None and (amount or 0) >= 100:
            # with no name said, the date names it ("Savings by August 2027"), so a second one is its own goal
            name = named or f"Savings by {when(by)}"
            return action_add(context, {"name": name, "amount": amount, "by": by})
    if start:
        name, by = _name_and_date(start.group("rest"), today)
        amount = _amount(start.groupdict().get("amount"))
        tail = re.search(r"(?:,| of| for| at)\s+" + _AMOUNT + r"$", name)
        lead = re.match(_AMOUNT + r" (?:for|toward|towards) ", name)
        if amount is None and tail:
            amount, name = _amount(tail.group("amount")), name[:tail.start()].strip(" ,")
        elif amount is None and lead:
            amount, name = _amount(lead.group("amount")), name[lead.end():].strip(" ,")
        if start.re is _WANT and (amount or 0) < 100 and by is None:
            return None  # "I want to save 20 for lunch" is no savings goal
        return action_add(context, {"name": name, "amount": amount, "by": by})
    moved = _PUT.fullmatch(text) or _TOOK.fullmatch(text)
    if moved:
        goal = _named_goal(budget.all_savings_goals(), moved.group("name"))  # a goal his words name as savings
        if goal is None and moved.re is _PUT and re.search(r" towards? ", text):
            # "put 200 toward the tractor" (sweep 316: only noted): a goal's whole name after "toward" is that goal's,
            # with no "fund" said; never only its last words, so "toward the truck loan" stays the debt's
            wanted = _clean_goal_words(moved.group("name"))
            whole = [g for g in budget.all_savings_goals() if wanted and _clean_goal_words(g.name) == wanted]
            goal = whole[0] if len(whole) == 1 else None
        amount = _amount(moved.group("amount"))
        if goal is None and amount and _clean_goal_words(moved.group("name")) == "" \
                and _SAVINGS_WORD.search(moved.group("name")):
            # "put $50 in savings" with no goal, or more than one: which (sweep 195: kept as done, "Noted")
            goals = budget.all_savings_goals()
            return find(goals, "")[1] if not goals else (
                "Which savings goal? " + ", ".join(g.name for g in goals[:6]) + ".")
        if goal is None or not amount:
            return None
        return action_put_in(context, {"goal": goal.name, "amount": amount if moved.re is _PUT else -amount})
    return None


def per_week(context, last: str = "", today: Optional[date] = None) -> Optional[str]:
    """For "how much a week is that?" after his last question started or asked about a goal: that goal (the one his
    words name, else the newest with a date when his words started one), what's left a week until its date; None
    when his last question wasn't about a savings goal (the review: "how much did I spend on savings bonds?")."""
    from core.region import money

    budget = getattr(context, "budget", None)
    goals = [g for g in (budget.all_savings_goals() if budget is not None else []) if g.target_date]
    if not goals:
        return None
    text = re.sub(r"\s*[?.!]+$", "", " ".join(str(last or "").lower().split()))
    started = bool(_START.fullmatch(text) or _WANT.fullmatch(text) or _WANT_BY.fullmatch(text))
    asked = bool(re.search(r"\bsavings? goals?\b|\b(?:save|saving) (?:each|per|every|a) (?:paycheck|month)\b", text))
    if not (started or asked):
        return None
    today = today or _today()
    named = None
    wanted = _clean_goal_words(text)
    if wanted:
        hits = [g for g in goals if _clean_goal_words(g.name) and _clean_goal_words(g.name) in wanted]
        named = hits[0] if len(hits) == 1 else None
    goal = named or goals[-1]
    left = max(0.0, float(goal.target_amount or 0) - float(goal.saved or 0))
    try:
        end = date.fromisoformat(goal.target_date)
    except ValueError:
        return None
    weeks = (end - today).days / 7
    if left <= 0:
        return f"{goal.name} is reached."
    if weeks < 1:
        return f"{goal.name}: all {_up(left)} before {when(goal.target_date)}."
    many = round(weeks)
    return (f"{goal.name}: about {money(math.ceil(left / weeks), ',.0f')} a week for the {many} week"
            f"{'' if many == 1 else 's'} until {when(goal.target_date)} ({_up(left)} to go).")


def _number(value) -> Optional[float]:
    """A number from what was said ("$300", "27,000"), or None."""
    if value in (None, ""):
        return None
    try:
        return float(str(value).replace("$", "").replace(",", "").strip())
    except ValueError:
        return None


def action_add(context, arguments: dict) -> str:
    """Assistant tool `add_savings_goal`: starts a goal, its target his amount, or with a plain house's size and no
    amount (never a dog house or a basement: core/build_cost.only_build_words) the house's materials estimate with its
    contingency (core/build_cost); says a month and a paycheck. A 0 amount reads as none said. A date it
    can't read, or one already here, is asked about; a goal of that name already there is said, not doubled."""
    from core import build_cost

    budget = getattr(context, "budget", None)
    if budget is None:
        return _NO_STORE
    name = " ".join(str(arguments.get("name") or "").split())
    name = re.sub(r"^(?:for\s+)?(?:a|an|my|the)\s+", "", name, flags=re.I)
    if not name:
        return "What's the savings goal for?"
    amount, note = _number(arguments.get("amount")), ""
    if amount is not None and amount <= 0:
        amount = None  # a model that sends 0 for "no amount said": the house estimate, or the question
    if amount is None:
        house = build_cost.house_from(name) if build_cost.only_build_words(name) else None  # never a dog house
        if house is None:
            return f"How much do you want to save for {name}?"
        amount = build_cost.total_with_contingency(context, house)
        note = (f" That's the materials estimate for the {house.title} with its contingency, without permits, labor "
                f"or the trades; change it any time.")
    today, target_date = _today(), None
    if arguments.get("by"):
        target_date = read_target_date(arguments.get("by"), today)
        if target_date is None:
            return "When would you like it by? A month and year works, like 'June 2028'."
        if target_date <= today.isoformat():
            return "That date's already here: when would you like it by?"
    goals = budget.all_savings_goals()
    same = [g for g in goals if _clean_goal_words(g.name) == _clean_goal_words(name)]
    if same:
        return "You already have that one. " + describe(same[0], plan_for(same[0], _sources(budget), today))
    goal = budget.add_savings_goal(name[:1].upper() + name[1:], amount, target_date)
    return ("Started a savings goal. " + describe(goal, plan_for(goal, _sources(budget), today)) + note
            + " When you put money in, tell me ('I put $300 into the house goal') and I'll keep count; I never move "
              "money myself.")


def action_put_in(context, arguments: dict) -> str:
    """Assistant tool `add_to_savings_goal`: counts what he put into a goal (a negative amount for what he took
    out) and says where it stands; an unclear goal is asked about, nothing changes. No money moves."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return _NO_STORE
    amount = _number(arguments.get("amount"))
    if not amount:
        return "How much did you put in?"
    goal, question = find(budget.all_savings_goals(), str(arguments.get("goal") or ""))
    if goal is None:
        return question
    try:
        goal = budget.add_to_savings_goal(goal.goal_id, amount)
    except ValueError as error:
        return str(error)
    lead = "Counted. " if amount > 0 else "Taken out. "
    return lead + describe(goal, plan_for(goal, _sources(budget), _today()))


def action_list(context, arguments: dict) -> str:
    """Assistant tool `get_savings_goals`: his goals (or the one named), each with a month and a paycheck."""
    return say_all(context, str((arguments or {}).get("goal") or ""))


def screen_rows(context, today: date) -> list:
    """The Money screen's Goals tab: each goal with what's saved, to go, its percent, a line with a month and a
    paycheck by its date, whether it's behind an even pace, and its form values."""
    from core.money_actions import RECORDS
    from core.web_money import _values

    budget = getattr(context, "budget", None)
    if budget is None:
        return []
    sources, rows = _sources(budget), []
    for goal in budget.all_savings_goals():
        plan = plan_for(goal, sources, today)
        if plan["left"] <= 0:
            line = "reached"
        elif not goal.target_date:
            line = "no date yet"
        elif plan["past"]:
            line = f"its date ({when(goal.target_date)}) has passed"
        else:
            line = " · ".join(filter(None, (
                f"about {_up(plan['per_month'])} a month",
                f"{_up(plan['per_paycheck'])} a paycheck" if plan["per_paycheck"] else "",
                f"by {when(goal.target_date)}")))
        rows.append({"id": goal.goal_id, "name": goal.name, "saved": round(goal.saved, 2),
                     "target": round(goal.target_amount, 2), "left": plan["left"], "percent": plan["percent"],
                     "plan": line, "behind": plan["behind"] > 0.05 * float(goal.target_amount or 0),
                     "values": _values(RECORDS["savings_goal"], goal)})
    return rows
