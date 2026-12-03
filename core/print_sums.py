"""
core.print_sums
=================

A 3D print's usual figures, worked out in code (a sweep, 2026-12-02: "how much does it cost to 3d print
something?", "how much filament for a print?" and "how long does a 3d print take?" each went to the model). His own
products' costs, from his spools and his sliced files, are core/print_shop's; this is the rule of thumb before he
has those.

- **A print's cost** (`print_cost`): its filament by the gram (`FILAMENT_PER_KG`, a typical spool of PLA or PETG)
  and the printer's power by the hour (`PRINTER_WATTS` at `POWER_RATE`), worked out when his words give grams or
  hours, else the rule with an example; in his currency through core.region.money.
- **Filament for a print** (`FILAMENT_FOR`): the slicer's figure, and what a spool holds.
- **How long a print takes** (`PRINT_TIME`): the usual times by size and settings, and what the slicer says.

`print_rule(context, words)` answers; `register_print_sum_actions` puts it on the 3D Printer app as `print_sum`.
"""

from __future__ import annotations

import re
from typing import Optional

FILAMENT_PER_KG = (18.0, 25.0)  # a 1 kg spool of PLA or PETG, late 2026, US
PRINTER_WATTS = 120  # a bed-slinger or a small enclosed printer, on average while printing
POWER_RATE = 0.17  # a typical kWh

FILAMENT_FOR = ("The slicer says it exactly: slice the file and it shows the grams (and meters) before you print. As "
                "a feel: a keychain or a small bracket is 5 to 15 g, a phone stand 30 to 60 g, a planter 100 to 200 g, "
                "a helmet-sized piece 500 g or more. A 1 kg spool of 1.75 mm PLA is about 330 m; supports and a brim "
                "add 10 to 30%.")
PRINT_TIME = ("Most small parts take 1 to 4 hours, a phone stand or a planter 4 to 12, a big piece a day or more. "
              "The slicer gives the time; what moves it most: size, layer height (0.28 mm about twice as fast as "
              "0.12), infill (15% is plenty for most things), walls and supports, and speed. Print a small test first "
              "on a new file.")

_ASKS = (
    (r"\b(?:how much|what) (?:does it |would it |will it )?cost\w*\b[^?]*\b(?:3d|3-d) ?print\w*\b|\bcost of (?:a )?"
     r"(?:3d |3-d )print\b|\b(?:3d|3-d) print\w*\b[^?]*\bcost\b|\b\d[\d,.]*\s*(?:g|grams?|kg|kilos?|h|hrs?|hours?|"
     r"min(?:ute)?s?|days?)\b[^?]*\bprint\w*\b[^?]*\bcost\b", "cost"),
    (r"\bhow much filament (?:does|will|would|do) (?:a|one|the|this|that) (?:3d )?print (?:take|use|need)\b|\bhow much "
     r"filament (?:for|in) (?:a|one) (?:3d )?print\b|\bhow many (?:grams|meters) of filament (?:does|will|for|in) (?:a|"
     r"one|the) (?:3d )?print\b", "filament"),
    (r"\bhow long (?:does|do|will|would) (?:a |this )?(?:3d|3-d) prints? (?:take|run)\b|\bhow long (?:does|do|will|would) "
     r"it take to (?:3d|3-d) print\b|\bhow long to (?:3d|3-d) print\b", "time"),
)
# paper, ink, photos, art, resin, a printer's own price, his own prints and shop, a house or a gun: never these
_NOT_THESE = re.compile(r"\b(?:printers?|ink|paper|toner|photos?|posters?|canvas|flyers?|documents?|resin|shop|ship\w*|"
                        r"staples|walgreens|cvs|my|our|left|waste\w*|house|home|building|gun|firearms?|painting)\b", re.I)


def _money(value: float) -> str:
    """A figure in his currency: cents under ten, whole above."""
    from core.region import money

    return money(value, ",.2f") if value < 10 else money(value, ",.0f")


