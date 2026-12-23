"""
core.money_periods
====================

Money over a period, in code (the live sweep, 2026-11-26: "how much did I spend last month?" got "I don't have that
information", "my biggest expense category this year" a guess, "what did I make from the shop this month?" the fact
sheet's words). From his own records:

- `spent`: his household's spending in the period (entity "", core/budget_manager), with its three biggest
  categories;
- `biggest`: the biggest category in the period (this year when none is said);
- `shop_made`: the workshop ledger's revenue, expenses and profit in the period (core/ledger_manager).
- `sold_of`: one product's units sold and their money in the period ("how many birdhouses have I sold?").
- `sold_in`: everything sold in the period ("what did I sell at the market last week?", sweep 165): products by
  units with their money, other income by what it was for, and the total (`SOLD_ASK` is its question).
- `compare`: this month so far against last month at the same day, and last month whole, with the categories
  that moved most, or one category's (brainstorm round 19: "did I spend more this month than last month?" got "I
  don't have last month's spending").
- `best_sellers`: his products by units sold in the period (this year when none is said), from the ledger's sales
  tied to a product, with the money each brought in (the live sweep, 2026-11-26: "what's my best-selling product?"
  had been judged by what's in stock). `best_seller_id` is the top one this year, and `make_more` answers "make more
  of those" after it: a build of the recipe that makes it, put up for his yes.
- `cut_back`: "where can I cut back?" (the money-stress conversation check, 2026-11-26: the model had read out the
  bills due): the categories he chooses (never rent, insurance, taxes or a debt) this month against his usual, the
  biggest first, and the recurring bills he could look at again; from his records, no advice made up.
- `afford`: a purchase once against this month's logged income, spending and what's still due (never a bank
  balance: none is linked).
- `made`: everything he took in for the period (this month when none is said), his household income by where it
  came from and the shop's sales (the eighteenth live sweep, 2026-12-01: the business plan had said only the
  business's $0.00, and "where did it come from?" was "not available"); registered as money_made. "How much did I
  make selling eggs this year?" is the part from the thing named (`from_thing`): his income lines and the shop's
  sales whose name says it (a sweep, 2026-12-01: it went to the model); none that say it, said, with the whole.

`savings_rate`: what came in less what went out over the period, as a share of what came in ("what's my savings
rate?", a sweep, 2026-12-01).

`period(words, today)` reads "today", "yesterday", "this week", "last week", "this month", "last month", "this year",
"last year" and a month by name ("in October": the latest one not after today; "in March 2025" that year, said in
the label); (start, end, label) or None. `only_period` keeps the routes to asks whose rest is only a period.
Read only.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, timedelta
from typing import Optional

MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}


def period(words: str, today: date) -> Optional[tuple[date, date, str]]:
    """Pure logic. (start, end, label) for the period his words name, or None; a month with its year when he says
    one, and the year in the label when it isn't this one."""
    said = (words or "").lower()
    if re.search(r"\btoday\b", said):
        return today, today, "today"
    if re.search(r"\byesterday\b", said):
        day = today - timedelta(days=1)
        return day, day, "yesterday"
    monday = today - timedelta(days=today.weekday())
    if re.search(r"\bthis week\b", said):
        return monday, today, "this week"
    if re.search(r"\blast week\b", said):
        return monday - timedelta(days=7), monday - timedelta(days=1), "last week"
    if re.search(r"\bthis month\b", said):
        return today.replace(day=1), today, "this month"
    if re.search(r"\blast month\b", said):
        end = today.replace(day=1) - timedelta(days=1)
        return end.replace(day=1), end, f"last month ({end:%B})"
    if re.search(r"\bthis year\b|\bso far this year\b|\bytd\b", said):
        return today.replace(month=1, day=1), today, "this year"
    if re.search(r"\blast year\b", said):
        return date(today.year - 1, 1, 1), date(today.year - 1, 12, 31), f"last year ({today.year - 1})"
    named = re.search(r"\b(?:in|for|during) (" + "|".join(MONTHS) + r")(?:,? (\d{4}))?\b", said)
    if named:
        month = MONTHS[named.group(1)]
        year = int(named.group(2)) if named.group(2) else (today.year if month <= today.month else today.year - 1)
        last = calendar.monthrange(year, month)[1]
        label = calendar.month_name[month] + (f" {year}" if year != today.year else "")
        return date(year, month, 1), min(date(year, month, last), today), label
    return None


