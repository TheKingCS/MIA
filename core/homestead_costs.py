"""
core.homestead_costs
=======================

Finance #2 (2026-09-28): what the owner's homestead builds and tools
actually cost. The owner asked for MIA to "help me manage my homestead
I am building and the costs associated with my tools, and builds."

**Connects what already exists instead of adding a parallel ledger.**
Builds are Projects (core/project_manager.py: the greenhouse, the
walipini, the fence), tools and equipment are Maintenance assets
(core/maintenance_manager.py: the mower, the chainsaw, a drill), and
money out is Budget expenses (core/budget_manager.py). The only new
data is the links: an expense can name the build (`project_id`) and/or
the tool (`asset_id`) it was for, a build can have a `budget`, and a
tool a `purchase_price`. Everything below is computed from those on
demand, never stored, so a Plaid-imported or hand-entered expense
counts the moment it's tagged.

The Workshop pipeline (Materials → Jobs → Products → Ledger) was the
first idea for this and was deliberately not used: it models making
products to sell, and a greenhouse build or a drill fits it badly.

**Cost of ownership** of a tool = what was paid for it + everything
spent on it since (parts, repairs, fuel, maintenance). The expense
that bought it is flagged `asset_purchase`, so the purchase counts
once. With engine-hour readings, it's also a **cost per hour**, which
is what the mower business-use write-off (Finance #3) builds on.

**The homestead's spending, all of it** (`spent`, `say_spent`): Money's expenses in its categories
(`HOMESTEAD_CATEGORIES`), or tagged to a build or a tool and not groceries, fuel or the house's bills (`NOT_HOMESTEAD`),
for this year, last year, this month or last month (`period`), by category and by build, with the flock book's feed
beyond what Money has (a bag logged in both counted once).

**One thing's spending for a period** (`asset_named`, `asset_spent`, `say_asset_spent`): "how much did I spend on
the truck this year?" is the expenses tagged to the asset his words name (its gas from his fill-ups, its repairs), by
category, its purchase left out (a sweep, 2026-12-01: the money plan's model had it).
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from core.region import money

TOOL_PURCHASE_CATEGORY = "Tools & Equipment"


@dataclass
class BuildCost:
    """What a build (project) has cost, worked out now from the expenses tagged to it: the budget and spent, spending
    by category (largest first), the tools bought for it, how many expenses and the latest one's date.
    """
    project_id: str
    name: str
    status: str
    budget: float
    spent: float
    by_category: dict[str, float] = field(default_factory=dict)
    tools_bought: list[str] = field(default_factory=list)
    expense_count: int = 0
    last_expense_date: str = ""

    @property
    def remaining(self) -> Optional[float]:
        """Budget left (negative when over), or None with no budget."""
        return round(self.budget - self.spent, 2) if self.budget > 0 else None

    @property
    def percent_used(self) -> Optional[float]:
        """How much of the budget is spent, as a percent, or None with no budget."""
        return round(100 * self.spent / self.budget, 1) if self.budget > 0 else None


@dataclass
class ToolCost:
    """What a tool (asset) has cost, worked out now: its purchase price, upkeep (the other expenses tagged to it) by
    category, its hours, and the builds it was bought for.
    """
    asset_id: str
    name: str
    category: str
    purchase_price: float
    upkeep: float
    by_category: dict[str, float] = field(default_factory=dict)
    hours: Optional[float] = None
    for_builds: list[str] = field(default_factory=list)

    @property
    def total(self) -> float:
        """Purchase price plus upkeep."""
        return round(self.purchase_price + self.upkeep, 2)

    @property
    def cost_per_hour(self) -> Optional[float]:
        """Total over hours, or None when no hours are known."""
        return round(self.total / self.hours, 2) if self.hours else None


def _money(value: float) -> str:
    """An amount in the person's currency, with no .00 on whole amounts."""
    return f"{money(value, ',.2f')}".replace(".00", "")


# ---------------------------------------------------------------------------
# Builds
# ---------------------------------------------------------------------------


def build_cost(context, project) -> BuildCost:
    """A project's BuildCost from the budget's expenses tagged to it; the tools bought are the asset purchases
    among them whose asset still exists.
    """
    expenses = [e for e in context.budget.all_expenses() if e.project_id == project.project_id]
    by_category: dict[str, float] = defaultdict(float)
    for e in expenses:
        by_category[e.category] += e.amount
    tools = []
    if context.maintenance is not None:
        for e in expenses:
            if e.asset_purchase and e.asset_id:
                asset = context.maintenance.get_asset(e.asset_id)
                if asset is not None:
                    tools.append(asset.name)
    return BuildCost(
        project_id=project.project_id, name=project.name, status=project.status,
        budget=project.budget, spent=round(sum(e.amount for e in expenses), 2),
        by_category={k: round(v, 2) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])},
        tools_bought=tools, expense_count=len(expenses),
        last_expense_date=max((e.date for e in expenses), default=""),
    )


