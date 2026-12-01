"""
core.land_need
================

"How many acres do I need to be self-sufficient?" worked out in code for his household (a live sweep, 2026-12-01:
the model said "around 2 acres... a more realistic estimate might be closer to 2 acres"; Zac's goal: self-sufficiency
and off-grid living). The land each part takes, added up, each from its own figure:

- **Vegetables** (core/food_plan.plan): the year's vegetables for his people, the beds' square feet, with paths
  (`PATHS`, half again as much).
- **A whole diet** (`DIET_SQFT_A_PERSON`): growing all of a person's calories (grains, beans, potatoes and the compost
  crops that keep the soil) takes about 4,000 square feet a person at its most intensive (Ecology Action's
  biointensive figure) and far more by ordinary methods, so a quarter acre a person is the usual planning figure.
- **Eggs** (`HEN_SQFT`): about 10 square feet a hen of coop and run, for the hens a dozen eggs a person a week takes.
- **Heat** (`CORDS_AN_ACRE`): a managed hardwood woodlot grows about half a cord to a cord an acre a year, so the
  cords he burns (`prepared.firewood_cords`) need that many acres to cut forever.
- **Pasture** (`GOAT_ACRES`): a pair of dairy goats on browse and pasture, about half an acre.

`say(context, words)` adds them up: the garden-only and whole-diet answers, plus the woodlot, the hens and goats if he
wants milk; each figure said, and the people from his words or his household (`prepared.people`).
"""

from __future__ import annotations

import math
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

ACRE = 43_560
PATHS = 0.5  # paths and access: half again the beds' own area
DIET_SQFT_A_PERSON = 0.25 * ACRE  # a quarter acre a person for all calories, the usual planning figure
BIOINTENSIVE_SQFT_A_PERSON = 4_000  # Ecology Action's minimum for a whole diet with compost crops
HEN_SQFT, HENS_A_PERSON = 10, 2.5  # coop and run a hen; a dozen eggs a person a week at about 5 a hen
CORDS_AN_ACRE = (0.5, 1.0)  # a managed hardwood woodlot's growth a year
GOAT_ACRES = 0.5  # a pair of dairy goats on browse and pasture


def _people(context, words: str) -> int:
    """The people his words say (core/food_plan.people_in), else his household (`prepared.people`), else one."""
    from core import food_plan

    return food_plan._people(context, food_plan.people_in(words))


def _cords(context) -> Optional[float]:
    """The cords a winter takes him (`prepared.firewood_cords`), or None when he hasn't said."""
    try:
        from core import person_settings

        got = person_settings.get(context, "prepared.firewood_cords", None)
        return float(got) if got not in (None, "") else None
    except (TypeError, ValueError, AttributeError):
        return None


def area(acres: float) -> str:
    """Pure logic. An area said the way it reads: square feet under a quarter acre, acres above."""
    return f"{acres * ACRE:,.0f} square feet" if acres < 0.25 else f"{acres:.2f} acres"


def need(context, words: str = "") -> dict:
    """The land each part takes, in acres: {people, vegetables, diet, biointensive, hens, woodlot (low, high) or None,
    cords, goats}."""
    from core import food_plan

    people = _people(context, words)
    veg = food_plan.plan(people)["sqft"] * (1 + PATHS)
    hens = math.ceil(HENS_A_PERSON * people) * HEN_SQFT
    cords = _cords(context)
    woodlot = (cords / CORDS_AN_ACRE[1], cords / CORDS_AN_ACRE[0]) if cords else None
    return {"people": people, "vegetables": veg / ACRE, "diet": DIET_SQFT_A_PERSON * people / ACRE,
            "biointensive": BIOINTENSIVE_SQFT_A_PERSON * people / ACRE, "hens": hens / ACRE,
            "hen_count": math.ceil(HENS_A_PERSON * people), "woodlot": woodlot, "cords": cords, "goats": GOAT_ACRES}


def say(context, words: str = "") -> str:
    """For "how many acres do I need to be self-sufficient?": each part's land for his people, and what it adds up to
    for vegetables and eggs, for a whole diet, and with a woodlot and goats (the woodlot said as left out, and usually
    the biggest part, when he hasn't said his cords)."""
    got = need(context, words)
    who = "you" if got["people"] == 1 else f"{got['people']} people"
    base = got["vegetables"] + got["hens"]
    whole = got["diet"] + got["hens"]
    parts = [f"For {who}: vegetables for the year take about {area(got['vegetables'])} with paths (the food plan's "
             f"beds, planted intensively), and {got['hen_count']} laying hens about {area(got['hens'])}, so "
             f"{area(base)} feeds you vegetables and eggs.",
             f"Growing every calorie too (grains, beans, potatoes and the cover crops that keep the soil) takes a quarter "
             f"acre a person as the usual planning figure (ordinary methods often take more), {area(got['diet'])}, or "
             f"as little as "
             f"{area(got['biointensive'])} at its most intensive (Ecology Action's biointensive figure)."]
    if got["woodlot"]:
        low, high = got["woodlot"]
        parts.append(f"Heating with the {got['cords']:g} cords you burn takes {low:g} to {high:g} acres of managed "
                     "hardwood to cut forever (a woodlot grows about half a cord to a cord an acre a year).")
    else:
        parts.append("Heating with wood takes an acre of managed hardwood for each half cord to cord you burn a year: "
                     "tell me yours (\"I burn 4 cords a winter\").")
    parts.append(f"A pair of dairy goats adds about {GOAT_ACRES:g} acre of browse and pasture.")
    total_low = whole + (got["woodlot"][0] if got["woodlot"] else 0)
    total_high = whole + GOAT_ACRES + (got["woodlot"][1] if got["woodlot"] else 0)
    wood = "" if got["woodlot"] else ", plus the woodlot if you heat with wood (usually the biggest part)"
    parts.append(f"All of it: about {total_low:.1f} to {total_high:.1f} acres{wood}; good soil, water and your own "
                 "work count for more than the acreage.")
    return " ".join(parts)


def _tool(context, arguments: dict) -> str:
    """Tool land_needed."""
    return say(context, str(arguments.get("question") or ""))


def register_land_need_actions(registry) -> None:
    """Registers land_needed: how much land self-sufficiency takes for his household (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="land_needed", domain="today",
        description="How many acres self-sufficiency takes for his household: vegetables, eggs, a whole diet, a "
                    "woodlot for his firewood and goats, each figure said.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_tool, prompt_arg="question",
        trigger_phrases=("how many acres", "how much land do i need", "acres to be self sufficient",
                         "land to be self sufficient"),
    ))
