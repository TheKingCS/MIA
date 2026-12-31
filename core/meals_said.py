"""
core.meals_said
=================

What he ate, said in his words and kept in his food log (core/fitness_manager.py), in code (the seventeenth live
sweep, 2026-12-01: "had 2 eggs and toast for breakfast" was the model looking for a recipe by that name):

- **A meal** (`log_said`): "had 2 eggs and toast for breakfast", "ate venison chili for dinner, about 650
  calories", logged through the screen's own action (fitness.food, undoable). Calories and protein are counted only
  when he says them or the meal is one of his own recipes (its nutrition from the Kitchen): never estimated from the
  food table, which is for recipe ingredients (raw rice, "toast" as French toast).
- **A meal out** ("I ordered the 6 tenders meal with fried okra from Cracker Barrel") is core/meal_lookup.py's: each
  item logged with its nutrition looked up.
- **The day** (`eaten_on`): "what have I eaten today?", "how many calories have I had?": each meal logged, what's
  counted against his targets, and how many meals have no count.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_MEAL = r"(?P<meal>breakfast|lunch|dinner|supper|a snack|snack)"
_COUNTS = (r"(?:[,;]?\s*(?:that'?s |it was |was )?(?:about |around |maybe |roughly |like )?(?P<kcal>\d{2,4})\s*(?:calories|"
           r"kcal|cals))?(?:[,;]?\s*(?:and\s*)?(?:about |around )?(?P<pro>\d{1,3})\s*(?:g|grams)\s*(?:of\s*)?protein)?")
_SAID = re.compile(r"^\s*(?:hey mia,? )?(?:i |we )?(?:just )?(?:had|ate|have had|'ve had)\s+(?P<what>[^?]{2,60}?)\s+for\s+"
                   + _MEAL + _COUNTS + r"\s*[.!]*\s*$|^\s*(?:hey mia,? )?for " + _MEAL.replace("meal>", "meal2>")
                   + r",? (?:i |we )?(?:just )?(?:had|ate)\s+(?P<what2>[^?]{2,60}?)" + _COUNTS.replace("kcal>", "kcal2>")
                   .replace("pro>", "pro2>") + r"\s*[.!]*\s*$", re.I)
_DAY = re.compile(r"\byesterday\b", re.I)
# had a fight / a meeting / a call for lunch: never food
_NOT_FOOD = re.compile(r"\b(?:fight|argument|meeting|call|date|talk|chat|appointment|nap|interview|visitors?|guests?|"
                       r"company|friends?|people|nothing|time|fun|blast|break|workout|run|walk|game|class|lesson|"
                       r"plans?|idea|problem|trouble|issue|over|kids?|children|mom|dad|mother|father|wife|husband|"
                       r"family|brother|sister|work|day|night|shower|bath|surgery|smoke|cigarettes?|headache|rest|sleep|"
                       r"breakfast|lunch|dinner|supper|snack|no|not|skipped)\b", re.I)


def meal_said(text: str) -> Optional[dict]:
    """Pure logic. {meal, what, kcal, protein_g} from "had 2 eggs and toast for breakfast, about 350 calories"; None
    when it isn't a meal said."""
    found = _SAID.match(str(text or ""))
    if not found:
        return None
    g = found.groupdict()
    meal = (g.get("meal") or g.get("meal2") or "").lower().replace("a snack", "snack").replace("supper", "dinner")
    what = " ".join((g.get("what") or g.get("what2") or "").split()).strip(" ,.")
    if not what or what.lower() in ("my", "it", "that", "this", "nothing") or _NOT_FOOD.search(what):
        return None
    kcal, pro = g.get("kcal") or g.get("kcal2"), g.get("pro") or g.get("pro2")
    return {"meal": meal, "what": what, "kcal": int(kcal) if kcal else None, "protein_g": int(pro) if pro else None}


_AMOUNT = re.compile(r"^(?:(?P<n>\d+(?:\.\d+)?)|(?P<w>an?|one|two|three|four|half(?: of)?(?: a| an)?|a half))\s+"
                     r"(?:(?:bowls?|plates?|servings?|helpings?|cups?|portions?|pieces?|slices?)\s+(?:of\s+)?)?"
                     r"(?:(?:the|my|some|leftover)\s+)*", re.I)
_WORD_COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4}


def _recipe(context, what: str):
    """(his recipe, servings) when his words are one recipe's name, an amount before it as the servings ("2 bowls of
    venison chili" is 2, "half the" 0.5); (None, 1) otherwise ("rice cakes" is never his Rice)."""
    kitchen = getattr(context, "kitchen", None)
    if kitchen is None:
        return None, 1
    try:
        recipes = list(kitchen.all_recipes())
    except Exception:  # noqa: BLE001 - logged by name instead
        log.exception("Couldn't read the recipes")
        return None, 1
    said, servings = what.lower().strip(), 1.0
    amount = _AMOUNT.match(said)
    if amount and amount.end() < len(said):
        word = (amount.group("w") or "").split()[0] if amount.group("w") else ""
        servings = float(amount.group("n")) if amount.group("n") else 0.5 if word == "half" or "half" in (
            amount.group("w") or "") else float(_WORD_COUNTS.get(word, 1))
        said = said[amount.end():]
    said = re.sub(r"^(?:(?:the|my|some|of|leftover)\s+)+", "", said)
    hits = [r for r in recipes if r.name and " ".join(r.name.lower().split()) == " ".join(said.split())]
    if len(hits) == 1 and 0 < servings <= 10:
        return hits[0], servings
    return None, 1


