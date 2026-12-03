"""
core.solar_size
=================

"How many solar panels would I need?" (Jarvis brainstorm, round 12; his power, docs/future/SMART_AG_PLAN.md): the
array and battery worked out in code (core/eng_calcs.py `solar_array`), from his own use:

- **The whole house** (`house_kwh_day`): his kWh meter's months (core/utility_bills.kwh_used, the last three with
  readings), else the kWh a month he says ("we use 900 kWh a month"; a bare "900 kWh" is a month's at 100 or more,
  a day's under); a bill in dollars alone can't say kWh, so he's
  asked for the kWh on it.
- **The essentials** (`what` = essentials, core/power_picture.loads): the loads that must keep running, his own or
  the typical ones said as typical, sized off-grid with two days of battery; only the loads his words name when he
  names some ("to run a chest freezer", then "and a well pump?": both).

"Do I have enough solar?" is about what he has, so it's answered by core/power_picture.say (`HAVE_ENOUGH`), even
when the model brings it here. Peak sun hours: the ones he gives, else 4, said as an assumption (much of the US gets about 4 to 5 a day over a year,
less in winter; NREL's PVWatts gives his own site's). Panels of 400 W unless he names a size.

"How many square feet of solar panels for 5 kW?" (`panel_area`, a sweep, 2026-12-01: it asked his power use) is the
room an array takes: its panels at about 21.5 square feet each (a 400 W panel, about 6.7 by 3.4 feet), and on the
ground about half again for rows that don't shade each other. Read-only.
"""

from __future__ import annotations

import math
import re
from datetime import date
from typing import Optional

ESSENTIAL_DAYS = 2  # an off-grid essentials system carries two sunless days
HAVE_ENOUGH = re.compile(r"\b(?:(?:do i have|have i got|is it) enough|is (?:my|the|our) (?:solar|battery)(?: \w+)? "
                         r"enough)\b|\benough solar\b|\bsolar (?:is |be )?enough\b", re.I)


def house_kwh_day(context, today: Optional[date] = None) -> Optional[tuple]:
    """(kWh a day, how many months) from his meter's last three months with readings, or None."""
    from core.utility_bills import _back, kwh_used

    today = today or date.today()
    month = today.strftime("%Y-%m")
    found = []
    for n in range(1, 13):
        used = kwh_used(context, _back(month, n))
        if used:
            found.append(used)
        if len(found) == 3:
            break
    if not found:
        return None
    return round(sum(found) / len(found) / 30.4, 1), len(found)


def _number(words, pattern: str) -> Optional[float]:
    """Pure logic. A number before a unit pattern in his words, or None."""
    got = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*" + pattern, str(words or ""), re.I)
    return float(got.group(1).replace(",", "")) if got else None


PANEL_W, PANEL_SQFT, GROUND_SPACING = 400, 21.5, 1.5  # a 400 W panel's face; ground rows set apart against shade
# asking for the room panels take, never "solar for a 2000 sq ft house" or "my office space" (the review)
_AREA = re.compile(r"\bhow (?:many square (?:feet|foot)|much (?:roof |ground )?(?:space|room|area))\b", re.I)


def panel_area(words: str) -> str:
    """Pure logic. The room the array his words give takes (its kW, its watts or its panels: "5 kw", "12 panels",
    "20 400w solar panels" twenty of them),
    at `PANEL_SQFT` a panel, on a roof and on the ground; asks for its size when his words don't give one."""
    said = str(words or "")
    kw = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:kw|kilowatts?)\b", said, re.I)
    watts = re.search(r"\b(\d[\d,]*)\s*(?:w|watts?)\b(?!\s*(?:solar\s*)?panels?)", said, re.I)
    count = re.search(r"\b(\d{1,3})\s+(?:\d{3}\s*(?:w|watts?)\s+)?(?:solar\s+)?panels?\b", said, re.I)
    size = re.search(r"\b(\d{3})\s*(?:w|watts?)\s*(?:solar\s*)?panels?\b", said, re.I)
    each = float(size.group(1)) if size else PANEL_W
    if count:
        panels = int(count.group(1))
    elif kw or watts:
        system = float(kw.group(1)) * 1000 if kw else float(watts.group(1).replace(",", ""))
        panels = math.ceil(system / each)
    else:
        return ("How big an array? Say its kilowatts (\"5 kW\") or panels (\"12 panels\"), or ask \"how much solar do I "
                "need?\" and I'll size it from your use first.")
    face = panels * PANEL_SQFT * each / PANEL_W
    return (f"{panels} panels of {each:g} W ({panels * each / 1000:g} kW) take about {face:,.0f} square feet of panel "
            f"(about {PANEL_SQFT * each / PANEL_W:.1f} each, a {PANEL_W} W panel being about 6.7 by 3.4 feet). On a "
            f"roof, add a foot or two of clearance at the edges (fire code often wants 18 to 36 inches); on the ground, "
            f"rows set apart so they don't shade each other take about {face * GROUND_SPACING:,.0f} square feet. A "
            "south-facing roof or rack is best; east or west gives about 15% less.")


