"""
core.shop_sums
================

The workshop's everyday sums, in code (a sweep of making things, 2026-12-01: each went to the model):

- **Paint and stain** (`paint_needed`): a room's walls from its size (length by width, an 8 ft ceiling unless a third
  number or "9 foot ceilings" says otherwise), less a door and a window, at about 350 square feet a gallon, two coats;
  the ceiling too when he says so; a fence's stain from its length and height (6 ft unless said), one side unless
  "both sides", at about 150 to 200 square feet a gallon on rough wood; a deck's from its size, 150 to 250.
- **Candle wax** (`candle_wax`): the wax for the candles his words count, in his jars' size (8 oz unless said),
  soy wax weighing about 0.86 oz a fluid ounce, a jar filled to about 85%, and the fragrance at 6 to 10% of the wax.
- **A cutting board's finish** (`food_safe_finish`): food-grade mineral oil and a beeswax board butter, how to put
  them on and keep them up, and what never to use.
- **Two-stroke mix** (`two_stroke_mix`): the oil for his gallons (or litres) at the ratio he names, 128 fluid
  ounces a gallon over the ratio; with no ratio, the usual ones and where his engine's is written.
- **Wire for a circuit** (`wire_for_amps`): the usual copper gauge for the amps (15 A on 14, 20 on 12, 30 on 10, 40
  on 8, 50 on 6, 60 on 4), aluminum two sizes up, a long run a size up, and the code and an inspection for the work.
- **Board feet in his words** (`board_feet_said`, `boards_said`): "a 2x6x8", "5 2x4x10s", several at once.

Figures are the usual label and trade figures, said as such. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

WALL_GAL_SQFT = 350  # a gallon of wall paint, one coat, on smooth drywall
DOOR_SQFT, WINDOW_SQFT = 20, 15
STAIN_GAL_SQFT = {"fence": (150, 200), "deck": (150, 250)}  # rough or weathered wood drinks more
JAR_FILL, WAX_OZ_PER_FLOZ = 0.85, 0.86  # how full a jar is poured; soy wax's weight a fluid ounce


def _size(said: str) -> list[float]:
    """Pure logic. The numbers of a size as said ("10x12", "10 by 12 by 9"), in order."""
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?"
                      r"(?:\s*(?:x|by)\s*(\d+(?:\.\d+)?))?", said, re.I)
    return [float(n) for n in found.groups() if n] if found else []


def _gallons(low: float, high: float) -> str:
    """Pure logic. "about 6 to 8 gallons", or "about 1 gallon" when both round up the same (never "1 to 1")."""
    a, b = math.ceil(low), math.ceil(high)
    if a == b:
        return f"about {a} gallon{'s' if a != 1 else ''}"
    return f"about {a} to {b} gallons"


def paint_needed(context, words: str = "") -> str:
    """For "how much paint for a 10x12 room?" or "how much stain for a 200 foot fence?": the gallons, from the size
    his words give (see the module's opening), a range that rounds to one said as one (`_gallons`); asks for the size
    when there's none."""
    said = str(words or "")
    if re.search(r"\bfence\b", said, re.I):
        figures = list(re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s*(?:'|ft\b|foot\b|feet\b)(\s*(?:tall|high))?", said, re.I))
        long_ = [f for f in figures if not f.group(2)]
        tall = [f for f in figures if f.group(2)]
        if not long_:
            return "How long is the fence? Like \"stain for a 200 foot fence\" (6 ft tall unless you say)."
        feet = float(long_[0].group(1).replace(",", ""))
        height = float(tall[0].group(1)) if tall else 6.0
        sides = 2 if re.search(r"\bboth sides\b", said, re.I) else 1
        area = feet * height * sides
        low, high = (area / c for c in reversed(STAIN_GAL_SQFT["fence"]))
        return (f"A {feet:,.0f} ft fence {height:g} ft tall, {'both sides' if sides == 2 else 'one side'}: "
                f"{area:,.0f} square feet, {_gallons(low, high)} of stain (150 to 200 "
                "square feet a gallon on rough wood; a second coat on new or dry wood takes about half again). Let "
                "new pressure-treated wood dry a few weeks first: water beads on it until it's ready.")
    sizes = _size(said)
    if re.search(r"\bdeck\b", said, re.I):
        if len(sizes) < 2:
            return "How big is the deck? Like \"stain for a 12 by 16 deck\"."
        area = sizes[0] * sizes[1]
        low, high = (area / c for c in reversed(STAIN_GAL_SQFT["deck"]))
        return (f"A {sizes[0]:g} by {sizes[1]:g} deck, {area:,.0f} square feet of boards: {_gallons(low, high)} "
                "of stain a coat (150 to 250 square feet a gallon), plus railings and "
                "stairs. Clean and let it dry 2 days first.")
    if len(sizes) < 2:
        return "How big is the room? Like \"paint for a 10 by 12 room\" (8 ft ceilings unless you say)."
    ceiling = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)\s*ceilings?", said, re.I)
    height = sizes[2] if len(sizes) > 2 else float(ceiling.group(1)) if ceiling else 8.0
    walls = 2 * (sizes[0] + sizes[1]) * height - DOOR_SQFT - WINDOW_SQFT
    coats = 2
    gallons = walls * coats / WALL_GAL_SQFT
    out = (f"A {sizes[0]:g} by {sizes[1]:g} room with {height:g} ft ceilings: about {walls:,.0f} square feet of wall "
           f"(less a door and a window), two coats at about {WALL_GAL_SQFT} square feet a gallon: "
           f"{gallons:.1f} gallons, so {math.ceil(gallons)}.")
    if re.search(r"\b(?:and|plus|with|include|including) (?:the )?ceilings?\b|\bceilings? too\b", said, re.I):
        top = sizes[0] * sizes[1] * coats / WALL_GAL_SQFT
        out += f" The ceiling too: {top:.1f} gallons more of ceiling paint."
    return out + " Over a dark color or bare drywall, prime first; that's its own gallon or so."


def candle_wax(context, words: str = "") -> str:
    """For "how much wax for 12 candles?": the wax by weight for the candles his words count (one unless said; "2
    dozen" is 24; "8 oz candles" a size, never a count) in his jars' size (8 oz unless said), and the fragrance and
    wicks; pillars, tapers, tealights and beeswax go by the mold instead."""
    said = str(words or "")
    if re.search(r"\b(?:pillars?|tapers?|tea ?lights?|votives?|molded|beeswax)\b", said, re.I):
        # never a jar's soy figures for a pillar or a beeswax candle (the review)
        return ("This works out soy wax for container candles. For pillars, tapers, votives or beeswax, go by the "
                "mold: fill it with water, weigh that water in ounces, and use about 0.9 of it in wax by weight (beeswax "
                "about the same), times the candles. Pillar blend or beeswax, never container soy, which is too soft "
                "to stand.")
    dozen = re.search(r"\b(\d{1,3}|a|one|two|three|four|five|six)\s+dozen\b", said, re.I)
    count = re.search(r"\b(\d{1,4})\s+(?!(?:oz|ounces?|fl|lb)\b)(?:\w+\s+){0,2}(?:candles?|jars?|tins?)\b", said, re.I)
    if dozen:  # "2 dozen candles" is 24 (the review)
        n = dozen.group(1).lower()
        candles = 12 * ({"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(n) or int(n))
    else:
        candles = int(count.group(1)) if count else 1
    jar = re.search(r"(\d{1,2}(?:\.\d+)?)\s*(?:oz|ounce)", said, re.I)
    floz = float(jar.group(1)) if jar else 8.0
    wax = candles * floz * JAR_FILL * WAX_OZ_PER_FLOZ
    scent = (wax * 0.06, wax * 0.10)
    jars = f"{floz:g} oz jars" if candles != 1 else f"an {floz:g} oz jar" if str(floz).startswith("8") else \
        f"a {floz:g} oz jar"
    return (f"For {candles} candle{'s' if candles != 1 else ''} in {jars}" + ("" if jar else " (say yours)") +
            f": about {wax:.1f} oz of soy wax ({wax / 16:.2f} lb) by weight, the jar filled to about 85%, and "
            f"{scent[0]:.1f} to {scent[1]:.1f} oz of fragrance oil (6 to 10% of the wax, within the oil's own "
            f"limit), plus {candles} wick{'s' if candles != 1 else ''} sized for the jar's width. Weigh, never measure "
            "by volume; add the fragrance at about 185 F, pour at 135 F, and let them cure 1 to 2 weeks before "
            "burning. Never leave melting wax on the heat: use a double boiler or a melter.")


def food_safe_finish(context, words: str = "") -> str:
    """For "what's the best finish for a cutting board?": a finish that's food-safe, how to put it on and keep it,
    and what never to use."""
    return ("For a cutting board or butcher block: food-grade mineral oil, flooded on, left 20 minutes, the rest wiped "
            "off, every few hours until it stops soaking in, then a board butter (about 4 parts mineral oil to 1 part "
            "beeswax, melted together) for the top coat. Re-oil monthly or when it looks dry. Never a vegetable or "
            "olive oil (they go rancid), and no film finish like polyurethane or varnish on a cutting surface; for "
            "salad bowls and utensils, pure tung oil or a finish sold as food-safe once fully cured (30 days) also "
            "works.")


def board_feet_said(words: str) -> Optional[tuple[float, float, float, float]]:
    """Pure logic. (thickness in, width in, length ft, count) from his words ("a 2x6x8", "5 2x4x10s", "a 2 by 6, 8
    feet long"), or None."""
    said = str(words or "")
    three = re.search(r"(?:\b(\d{1,4})\s+)?\b(\d{1,2}(?:\.\d+)?)\s*(?:x|by)\s*(\d{1,2}(?:\.\d+)?)\s*(?:x|by)\s*"
                      r"(\d{1,2}(?:\.\d+)?)(?:\s*(?:'|ft|foot|feet))?", said, re.I)
    if three:
        return (float(three.group(2)), float(three.group(3)), float(three.group(4)),
                float(three.group(1)) if three.group(1) else 1.0)
    two = re.search(r"(?:\b(\d{1,4})\s+)?\b(\d{1,2}(?:\.\d+)?)\s*(?:x|by)\s*(\d{1,2}(?:\.\d+)?)s?\b[^?\d]{0,12}?"
                    r"(\d{1,2}(?:\.\d+)?)\s*(?:'|ft|foot|feet)", said, re.I)
    if two:
        return (float(two.group(2)), float(two.group(3)), float(two.group(4)),
                float(two.group(1)) if two.group(1) else 1.0)
    return None


def boards_said(words: str) -> list[tuple[float, float, float, float]]:
    """Pure logic. Every board his words give, split at "and" or a comma ("a 2x6x8 and 3 2x4x10s" is two), each as
    `board_feet_said` reads it."""
    parts = re.split(r"\s*(?:,|\band\b|\bplus\b)\s*", str(words or ""), flags=re.I)
    return [b for b in (board_feet_said(p) for p in parts) if b]


OZ_A_GALLON, ML_A_GALLON, ML_A_LITRE = 128, 3785, 1000
_RATIO = re.compile(r"\b(\d{2,3})\s*(?::|to|-)\s*1\b", re.I)


def two_stroke_mix(context, words: str = "") -> str:
    """The two-stroke oil for his gas at the ratio his words give ("50:1", "40 to 1"): fluid ounces and millilitres
    for the gallons (or litres) named ("2 1/2 gallons", "a half gallon"), else for 1, 2 1/2 and 5 gallons; with no ratio, the usual ones and where his
    engine's own is written."""
    said = str(words or "")
    ratio = _RATIO.search(said)
    if not ratio:
        return ("Most chainsaws, trimmers and blowers made in the last 20 years run 50 to 1 (2.6 oz of two-stroke oil "
                "a gallon); some older or other engines 40 to 1 (3.2 oz) or 32 to 1 (4 oz). The engine's own is on the "
                "fuel cap or in its manual, and the bottle of oil says the ratio it mixes to. Tell me the ratio and the "
                "gallons and I'll work it out.")
    r = int(ratio.group(1))
    if not 16 <= r <= 100:
        return f"{r} to 1 isn't a two-stroke mix I know; most run 50 to 1, older ones 40 or 32 to 1."
    litres = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:l|litres?|liters?)\b", said, re.I)
    if litres:
        amount = float(litres.group(1))
        return (f"{amount:g} litre{'s' if amount != 1 else ''} at {r} to 1: {amount * ML_A_LITRE / r:.0f} ml of "
                "two-stroke oil. Pour the oil in first, then the gas, and shake before each fill.")
    gal = re.search(r"\b(?:(\d+)\s+1/2|(\d+(?:\.\d+)?)|(a half|half a|a|one|two|five))\s*(?:-\s*)?gal(?:lons?|s)?\b",
                    said, re.I)
    if gal:
        if gal.group(1):
            g = float(gal.group(1)) + 0.5
        elif gal.group(2):
            g = float(gal.group(2))
        else:
            g = {"a half": 0.5, "half a": 0.5, "a": 1.0, "one": 1.0, "two": 2.0, "five": 5.0}[gal.group(3).lower()]
        sizes = [g]
    else:
        sizes = [1.0, 2.5, 5.0]
    parts = [f"{g:g} gallon{'s' if g != 1 else ''}: {g * OZ_A_GALLON / r:.1f} oz ({g * ML_A_GALLON / r:.0f} ml)"
             for g in sizes]
    return (f"At {r} to 1, " + "; ".join(parts) + " of two-stroke oil. Pour the oil in first, then the gas, shake "
            "before each fill, and use the mix within about a month (longer with stabilizer or ethanol-free gas).")


# copper wire for a circuit's breaker: the usual sizes in a house (NM-B cable at its 60 C rating; THHN in conduit can
# carry more at 75 C, but the breaker and the terminals set the limit)
COPPER_AWG = ((15, "14"), (20, "12"), (30, "10"), (40, "8"), (50, "6"), (60, "4"))
ALUMINUM_AWG = ((15, "12"), (20, "10"), (30, "8"), (40, "6"), (50, "4"), (60, "2"))
_AMPS = re.compile(r"\b(\d{2,3})\s*(?:-\s*)?(?:amps?|a)\b", re.I)


def wire_for_amps(context, words: str = "") -> str:
    """The copper wire gauge for a circuit's amps (`COPPER_AWG`, or `ALUMINUM_AWG` when he says aluminum), the
    long-run note (a run said with a comma read whole), and that
    the breaker protects the wire; said as the usual sizes, with the local code and an inspection or electrician
    for the work. Asked the other way, a gauge with no amps ("what breaker for 12 gauge wire"), the breaker that wire
    takes (sweep 484)."""
    said = re.sub(r"(?<=\d),(?=\d{3}\b)", "", str(words or ""))
    found = _AMPS.search(said)
    gauge = re.search(r"\b(14|12|10|8|6|4)[- ]?(?:gauge|ga|awg)\b", said, re.I)
    if not found and gauge:
        aluminum = bool(re.search(r"\balumin(?:um|ium)\b", said, re.I))
        amps = next((limit for limit, awg in (ALUMINUM_AWG if aluminum else COPPER_AWG) if awg == gauge.group(1)), None)
        if amps:
            return (f"{gauge.group(1)} gauge {'aluminum' if aluminum else 'copper'} wire takes a {amps} A breaker at most "
                    "in a house: the breaker protects the wire, so never a bigger one, though a smaller one "
                    "is always safe. Your local code and an inspection or electrician for the work.")
    if not found:
        return ("Which circuit, in amps? The usual copper sizes: 15 A on 14 gauge, 20 A on 12, 30 A on 10, 40 A on 8, "
                "50 A on 6, 60 A on 4.")
    amps = int(found.group(1))
    aluminum = bool(re.search(r"\balumin(?:um|ium)\b", said, re.I))
    size = next((awg for limit, awg in (ALUMINUM_AWG if aluminum else COPPER_AWG) if amps <= limit), None)
    if size is None:
        return (f"{amps} A is beyond a branch circuit: a feeder or service that size is sized by its run, its "
                "conductor type and the code's tables. That one is for an electrician and an inspection.")
    step = next(limit for limit, awg in (ALUMINUM_AWG if aluminum else COPPER_AWG) if awg == size)
    note = f" (wired as a {step} A circuit would be)" if step != amps else ""
    long_run = re.search(r"\b(\d{3,4})\s*(?:ft|feet|foot)\b", said, re.I)
    run = " Runs over about 100 feet go a size bigger for voltage drop."
    if long_run and int(long_run.group(1)) >= 300:
        run = (f" At {int(long_run.group(1)):,} feet the voltage drop rules the size, not the breaker: several sizes "
               "bigger, worked out for that run's load and voltage (about 3% drop is the usual aim).")
    elif long_run and int(long_run.group(1)) >= 100:
        run = (f" At {int(long_run.group(1)):,} feet the voltage drop adds up: go a size bigger (about 3% drop is the "
               "usual aim), more so on 120 V than 240 V.")
    metal = ("aluminum (two sizes bigger than copper's; with terminals rated AL/CU and antioxidant paste)" if aluminum
             else "copper, the usual size in a house (NM-B cable; aluminum runs two sizes bigger)")
    return (f"{amps} A: {size} gauge{note} {metal}. The breaker is there to protect the wire, so never put a bigger breaker on smaller wire.{run} "
            "Your local code and the appliance's own "
            "nameplate have the last word, and a new circuit wants a permit and an inspection, or an electrician.")


def register_shop_sum_actions(registry) -> None:
    """Registers paint_needed, food_safe_finish, two_stroke_mix and wire_for_amps (the Toolbox's) and candle_wax (the
    Kitchen's, beside soap): read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, domain, fn, description, phrases in (
        ("paint_needed", "toolbox", paint_needed, "The paint for a room, or the stain for a fence or deck, by its size.",
         ("how much paint", "gallons of paint", "how much stain")),
        ("food_safe_finish", "toolbox", food_safe_finish, "A food-safe finish for a cutting board or butcher block.",
         ("finish for a cutting board", "cutting board oil", "food safe finish")),
        ("two_stroke_mix", "toolbox", two_stroke_mix, "The two-stroke oil for an amount of gas at a mix ratio (50:1).",
         ("two stroke mix", "mix ratio", "oil for a gallon", "50 to 1", "50:1")),
        ("wire_for_amps", "toolbox", wire_for_amps, "The copper wire gauge for a circuit's amps, with the code notes.",
         ("wire size", "what gauge wire", "wire for a 30 amp", "wire for 20 amps")),
        ("candle_wax", "kitchen", candle_wax, "The wax, fragrance and wicks for a batch of container candles.",
         ("how much wax", "wax for candles", "candle wax")),
    ):
        registry.register(AssistantAction(name=name, domain=domain, description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