def log_said(context, text: str, on: Optional[date] = None) -> Optional[str]:
    """For "had 2 eggs and toast for breakfast": logged (fitness.food, undoable) on `on` (today), with the calories
    and protein he said or his recipe's servings; None when his words aren't a meal."""
    said = meal_said(text)
    if said is None:
        return None
    fit = getattr(context, "fitness", None)
    if fit is None:
        return "Fitness isn't on this MIA."
    from core.assistant_correction_actions import _run

    recipe, servings = _recipe(context, said["what"]) if said["kcal"] is None else (None, 1)
    day = {"date": on.isoformat()} if on is not None else {}
    if recipe is not None:
        return _run(context, "fitness.food", {"meal": said["meal"], "recipe_id": recipe.recipe_id, "servings": servings,
                                              **day})
    name = re.sub(r"^(?:(?:a|an|some|the|my|of)\s+)+", "", said["what"], flags=re.I)  # "a burger" is a Burger
    params = {"meal": said["meal"], "name": name[:1].upper() + name[1:], **day}
    if said["kcal"] is not None:
        params["kcal"] = said["kcal"]
    if said["protein_g"] is not None:
        params["protein_g"] = said["protein_g"]
    out = _run(context, "fitness.food", params)
    if said["kcal"] is None and (fit.plan.get("targets") or {}).get("calories") and out.startswith("Logged"):
        head, _, undo = out.partition(" (Say")  # the hint before the undo note
        out = (head + " No calories counted with it: say them with the meal (\"..., about 350 calories\") to count "
               "them." + (" (Say" + undo if undo else ""))
    return out


def eaten_on(context, text: str = "", today: Optional[date] = None) -> str:
    """For "what have I eaten today?" (or yesterday): each meal logged, what's counted against his targets, and how
    many have no count."""
    from core.fitness_manager import MEALS

    today = today or date.today()
    fit = getattr(context, "fitness", None)
    if fit is None:
        return "Fitness isn't on this MIA."
    day = today - timedelta(days=1) if _DAY.search(text or "") else today
    which = "yesterday" if day != today else "today"
    totals = fit.day_totals(day.isoformat())
    entries = sorted(totals["entries"], key=lambda e: MEALS.index(e["meal"]) if e["meal"] in MEALS else 9)
    if not entries:
        return (f"Nothing logged {which}." + (" Say \"had oatmeal for breakfast\" and I'll keep it." if which == "today"
                                              else ""))
    lines, uncounted = [], 0
    for e in entries:
        kcal = e.get("kcal")
        if kcal is None:
            uncounted += 1
        lines.append(f"{e['meal']} {e['name']}" + (f" ({round(kcal):,} kcal)" if kcal is not None else ""))
    out = f"{which.capitalize()}: " + "; ".join(lines) + "."
    kcal, goal = totals["totals"].get("kcal"), totals["targets"].get("kcal")
    if kcal is not None:
        out += f" {round(kcal):,} calories counted" + (f" of your {goal:,}" if goal else "")
        out += f" ({uncounted} without a count)." if uncounted else "."
    elif uncounted:
        out += " No calories counted with these."
    protein, pro_goal = totals["totals"].get("protein_g"), totals["targets"].get("protein_g")
    if protein is not None:
        out += f" Protein: {protein:g} g" + (f" of {pro_goal:g}." if pro_goal else ".")
    return out


def _log_tool(context, arguments: dict) -> str:
    """Tool log_meal_eaten: a meal from his words, kept (one from a restaurant looked up, core/meal_lookup.py); asked
    about when they aren't one."""
    from core.meal_lookup import log_out

    words = str(arguments.get("question") or "")
    out = log_out(context, words)
    if out is not None:
        return out
    on = date.today() - timedelta(days=1) if _DAY.search(words) or re.search(r"\blast night\b", words, re.I) else None
    found = log_said(context, words, on)
    if found is not None:
        return found
    food = re.sub(r"\s+for (?:breakfast|lunch|dinner|supper|a snack|snack)\b.*$", "", str(arguments.get("food") or ""),
                  flags=re.I).strip()
    meal = str(arguments.get("meal") or "").strip().lower().replace("a snack", "snack")
    if food and meal in ("breakfast", "lunch", "dinner", "supper", "snack"):
        return log_said(context, f"had {food} for {meal}", on) or \
            "That doesn't sound like food, so nothing was logged."
    return "Nothing logged: tell me what you ate and for which meal, like \"had 2 eggs and toast for breakfast\"."


def register_meals_said_actions(registry) -> None:
    """Registers log_meal_eaten (kept in his food log, undoable; a restaurant's food looked up) and food_today (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="log_meal_eaten", domain="workout",
        description="Log what he ate for a meal from his words (\"had 2 eggs and toast for breakfast, about 350 "
                    "calories\"); calories when he says them or it's one of his recipes. A restaurant's food (\"I "
                    "ordered 6 tenders with fried okra from Cracker Barrel\") has its calories, protein, carbs and fat "
                    "looked up.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "his words"},
            "food": {"type": "string", "description": "what he ate"},
            "meal": {"type": "string", "description": "breakfast, lunch, dinner or snack"}}, "required": []},
        handler=_log_tool, prompt_arg="question",
        trigger_phrases=("log what i ate", "log my meal", "log a meal", "log my breakfast", "log my lunch",
                         "log my dinner"),
    ))
    registry.register(AssistantAction(
        name="food_today", domain="workout",
        description="What he's eaten today (or yesterday), the calories and protein counted against his targets.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: eaten_on(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("what have i eaten", "what did i eat", "calories have i had", "protein have i had"),
    ))
