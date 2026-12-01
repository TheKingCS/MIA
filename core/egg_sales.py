"""
core.egg_sales
================

"I want to start selling eggs", answered from his own flock in code (the eighteenth live sweep, 2026-12-01: it was
the model asking "Should I add eggs to the grocery list?"): what his hens laid this week and how many dozen that is,
what a dozen costs him in feed and a carton (his floor price, never a market price made up; only the flocks with
eggs logged count), and the steps to start:
the rules, cartons and labels, keeping them cold, where farm eggs sell, and logging each sale so the money is counted.

`extra_eggs` answers "what should I do with my extra eggs?" (his surplus a week against his household, selling,
water glassing, freezing) and `hens_for_profit` "how many chickens do I need to sell eggs for profit?" (a hen's
year at his own feed cost a dozen when logged, what she keeps at a price, the hens a profit he names takes; a sweep,
2026-12-01: both went to a plan that didn't fit or the model).

Read only. His flock's numbers come from core/flock.figures (the last 7 and 30 days of his log, `flock_numbers`).
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

CARTON = 0.50  # a new carton, roughly


def flock_numbers(context, today: Optional[date] = None) -> tuple:
    """(hens, eggs the last 7 days, eggs the last 30, feed cost the last 30) from his flocks with eggs logged (ducks or
    meat birds with none never count); hens are all his flocks' when none has eggs logged. Zeros with no flock."""
    from core.flock import figures

    today = today or date.today()
    flock_store = getattr(context, "flock", None)
    rows = list(getattr(flock_store, "flocks", None) or [])
    hens = week = month = feed = 0.0
    for f in rows:
        got = figures(f, flock_store.entries_for(f.flock_id), today)
        if not (got.get("month") or 0):
            continue
        hens += max(0, int(f.hens))
        week += got.get("week") or 0
        month += got.get("month") or 0
        feed += got.get("feed_cost_month") or 0
    return int(hens) or sum(max(0, int(f.hens)) for f in rows), week, month, feed


def start_selling(context, today: Optional[date] = None) -> str:
    """For "I want to start selling eggs": his eggs a week and dozens, his feed-and-carton floor per dozen, and the
    steps to start selling; his flock's numbers from `flock_numbers`."""
    from core.region import money

    today = today or date.today()
    flock_store = getattr(context, "flock", None)
    rows = list(getattr(flock_store, "flocks", None) or [])
    parts = []
    if rows:
        try:
            hens, week, month, feed = flock_numbers(context, today)
            if week:
                parts.append(f"Your {hens} hens laid {week:g} eggs in the last 7 days: about {week / 12:.1f} dozen a "
                             "week, less what your house eats.")
            elif hens:
                parts.append(f"You have {hens} hens but no eggs logged this week; log a few days (\"collected 8 eggs\") "
                             "and I'll say how many dozen you have to sell.")
            per_dozen = feed / (month / 12) if month and feed else None
            if per_dozen:
                parts.append(f"A dozen costs you about {money(per_dozen)} in feed (the last 30 days) and about "
                             f"{money(CARTON)} for a new carton, so {money(per_dozen + CARTON)} is your floor before "
                             "your time.")
            else:
                parts.append(f"Log your feed (\"bought 50 lb of layer feed for {money(18)}\") and I'll work out what "
                             "a dozen costs you, your floor price.")
        except Exception:  # noqa: BLE001 - the steps still stand
            log.exception("Couldn't read the flock for selling eggs")
    else:
        parts.append("There's no flock in MIA yet: add yours in Flock (the hens you have) and log eggs as you collect "
                     "them, and I'll say how many dozen you have to sell.")
    parts.append("To start: check your state's rules first (many let a small flock sell from home or a farm stand, "
                 "often with a label giving your name and address and \"ungraded\"; some ban reused store cartons). "
                 "Collect daily, keep them clean and in the fridge, and sell them within a few weeks. Price at or a "
                 "little under what farm eggs go for near you (a farm stand, the feed store's board, local listings), "
                 "never under your floor. Start with neighbors, coworkers and a sign at the road.")
    parts.append(f"Tell me each sale (\"sold 3 dozen eggs for {money(15)}\") and I'll keep the count and the money.")
    return " ".join(parts)


