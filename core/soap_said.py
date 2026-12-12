"""
core.soap_said
================

"How much lye do I need for a batch of soap?" in his words (a sweep, 2026-12-01: it went to the model, though the
soap lye calculator was built: core/eng_calcs' soap_lye). His oils and their weights as he says them ("24 oz lard, 6
oz coconut and 2 oz castor", ounces, pounds, grams or kilograms; "at 8% superfat"), worked out by that calculator,
and said back in his own unit with the calculator's safety lines and its draft caveat; a soap from his own lard or
tallow with no oils named is a starter recipe worked out the same way (tallow's own when he says tallow), said as one. Every weight is said to the
gram beside his unit (`_in_unit`: a tenth of a pound off is a caustic bar), and a fat the calculator doesn't know
(`unknown_oils`: shea butter, sunflower) refuses the batch rather than leave it out. Read only.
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
    """Pure logic. A weight in his unit with its grams beside it ("4.43 oz (125.7 g)", "125.7 g"): lye is weighed to the
    gram, so never rounded to a tenth of a pound (0.262 lb said as 0.3 is 14% too much lye, a caustic bar)."""
    if unit == "g":
        return f"{grams:.1f} g"
    value = grams / TO_GRAMS[unit]
    return f"{value:.2f} {unit} ({grams:.1f} g)"


def unknown_oils(words: str) -> list[str]:
    """Pure logic. The fats his words weigh out that the calculator doesn't know ("8 oz shea butter" -> ["shea butter"]):
    each changes the lye, so the answer refuses rather than leave it out."""
    out = []
    for hit in re.finditer(_AMOUNT + r"([a-z]+(?: (?:butter|oil|wax|fat))?)", str(words or ""), re.I):
        what = hit.group(3).lower()
        if any(re.fullmatch(rf"(?:{pattern})", what, re.I) or re.match(rf"(?:{pattern})\b", what, re.I)
               for pattern in OILS.values()):
            continue
        out.append(what)
    return out


CURE = ("Cold-process soap cures 4 to 6 weeks: on a rack, in a dry room with air moving, turned now and then. It's "
        "still caustic for the first days, so cut and handle it with gloves; the water leaves and the bar hardens and "
        "mellows over those "
        "weeks. Check a cured bar with pH strips (about 9 to 10 is right); higher, or a bar with white crystals or "
        "a greasy, crumbly feel, may be lye-heavy, so don't sell or use it. Hot-process soap is "
        "usable in a few days, and better after 2 weeks. Castile (all olive) improves for 6 months or more.")


def _each_oil(amount: float, unit: str, said: str) -> str:
    """The lye for a weight of oil he didn't name ("2 pounds of oil"), worked out by the calculator for each oil it
    knows at that weight and his superfat (5% unless said), with a reminder that a blend is worked out oil by oil (a
    whole-turn sweep, 2026-12-03: it went to the model)."""
    from core import eng_calcs

    superfat = re.search(r"(\d{1,2}(?:\.\d+)?)\s*%\s*(?:super ?fat)", said, re.I)
    each = []
    for name in OILS:
        inputs = {name: f"{amount:g} {unit}"}
        if superfat:
            inputs["superfat"] = f"{superfat.group(1)} %"
        try:
            result = eng_calcs.calculate("soap_lye", inputs)
        except eng_calcs.CalcError as problem:
            return str(problem)
        each.append(f"{name} {_in_unit(result['values']['lye'].si * 1000, unit)}")
    fat = superfat.group(1) if superfat else "5"
    return (f"It depends on the oil: {amount:g} {unit} of one oil at {fat}% superfat takes, in lye (sodium hydroxide, "
            f"100% pure): {'; '.join(each)}. For a blend, tell me each oil's weight (\"20 oz lard, 8 oz coconut and 4 "
            "oz olive\") and I'll work out the whole batch; an oil I don't know changes it, so never leave one out. "
            "Weigh on a scale, wear gloves and eye protection, and add lye to water, never water to lye. "
            + eng_calcs.CAVEAT)


def say(context, words: str = "") -> str:
    """The lye and water for his oils at his superfat (5% unless said), in his unit with its grams; a starter lard
    bar when he names no oils (a tallow bar when he says tallow); with an oil the calculator doesn't know among them, that it can't, never part of it;
    "how long do soap bars need to cure?" the cure (`CURE`); a weight of oil he didn't name ("2 pounds of oil"), each
    oil's lye at that weight (`_each_oil`), but beside a named oil, refused as an unknown one."""
    from core import eng_calcs

    said = str(words or "")
    if re.search(r"\bhow long\b[^?]*\bcure", said, re.I):
        return CURE
    others = unknown_oils(said)
    if not oils_in(said)[0]:  # an unnamed oil alone is `_each_oil`'s; beside a named one, never left out
        others = [w for w in others if w not in ("oil", "oils", "fat", "fats")]
    if others:  # never the lye for part of a recipe: a fat left out changes it
        return (f"I can only work out olive, coconut, lard, tallow and castor, and {', '.join(others)} changes the lye: "
                "run the whole recipe through a full soap calculator with every oil in it, or leave it out and ask me "
                "again.")
    oils, unit = oils_in(said)
    bare = None if oils else re.search(_AMOUNT + r"(?:oils?|fats?)\b", said, re.I)
    if bare:  # "how much lye for 2 pounds of oil?": it depends on the oil, so each one's at that weight, never a guess
        return _each_oil(float(bare.group(1)), _UNIT[bare.group(2).lower()], said)
    starter = not oils
    tallow = starter and re.search(r"\b(?:beef )?tallow\b|\bbeef fat\b", said, re.I)
    if starter:  # tallow's bar when tallow is said (a soap sweep, 2026-12-12: it had been called lard)
        oils, unit = ({"tallow": STARTER["lard"]} | {k: v for k, v in STARTER.items() if k != "lard"} if tallow
                      else dict(STARTER)), "oz"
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
    head = (f"A starter bar from your own {'tallow' if tallow else 'lard'} ({listed}): " if starter else f"For {listed}: ")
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
