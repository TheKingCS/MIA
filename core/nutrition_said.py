"""
core.nutrition_said
=====================

"How many calories in a dozen eggs?" and "how much protein in a chicken breast?" from MIA's own food table
(core/food_table: USDA FoodData Central, offline), in code (a life sweep, 2026-12-01: both went to the model, which
would guess). His words give the amount ("a dozen", "2", "a pound of", "100 g of") and the food; the table matches the
food by its words and turns the amount into grams (by weight, or the food's own household measure), and the answer
says the calories, protein, fat and carbs, with which food it matched, so a wrong match is plain to see. A food the
table can't match, or an amount it can't weigh, is said, never guessed. Everyday words the table's own matcher gets
wrong are pinned to the entry meant (`PINNED`: coffee, ground beef by its fat, rice and oats cooked, the beans by
kind), and a branded or restaurant match he didn't name is refused (`_BRANDED`). Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "a dozen": 12,
           "one dozen": 12, "half a dozen": 6, "a half dozen": 6}
_UNITS = r"lbs?|pounds?|oz|ounces?|g|grams?|kg|cups?|tbsp|tablespoons?|tsp|teaspoons?|slices?|pieces?|sticks?"
# everyday words the table's matcher gets wrong, pinned to the USDA entry meant (the review, 2026-12-02: coffee had
# matched a soymilk coffee, a hamburger McDonald's, 80/20 ground beef the 93% lean, a cup of rice the dry grain);
# checked in order, the most exact first
PINNED = (
    (r"\b80\s*/\s*20\b|\b80\s*%", r"\bground beef\b|\bhamburger\b|\bburger\b", "174036"),
    (r"\b85\s*/\s*15\b|\b85\s*%", r"\bground beef\b|\bhamburger\b|\bburger\b", "171796"),
    (r"\b90\s*/\s*10\b|\b90\s*%", r"\bground beef\b|\bhamburger\b|\bburger\b", "174030"),
    (r"", r"\bground beef\b|\bhamburger(?: meat)?\b|\bburger\b", "174036"),
    (r"", r"^(?:black |plain |hot |brewed )?coffee$", "171890"),
    (r"\bbrown\b", r"\brice\b", "169704"),
    (r"", r"^(?:white |cooked |plain )*rice$", "168878"),
    (r"", r"^(?:cooked |plain )*(?:oatmeal|oats|rolled oats)$", "173905"),
    (r"", r"\bkidney beans?\b", "173740"),
    (r"", r"\bblack beans?\b", "173735"),
    (r"", r"\bpinto beans?\b", "175200"),
)
_DRY = re.compile(r"\b(?:dry|raw|uncooked)\b", re.I)
# a branded or restaurant item the table matched when he named none: never its numbers for a plain food
_BRANDED = re.compile(r"\b[A-Z][A-Za-z]*[A-Z]{2,}[A-Za-z']*\b|\b\w+'S\b|\brestaurant\b|\bfast foods?\b", re.U)


def pinned(food: str) -> Optional[str]:
    """Pure logic. The USDA food id an everyday name means (`PINNED`), or None; "dry" or "raw" rice or oats keep the
    table's own match."""
    said = str(food or "").lower().strip()
    if _DRY.search(said) and re.search(r"\b(?:rice|oats|oatmeal)\b", said):
        return None
    for extra, name, fdc_id in PINNED:
        if re.search(name, said) and (not extra or re.search(extra, said)):
            return fdc_id
    return None


_ASK = re.compile(r"\b(?:calories|kcal|protein|carbs?|carbohydrates|fat|nutrition|macros)\b[^?]*?\bin\s+(?P<what>[^?]+?)"
                  r"\s*[?.!]*\s*$", re.I)


def parse(words: str):
    """Pure logic. (quantity, unit, food) from "how many calories in a dozen eggs?" -> (12, "", "eggs"); "a pound of
    potatoes" -> (1, "lb", "potatoes"); "100 g of chicken breast" -> (100, "g", "chicken breast"); a size before the
    food is its amount ("a 12 oz steak" -> (12, "oz", "steak")); None when his words don't ask what's in a food, or
    ask about his own meals or day."""
    found = _ASK.search(str(words or ""))
    if not found or re.search(r"\b(?:my|today|yesterday|diet|meals?|lunch|dinner|breakfast|plan|that|this)\b",
                              found.group("what"), re.I):
        return None  # his own meals and day are core/meals_said's, never a food named "diet"
    what = re.sub(r"^(?:my|the|your)\s+", "", found.group("what").strip(), flags=re.I)
    quantity, unit = 1.0, ""
    sized = re.match(rf"^(?:a|an|one|(?P<count>\d+))\s+(?P<size>\d+(?:\.\d+)?)\s*-?\s*(?P<u>oz|ounces?|lbs?|pounds?|g|"
                     rf"grams?)\s+(?P<food>.+)$", what, re.I)
    if sized:  # "a 12 oz steak", "two 6 oz chicken breasts": the size, never one whole one (the review)
        quantity = float(sized.group("size")) * float(sized.group("count") or 1)
        unit = {"ounce": "oz", "ounces": "oz", "pound": "lb", "pounds": "lb", "lbs": "lb", "gram": "g",
                "grams": "g"}.get(sized.group("u").lower(), sized.group("u").lower())
        return quantity, unit, sized.group("food").strip()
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
    """The calories, protein, fat and carbs in the amount of the food his words give, from the food table: an everyday
    food pinned to the entry meant (`pinned`), a dish or plain "beans" asked about rather than guessed, and a branded
    match refused unless he named that item."""
    from core import food_table

    parsed = parse(words)
    if parsed is None:
        return "Which food, and how much? Like \"how many calories in a dozen eggs?\""
    quantity, unit, food = parsed
    if not food_table.available():
        return "My food table isn't on this MIA, so I can't look that up."
    if re.search(r"\b(?:chili|soup|stew|casserole|lasagna|pizza|sandwich|burrito|tacos?|curry|pie|cake|cookies?)\b",
                 food, re.I) and not re.search(r"\bpeppers?\b", food, re.I):
        return (f"A {food} depends on its recipe, so I won't guess from a single food. If it's one of your recipes, "
                "open it in the Kitchen: its nutrition is worked out from its ingredients.")
    if re.fullmatch(r"(?:a |some )?(?:beans?)", food.strip(), re.I):
        return "Which beans? Black, kidney, pinto or green beans each differ a lot; say which, like \"a cup of black beans\"."
    spec = {"name": food, "quantity": quantity, "unit": unit}
    fdc_id = pinned(food)
    if fdc_id:
        spec["fdc_id"] = fdc_id
    result = food_table.recipe_nutrition([spec], 1)
    if result["not_found"]:
        return f"I don't have \"{food}\" in my food table. Name it the way a label would, like \"chicken breast\"."
    if result["no_amount"] or not result["matched"]:
        return (f"I can't weigh that amount of {food}: say it by weight or count, like \"100 g\", \"a pound\" or "
                "\"2 eggs\".")
    got, m = result["per_serving"], result["matched"][0]
    named_it = all(w in m["food"].lower() for w in re.findall(r"[a-z]{3,}", food.lower()))  # "a big mac": his own
    if not fdc_id and _BRANDED.search(m["food"]) and not _BRANDED.search(food) and not named_it:
        return (f"My closest match for \"{food}\" is a branded item ({m['food']}), so I won't give its numbers for "
                "yours: name it more exactly, like \"ground beef\" or \"brewed coffee\".")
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