def all_build_costs(context) -> list[BuildCost]:
    """Every project with a budget or any tagged spending, biggest spend first."""
    if context.projects is None or context.budget is None:
        return []
    costs = [build_cost(context, p) for p in context.projects.all_projects()]
    return sorted((c for c in costs if c.budget > 0 or c.expense_count), key=lambda c: -c.spent)


def describe_build(cost: BuildCost) -> str:
    """Pure logic: one or two spoken sentences."""
    if cost.expense_count == 0:
        text = f"Nothing's been spent on {cost.name} yet"
        return text + (f"; the budget is {_money(cost.budget)}." if cost.budget > 0 else ".")
    text = f"You've spent {_money(cost.spent)} on {cost.name}"
    if cost.budget > 0:
        if cost.remaining >= 0:
            text += f", {cost.percent_used:g}% of the {_money(cost.budget)} budget, with {_money(cost.remaining)} left"
        else:
            text += f", {_money(-cost.remaining)} over the {_money(cost.budget)} budget"
    text += "."
    top = list(cost.by_category.items())[:3]
    if len(top) > 1:
        text += " Biggest costs: " + ", ".join(f"{cat.lower()} {_money(amount)}" for cat, amount in top) + "."
    if cost.tools_bought:
        text += f" Tools bought for it: {', '.join(cost.tools_bought)}."
    return text


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


def hour_readings(context, asset) -> list[tuple[str, float]]:
    """Every engine-hour reading for the asset as (timestamp, value),
    oldest first: its own hour meter plus any runtime (hours-based)
    maintenance task's readings."""
    maintenance = context.maintenance
    readings = []
    for meter in maintenance.asset_meter_names(asset.asset_id):
        if "hour" in meter.lower():
            readings += maintenance.asset_readings(asset.asset_id, meter)
    for task in maintenance.tasks_for_asset(asset.asset_id):
        if task.trigger_type == "runtime":
            readings += maintenance.readings_for_task(task.task_id)
    return sorted(((r.timestamp or "", float(r.value)) for r in readings), key=lambda pair: pair[0])


def current_hours(context, asset) -> Optional[float]:
    """The asset's latest (highest) engine-hour reading. None without readings."""
    values = [value for _, value in hour_readings(context, asset)]
    return max(values) if values else None


def tool_cost(context, asset) -> ToolCost:
    """An asset's ToolCost: the purchase counts once (the recorded price or the purchase expenses, whichever is more),
    the rest is upkeep; hours come from the data logger when it's wired.
    """
    tagged = [e for e in context.budget.all_expenses() if e.asset_id == asset.asset_id]
    purchases = sum(e.amount for e in tagged if e.asset_purchase)
    upkeep_entries = [e for e in tagged if not e.asset_purchase]
    by_category: dict[str, float] = defaultdict(float)
    for e in upkeep_entries:
        by_category[e.category] += e.amount
    builds = []
    if context.projects is not None:
        for e in tagged:
            if e.asset_purchase and e.project_id:
                project = context.projects.get_project(e.project_id)
                if project is not None:
                    builds.append(project.name)
    hours = None
    try:
        hours = current_hours(context, asset)
    except AttributeError:
        pass  # no data logger wired (tests, headless)
    return ToolCost(
        asset_id=asset.asset_id, name=asset.name, category=asset.category,
        # The purchase counts once: the recorded price, or the purchase
        # expense if the price was never filled in.
        purchase_price=round(max(asset.purchase_price, purchases), 2),
        upkeep=round(sum(e.amount for e in upkeep_entries), 2),
        by_category={k: round(v, 2) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])},
        hours=hours, for_builds=builds,
    )


def all_tool_costs(context) -> list[ToolCost]:
    """Every asset with a known price or any tagged spending, costliest first."""
    if context.maintenance is None or context.budget is None:
        return []
    costs = [tool_cost(context, a) for a in context.maintenance.all_assets()]
    return sorted((c for c in costs if c.total > 0), key=lambda c: -c.total)


_STOP = {"the", "my", "our", "old", "new", "and", "a", "an", "his", "her", "of", "on", "for", "this", "last", "year",
         "month", "week", "spend", "spent", "did", "have", "how", "much", "i", "we"}


