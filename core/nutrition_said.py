"""
core.nutrition_said
=====================

"How many calories in a dozen eggs?" and "how much protein in a chicken breast?" from MIA's own food table
(core/food_table: USDA FoodData Central, offline), in code (a life sweep, 2026-12-01: both went to the model, which
would guess). His words give the amount ("a dozen", "2", "a pound of", "100 g of") and the food; the table matches the
food by its words and turns the amount into grams (by weight, or the food's own household measure), and the answer
says the calories, protein, fat and carbs, with which food it matched, so a wrong match is plain to see. A food the
table can't match, or an amount it can't weigh, is said, never guessed. Read only.
"""

from __future__ import annotations

import re

from core.logger import get_logger

log = get_logger(__name__)

_COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "a dozen": 12,
           "one dozen": 12, "half a dozen": 6, "a half dozen": 6}
_UNITS = r"lbs?|pounds?|oz|ounces?|g|grams?|kg|cups?|tbsp|tablespoons?|tsp|teaspoons?|slices?|pieces?"
_ASK = re.compile(r"\b(?:calories|kcal|protein|carbs?|carbohydrates|fat|nutrition|macros)\b[^?]*?\bin\s+(?P<what>[^?]+?)"
                  r"\s*[?.!]*\s*$", re.I)


def parse(words: str):
    """Pure logic. (quantity, unit, food) from "how many calories in a dozen eggs?" -> (12, "", "eggs"); "a pound of
    potatoes" -> (1, "lb", "potatoes"); "100 g of chicken breast" -> (100, "g", "chicken breast"); None when his words
    don't ask what's in a food."""
    found = _ASK.search(str(words or ""))
    if not found or re.search(r"\b(?:my|today|yesterday|diet|meals?|lunch|dinner|breakfast|plan|that|this)\b",
                              found.group("what"), re.I):
        return None  # his own meals and day are core/meals_said's, never a food named "diet"
    what = re.sub(r"^(?:my|the|your)\s+", "", found.group("what").strip(), flags=re.I)
    quantity, unit = 1.0, ""
    lead = re.match(rf"^(?P<n>\d+(?:\.\d+)?|half a dozen|a half dozen|a dozen|one dozen|a|an|one|two|three|four|five|"
                    rf"six)\s+(?:(?P<u>{_UNITS})\s+)?(?:of\s+)?(?P<food>.+)$", what, re.I)
    if lead:
        n = lead.group("n").lower()
        quantity = float(n) if re.match(r"\d", n) else float(_COUNTS[n])
        unit = (lead.group("u") or "").lower()
        what = lead.group("food")
    unit = {"pound": "lb", "pounds": "lb", "lbs": "lb", "ounce": "oz", "ounces": "oz", "grams": "g", "gram": "g"}.get(
        unit, unit)
    return quantity, unit, what.strip()


def say(context, words: str = "") -> str:
    """The calories, protein, fat and carbs in the amount of the food his words give, from the food table."""
    from core import food_table

    parsed = parse(words)
    if parsed is None:
        return "Which food, and how much? Like \"how many calories in a dozen eggs?\""
    quantity, unit, food = parsed
    if not food_table.available():
        return "My food table isn't on this MIA, so I can't look that up."
    result = food_table.recipe_nutrition([{"name": food, "quantity": quantity, "unit": unit}], 1)
    if result["not_found"]:
        return f"I don't have \"{food}\" in my food table. Name it the way a label would, like \"chicken breast\"."
    if result["no_amount"] or not result["matched"]:
        return (f"I know {food} but not how much that is: say it by weight, like \"100 g of {food}\" or \"a pound of "
                f"{food}\".")
    got, m = result["per_serving"], result["matched"][0]
    amount = f"{quantity:g} {unit} " if unit else ("A dozen " if quantity == 12 else f"{quantity:g} ")
    return (f"{amount}{food} (about {m['grams']} g, as USDA's \"{m['food']}\"): about {got.get('kcal', 0):,.0f} "
            f"calories, {got.get('protein_g', 0):.1f} g protein, {got.get('fat_g', 0):.1f} g fat and "
            f"{got.get('carbs_g', 0):.1f} g carbs. Raw weights unless it says cooked; ask with \"cooked\" for cooked.")


def register_nutrition_actions(registry) -> None:
    """Registers nutrition_in (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="nutrition_in", domain="workout",
        description="The calories, protein, fat and carbs in an amount of a food (\"a dozen eggs\", \"a chicken "
                    "breast\", \"100 g of rice\"), from the built-in USDA food table.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("calories in", "protein in", "how many calories", "how much protein", "carbs in")))