# a system's price asked (a whole-turn sweep, 2026-12-03: "how much does a solar system cost for a house?" went to
# the model): typical late-2026 US prices a watt (as core/buying_prices' solar panels), and the EIA's average house
_COST = re.compile(r"\b(?:cost\w*|price\w*|run me|set me back)\b|\bhow much (?:is|are|would|will) (?:a |an )?"
                   r"solar (?:system|setup|array|installation)\b", re.I)
INSTALLED = (2.5, 3.5)
PANELS_ONLY = (0.25, 0.6)
TYPICAL_HOUSE_KWH_MONTH = 900


def say(context, what: str = "", words: str = "") -> str:
    """The answer (see the module's opening); a question about the solar he has goes to the power picture, and one
    about the room panels take to `panel_area`. A follow-up's own words decide its figures and whether it's the
    house or the essentials; for the essentials, only the loads his words (and the question they follow) name, when
    they name some (a fridge named is one of them, never the house's bill: a sweep, 2026-12-02). Its cost asked, the
    array priced installed and as panels alone (`INSTALLED`, `PANELS_ONLY`), and with no use known, a typical house's
    (`TYPICAL_HOUSE_KWH_MONTH`), said as typical."""
    from core import eng_calcs, power_picture

    asked = str(words or "").split(" (after:")[0]  # his own words, never the tool's "essentials" label
    if _AREA.search(asked) and not re.search(r"\bkwh\b", asked, re.I):
        return panel_area(asked)
    words = f"{what} {words}"
    if HAVE_ENOUGH.search(words):  # about the solar he has: the power picture's answer (live check 2026-11-24)
        return power_picture.say(context)
    own = words.split(" (after:")[0]  # a follow-up's own words decide; the question it follows fills the rest

    def figure(pattern):
        """A number from the follow-up's own words, else from the whole."""
        found = _number(own, pattern)
        return found if found is not None else _number(words, pattern)

    # his house named is the house, a fridge in it or not (the review, 2026-12-02)
    house = re.compile(r"whole house|the house|whole home|\b(?:my|our) (?:house|home)\b(?!\s+(?:freezer|fridge))", re.I)
    # a fridge named is one of the essentials too (a sweep, 2026-12-02: it was sized as the whole house's bill)
    backup = re.compile(r"essential|backup|off.?grid|well pump|freezer|fridge|refrigerator|outage|the pumps", re.I)
    essentials = (bool(backup.search(own)) and not house.search(own)) if (house.search(own) or backup.search(own)) \
        else bool(backup.search(words))
    sun = figure(r"(?:peak\s*)?sun\s*hours?")
    panel = figure(r"(?:w|watt)s?\b(?:\s*(?:solar\s*)?panels?)")
    inputs = {"sun": f"{sun:g} h"} if sun else {}
    if panel:
        inputs["panel"] = f"{panel:g} W"
    if essentials:
        rows, mine = power_picture.loads(context)
        # the loads his words name, the question it follows's too ("a chest freezer", then "and a well pump?"): only
        # those; none named, all his essentials (the twenty-first sweep: a freezer alone had been sized as all of them)
        named = _loads_meant(rows, asked or own, words)
        if named:
            rows = named
        daily = sum(r["kwh_day"] for r in rows)
        inputs.update({"daily": f"{daily:g} kWh", "days": str(ESSENTIAL_DAYS)})
        names = ", ".join(r["name"] for r in rows)
        ask = "; tell me yours, like \"the well pump draws 1000 watts for an hour a day\")"
        if named:
            source = (f"your {names} ({daily:.3g} kWh a day)" if mine else
                      f"a typical {names} ({daily:.3g} kWh a day" + ask)
        else:
            source = (f"your essentials ({daily:.3g} kWh a day: {names})" if mine else
                      f"typical homestead essentials ({daily:.3g} kWh a day: {names}" + ask)
    else:
        month = _number(own, r"kwh\s*(?:a|per|each)?\s*month")
        day = _number(own, r"kwh\s*(?:a|per|each)\s*day")
        if month is None and day is None:  # none in the follow-up's own words: the question it follows
            month = _number(words, r"kwh\s*(?:a|per|each)?\s*month")
            day = _number(words, r"kwh\s*(?:a|per|each)\s*day")
        bare = figure(r"kwh\b")  # the model often passes only "900 kWh": a month's at 100 or more, else a day's
        metered = house_kwh_day(context)
        if not (day or month) and bare:
            month, day = (bare, None) if bare >= 100 else (None, bare)
        if day:
            daily, source = day, f"the {day:g} kWh a day you said"
        elif month:
            daily, source = round(month / 30.4, 1), f"the {month:g} kWh a month you said"
        elif metered:
            daily, source = metered[0], f"your meter's last {metered[1]} month{'s' if metered[1] != 1 else ''}"
        elif _COST.search(own):  # "what does a solar system cost for a house?": a typical house's, said as typical
            daily = round(TYPICAL_HOUSE_KWH_MONTH / 30.4, 1)
            source = (f"a typical US house ({TYPICAL_HOUSE_KWH_MONTH} kWh a month, the EIA's average; tell me your "
                      "bill's kWh for yours)")
        else:
            return ("How much power does the house use? The kWh on your electric bill (\"we use 900 kWh a month\") is "
                    "what I size from; or ask for the essentials only (well pump, freezer, the greenhouse pumps) "
                    "for a backup system.")
        inputs["daily"] = f"{daily:g} kWh"
    try:
        result = eng_calcs.calculate("solar_array", inputs)
    except eng_calcs.CalcError as problem:
        return str(problem)
    sun_said = (f"the {sun:g} peak sun hours you gave" if sun else
                "4 peak sun hours, an assumption: much of the US gets about 4 to 5 a day over a year, less in winter, "
                "and NREL's PVWatts gives your own site's")
    cost = ""
    if _COST.search(own):  # its price asked: the array's watts at the usual installed and do-it-yourself prices
        from core.region import money

        watts = result["values"]["array"].si
        cost = (f" Grid-tied and installed, that's about {money(round(watts * INSTALLED[0], -2), ',.0f')} to "
                f"{money(round(watts * INSTALLED[1], -2), ',.0f')} (about {money(INSTALLED[0])} to "
                f"{money(INSTALLED[1])} a watt); the panels alone about {money(round(watts * PANELS_ONLY[0], -2), ',.0f')}"
                f" to {money(round(watts * PANELS_ONLY[1], -2), ',.0f')}. Batteries for backup or off grid are on top "
                "(ask \"what would it cost to go off grid?\"). Check what credits or rebates apply where you are.")
    return (f"From {source}, at {sun_said}: {result['said']}{cost} " + result["caveat"])