def asset_named(context, words: str):
    """The one asset of his his words name by whole words ("the truck", "my mower"): its whole name said, or every word
    said in its name ("fishing gear" is never the Fishing Rod), the one with the most of its name said; None when
    none, or two alike."""
    maintenance = getattr(context, "maintenance", None)
    said = set(re.findall(r"[a-z0-9][a-z0-9-]*", str(words or "").lower())) - _STOP
    scored = []
    for asset in (maintenance.all_assets() if maintenance is not None else []):
        own = [w for w in re.findall(r"[a-z0-9][a-z0-9-]*", asset.name.lower()) if w not in _STOP]
        hits = sum(1 for w in own if w in said)
        if hits and (hits == len(own) or said <= set(own)):  # "the mower" is the Riding Mower; "fishing gear" no Fishing Rod
            scored.append((hits == len(own), hits, asset))
    scored.sort(key=lambda s: (s[0], s[1]), reverse=True)
    if not scored or (len(scored) > 1 and scored[0][:2] == scored[1][:2]):
        return None
    return scored[0][2]


def asset_spent(context, asset, start: Optional[date], end: date) -> tuple[float, dict]:
    """(what his expenses tagged to the asset came to between the days, by category), its purchase left out."""
    budget = getattr(context, "budget", None)
    by_category: dict = defaultdict(float)
    for e in (budget.all_expenses() if budget is not None else []):
        if getattr(e, "asset_id", "") != asset.asset_id or getattr(e, "asset_purchase", False):
            continue
        on = str(e.date or "")[:10]
        if (start is None or start.isoformat() <= on) and on <= end.isoformat():
            by_category[e.category] += float(e.amount or 0)
    return round(sum(by_category.values()), 2), {k: round(v, 2) for k, v in sorted(by_category.items(),
                                                                                   key=lambda kv: -kv[1])}


def say_asset_spent(context, asset, start: Optional[date], end: date, label: str) -> str:
    """"The Truck cost you $412.00 this year: Transportation $300.00, Maintenance $112.00." from the expenses tagged to
    it, or that none are, with how to tag them."""
    total, by_category = asset_spent(context, asset, start, end)
    if not total:
        how = (f"its fill-ups (\"filled up the {asset.name.lower()} with 15 gallons for {_money(52)}\") and its upkeep "
               "logged done with what it cost" if getattr(asset, "category", "") == "Vehicle" else
               "its upkeep logged done with what it cost, and what's spent tagged to it in Money")
        return f"Nothing tagged to the {asset.name} {label}. What counts here: {how}."
    parts = ", ".join(f"{k} {_money(v)}" for k, v in list(by_category.items())[:3])
    return f"The {asset.name} cost you {_money(total)} {label}: {parts}. That's what's tagged to it in Money."


def describe_tool(cost: ToolCost) -> str:
    """Pure logic: one or two spoken sentences."""
    if cost.total == 0:
        return f"I don't have any costs for the {cost.name} yet. Tell me what you paid for it."
    parts = []
    if cost.purchase_price:
        parts.append(f"{_money(cost.purchase_price)} to buy")
    if cost.upkeep:
        top = ", ".join(f"{cat.lower()} {_money(amount)}" for cat, amount in list(cost.by_category.items())[:2])
        parts.append(f"{_money(cost.upkeep)} since ({top})")
    text = f"The {cost.name} has cost you {_money(cost.total)}: " + " and ".join(parts) + "."
    if cost.cost_per_hour is not None:
        text += f" At {cost.hours:g} hours, that's {_money(cost.cost_per_hour)} an hour."
    return text


# ---------------------------------------------------------------------------
# Recording
# ---------------------------------------------------------------------------


def record_tool_purchase(
    context, name: str, price: float, category: str = "Tool", project_id: str = "",
    purchase_date: Optional[str] = None, description: str = "",
):
    """A new tool: the Maintenance asset (with its purchase price) and the
    Budget expense that bought it, linked, and tagged to a build if given."""
    when = purchase_date or date.today().isoformat()
    asset = context.maintenance.add_asset(name=name, category=category, purchase_date=when, purchase_price=price)
    expense = context.budget.add_expense(
        amount=price, category=TOOL_PURCHASE_CATEGORY, description=description or f"Bought {name}",
        date=when, asset_id=asset.asset_id, project_id=project_id, asset_purchase=True,
    )
    return asset, expense


# ---------------------------------------------------------------------------
# The homestead's spending, all of it (a live sweep, 2026-12-01: "what did I spend on the homestead this year?" was
# answered "The homestead I don't have any expenses.")
# ---------------------------------------------------------------------------