def print_cost(words: str) -> str:
    """For "how much does it cost to 3d print something?": filament by the gram and power by the hour, worked out
    for the weight and time his words give ("a 50 gram print that takes 3 hours", "1,000 g", "1.5 kg", "3 hours 20
    minutes", "1h30m", "2 days": the review), one figure when the low and the high come out the same; else the rule
    with an example."""
    said = str(words or "")
    num = r"(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"
    grams_said = re.search(num + r"\s*(?:g|grams?)\b", said, re.I)
    kilos = re.search(num + r"\s*(?:kg|kilos?|kilograms?)\b", said, re.I)
    grams = (float(grams_said.group(1).replace(",", "")) if grams_said else 0.0) + (
        float(kilos.group(1).replace(",", "")) * 1000 if kilos else 0.0)
    h_said = re.search(num + r"\s*(?:h|hrs?|hours?)(?=\d|\b)", said, re.I)
    m_said = re.search(r"(?:\b|(?<=h))(\d+)\s*(?:m|mins?|minutes?)\b", said, re.I)
    d_said = re.search(num + r"\s*days?\b", said, re.I)
    hours = (float(h_said.group(1).replace(",", "")) if h_said else 0.0) + (
        float(m_said.group(1)) / 60 if m_said else 0.0) + (float(d_said.group(1).replace(",", "")) * 24 if d_said else 0.0)
    low_g, high_g = FILAMENT_PER_KG[0] / 1000, FILAMENT_PER_KG[1] / 1000
    power_h = PRINTER_WATTS / 1000 * POWER_RATE
    if grams or hours:
        g, h = grams, round(hours, 2)
        low, high = g * low_g + h * power_h, g * high_g + h * power_h
        parts = ([f"{g:g} g of filament {_money(g * low_g)} to {_money(g * high_g)}"] if g else []) + (
            [f"{h:g} hours of power about {_money(h * power_h)}"] if h else [])
        missing = (" Add its grams from the slicer for the filament." if not g else
                   " Add its hours from the slicer for the power." if not h else "")
        span = _money(low) if _money(low) == _money(high) else f"{_money(low)} to {_money(high)}"
        return (f"About {span}: " + "; ".join(parts) + "." + missing + " Wear (nozzles, the "
                "bed, belts) adds a few cents an hour, failed prints more; your time is apart.")
    return (f"Mostly filament: about {_money(low_g * 100)} to {_money(high_g * 100)} per 100 g "
            f"({_money(FILAMENT_PER_KG[0])} to {_money(FILAMENT_PER_KG[1])} a 1 kg spool), plus about "
            f"{_money(power_h)} an hour of power. A 50 g part over 3 hours comes to about "
            f"{_money(50 * low_g + 3 * power_h)} to {_money(50 * high_g + 3 * power_h)}. Tell me its grams and hours "
            "from the slicer and I'll work yours out; for selling, ask \"what should I charge for my prints?\".")


def print_rule(context, words: str = "") -> Optional[str]:
    """The answer his words ask (see the module's opening), or None when they ask none of these: a 3D print said as
    one ("3d", or its grams or hours), never paper, ink, a photo or art print, resin, a printer's own price, his own
    prints, stock or shop, nor a house or a gun (`_NOT_THESE`, the review)."""
    said = str(words or "")
    if not re.search(r"\b(?:3d|3-d|print\w*|filament|slicer)\b", said, re.I) or _NOT_THESE.search(said):
        return None
    for pattern, kind in _ASKS:
        if re.search(pattern, said, re.I):
            return {"cost": print_cost, "filament": lambda w: FILAMENT_FOR, "time": lambda w: PRINT_TIME}[kind](said)
    return None


def register_print_sum_actions(registry) -> None:
    """Registers print_sum (the 3D Printer app's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="print_sum", domain="printer",
        description="A 3D print's usual figures: what a print costs (filament by the gram, power by the hour, worked "
                    "out for the grams and hours said), how much filament a print takes, and how long a print takes.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: print_rule(c, str(a.get("question") or "")) or (
            "Ask what a print costs, how much filament it takes, or how long it takes."),
        prompt_arg="question", trigger_phrases=()))
