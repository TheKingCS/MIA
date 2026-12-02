"""
core.wood_sell
================

"What can I make and sell from wood?" from what MIA knows, in code (a stubbed sweep, 2026-12-01: it went to the
model). One answer across the parts that each know some of it, nothing guessed:

- **What already sells** (core/make_next.ranked): his own wood goods (`_WOODEN`, by name) that sold lately, as a count
  in the window, the ones running low first.
- **Builds she can work out** (`BUILDS`, each worked out by core/build_calcs at a common size and priced
  by core/build_cost.priced: his own prices first, then his price book, then typical prices said as typical): a 4 by
  8 raised bed, a 3-bay compost bin, a cold frame, a firewood rack, a picnic table, each with its materials' cost.
- **Small wood goods** (core/goods_starters: the starter recipes' wood goods, with their hours), to add in the
  Workshop and price from his own costs.

How to price ends it: materials plus his hours at his rate, which the Workshop works out once a build is logged.
`firewood_price` answers "how much is a cord of firewood worth?": typical prices a cord, a face cord and a
bundle, what a cord pays an hour of his work against his rate, and the cords he has past his winter's figure
(core/firewood) priced (a sweep, 2026-12-01: it went to the model). `sell_or_burn` answers "should I sell firewood
or burn it?": a cord sold against the heat it replaces, fuel by fuel at his own prices (core/heat_cost).
Read only.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

import re

# a product that's wood by its name (the shop's other goods, eggs or soap, are never in a wood answer)
_WOODEN = re.compile(r"\b(?:wood(?:en)?|cedar|oak|walnut|maple|cherry|pine|board|boards|box|bench|table|shelf|"
                     r"shelves|sign|planter|rack|stool|crate|tray|spoon|bowl|frame|birdhouse|bed)\b", re.I)

# (said as, the calculator, its size)
BUILDS = (
    ("a 4 by 8 raised bed", "raised_bed", (8, 4)),
    ("a 3-bay compost bin", "compost_bin", ()),
    ("a 3 by 6 cold frame", "cold_frame", ()),
    ("an 8 ft firewood rack", "firewood_rack", ()),
    ("an 8 ft picnic table", "picnic_table", ()),
)


def builds_priced(context) -> list[tuple[str, float, bool]]:
    """(said as, its materials' cost, whether all of it is priced) for each of `BUILDS`, his prices first."""
    from core import build_calcs
    from core.build_cost import _stock, priced

    out = []
    for said, calc, size in BUILDS:
        try:
            result = getattr(build_calcs, calc)(*size)
            got = priced(result, _stock(context), getattr(context, "prices", None))
        except Exception:  # noqa: BLE001 - the others still stand
            log.exception("Wood sell: %s couldn't be priced", calc)
            continue
        whole = not [n for n in got["unpriced"] if "soil" not in n.lower()]  # a bed's soil isn't the build's
        out.append((said, float(got["total"]), whole))
    return out


def say(context, today: Optional[date] = None) -> str:
    """For "what can I make and sell from wood?": what already sells of his, the builds people buy with their
    materials' cost, the small wood goods, and how to price them."""
    from core.region import money

    parts = []
    try:
        from core import make_next

        selling = [r for r in make_next.ranked(context, today) if _WOODEN.search(r["name"])][:3]
        if selling:
            parts.append("Your wood goods already selling: " + "; ".join(
                f"{r['name']}, {r['sold']:g} sold in the last {make_next.WINDOW_DAYS} days"
                + (" (running low)" if r.get("low") else "") for r in selling) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Wood sell: the sales couldn't be read")
    rows = builds_priced(context)
    if rows:
        parts.append("Builds I can work out for you, with their materials' cost: " + "; ".join(
            f"{said} about {money(total, ',.0f')}" + ("" if whole else " (some parts unpriced)")
            for said, total, whole in rows) + ".")
    try:
        from core.goods_starters import STARTERS

        small = [s for s in STARTERS if s.get("group") == "Wood goods"]
        if small:
            parts.append("Small wood goods with starter recipes in the Workshop: " + ", ".join(
                f"{s['name'].lower()} (about {s.get('est_hours', 1):g} hours for {s.get('makes', 1)})"
                for s in small) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Wood sell: the starters couldn't be read")
    parts.append("Price each one to cover its materials and your hours at your rate: log a build and the Workshop "
                 "works it out. Ask for one's materials (\"materials for a 4 by 8 raised bed\") for the cut list. "
                 "The materials are at your prices where you've given them, else typical late-2026 ones.")
    return " ".join(parts)


CORD_PRICE = {"cord": (250.0, 450.0), "face cord": (100.0, 200.0), "bundle": (5.0, 8.0)}  # seasoned hardwood, late 2026
CORD_HOURS = (8.0, 12.0)  # felling, bucking, splitting and stacking a cord with a saw and a maul
CORD_FUEL = (15.0, 30.0)  # a cord's saw gas, bar oil and chain wear


def firewood_price(context, words: str = "") -> str:
    """For "how much is a cord of firewood worth?" or "what should I sell firewood for?": typical prices a cord, a
    face cord and a bundle (said as typical, and to check locally), and what a cord pays an hour at his own pace
    against his rate (`workshop.labor_rate_per_hour`), after the saw's fuel; "sell it or burn it?" is `sell_or_burn`."""
    from core.region import money

    if re.search(r"\b(?:sell|selling)\b[^?]*\bor\b[^?]*\b(?:burn|use|keep|heat)\w*\b|\b(?:burn|use|keep)\w*\b[^?]*\bor\b"
                 r"[^?]*\bsell\w*\b", str(words or ""), re.I):
        return sell_or_burn(context, words)
    m = lambda v: money(v, ",.0f")  # noqa: E731
    c, f, b = CORD_PRICE["cord"], CORD_PRICE["face cord"], CORD_PRICE["bundle"]
    out = (f"Seasoned hardwood sells for about {m(c[0])} to {m(c[1])} a full cord (4 by 4 by 8 feet, 128 cubic feet), "
           f"{m(f[0])} to {m(f[1])} a face cord (a third of that: one row of 16-inch pieces), and {money(b[0])} to "
           f"{money(b[1])} a bundle at a campground or store; delivered and stacked brings the top of the range, green "
           "wood far less. Prices swing by region, so the going rate near you sets yours.")
    low = (c[0] - CORD_FUEL[1]) / CORD_HOURS[1]
    high = (c[1] - CORD_FUEL[0]) / CORD_HOURS[0]
    out += (f" A cord takes about {CORD_HOURS[0]:g} to {CORD_HOURS[1]:g} hours to cut, split and stack by hand and "
            f"{m(CORD_FUEL[0])} to {m(CORD_FUEL[1])} in saw fuel and chain, so it pays about {money(low)} to "
            f"{money(high)} an hour")
    rate = None
    if getattr(context, "config", None) is not None:
        try:  # his own rate, as goods pricing reads it (his person settings, then the config)
            from core.print_shop import _number, _setting

            rate = _number(_setting(context, "workshop.labor_rate_per_hour")) or None
        except Exception:  # noqa: BLE001 - the rate is one part
            log.exception("Firewood price: his labor rate couldn't be read")
            rate = None
    if rate:
        out += f", against your {money(rate)} an hour"
    out += " (more with a log splitter, and your own trees cost nothing but the work). Bundles bring the most a cord."
    return out + _spare_cords(context)


def sell_or_burn(context, words: str = "") -> str:
    """For "should I sell firewood or burn it?": what a cord fetches sold (`CORD_PRICE`) against what it saves in the
    heat it replaces, a cord's 20 million BTU at an EPA stove's 70% (core/heat_cost), for each fuel at his own price
    where he's given one, else the typical; and so which pays more, his heat said first when he names it, the summary
    following the rows' own verdicts."""
    from core import heat_cost
    from core.region import money

    delivered = 20_000_000 * 0.70 / 1_000_000  # million BTU of heat a cord gives in an EPA stove
    low, high = CORD_PRICE["cord"]
    rows = []
    for fuel in heat_cost.FUELS:
        if fuel.id in ("wood", "pellets"):
            continue
        mine = heat_cost._his_price(context, fuel) if context is not None else None
        price = mine or fuel.price
        saved = heat_cost.cost_per_mmbtu(fuel, price) * delivered
        rows.append((fuel, saved, mine is not None))
    said = str(words or "").lower()
    named = next((r for r in rows if re.search(rf"\b{r[0].id.replace('_', ' ')}\b", said)), None)
    out = [f"Sold, a seasoned cord brings about {money(low, ',.0f')} to {money(high, ',.0f')}. Burned instead, its heat "
           f"(about {delivered:g} million BTU in an EPA stove) saves what that heat costs you otherwise:"]
    by_verdict: dict = {"burn it": [], "sell it": [], "about even": []}
    for fuel, saved, mine in ([named] if named else []) + [r for r in rows if r is not named]:
        verdict = "burn it" if saved > high else "sell it" if saved < low else "about even"
        short = fuel.name.split(" (")[0]
        by_verdict[verdict].append(short)
        out.append(f"{short}, about {money(saved, ',.0f')} a cord"
                   f"{' at your price' if mine else ' at a typical price'} ({verdict});")

    def joined(names: list) -> str:
        """"propane, heating oil and electric baseboard"."""
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]

    # the summary follows the rows' own verdicts, never a fixed sentence (the review: a heat pump "about even" had been
    # summed up as "selling pays more")
    said_up = []
    if by_verdict["burn it"]:
        said_up.append(f"if you heat with {joined(by_verdict['burn it'])}, burning your own wood is worth more than "
                       "selling it")
    if by_verdict["sell it"]:
        said_up.append(f"with {joined(by_verdict['sell it'])}, selling pays more")
    if by_verdict["about even"]:
        said_up.append(f"with {joined(by_verdict['about even'])}, it's about even")
    tail = (" So " + "; ".join(said_up) + ". Either way the cutting is the same work; selling adds the delivery. "
            f"Tell me your fuel's price (\"propane is {money(2.5)} a gallon\") and it's your number.")
    return " ".join(out).rstrip(";") + "." + tail


def _spare_cords(context) -> str:
    """" Past your 4 cords a winter, 2 cords to spare: about $500 to $900." from his inventory's cords and his
    winter's figure (core/firewood), or "" when there's none to spare or no winter figure."""
    from core import firewood
    from core.region import money

    inventory = getattr(context, "inventory", None)
    if inventory is None:
        return ""
    try:
        have, _unread = firewood.cords_on_hand(inventory.all_items())
        need = firewood._setting(context, "prepared.firewood_cords")
    except Exception:  # noqa: BLE001 - the spare line is one part
        log.exception("Firewood price: the cords on hand couldn't be read")
        return ""
    spare = round(have - need, 2) if need else 0
    if spare <= 0:
        return ""
    c = CORD_PRICE["cord"]
    return (f" Past your {need:g} cords a winter you have {spare:g} to spare: about {money(spare * c[0], ',.0f')} to "
            f"{money(spare * c[1], ',.0f')} at those prices.")


def register_wood_sell_actions(registry) -> None:
    """Registers wood_to_sell and firewood_price (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="firewood_price", domain="business",
        description="What firewood sells for (a cord, a face cord, a bundle, typical prices) and what a cord pays an "
                    "hour of his work.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: firewood_price(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("cord of firewood worth", "sell firewood for", "price of firewood", "price a cord"),
    ))

    registry.register(AssistantAction(
        name="wood_to_sell", domain="business",
        description="What he can make and sell from wood: what already sells, builds people buy with their "
                    "materials' cost, and small wood goods with starter recipes.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: say(c),
        trigger_phrases=("sell from wood", "make and sell from wood", "woodworking projects that sell",
                         "wood projects that sell"),
    ))