_PERIOD_WORDS = re.compile(r"\b(?:so far )?(?:today|yesterday|this week|last week|this month|last month|this year|"
                           r"last year|ytd|so far this year)\b|\b(?:in|for|during) (?:" + "|".join(MONTHS) +
                           r")(?:,? \d{4})?\b", re.I)
_FILLER = re.compile(r"\b(?:in total|in all|total|overall|altogether|so far|all|money|of my money|of our money|then|"
                     r"exactly|roughly|about|again|please|mia)\b|[,.!?]", re.I)


def only_period(rest: str) -> bool:
    """Pure logic. Whether what follows the question is a period and filler only ("last month", "so far this year"),
    never a place, a thing or a comparison ("at Costco last month", "this month vs last month": the Fable review)."""
    if re.search(r"\b(?:vs\.?|versus|compared|than|and)\b", rest or "", re.I):
        return False
    left = _FILLER.sub(" ", _PERIOD_WORDS.sub(" ", rest or ""))
    return not left.strip()


def _money(amount: float) -> str:
    """In his currency."""
    from core.region import money

    return money(amount)


def _in(label: str) -> str:
    """Pure logic. A period's label as said after "spent": "in November" for a month or a year said alone, else as it
    is ("this year", "last week"; sweep 339: "Nothing logged as spent November")."""
    if re.match(r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\d{4}\b", str(label or ""), re.I):
        return f"in {label}"
    return label


def spent(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """His household's spending in the period with its biggest three categories ("in November" for a month,
    `_in`), or None with no period said."""
    today = today or date.today()
    found = period(words, today)
    budget = getattr(context, "budget", None)
    if found is None:
        return None
    if budget is None:
        return "Your budget isn't on this MIA."
    start, end, label = found
    by = budget.total_expenses_by_category(start.isoformat(), end.isoformat(), entity_id="")
    total = sum(by.values())
    if not total:
        return f"Nothing logged as spent {_in(label)}. Tell me as you spend (\"I spent $30 on groceries\") and I'll keep count."
    top = sorted(by.items(), key=lambda kv: -kv[1])[:3]
    return (f"You spent {_money(total)} {_in(label)}. The most: " + ", ".join(f"{c} {_money(v)}" for c, v in top) + ".")


def savings_rate(context, words: str = "", today: Optional[date] = None) -> str:
    """For "what's my savings rate?": his household's income less what his household spent, over the period his words
    say (this year unless said), as a share of what came in (the shop's sales left out: its costs are its own); said
    with what's not counted (money not told to MIA), and never as a rate when no spending is logged."""
    today = today or date.today()
    start, end, label = period(words, today) or (today.replace(month=1, day=1), today, "this year")
    budget = getattr(context, "budget", None)
    if budget is None:
        return "Your budget isn't on this MIA."
    # the household's own income against its own spending: the shop's sales would come without the shop's costs
    s_iso, e_iso = start.isoformat(), end.isoformat()
    came = sum(float(i.amount or 0) for i in _household(budget.all_income()) if s_iso <= str(i.date)[:10] <= e_iso)
    out = sum(budget.total_expenses_by_category(s_iso, e_iso, entity_id="").values())
    if not came:
        return (f"Nothing logged as coming in {label}, so there's no rate to work out. Tell me your pay as it comes "
                f"(\"got paid {_money(1200)}\") and I'll keep it.")
    if not out:  # nothing spent logged is no 100% rate: the spending just isn't told to MIA
        return (f"{_money(came)} came in {label}, but no spending is logged, so a rate would only be a guess. Tell me "
                f"as you spend (\"I spent {_money(30)} on groceries\") or import a bank statement, and I'll work it out.")
    kept = came - out
    rate = kept / came * 100
    how = ("a strong rate" if rate >= 20 else "a start" if rate >= 5 else "about breaking even" if rate > -5 else
           "more out than in")
    return (f"{label[:1].upper() + label[1:]}: {_money(came)} came in and {_money(out)} went out, so you kept "
            f"{_money(kept)}: a savings rate of {rate:.0f}% ({how}). That's what's logged; money not told to me isn't "
            "in it.")


def biggest(context, words: str, today: Optional[date] = None) -> str:
    """The biggest household spending category in the period (this year when none is said; a month said alone as
    "in November", `_in`)."""
    today = today or date.today()
    start, end, label = period(words, today) or (today.replace(month=1, day=1), today, "this year")
    budget = getattr(context, "budget", None)
    if budget is None:
        return "Your budget isn't on this MIA."
    by = budget.total_expenses_by_category(start.isoformat(), end.isoformat(), entity_id="")
    if not by or not sum(by.values()):
        return f"Nothing logged as spent {_in(label)} yet, so there's no biggest category to say."
    ranked = sorted(by.items(), key=lambda kv: -kv[1])
    total = sum(by.values())
    first, amount = ranked[0]
    then = f" Next: {ranked[1][0]} ({_money(ranked[1][1])})." if len(ranked) > 1 else ""
    return (f"Your biggest category {label} is {first}: {_money(amount)}, {round(100 * amount / total)}% of the "
            f"{_money(total)} you spent.{then}")


def shop_made(context, words: str, today: Optional[date] = None) -> str:
    """The workshop's revenue, expenses and profit in the period (this month when none is said)."""
    today = today or date.today()
    start, end, label = period(words, today) or (today.replace(day=1), today, "this month")
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    s, e = start.isoformat(), end.isoformat()
    revenue, expenses = ledger.total_revenue(s, e), ledger.total_expenses(s, e)
    if not revenue and not expenses:
        return f"No sales or shop costs logged {label}. Tell me when you sell (\"I sold 2 cutting boards for $80\")."
    net = revenue - expenses
    return (f"The shop {label}: {_money(revenue)} in sales, {_money(expenses)} in costs, "
            + (f"{_money(net)} profit." if net >= 0 else f"{_money(-net)} behind."))


def _sources(context, start: date, end: date) -> list:
    """(source, amount) of the money he took in between the days, largest first: his household income by category
    (an "Other" line by what it was, "Egg sales: 3 dozen" as Egg sales) and the shop's sales."""
    got: dict = {}
    budget = getattr(context, "budget", None)
    if budget is not None:
        s, e = start.isoformat(), end.isoformat()
        for entry in budget.all_income():
            if entry.entity_id or not (s <= str(entry.date)[:10] <= e):
                continue
            name = entry.category or "Other"
            if name == "Other" and entry.description:
                name = entry.description.split(":")[0].strip()[:40] or name
            got[name] = got.get(name, 0.0) + float(entry.amount or 0)
    ledger = getattr(context, "ledger", None)
    if ledger is not None:
        revenue = ledger.total_revenue(start.isoformat(), end.isoformat())
        if revenue:
            got["the shop's sales"] = got.get("the shop's sales", 0.0) + revenue
    return sorted(((k, v) for k, v in got.items() if v), key=lambda kv: -kv[1])


# "selling eggs", "from the eggs", "on firewood": the thing the money came from, before any period
_FROM_THING = re.compile(r"\b(?:selling|from selling|from|on|off)\s+(?:my |the |our |all (?:my |the |our )?)?"
                         r"(?P<thing>[a-z][a-z' -]{1,30}?)(?=\s+(?:this|last|so far|today|yesterday|in (?:19|20|"
                         r"january|february|march|april|may|june|july|august|september|october|november|december))\b|"
                         r"\s*[?.!]*\s*$)", re.I)
# his pay is the whole answer's, never a thing; nor "on the side", "on average", "on top of", "off of the sale"
_NOT_A_THING = re.compile(r"^(?:it|that|this|them|those|side|month|year|week|hour|average|total|job|work|paycheck|"
                          r"salary|wages)$|^(?:of|top|top of)\b", re.I)


# the thing as the subject: "how much did the eggs make this year?" (a sweep, 2026-12-01: it went to the model)
_THING_MADE = re.compile(r"\bhow much (?:money )?(?:did|have|has) (?:my |the |our )?(?P<thing>[a-z][a-z' -]{1,30}?) "
                         r"(?:make|made|bring in|brought in|earn|earned|take in|taken in)\b", re.I)


def from_thing(words: str) -> str:
    """Pure logic. The thing his words say the money came from ("how much did I make selling eggs this year?" or
    "how much did the eggs make this year?" -> "eggs"), or "" (never "I" or "we")."""
    subject = _THING_MADE.search(str(words or ""))
    if subject and subject.group("thing").lower() not in ("i", "we", "you", "i have", "we have"):
        thing = subject.group("thing").strip().lower()
        return "" if _NOT_A_THING.search(thing) else thing
    found = _FROM_THING.search(str(words or ""))
    thing = found.group("thing").strip().lower() if found else ""
    return "" if _NOT_A_THING.search(thing) else thing


def says_thing(thing: str) -> "re.Pattern":
    """Pure logic. A whole-word pattern for the thing and its singular ("eggs" finds "Egg sales", never "Eggplant";
    "bees" never "Beef"): a trailing "s" comes off (an "oes" word's "es"), then an optional "s" or "es" goes back on,
    matched as whole words."""
    words = thing.split()
    last = words[-1] if words else thing
    if len(last) > 4 and last.endswith("oes"):
        last = last[:-2]  # tomatoes, potatoes
    elif len(last) > 3 and last.endswith("s") and not last.endswith("ss"):
        last = last[:-1]
    stem = " ".join([*words[:-1], last]) if words else last
    return re.compile(r"\b" + re.escape(stem) + r"(?:e?s)?\b", re.I)


def _thing_rows(context, thing: str, start: date, end: date) -> list:
    """(name, amount) of his income lines and the shop's sales between the days whose name says `thing` (its
    singular too, whole words: "egg" in "Egg sales", "Sold Farm-fresh eggs", never "Eggplant", `says_thing`)."""
    says = says_thing(thing)
    got: dict = {}
    s, e = start.isoformat(), end.isoformat()
    budget = getattr(context, "budget", None)
    if budget is not None:
        for entry in budget.all_income():
            if entry.entity_id or not (s <= str(entry.date)[:10] <= e):
                continue
            name = entry.description.split(":")[0].strip()[:40] if entry.description else (entry.category or "")
            if says.search(f"{entry.category or ''} {entry.description or ''}"):
                got[name or thing] = got.get(name or thing, 0.0) + float(entry.amount or 0)
    ledger = getattr(context, "ledger", None)
    if ledger is not None:
        for entry in ledger.all_revenue():
            if not (s <= str(entry.date)[:10] <= e) or not says.search(entry.description or ""):
                continue
            name = re.sub(r"^Sold\s+", "", entry.description or "")[:40] or thing
            got[name] = got.get(name, 0.0) + float(entry.amount or 0)
    return sorted(((k, v) for k, v in got.items() if v), key=lambda kv: -kv[1])


_ALL_SALES = re.compile(r"^(?:my |the |our )?(?:sales?|selling|selling things|the shop|my shop|shop sales|the business)$",
                        re.I)


def made(context, words: str = "", today: Optional[date] = None, every: bool = False) -> str:
    """For "how much money did I make this month?": everything he took in for the period (this month when none is
    said), household income and the shop's sales, with where the most came from (`every`: each source, for "where did
    it come from?"); with a thing named ("selling eggs"), the part from it (`from_thing`), else that none says it and
    the whole; "sales" said alone, sweep 288: every sale, the shop's with them)."""
    today = today or date.today()
    start, end, label = period(words, today) or (today.replace(day=1), today, "this month")
    thing = "" if every else from_thing(words)
    if thing and _ALL_SALES.match(thing):
        # "how much have I made from sales this month?" (sweep 288): every sale, the shop's and income named a sale
        rows = [(k, v) for k, v in _sources(context, start, end) if k == "the shop's sales"]
        rows += [(k, v) for k, v in _thing_rows(context, "sales", start, end)]
        total = sum(v for _k, v in rows)
        if total:
            return (f"From sales {label}: {_money(total)}. That's every sale logged; a sale that wasn't told to me "
                    "isn't in it.")
    if thing:
        mine = _thing_rows(context, thing, start, end)
        if mine:
            total = sum(v for _k, v in mine)
            parts = f" ({', '.join(f'{k} {_money(v)}' for k, v in mine[:3])})" if len(mine) > 1 else ""
            return (f"From {thing} {label}: {_money(total)}{parts}. That's the income and sales logged with "
                    f"{thing} in their name; a sale that wasn't told to me isn't in it.")
        rows = _sources(context, start, end)
        whole = (f" All you took in {label}: {_money(sum(v for _k, v in rows))}, the most from "
                 f"{rows[0][0]}." if rows else "")
        return (f"Nothing logged {label} says {thing}.{whole} Tell me each sale (\"sold 3 dozen eggs for "
                f"{_money(15)}\") and I'll count it.")
    rows = _sources(context, start, end)
    if not rows:
        return (f"Nothing logged as coming in {label}: no income and no sales. Tell me as it comes (\"got paid "
                f"{_money(1200)}\", \"sold 3 dozen eggs for {_money(15)}\") and I'll keep count.")
    total = sum(v for _k, v in rows)
    shown = rows if every else rows[:3]
    out = (f"You took in {_money(total)} {label}" if not every else f"Where the {_money(total)} {label} came from") \
        + ": " + ", ".join(f"{k} {_money(v)}" for k, v in shown)
    if not every and len(rows) > 3:
        out += f", and {len(rows) - 3} more"
    return out + ". That's what's logged; money that came in without being told to me isn't in it."


def _made_tool(context, arguments: dict) -> str:
    """Tool money_made: what he took in for the period his words say."""
    return made(context, str(arguments.get("question") or ""))


def compare(context, category: str = "", today: Optional[date] = None) -> str:
    """This month so far against last month to the same day (a month half gone never against a whole one), with last
    month's whole said beside it; for every category, the two that moved most; for one (`category`, a budget
    category's name), only its own; nothing yet this month said as that. From his household's expenses."""
    today = today or date.today()
    budget = getattr(context, "budget", None)
    if budget is None:
        return "Your budget isn't on this MIA."
    start = today.replace(day=1)
    last_end = start - timedelta(days=1)
    last_start = last_end.replace(day=1)
    same_day = last_start.replace(day=min(today.day, last_end.day))

    def by(a: date, b: date) -> dict:
        """Spending per category from a to b."""
        found = budget.total_expenses_by_category(a.isoformat(), b.isoformat(), entity_id="")
        return {c: v for c, v in found.items() if not category or c == category}

    now, then, whole = by(start, today), by(last_start, same_day), by(last_start, last_end)
    what = f"on {category} " if category else ""
    a, b, w = sum(now.values()), sum(then.values()), sum(whole.values())
    if not a and not w:
        return f"Nothing logged as spent {what}this month or last, so there's nothing to compare yet."
    if not w:
        return f"You've spent {_money(a)} {what}this month; nothing's logged {what}for {last_start:%B} to compare."
    day = f"{last_start:%B} {same_day.day}"
    if not a:
        head = f"Nothing logged {what}this month yet; by {day} it was {_money(b)}."
    elif abs(a - b) < 0.005:
        head = f"About the same: {_money(a)} {what}this month so far, and {_money(b)} by {day}."
    else:
        word = "more" if a > b else "less"
        head = (f"{_money(abs(a - b))} {word}: {_money(a)} {what}this month so far, against {_money(b)} by {day}.")
    head += f" All of {last_start:%B} came to {_money(w)}."
    if category:
        return head
    moved = sorted(set(now) | set(then), key=lambda c: -abs(now.get(c, 0) - then.get(c, 0)))
    moved = [c for c in moved if abs(now.get(c, 0) - then.get(c, 0)) >= 1][:2]
    if moved:
        head += " Moved most: " + ", ".join(
            f"{c} ({'up' if now.get(c, 0) > then.get(c, 0) else 'down'} {_money(abs(now.get(c, 0) - then.get(c, 0)))})"
            for c in moved) + "."
    return head


def best_seller_id(context, today: Optional[date] = None) -> Optional[str]:
    """His best-selling product this year by units (as `best_sellers` counts them), or None."""
    today = today or date.today()
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return None
    s, e = today.replace(month=1, day=1).isoformat(), today.isoformat()
    units: dict = {}
    for entry in ledger.all_revenue():
        if entry.product_id and (entry.quantity_sold or 0) > 0 and s <= (entry.date or "")[:10] <= e:
            units[entry.product_id] = units.get(entry.product_id, 0) + (entry.quantity_sold or 0)
    return max(units, key=units.get) if units else None


def make_more(context, today: Optional[date] = None) -> str:
    """For "make more of those" after his best seller: a build of the recipe that makes it (`craft.start`) put up for
    his yes, with what's short for it; or why it can't (no recipe makes it)."""
    from core.actions import ActionError

    pid = best_seller_id(context, today)
    if pid is None:
        return "No sales tied to a product this year, so I don't know which to make more of: name it."
    book, actions = getattr(context, "craft_recipes", None), getattr(context, "actions", None)
    recipe = next((r for r in (book.all_recipes() if book is not None else []) if r.product_id == pid), None)
    products = getattr(context, "products", None)
    product = products.get_product(pid) if products is not None and hasattr(products, "get_product") else None
    name = getattr(product, "name", "") or "your best seller"
    if recipe is None:
        return (f"No Workshop recipe makes {name} yet: save one (its materials, hours and what a batch makes) and "
                "I'll start a build of it, with what you're short.")
    if actions is None:
        return f"Start a build of {recipe.name} on its Workshop page."
    try:
        card = actions.propose(context, "craft.start", {"recipe_id": recipe.recipe_id, "times": 1})
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def best_sellers(context, words: str = "", today: Optional[date] = None) -> str:
    """His products by units sold in the period (this year when none is said), the money each brought in beside it,
    from the ledger's sales tied to a product with a count; the top three. Stock is never taken for sales, and a month
    is said "in October"."""
    today = today or date.today()
    start, end, label = period(words, today) or (today.replace(month=1, day=1), today, "this year")
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    s, e = start.isoformat(), end.isoformat()
    units, money_in = {}, {}
    said_when = label if label.split()[0].lower() in ("this", "last", "today", "yesterday", "so") else f"in {label}"
    for entry in ledger.all_revenue():
        if entry.product_id and (entry.quantity_sold or 0) > 0 and s <= (entry.date or "")[:10] <= e:
            units[entry.product_id] = units.get(entry.product_id, 0) + (entry.quantity_sold or 0)
            money_in[entry.product_id] = money_in.get(entry.product_id, 0) + (entry.amount or 0)
    if not units:
        return (f"No sales tied to a product {said_when}, so I can't say what sells best. Tell me when you sell (\"I sold "
                f"2 cutting boards for $80\") and I'll keep count.")
    products = getattr(context, "products", None)

    def name(pid: str) -> str:
        """The product's name, or that it's no longer on the list."""
        found = products.get_product(pid) if products is not None and hasattr(products, "get_product") else None
        return found.name if found is not None else "a product no longer listed"

    ranked = sorted(units, key=lambda pid: (-units[pid], -money_in[pid]))
    said = [f"{name(pid)}: {units[pid]:g} sold, {_money(money_in[pid])}" for pid in ranked[:3]]
    return f"Your best seller {said_when} is " + said[0] + (". Then " + "; ".join(said[1:]) if len(said) > 1 else "") + "."


def sold_of(context, product, words: str = "", today: Optional[date] = None) -> str:
    """For "how many birdhouses have I sold?" (a whole-turn sweep, 2026-12-03: it went to the model): one product's
    units sold in the period (this year when none is said; "ever" or "so far" is all of them) and what they brought in,
    from the ledger's sales tied to it, as `best_sellers` counts them."""
    today = today or date.today()
    ever = bool(re.search(r"\b(?:ever|so far|all time|in total|altogether)\b", words or "", re.I)) and not period(
        words, today)
    start, end, label = (None, today, "so far") if ever else (
        period(words, today) or (today.replace(month=1, day=1), today, "this year"))
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    s, e = (start.isoformat() if start else ""), end.isoformat()
    units, money_in = 0.0, 0.0
    for entry in ledger.all_revenue():
        if entry.product_id == product.product_id and (entry.quantity_sold or 0) > 0 and s <= (entry.date or "")[:10] <= e:
            units += entry.quantity_sold or 0
            money_in += entry.amount or 0
    said_when = label if label.split()[0].lower() in ("this", "last", "today", "yesterday", "so") else f"in {label}"
    if not units:
        return (f"No {product.name} sales logged {said_when}. Tell me when you sell one (\"I sold 2 {product.name.lower()}s "
                f"for {_money(80)}\") and I'll keep count.")
    return f"{units:g} {product.name} sold {said_when}, {_money(money_in)} in all."


SOLD_ASK = re.compile(r"^\s*(?:hey mia,? )?what (?:(?:did|have) (?:i|we) (?:sell|sold)|(?:has |items? |things? )?sold)(?: at (?:the )?(?:farmers'? )?(?:market|"
                      r"shop|stand|sale|fair))?(?P<when> (?:today|yesterday|this (?:week|month|year)|last (?:week|month|"
                      r"year)|in (?:january|february|march|april|may|june|july|august|september|october|november|"
                      r"december)(?: \d{4})?))\s*[?.!]*\s*$", re.I)  # "what sold this week" too (sweep 297)


def sold_in(context, words: str, today: Optional[date] = None) -> str:
    """For "what did I sell at the market last week?" (sweep 165, 2026-12-07: it went to the model): every sale the
    ledger holds for the period said, products by units with what they brought in, then other income by what it was
    for, biggest first, and the total. Only revenue: money moved between his own accounts is never in the ledger."""
    today = today or date.today()
    found = period(words, today)
    if found is None:
        return "Which time: today, last week, this month?"
    start, end, label = found
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    s, e = start.isoformat(), end.isoformat()
    said_when = label if label.split()[0].lower() in ("this", "last", "today", "yesterday", "so") else f"in {label}"
    rows = [x for x in ledger.all_revenue() if s <= (x.date or "")[:10] <= e]
    if not rows:
        return (f"No sales logged {said_when}. Tell me as you sell (\"sold 3 dozen eggs for {_money(15)}\") and I'll "
                "keep them.")
    products = getattr(context, "products", None)
    units, money_in, other = {}, {}, {}
    for x in rows:
        if x.product_id and (x.quantity_sold or 0) > 0:
            units[x.product_id] = units.get(x.product_id, 0) + (x.quantity_sold or 0)
            money_in[x.product_id] = money_in.get(x.product_id, 0) + (x.amount or 0)
        else:
            what = (x.description or "other income").strip()
            other[what] = other.get(what, 0) + (x.amount or 0)

    def name(pid: str) -> str:
        """The product's name, or that it's no longer on the list."""
        got = products.get_product(pid) if products is not None and hasattr(products, "get_product") else None
        return got.name if got is not None else "a product no longer listed"

    parts = [f"{units[p]:g} {name(p)} ({_money(money_in[p])})" for p in sorted(units, key=lambda p: -money_in[p])]
    parts += [f"{w} ({_money(a)})" for w, a in sorted(other.items(), key=lambda kv: -kv[1])]
    total = sum(x.amount or 0 for x in rows)
    shown = parts[:8]
    more = f", and {len(parts) - 8} more" if len(parts) > 8 else ""
    return f"You sold {said_when}: " + "; ".join(shown) + more + f". {_money(total)} in all."


FIXED = {"Mortgage/Rent", "Insurance", "Taxes", "Bank Fees", "Medical", "Debt Payment"}  # never a cut
_PER_MONTH = {"weekly": 52 / 12, "biweekly": 26 / 12, "monthly": 1, "quarterly": 1 / 3, "yearly": 1 / 12}


def cut_back(context, today: Optional[date] = None) -> str:
    """Where his money goes that he chooses: this month's spending so far by category (never a fixed cost or a debt
    payment, `FIXED`), each against its usual by this day of the month (the average of the last three months with
    spending), the three biggest; then his recurring household bills outside the fixed costs (subscriptions, the
    phone), biggest a month first."""
    today = today or date.today()
    budget = getattr(context, "budget", None)
    if budget is None:
        return "Your budget isn't on this MIA."
    first = today.replace(day=1)
    now = {c: v for c, v in budget.total_expenses_by_category(first.isoformat(), today.isoformat(), entity_id="").items()
           if c not in FIXED and v > 0}
    usual: dict = {}
    end = first - timedelta(days=1)
    months = 0
    for _ in range(3):
        start = end.replace(day=1)
        got = budget.total_expenses_by_category(start.isoformat(), end.isoformat(), entity_id="")
        if got:
            months += 1
            for c, v in got.items():
                usual[c] = usual.get(c, 0) + v
        end = start - timedelta(days=1)
    parts = []
    if now:
        top = sorted(now.items(), key=lambda kv: -kv[1])[:3]
        days_in = calendar.monthrange(today.year, today.month)[1]
        share = today.day / days_in  # this month so far against the usual by now, never a whole month
        said = []
        for c, v in top:
            line = f"{c} {_money(v)}"
            if months and usual.get(c):
                by_now = usual[c] / months * share
                line += f" (usually about {_money(by_now)} by now)" if today.day < days_in else \
                    f" (usually {_money(usual[c] / months)} a month)"
            said.append(line)
        parts.append("Where your money goes that you choose, this month so far: " + "; ".join(said) + ".")
    bills = [b for b in _household(budget.all_bills() if hasattr(budget, "all_bills") else [])
             if b.recurrence and b.category not in FIXED and float(b.amount or 0) > 0]
    if bills:
        bills.sort(key=lambda b: -float(b.amount) * _PER_MONTH.get(str(b.recurrence).lower(), 1))  # per month
        parts.append("Recurring bills to look at again: " + "; ".join(
            f"{b.name} {_money(float(b.amount))} {str(b.recurrence).lower()}" for b in bills[:5]) + ".")
    if not parts:
        return ("Nothing logged yet that I could point to: tell me as you spend (\"I spent $30 on groceries\") and "
                "I'll show you where it goes.")
    return " ".join(parts) + (" Rent, insurance, taxes, medical costs, bank fees and your debt payments are left out: "
                              "those aren't cuts.")


def afford(context, amount: Optional[float], today: Optional[date] = None) -> str:
    """For "can I afford a $500 purchase this month?" (the live sweep, 2026-11-26: "you can afford it ... you have the
    full $0.00 available"): this month's household income (logged, plus what's expected by its end) less its
    household spending and what's still due by its end (a bill already paid this month never twice, a debt's
    minimum not paid this month counted, a bill not marked paid counted once, never every missed month), against the
    amount; with no income logged or expected, that it can't be told (no bank balance is linked), and what's still
    due. A purchase once; a monthly cost is the afford plan's (the freedom date). The Fable review (2026-11-26) found
    an early-paid bill counted twice, a passed minimum dropped, business income counted and an overrun said as $0.
    With `amount` None it's "how much is left this month?" (the money conversation check, 2026-11-26: the model had
    made up a $4,900 to start from): what's left after what's due, from the same records."""
    from core import money_ahead

    today = today or date.today()
    budget = getattr(context, "budget", None)
    if budget is None:
        return "Your budget isn't on this MIA."
    month = today.strftime("%Y-%m")
    first = today.replace(day=1).isoformat()
    income = budget.total_income(first, today.isoformat(), entity_id="")
    spent = sum(budget.total_expenses_by_category(first, today.isoformat(), entity_id="").values())
    end = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    bills, incomes, debts = (_household(r) for r in money_ahead._records(context))
    paid_now = {b.name for b in bills if str(getattr(b, "last_paid_date", "") or "").startswith(month)}
    moves = money_ahead.flows(bills, incomes, debts, today, 6)
    due = [m for m in moves if m["amount"] < 0 and m["day"] <= end and m["note"] != "overdue"
           and m["what"] not in paid_now]  # paid ahead of its day this month: already in what's spent
    for d in debts:  # a minimum whose day has passed this month, not paid: flows has only next month's
        name = f"{d.name} minimum"
        if float(d.minimum_payment or 0) > 0 and float(d.balance or 0) > 0 and \
                not str(d.last_payment_date or "").startswith(month) and all(m["what"] != name for m in due) and \
                not any(d.name.lower() in b.name.lower() or b.name.lower() in d.name.lower() for b in bills):
            due.append({"day": today, "amount": -float(d.minimum_payment), "what": name, "note": ""})
    expected = [m for m in moves if m["amount"] > 0 and today < m["day"] <= end and m["note"] != "late"]
    coming = sum(m["amount"] for m in expected)
    late_amounts = {}
    for m in moves:
        if m["note"] == "overdue":
            late_amounts.setdefault(m["what"], -m["amount"])  # each counted once, never every missed month
    owed = sum(-m["amount"] for m in due) + sum(late_amounts.values())
    names = ", ".join(dict.fromkeys(m["what"] for m in due))
    nth = "st" if end.day == 31 else "th"  # a month ends on the 28th, 29th, 30th or 31st
    still = f" Still due by the {end.day}{nth}: {_money(sum(-m['amount'] for m in due))} ({names})." if due else ""
    if late_amounts:
        still += (f" Not marked paid yet: {', '.join(late_amounts)}, {_money(sum(late_amounts.values()))} "
                  f"(each counted once).")
    if not income and not coming:
        return (f"I can't tell from your records: no income is logged this month, and no bank balance is linked, so I "
                f"don't know what you have.{still} Log your pay as it comes in (\"I got paid $1,200\") and I'll work it "
                f"out.")
    left = income + coming - spent - owed
    if amount is None:
        verdict = (f"From what's logged, {_money(left)} is left this month after what's due." if left >= 0 else
                   f"From what's logged, this month is {_money(-left)} over after what's due.")
    elif left >= amount:
        verdict = f"From what's logged, {_money(amount)} fits: {_money(left)} is left after what's due."
    elif left >= 0:
        verdict = f"From what's logged, it doesn't fit: {_money(left)} is left after what's due, {_money(amount - left)} short."
    else:
        verdict = f"From what's logged, it doesn't fit: you're already {_money(-left)} over before it."
    expect = (f" That counts {_money(coming)} still expected ({', '.join(dict.fromkeys(m['what'] for m in expected))})."
              if coming else "")
    return (f"{verdict} This month: {_money(income)} in, {_money(spent)} spent.{expect}{still} That's from your "
            f"records, not a bank balance.")


def _household(records: list) -> list:
    """Only the household's own records (entity_id ""): a business's bills, income and debts are its own."""
    return [r for r in records if not getattr(r, "entity_id", "")]


def register_money_made_actions(registry) -> None:
    """Registers money_made (what he took in for a period) and savings_rate (what he kept of it), read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="money_made", domain="budget",
        description="How much money he took in for a period (this month by default): household income and the shop's "
                    "sales, by where it came from.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_made_tool, prompt_arg="question",
        trigger_phrases=("how much money did i make", "how much did i make", "how much did i earn",
                         "how much came in"),
    ))
    registry.register(AssistantAction(
        name="savings_rate", domain="budget",
        description="His savings rate for a period (this year by default): what came in less what went out, as a "
                    "share of what came in.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: savings_rate(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("savings rate", "how much am i saving", "what percent am i saving"),
    ))
