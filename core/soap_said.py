"""
core.soap_said
================

"How much lye do I need for a batch of soap?" in his words (a sweep, 2026-12-01: it went to the model, though the
soap lye calculator was built: core/eng_calcs' soap_lye). His oils and their weights as he says them ("24 oz lard, 6
oz coconut and 2 oz castor", ounces, pounds, grams or kilograms; "at 8% superfat"), worked out by that calculator,
and said back in his own unit with the calculator's safety lines and its draft caveat; a soap from his own lard or
tallow with no oils named is a starter recipe worked out the same way, said as one. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

OILS = {"olive": r"olive(?: oil)?", "coconut": r"coconut(?: oil)?", "lard": r"lard|pork fat", "tallow":
        r"(?:beef )?tallow|beef fat", "castor": r"castor(?: oil)?"}
_AMOUNT = r"(\d+(?:\.\d+)?)\s*(oz|ounces?|g|grams?|lbs?|pounds?|kg|kilos?|kilograms?)\b\s*(?:of\s+)?(?:the\s+)?"
_UNIT = {"oz": "oz", "ounce": "oz", "ounces": "oz", "g": "g", "gram": "g", "grams": "g", "lb": "lb", "lbs": "lb",
         "pound": "lb", "pounds": "lb", "kg": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg", "kilograms": "kg"}
TO_GRAMS = {"g": 1.0, "oz": 28.349523125, "lb": 453.59237, "kg": 1000.0}
STARTER = {"lard": (24, "oz"), "coconut": (6, "oz"), "castor": (2, "oz")}  # a plain lard bar, a common starting recipe


def oils_in(words: str) -> tuple[dict, Optional[str]]:
    """Pure logic. ({oil: (amount, unit)} his words give, the unit he used most), e.g. "24 oz lard and 6 oz coconut"
    -> ({"lard": (24, "oz"), "coconut": (6, "oz")}, "oz"); an oil the calculator doesn't know is left out."""
    found, units = {}, []
    for name, pattern in OILS.items():
        hit = re.search(_AMOUNT + rf"(?:{pattern})\b", str(words or ""), re.I)
        if hit:
            unit = _UNIT[hit.group(2).lower()]
            found[name] = (float(hit.group(1)), unit)
            units.append(unit)
    return found, (max(set(units), key=units.count) if units else None)


def _in_unit(grams: float, unit: str) -> str:
    """Pure logic. A weight in his unit ("4.4 oz", "125.7 g")."""
    value = grams / TO_GRAMS[unit]
    return f"{value:.1f} {unit}" if unit in ("oz", "lb") else f"{value:.1f} {unit}"


def say(context, words: str = "") -> str:
    """The lye and water for his oils at his superfat (5% unless said), in his unit; a starter lard bar when he
    names no oils; the oils the calculator knows when he names others."""
    from core import eng_calcs

    said = str(words or "")
    oils, unit = oils_in(said)
    starter = not oils
    if starter:
        oils, unit = dict(STARTER), "oz"
    superfat = re.search(r"(\d{1,2}(?:\.\d+)?)\s*%\s*(?:super ?fat)", said, re.I)
    inputs = {name: f"{amount:g} {u}" for name, (amount, u) in oils.items()}
    if superfat:
        inputs["superfat"] = f"{superfat.group(1)} %"
    try:
        result = eng_calcs.calculate("soap_lye", inputs)
    except eng_calcs.CalcError as problem:
        return str(problem)
    lye = result["values"]["lye"].si * 1000  # the calculator's grams, kept in kilograms
    water = result["values"]["water"].si * 1000
    listed = ", ".join(f"{amount:g} {u} {name}" for name, (amount, u) in oils.items())
    fat = superfat.group(1) if superfat else "5"
    head = (f"A starter bar from your own lard ({listed}): " if starter else f"For {listed}: ")
    out = (f"{head}{_in_unit(lye, unit)} of lye (sodium hydroxide, 100% pure) in {_in_unit(water, unit)} of water, at "
           f"{fat}% superfat. Weigh everything on a scale, never by volume. Wear gloves and eye protection, add the lye "
           "to the water (never water to lye), and work with air moving; mix at about 100 to 110 F, pour at trace, "
           "and cure the bars 4 to 6 weeks.")
    if starter:
        out += " Name your own oils and weights (olive, coconut, lard, tallow, castor) and I'll work yours out."
    return out + " " + eng_calcs.CAVEAT


def register_soap_actions(registry) -> None:
    """Registers soap_lye_said (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="soap_lye_said", domain="kitchen",
        description="The lye and water for a batch of cold-process soap from the oils and weights he says (olive, "
                    "coconut, lard, tallow, castor), at his superfat.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("how much lye", "lye for soap", "lye do i need", "soap recipe")))