_ALL = re.compile(r"\b(?:all|every|everything|whole|essentials|the rest|everything else|backup system)\b", re.I)
_LEFT_OUT = re.compile(r"\b(?:not counting|without|except(?: for)?|other than|besides|minus|leaving out|but not)\s+"
                       r"(?:the |my |our )?(?P<what>[a-z ]{2,40}?)(?=[,.?!]|\s+(?:and|or|for|to|on)\b|$)", re.I)


def _loads_meant(rows: list, own: str, words: str) -> list:
    """Pure logic. The loads his words mean, [] for all of them: the ones his own words name, best match only ("the
    freezer in the shop" is the shop freezer, not every freezer); with none named, the ones the question it follows
    named, unless his words widen it again ("and all my essentials?", "everything else"), and added to them on "and
    a well pump?"; never one he leaves out
    ("not counting the freezer"), and "keep the lights on" is an outage, never the lights alone (the review)."""
    from core.power_picture import _named, _said

    def best(text):
        """The loads a text names, only those with the best score."""
        text = re.sub(r"\bkeep(?:ing)? the lights on\b", " ", text, flags=re.I)
        text = _LEFT_OUT.sub(" ", text)
        said = _said(text)
        scored = [(_named(r, said), r) for r in rows]
        top = max((s for s, _r in scored), default=0)
        return [r for s, r in scored if s and s == top]

    if re.search(r"\b(?:essentials|backup|everything)\s+(?:like|such as|including)\b", own, re.I):
        own = re.split(r"\b(?:like|such as|including)\b", own, maxsplit=1, flags=re.I)[0]  # examples: all of them
    left_out = [m.group("what") for m in _LEFT_OUT.finditer(own)]
    out_rows = [r for w in left_out for r in rows if _named(r, _said(w))]
    mine = best(own)
    before = best(words.split(" (after:", 1)[1]) if " (after:" in words else []
    if mine and before and re.match(r"\s*(?:and|plus|also|add|with)\b", own, re.I):
        mine = before + [r for r in mine if r not in before]  # "and a well pump?" after the freezer: both
    if not mine and not _ALL.search(own):
        mine = before
    if _ALL.search(own) and not mine:
        mine = []
    if out_rows:
        base = mine or rows
        return [r for r in base if r not in out_rows]
    return mine


def _tool(context, arguments: dict) -> str:
    """Tool size_solar: `say` with what he asked for and his words."""
    return say(context, str(arguments.get("what", "") or ""), str(arguments.get("question", "") or ""))


def register_solar_size_actions(registry) -> None:
    """Registers size_solar."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="size_solar", domain="power",
        description="Planning solar he doesn't have yet: how many panels to buy and how big a battery, for the whole "
                    "house from his kWh, or for the essentials (well pump, freezer, greenhouse pumps) off-grid, worked "
                    "out in code. \"Do I have enough solar?\" about what he has now is power_picture, not this.",
        parameters={"type": "object", "properties": {
            "what": {"type": "string", "description": "house or essentials"},
            "question": {"type": "string", "description": "his words, with any kWh, sun hours or panel size"}},
            "required": []},
        handler=_tool, trigger_phrases=("how many solar panels", "how many panels", "solar panels would",
                                        "size a solar", "solar array", "solar system for", "panels do i need",
                                        "panels would i need", "go solar", "going solar", "solar setup"),
    ))