EGGS_A_PERSON_WEEK = 5  # a US person eats about 280 eggs a year (USDA), about 5 a week
HEN = {"eggs_year": 250, "feed_lb_year": 90, "feed_lb": (0.30, 0.45), "other": (5.0, 10.0), "pullet": (20.0, 30.0),
       "coop_each": (30.0, 60.0)}  # a laying hen's typical year and start, late 2026


def own_feed_dozen(context, today: Optional[date] = None) -> tuple:
    """(his feed cost a dozen from the last 30 days, or None; a note when it's left out): a month's figure over twice
    a typical dozen's feed (a molt or a winter month, few eggs on the same feed) is left out and said so."""
    from core.region import money

    try:
        _hens, _week, month, feed = flock_numbers(context, today)
    except Exception:  # noqa: BLE001 - the typical figures still stand
        log.exception("Couldn't read the flock's feed a dozen")
        return None, ""
    if not (month and feed):
        return None, ""
    mine = feed / (month / 12)
    typical_high = HEN["feed_lb_year"] * HEN["feed_lb"][1] / (HEN["eggs_year"] / 12)
    if mine > 2 * typical_high:
        return None, (f" Your last 30 days' feed comes to {money(mine)} a dozen, a slow-laying month's, so typical "
                      "figures are used.")
    return mine, ""


def _range(money, low: float, high: float) -> str:
    """"$2.04 to $2.92", or one amount when they're the same."""
    return money(low) if round(low, 2) == round(high, 2) else f"{money(low)} to {money(high)}"


def extra_eggs(context, today: Optional[date] = None) -> str:
    """For "what should I do with my extra eggs?": his week's eggs against what his household eats (`prepared.people`
    at about 5 eggs a person a week), the surplus in dozens, and what to do with it: sell (his floor), put up (water
    glassing, freezing), pickle, feed back cooked, trade."""
    from core.region import money

    today = today or date.today()
    try:
        _hens, week, _month, _feed = flock_numbers(context, today)
    except Exception:  # noqa: BLE001 - the ways still stand
        log.exception("Couldn't read the flock for extra eggs")
        week = 0
    head = ""
    if week:
        try:
            from core import person_settings

            people = max(1, int(person_settings.get(context, "prepared.people", 1) or 1))
        except (TypeError, ValueError, AttributeError):
            people = 1
        spare = week - people * EGGS_A_PERSON_WEEK
        head = (f"Your hens laid {week:g} eggs in the last 7 days; {people} {'person eats' if people == 1 else 'people eat'}"
                f" about {people * EGGS_A_PERSON_WEEK} a week, so " + (f"about {spare / 12:.1f} dozen a week are extra. "
                                                                      if spare > 0 else "there's little to spare. "))
    mine, _note = own_feed_dozen(context, today)
    floor = f" (your floor is about {money(mine + CARTON)} a dozen: feed and a carton)" if mine else ""
    return (head + f"Sell them: neighbors, coworkers, a sign at the road{floor}; say \"I want to start selling eggs\" "
            "for the steps. Put them up: unwashed, clean eggs water-glassed in pickling lime (1 oz of lime to a quart of "
            "water, covered, somewhere cool) keep 8 to 12 months; or crack, whisk with a pinch of salt and freeze them "
            "in muffin tins, then bag them, for a year. Pickle a few jars for the fridge, bake (egg noodles freeze "
            "well), cook them back to the chickens with their crushed shells for calcium, or trade a dozen for "
            "something you'd buy.")