HOMESTEAD_CATEGORIES = ("Building Materials", "Tools & Equipment", "Animals & Feed")
# a build's or a tool's tag never makes these the homestead's (groceries for the crew, the truck's fuel)
NOT_HOMESTEAD = ("Groceries", "Transportation", "Mortgage/Rent", "Insurance", "Medical", "Personal Care",
                 "Entertainment", "Travel", "Debt Payment", "Bank Fees", "Taxes", "Utilities", "Shopping")


def period(words: str, today: date) -> tuple:
    """Pure logic. (since, until, said) for "this year" (the default), "last year", "this month", "last month" or
    "so far" in his words, as ISO days with `until` inclusive."""
    import re

    said = str(words or "").lower()
    if re.search(r"\blast month\b", said):
        first = date(today.year, today.month, 1)
        end = date.fromordinal(first.toordinal() - 1)
        return date(end.year, end.month, 1).isoformat(), end.isoformat(), "last month"
    if re.search(r"\bthis month\b", said):
        return date(today.year, today.month, 1).isoformat(), today.isoformat(), "this month"
    if re.search(r"\blast year\b", said):
        return date(today.year - 1, 1, 1).isoformat(), date(today.year - 1, 12, 31).isoformat(), "last year"
    return date(today.year, 1, 1).isoformat(), today.isoformat(), "this year"


def spent(context, today: Optional[date] = None, words: str = "") -> dict:
    """What the homestead cost in the period his words say (this year unless said: `period`): {total, by_category,
    builds (name, spent), feed_book (the flock book's feed beyond what Money already has as Animals & Feed, so a bag
    logged in both is counted once), since, until, when}: Money's expenses in the homestead's categories, or tagged to
    a build or a tool and not in a category that's never the homestead's (`NOT_HOMESTEAD`)."""
    today = today or date.today()
    since, until, when = period(words, today)
    budget = getattr(context, "budget", None)
    rows = [e for e in (budget.all_expenses() if budget is not None else [])
            if since <= str(e.date or "")[:10] <= until
            and (e.category in HOMESTEAD_CATEGORIES or ((getattr(e, "project_id", "") or getattr(e, "asset_id", ""))
                                                       and e.category not in NOT_HOMESTEAD))]
    by_category: dict = defaultdict(float)
    builds: dict = defaultdict(float)
    names = {}
    projects = getattr(context, "projects", None)
    for e in rows:
        by_category[e.category] += float(e.amount or 0)
        pid = getattr(e, "project_id", "")
        if pid:
            if pid not in names:
                p = projects.get_project(pid) if projects is not None and hasattr(projects, "get_project") else None
                names[pid] = getattr(p, "name", "") or f"a build no longer listed ({pid[:6]})"
            builds[names[pid]] += float(e.amount or 0)
    book = getattr(context, "flock", None)
    flock_feed = sum(float(getattr(x, "cost", 0) or 0) for x in (getattr(book, "entries", []) or [])
                     if getattr(x, "kind", "") == "feed" and since <= str(getattr(x, "date", "") or "")[:10] <= until)
    feed_book = max(0.0, flock_feed - by_category.get("Animals & Feed", 0.0))
    total = sum(by_category.values()) + feed_book
    return {"total": round(total, 2), "since": since, "until": until, "when": when, "feed_book": round(feed_book, 2),
            "by_category": {k: round(v, 2) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])},
            "builds": sorted(((n, round(v, 2)) for n, v in builds.items()), key=lambda kv: -kv[1])}


def say_spent(context, today: Optional[date] = None, words: str = "") -> str:
    """For "what did I spend on the homestead this year?" (or last month, last year): the total, by category, the
    builds it went to, the flock book's feed Money doesn't have; and what isn't counted."""
    got = spent(context, today, words)
    when = got["when"]
    if not got["total"]:
        return (f"Nothing spent on the homestead {when} in your records: expenses in Money as Building Materials, Tools "
                "& Equipment or Animals & Feed, or tagged to a build or a tool, count here.")
    parts = [f"{_money(v)} on {k.lower()}" for k, v in got["by_category"].items()]
    if got["feed_book"]:
        parts.append(f"{_money(got['feed_book'])} of feed from the flock book")
    said = f"The homestead cost {_money(got['total'])} {when}: " + ", ".join(parts) + "."
    if got["builds"]:
        said += " By build: " + ", ".join(f"{n} {_money(v)}" for n, v in got["builds"][:4]) + "."
    return said + (" Groceries, the house's bills and the workshop's own ledger aren't in it; ask \"is the homestead "
                   "paying for itself?\" for it against what it made.")
