"""
core.maker_experiments
========================

Small-batch experiments (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Product development"): make five of
something new, track the sell-through, and get a verdict with the numbers at the end.

**What it does.** `experiment.start`: a product (core/product_manager.py) made in a small batch: how many pieces, from
a day, to an end day (`DEFAULT_DAYS` when he doesn't say), and what one cost him when he knows. The sales are read
from the workshop ledger (sales of that product in the window, core/ledger_manager.py); nothing else counts.
`experiment.close` (on or after the end day, or early when he says) keeps the verdict and its numbers.

**The verdict** (`verdict`, pure): sell-through = pieces sold / pieces made.
- keep: at least `KEEP_AT` sold through and each sale kept money over its cost (or no cost was given);
- drop: under `DROP_UNDER` sold through;
- change: in between, or sold well but at a loss (the price or the cost needs changing).
These thresholds are MIA's rule of thumb, said with the numbers so he can judge for himself.

**How.** The household's `maker_experiments.json` (core/maker_store.py, undoable). `offer(context, now)` says the
verdict once an experiment reaches its end day (topic `maker_experiment`); `say(context, words)` answers "how's the
mushroom stake experiment going?".
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, money, number, store_for

log = get_logger(__name__)

DEFAULT_DAYS = 30
KEEP_AT = 0.6
DROP_UNDER = 0.3
OPEN, CLOSED = "open", "closed"


class ExperimentBook(MakerStore):
    """The household's experiments (`experiments`: {id, name, product_id, pieces, started, ends, cost_each, status,
    verdict, numbers})."""

    FILE = "maker_experiments.json"
    ATTR = "maker_experiments"
    LISTS = ("experiments",)


def book(context) -> ExperimentBook:
    """The household's ExperimentBook, kept on the context."""
    return store_for(context, ExperimentBook)


def verdict(made: float, sold: float, money_in: float, cost_each: Optional[float]) -> str:
    """Pure logic. keep, change or drop, from the sell-through and whether the sales kept money over their cost."""
    if made <= 0:
        return "change"
    through = sold / made
    losing = cost_each is not None and sold > 0 and money_in / sold <= cost_each
    if through < DROP_UNDER:
        return "drop"
    if through >= KEEP_AT and not losing:
        return "keep"
    return "change"


def sales_of(context, experiment: dict, until: Optional[date] = None) -> dict:
    """{sold (pieces), money, sales} of the experiment's product in its window (to `until` or its end)."""
    ledger = getattr(context, "ledger", None)
    first, last = day(experiment["started"]), until or day(experiment["ends"])
    sold, money_in, n = 0.0, 0.0, 0
    for e in ledger.all_revenue() if ledger is not None else []:
        when = day(e.date)
        if e.product_id == experiment["product_id"] and when and first <= when <= last:
            sold += float(e.quantity_sold or 0) or 1.0
            money_in += float(e.amount or 0)
            n += 1
    return {"sold": sold, "money": round(money_in, 2), "sales": n}


def start(context, product_id: str, pieces, started: str = "", ends: str = "", days=None, cost_each=None,
          name: str = "") -> dict:
    """An experiment: a product made in a small batch, tracked from `started` (today) to `ends` (or `days` on)."""
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None and product_id else None
    if product is None:
        raise ValueError("Which product is the experiment? Add it as a product first.")
    made = number(pieces, "How many you made")
    if not made:
        raise ValueError("How many did you make?")
    first = day(started) or date.today()
    last = day(ends) or first + timedelta(days=int(number(days, "The days", DEFAULT_DAYS)))
    if last <= first:
        raise ValueError("The end has to be after the start.")
    if any(x["product_id"] == product_id and x["status"] == OPEN for x in book(context).items("experiments")):
        raise ValueError(f"{product.name} already has an experiment running.")
    return book(context).add("experiments", {"name": str(name or "").strip() or product.name,
                                             "product_id": product_id, "pieces": made, "started": first.isoformat(),
                                             "ends": last.isoformat(), "cost_each": number(cost_each, "The cost"),
                                             "status": OPEN, "verdict": "", "numbers": {}})


def numbers_text(x: dict, found: dict) -> str:
    """Pure logic. The experiment's numbers in a sentence."""
    through = found["sold"] / x["pieces"] if x["pieces"] else 0
    text = (f"{found['sold']:g} of {x['pieces']:g} sold ({through:.0%} sell-through), {money(found['money'])}")
    if x.get("cost_each") is not None and found["sold"]:
        text += f", {money(found['money'] / found['sold'])} a piece against {money(x['cost_each'])} cost"
    return text


def close(context, experiment_id: str, today: Optional[date] = None) -> dict:
    """The experiment closed with its verdict and numbers (to today when closed early)."""
    x = book(context).get("experiments", experiment_id)
    if x is None or x["status"] != OPEN:
        raise ValueError("That experiment isn't running.")
    today = today or date.today()
    until = min(today, day(x["ends"]))
    found = sales_of(context, x, until)
    v = verdict(x["pieces"], found["sold"], found["money"], x.get("cost_each"))
    return book(context).update("experiments", x["id"], status=CLOSED, verdict=v,
                                numbers={**found, "closed_on": today.isoformat()})


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """Each experiment: its numbers so far and the verdict they point to (or its kept verdict)."""
    today = today or date.today()
    found = book(context).items("experiments")
    if not found:
        return ("No experiments running. Say \"start an experiment: 5 mushroom stakes for 30 days\" once it's a "
                "product, and I'll track how they sell.")
    said = str(words or "").lower()
    chosen = [x for x in found if x["name"].lower() in said] or [x for x in found if x["status"] == OPEN] or found[-3:]
    parts = []
    for x in chosen[:5]:
        if x["status"] == CLOSED:
            parts.append(f"{x['name']}: {x['verdict']} ({numbers_text(x, x['numbers'])})")
            continue
        now = sales_of(context, x, min(today, day(x["ends"])))
        leaning = verdict(x["pieces"], now["sold"], now["money"], x.get("cost_each"))
        parts.append(f"{x['name']}: {numbers_text(x, now)} so far, until {x['ends']}; heading for {leaning}")
    return ". ".join(parts) + "."


def offer(context, now: datetime) -> list:
    """The daily check: an open experiment at or past its end day, with its verdict and numbers (once each)."""
    from core.communication_gate import AMBIENT, Candidate

    out = []
    try:
        today = now.date()
        for x in book(context).items("experiments"):
            if x["status"] == OPEN and day(x["ends"]) and day(x["ends"]) <= today:
                found = sales_of(context, x)
                v = verdict(x["pieces"], found["sold"], found["money"], x.get("cost_each"))
                out.append(Candidate(topic="maker_experiment", title=f"Experiment done: {x['name']}",
                                     message=f"{numbers_text(x, found)}. My verdict: {v}. Close it to keep that.",
                                     urgency=AMBIENT, fingerprint=f"experiment-{x['id']}"))
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Experiments: couldn't be read")
    return out