def hens_for_profit(context, words: str = "") -> str:
    """For "how many chickens do I need to sell eggs for profit?": a hen's year (about 21 dozen, her feed at his
    own cost a dozen when he logs it, else typical), what she keeps at the price his words say (else 5 and 7 a
    dozen), the hens a profit he names takes ("$300 a month"), and the start (pullets and coop space)."""
    import re

    from core.region import money

    h = HEN
    dozens = h["eggs_year"] / 12
    mine, note = own_feed_dozen(context)
    if mine:
        cost_dozen = tuple(mine + o / dozens + CARTON for o in h["other"])
        whose = f"your own feed cost a dozen ({money(mine)}), typical grit and bedding, and a carton"
    else:
        cost_dozen = tuple((h["feed_lb_year"] * p + o) / dozens + CARTON for p, o in zip(h["feed_lb"], h["other"]))
        whose = "typical feed, grit, bedding and a carton"
    said = str(words or "")
    price = re.search(r"\$?\s?(\d+(?:\.\d+)?)\s*(?:a|per|/)\s*dozen", said, re.I)
    prices = (float(price.group(1)),) if price else (5.0, 7.0)
    goal = re.search(r"\$?\s?(\d[\d,]*)\s*(?:dollars\s*)?(?:a|per|each)\s*(month|year|week)", said, re.I)
    keep = [(p, dozens * (p - cost_dozen[1]), dozens * (p - cost_dozen[0])) for p in prices]

    def kept(p, lo, hi) -> str:
        """What a hen keeps a year at a price, or that it doesn't cover her cost."""
        if hi <= 0:
            return f"at {money(p)} a dozen she doesn't cover her cost"
        if lo <= 0:
            return f"at {money(p)} a dozen she keeps up to about {money(hi)} a year, nothing at the dearer cost"
        return f"at {money(p)} a dozen she keeps about {_range(money, lo, hi)} a year"

    out = (f"A good laying hen gives about {h['eggs_year']} eggs a year, about {dozens:.0f} dozen, at "
           f"{_range(money, *cost_dozen)} a dozen to produce ({whose}): " + "; ".join(kept(*k) for k in keep) + "."
           + note)
    p, lo, hi = keep[0]  # the lower price unless he said one: never counting on the best case
    if hi <= 0:
        out += (f" Eggs pay only above about {money(cost_dozen[1])} a dozen, so no number of hens makes money at "
                f"{money(p)}.")
    elif goal:
        want = float(goal.group(1).replace(",", "")) * {"week": 52, "month": 12, "year": 1}[goal.group(2).lower()]
        most = f"{want / lo:.0f}" if lo > 0 else "more"
        out += (f" For {money(want, ',.0f')} a year at {money(p)} a dozen: about {want / hi:.0f} to {most} hens, if you "
                "can sell every dozen.")
    else:
        out += (f" So 25 hens at {money(p)} keep about {money(max(lo, 0) * 25, ',.0f')} to {money(hi * 25, ',.0f')} a year "
                "before your time: a side income, not a living, and selling every dozen is the hard part.")
    return (out + f" To start: pullets about {money(h['pullet'][0], ',.0f')} to {money(h['pullet'][1], ',.0f')} each "
            f"and about {money(h['coop_each'][0], ',.0f')} to {money(h['coop_each'][1], ',.0f')} of coop a hen (4 square "
            "feet inside, 10 in the run). Hens lay best their first two years; plan to replace a third of them each "
            "year. Typical late-2026 figures.")


def register_egg_sales_actions(registry) -> None:
    """Registers start_selling_eggs, extra_eggs and hens_for_profit (read only)."""
    from core.assistant_actions import AssistantAction

    for name, fn, description, phrases in (
        ("extra_eggs", lambda c, a: extra_eggs(c), "What to do with his extra eggs: his surplus a week, selling, "
                                                   "putting them up, and other uses.",
         ("extra eggs", "too many eggs", "surplus eggs")),
        ("hens_for_profit", lambda c, a: hens_for_profit(c, str(a.get("question") or "")),
         "How many hens it takes to make money selling eggs: a hen's year, what she keeps at a price, the hens a "
         "profit takes, and the start.",
         ("sell eggs for profit", "make money with chickens", "profit from eggs", "hens to make money")),
    ):
        registry.register(AssistantAction(
            name=name, domain="flock", description=description,
            parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                        "required": []},
            handler=fn, prompt_arg="question", trigger_phrases=phrases))

    registry.register(AssistantAction(
        name="start_selling_eggs", domain="flock",
        description="How to start selling his eggs: his eggs a week and dozens, his feed-and-carton floor price, the "
                    "rules, cartons, where to sell, and logging sales.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: start_selling(c),
        trigger_phrases=("start selling eggs", "sell my eggs", "selling eggs"),
    ))
