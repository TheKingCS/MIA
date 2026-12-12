"""
core.product_pricing
======================

Which products are priced below what they take (Jarvis brainstorm round 8, 2026-11-24; his businesses): "which
products should I raise prices on?", "am I charging enough?". The products, the jobs that made them and his own
quoting rate read together.

**How.** For each product with a price: every finished job that produced it, its materials (core/job_manager.
job_material_cost) and labor hours, shared over what the job produced (a job that made two products shares by the
count of each); added up across those jobs and divided by all the pieces made, so a piece's materials and hours are
the average of what they really took. At his quoting rate (`workshop.labor_rate_per_hour`) that's the least a piece
should sell for; a product whose price is under it is named, with the gap and what the price would be at his rate.
Without a rate, the materials and hours a piece are said and he's asked for one. A product no finished job made, or
made with no hours logged, is said as not worked out, never guessed. `margin` answers "am I making money on cutting
boards?" for the one product his words name (`product_named`): what a piece keeps, and an hour, against his rate.
`ranked` answers "which product has the best margin?": every timed product by what it keeps an hour. Read-only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


def per_piece(context) -> dict:
    """{product_id: {pieces, materials, hours, timed}} per piece, from the finished jobs that made each product (a
    job's materials and hours shared by the value of each product it made, price times count, else by count; hours
    averaged over the jobs that logged them). {} without jobs."""
    from core.job_manager import job_material_cost

    jobs = getattr(context, "jobs", None)
    if jobs is None:
        return {}
    materials = getattr(context, "materials", None)
    by_id = {m.material_id: m for m in materials.all_materials()} if materials is not None else {}
    products = getattr(context, "products", None)
    prices = {p.product_id: float(p.base_price or 0) for p in (products.all_products() if products is not None else [])}
    totals: dict = {}
    for job in jobs.all_jobs():
        made = [p for p in (job.products_produced or []) if float(p.quantity_produced or 0) > 0]
        if job.status != "Complete" or not made:
            continue
        # a job that made several products shares by value (price times how many), else by count: a table and ten
        # coasters from one job don't take the same share each
        weight = {p.product_id: float(p.quantity_produced) * max(prices.get(p.product_id, 0.0), 0.0) for p in made}
        if not all(weight.values()):
            weight = {p.product_id: float(p.quantity_produced) for p in made}
        whole = sum(weight.values())
        cost = job_material_cost(job, by_id)
        for p in made:
            share = weight[p.product_id] / whole
            row = totals.setdefault(p.product_id, {"pieces": 0.0, "materials": 0.0, "hours": 0.0, "timed_pieces": 0.0})
            row["pieces"] += float(p.quantity_produced)
            row["materials"] += cost * share
            if job.labor_hours:  # hours averaged over the jobs that logged them
                row["hours"] += float(job.labor_hours) * share
                row["timed_pieces"] += float(p.quantity_produced)
    return {pid: {"pieces": r["pieces"], "materials": round(r["materials"] / r["pieces"], 2),
                  "hours": round(r["hours"] / r["timed_pieces"], 3) if r["timed_pieces"] else 0.0,
                  "timed": bool(r["timed_pieces"])} for pid, r in totals.items()}


def checked(context) -> list[dict]:
    """Each priced product: {name, price, materials, hours, floor (None without a rate), gap, known}, most underpriced
    first; `known` False when no finished, timed job made it."""
    products = getattr(context, "products", None)
    if products is None:
        return []
    config = getattr(context, "config", None)
    rate = float(config.get("workshop.labor_rate_per_hour", 0) or 0) if config is not None else 0.0
    pieces = per_piece(context)
    out = []
    for product in products.all_products():
        if not product.base_price:
            continue
        p = pieces.get(product.product_id)
        known = bool(p and p["timed"])
        floor = round(p["materials"] + p["hours"] * rate, 2) if known and rate else None
        out.append({"name": product.name, "price": float(product.base_price), "known": known,
                    "materials": p["materials"] if p else None, "hours": p["hours"] if p else None, "floor": floor,
                    "gap": round(floor - product.base_price, 2) if floor is not None else None})
    return sorted(out, key=lambda r: -(r["gap"] or -1e9))


def product_named(context, words: str):
    """His one product his words name (its name's words all said, else the one whose name holds a said word), or
    None."""
    import re

    products = getattr(context, "products", None)
    if products is None:
        return None
    said = set(w.rstrip("s") for w in re.findall(r"[a-z]+", str(words or "").lower()) if len(w) > 2)
    items = list(products.all_products())
    whole = [p for p in items if p.name and all(w.rstrip("s") in said for w in re.findall(r"[a-z]+", p.name.lower())
                                                  if len(w) > 2)]
    if len(whole) == 1:
        return whole[0]
    some = [p for p in items if p.name and said & set(w.rstrip("s") for w in re.findall(r"[a-z]+", p.name.lower())
                                                      if len(w) > 2)]
    return some[0] if len(some) == 1 else None


def margin(context, words: str) -> Optional[str]:
    """For "am I making money on cutting boards?": the product his words name, its price, what a piece takes in
    materials and hours (from his finished, timed jobs), what it keeps a piece and an hour, and against his rate;
    None when his words name no product of his (the model's)."""
    from core.region import money

    product = product_named(context, words)
    if product is None:
        return None
    price = float(product.base_price or 0)
    if not price:
        return f"{product.name} has no price yet: set one in the Workshop and I'll say what it keeps."
    p = per_piece(context).get(product.product_id)
    if not (p and p["timed"]):
        return (f"{product.name} sells at {money(price)}, but no finished build of it has its hours and materials "
                "logged, so I can't say what it keeps. Log the next build's time and materials in the Workshop.")
    keeps = price - p["materials"]
    hourly = keeps / p["hours"] if p["hours"] else None
    out = (f"{product.name}: sells at {money(price)}, takes about {money(p['materials'])} in materials and "
           f"{p['hours'] * 60:.0f} minutes a piece, so it keeps about {money(keeps)} a piece"
           + (f", about {money(hourly)} an hour" if hourly is not None else "") + ".")
    config = getattr(context, "config", None)
    rate = float(config.get("workshop.labor_rate_per_hour", 0) or 0) if config is not None else 0.0
    if rate and hourly is not None:
        out += (" That's above your " if hourly >= rate else " That's under your ") + f"{money(rate)} an hour."
        if hourly < rate:
            out += f" At your rate it would sell for about {money(p['materials'] + p['hours'] * rate)}."
    elif keeps <= 0:
        out += " It sells for less than its materials."
    return out


def ranked(context) -> str:
    """For "which product has the best margin?" (sweep 164, 2026-12-04: it went to the model): his priced products
    ranked by what each keeps an hour of his time (price less materials, over its hours a piece, from his finished,
    timed jobs), with a piece's keep beside it; the best named first and the worst last; those not worked out said."""
    from core.region import money

    if getattr(context, "products", None) is None:
        return "The Workshop's products aren't on this MIA."
    rows = [r for r in checked(context) if r["known"] and r["hours"]]
    unknown = [r["name"] for r in checked(context) if not (r["known"] and r["hours"])]
    if not rows:
        return ("No product has a finished build with its hours and materials logged yet, so I can't rank them. Log "
                "the next build's time and materials in the Workshop and I'll say which earns most an hour.")
    for r in rows:
        r["keeps"] = r["price"] - r["materials"]
        r["hourly"] = r["keeps"] / r["hours"]
    rows.sort(key=lambda r: -r["hourly"])
    said = "By what each keeps an hour of your time: " + "; ".join(
        f"{r['name']} about {money(r['hourly'])} an hour ({money(r['keeps'])} a piece)" for r in rows[:6]) + "."
    if len(rows) > 1:
        said += f" {rows[0]['name']} pays best for your time"
        said += (f"; {rows[-1]['name']} the least" + (", under its materials" if rows[-1]["keeps"] <= 0 else "")
                 + ".")
    if unknown:
        said += " Not worked out (no timed build): " + ", ".join(unknown[:5]) + "."
    return said


# "which product has the best margin?", "what pays best for my time?": every product ranked (`ranked`), not one
RANK_ASK = re.compile(r"\b(?:which|what) (?:product|thing (?:i|we) (?:make|sell)|of my products)\b[^?]*\b(?:best|most|"
                      r"highest|worst|least|lowest)\b|\bmost profitable (?:product|thing (?:i|we) (?:make|sell))\b|"
                      r"\bwhat pays (?:me )?(?:best|most) for my time\b|\brank my products\b", re.I)


def _margin_tool(context, arguments: dict) -> str:
    """Tool product_margin: every product ranked when his words ask which is best (`RANK_ASK`), else the one product
    they name."""
    question = str(arguments.get("question") or "")
    if RANK_ASK.search(question):
        return ranked(context)
    return margin(context, question) or "Which product? Say it as it's named."


def register_product_margin_actions(registry) -> None:
    """Registers product_margin (read only; one product's figures, or every product ranked by what it keeps an
    hour)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="product_margin", domain="business",
        description="Whether one of his products makes money: its price, materials and time a piece, and what it "
                    "keeps a piece and an hour against his rate.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_margin_tool,
        prompt_arg="question",
        trigger_phrases=("making money on", "profitable", "make on each", "keep on each"),
    ))


def say(context) -> str:
    """The products priced under what they take at his rate, with what they'd be at it; those not worked out."""
    from core.region import money

    if getattr(context, "products", None) is None:
        return "The Workshop's products aren't on this MIA, so I can't check your prices."
    rows = checked(context)
    if not rows:
        return "No product has a price yet, so there's nothing to check."
    config = getattr(context, "config", None)
    rate = float(config.get("workshop.labor_rate_per_hour", 0) or 0) if config is not None else 0.0
    known = [r for r in rows if r["known"]]
    unknown = [r["name"] for r in rows if not r["known"]]
    parts = []
    if not rate:
        parts.append("You haven't set the hourly rate you quote, so I can't say what each should sell for. Set it in "
                     "the Workshop's quotes; meanwhile, a piece takes: " + "; ".join(
                         f"{r['name']} {money(r['materials'])} of materials and {r['hours'] * 60:.0f} minutes"
                         for r in known[:5]) + "." if known else
                     "You haven't set the hourly rate you quote, and no finished job with hours logged made a "
                     "product yet, so there's nothing to work out.")
    else:
        under = [r for r in known if r["gap"] and r["gap"] > 0]
        if under:
            parts.append(f"At your {money(rate)} an hour, these sell for less than their materials and time: " + "; ".join(
                f"{r['name']} at {money(r['price'])}, about {money(r['floor'])} at your rate ({money(r['materials'])} "
                f"materials, {r['hours'] * 60:.0f} minutes)" for r in under[:5]) + ".")
        elif known:
            parts.append(f"Every product with its time logged sells for at least its materials and your "
                         f"{money(rate)} an hour.")
        else:
            parts.append("No finished job with hours logged made a product yet, so there's nothing to compare.")
    if unknown:
        parts.append("Not worked out (no finished job with hours made it): " + ", ".join(unknown[:5])
                     + (f" and {len(unknown) - 5} more" if len(unknown) > 5 else "") + ".")
    return " ".join(parts) + " Your margin and overhead aren't in these: they're the least, not the price."
