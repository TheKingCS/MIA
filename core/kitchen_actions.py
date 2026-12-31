"""
core.kitchen_actions
======================

Every change the Kitchen screen makes (2026-10-06, DEC-0017/0018), as
action kinds on the contract in core/actions.py, from the shared table in
core/record_actions.py: recipes (add, edit, delete, their ingredients
written one per line), the pantry (add, edit, delete), the grocery list
(add, check off, remove, clear the checked ones, add a recipe's missing
ingredients), the meal log (log a meal, remove one), and each person's
own favorites. The kitchen is the household's and in CHILD_APPS, so these
are child-safe, except deleting a recipe.
"""

from __future__ import annotations

import re
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.record_actions import (Field, Record, add_describe, add_execute, delete_describe, delete_execute, field_dict,
                                 get, parse, record_form, record_kinds)


def _lists():
    """The recipe and pantry category choices, imported late so this module loads before the kitchen store."""
    from core.kitchen_manager import PANTRY_CATEGORIES, RECIPE_CATEGORIES

    return tuple(RECIPE_CATEGORIES), tuple(PANTRY_CATEGORIES)


_RECIPES, _PANTRY = _lists()

RECORDS: dict[str, Record] = {r.key: r for r in (
    Record("recipe", "recipe", "recipe_id", "get_recipe", "add_recipe", "update_recipe", "delete_recipe",
           store="kitchen", delete_note="The meals you logged with it stay in the meal log.", fields=(
               Field("name", "Name", "text", True),
               Field("category", "Meal", "choice", options=_RECIPES, default="Dinner", say="meal"),
               Field("servings", "Servings", "int", default=4),
               Field("prep_time_minutes", "Prep (minutes)", "int", default=0, say="prep"),
               Field("cook_time_minutes", "Cook (minutes)", "int", default=0, say="cook"),
               Field("calories_per_serving", "Calories per serving", "amount", say="calories"),
               Field("instructions", "Steps", "textarea"),
               Field("source", "From", "text", say="from"),
               Field("notes", "Notes", "textarea"),
           )),
    Record("pantry", "pantry item", "item_id", "get_pantry_item", "add_pantry_item", "update_pantry_item",
           "delete_pantry_item", store="kitchen", fields=(
               Field("name", "Name", "text", True),
               Field("quantity", "How much", "amount", default=0.0, say="amount"),
               Field("unit", "Unit", "text"),
               Field("category", "Shelf", "choice", options=_PANTRY, default="Pantry/Dry Goods", say="shelf",
                     quiet_default=True),
               Field("expiration_date", "Use by", "date", say="use by"),
               Field("notes", "Notes", "textarea"),
           )),
)}

GROCERY = Record("grocery", "grocery item", "item_id", "get_grocery_item", "add_grocery_item", "", "delete_grocery_item",
                 store="kitchen", fields=(Field("name", "Item", "text", True), Field("quantity", "How much", "amount", default=0.0, say="amount"),
                                          Field("unit", "Unit", "text")))

# ------------------------------------------------------------------ ingredients, one per line

_INGREDIENTS = Field("ingredients", "Ingredients (one per line, e.g. \"2 cups rice\")", "textarea")
_UNITS = r"cups?|c|tbsp|tablespoons?|tsp|teaspoons?|g|grams?|kg|lbs?|pounds?|oz|ounces?|ml|l|liters?|cans?|cloves?|pcs?|pieces?|slices?|scoops?|pinch(?:es)?|dash(?:es)?|splash(?:es)?|bunch(?:es)?"
_LINE = re.compile(rf"^\s*(\d+\s+\d+/\d+|\d+(?:\.\d+)?(?:/\d+)?)?\s*({_UNITS})?\.?\s+(.+?)\s*$", re.IGNORECASE)


_SIZED = re.compile(r"^\s*(\d+(?:\.\d+)?(?:/\d+)?)?\s*\(\s*(\d+(?:\.\d+)?)\s*-?\s*(oz|ounces?|g|grams?|lbs?|ml)\.?\s*\)\s*"
                    r"(?:cans?|jars?|packages?|pkgs?|bags?|boxes?|bottles?|cartons?|containers?)?\.?\s+(.+?)\s*$", re.IGNORECASE)


def _amount(raw: Optional[str]) -> float:
    """A quantity from an ingredient line: a number or a fraction ("1/2"); 0 when it can't be read."""
    try:
        if raw and "/" in raw:
            top, bottom = raw.split("/")
            return float(top) / float(bottom)
        return float(raw) if raw else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def parse_ingredients(text: str) -> list[dict]:
    """Pure logic. "2 cups rice\\n1/2 tsp salt\\neggs" -> the recipe's ingredient list."""
    found = []
    for line in (text or "").splitlines():
        line = line.strip(" -•\t")
        if not line:
            continue
        sized = _SIZED.match(line)  # "1 (10 oz) can Rotel": one can of 10 oz is 10 oz
        if sized:
            count = _amount(sized.group(1)) or 1.0
            found.append({"name": sized.group(4).strip(), "quantity": round(count * float(sized.group(2)), 3),
                          "unit": sized.group(3).lower(), "notes": ""})
            continue
        match = _LINE.match(" " + line) if line[0].isdigit() else None
        quantity, unit, name = 0.0, "", line
        if match and match.group(3):
            raw = (match.group(1) or "").strip()
            try:
                if " " in raw:
                    whole, frac = raw.split()
                    quantity = float(whole) + float(frac.split("/")[0]) / float(frac.split("/")[1])
                elif "/" in raw:
                    top, bottom = raw.split("/")
                    quantity = float(top) / float(bottom)
                elif raw:
                    quantity = float(raw)
            except (ValueError, ZeroDivisionError):
                quantity = 0.0
            unit, name = (match.group(2) or "").lower(), match.group(3)
        found.append({"name": name, "quantity": round(quantity, 3), "unit": unit, "notes": ""})
    return found


def ingredients_text(ingredients: list) -> str:
    """Pure logic. The other way round, for the edit form."""
    lines = []
    for item in ingredients or []:
        qty = item.get("quantity") or 0
        lines.append(" ".join(p for p in (f"{qty:g}" if qty else "", item.get("unit") or "", item.get("name") or "") if p))
    return "\n".join(lines)


def _recipe(context, params):
    """The recipe the params name (record_actions.get raises when it's gone)."""
    return get(context, RECORDS["recipe"], params)


def _describe_ingredients(context, params) -> str:
    """The sentence the approval card shows for `recipe.ingredients` (Propose); raises ActionError when it can't be done. It names the first six."""
    recipe = _recipe(context, params)
    items = parse_ingredients(params.get("ingredients", ""))
    return f"Set {recipe.name}'s ingredients ({len(items)}): " + (", ".join(i["name"] for i in items[:6]) or "none") + (
        "…" if len(items) > 6 else "")


def _set_ingredients(context, params) -> str:
    """Does `recipe.ingredients` once approved, and says what happened. The lines replace the recipe's ingredients."""
    recipe = _recipe(context, params)
    context.kitchen.update_recipe(recipe.recipe_id, ingredients=parse_ingredients(params.get("ingredients", "")))
    return f"{recipe.name}'s ingredients are saved."


# ------------------------------------------------------------------ the grocery list


def _grocery(context, params):
    """The grocery line the params name."""
    return get(context, GROCERY, params)


def _describe_check(context, params) -> str:
    """The sentence the approval card shows for `grocery.check` (Propose); raises ActionError when it can't be done. Check off, or put back on the list."""
    item = _grocery(context, params)
    checked = params.get("checked", True) not in (False, "false", 0, "0")
    return f"{'Check off' if checked else 'Uncheck'} {item.name}"


def _check(context, params) -> str:
    """Does `grocery.check` once approved, and says what happened."""
    item = _grocery(context, params)
    checked = params.get("checked", True) not in (False, "false", 0, "0")
    context.kitchen.set_grocery_item_checked(item.item_id, checked)
    return f"{item.name} is {'checked off' if checked else 'back on the list'}."


def _describe_clear(context, params) -> str:
    """The sentence the approval card shows for `grocery.clear_checked` (Propose); raises ActionError when it can't be done. Nothing checked is refused."""
    checked = [i for i in _need(context, "kitchen").all_grocery_items() if i.checked]
    if not checked:
        raise ActionError("Nothing is checked off yet.")
    return f"Clear {len(checked)} checked item{'s' if len(checked) != 1 else ''} off the grocery list"


def _clear(context, params) -> str:
    """Does `grocery.clear_checked` once approved, and says what happened."""
    context.kitchen.clear_checked_grocery_items()
    return "The checked items are cleared."


def _describe_missing(context, params) -> str:
    """The sentence the approval card shows for `grocery.from_recipe` (Propose); raises ActionError when it can't be done. It lists what's missing from the pantry and not already on the
    list; a recipe with no ingredients saved says so.
    """
    from core.kitchen_manager import has_ingredients, recipe_missing_ingredients

    recipe = _recipe(context, params)
    if not has_ingredients(recipe):
        raise ActionError(f"{recipe.name} has no ingredients saved yet. Add them to the recipe first.")
    missing = recipe_missing_ingredients(recipe, context.kitchen.all_pantry_items())
    if not missing:
        raise ActionError(f"You have everything for {recipe.name}.")
    from core.kitchen_manager import ingredient_key

    listed = {ingredient_key(g.name) for g in context.kitchen.all_grocery_items()}
    to_add = [n for n in missing if ingredient_key(n) not in listed]
    if not to_add:
        raise ActionError(f"What {recipe.name} needs is already on the grocery list.")
    return f"Add what's missing for {recipe.name} to the grocery list: " + ", ".join(to_add)


def _add_missing(context, params) -> str:
    """Does `grocery.from_recipe` once approved, and says what happened."""
    recipe = _recipe(context, params)
    added = context.kitchen.add_missing_ingredients_to_grocery_list(recipe.recipe_id)
    return f"Added {len(added)} item{'s' if len(added) != 1 else ''} to the grocery list."


# ------------------------------------------------------------------ meals and favorites

_DATE = Field("date", "Date", "date")
_NOTES = Field("notes", "Notes", "textarea")


def _describe_meal(context, params) -> str:
    """The sentence the approval card shows for `meal.log` (Propose); raises ActionError when it can't be done. A locked recipe can't be logged."""
    recipe = _recipe(context, params)
    if recipe.locked:
        raise ActionError(f"{recipe.name} is still locked.")
    when = parse(_DATE, params.get("date"))
    return f"Log a meal: {recipe.name}" + (f" on {when}" if when else " today")


def _log_meal(context, params) -> str:
    """Does `meal.log` once approved, and says what happened. The kitchen's log_meal grants the XP and completes an unlock mission."""
    recipe = _recipe(context, params)
    context.kitchen.log_meal(recipe.recipe_id, parse(_DATE, params.get("date")), parse(_NOTES, params.get("notes")))
    return f"{recipe.name} is in the meal log."


_BATCHES = Field("batches", "How many batches", "amount", default=1.0)
_USE = Field("pantry", "Take it out of the pantry", "choice", options=("Yes", "No"), default="Yes")


def _cook_args(context, params):
    """What "I made this" takes, checked: the recipe (not locked), how many batches (1 when blank), and whether to take
    it out of the pantry (yes unless they say no).
    """
    recipe = _recipe(context, params)
    if recipe.locked:
        raise ActionError(f"{recipe.name} is still locked.")
    batches = parse(_BATCHES, params.get("batches")) or 1.0
    if batches <= 0:
        raise ActionError("Cook at least one batch.")
    use = str(params.get("pantry") or "Yes").strip().lower() not in ("no", "false", "0")
    return recipe, batches, use


def _describe_cook(context, params) -> str:
    """Kitchen recipes as blueprints (core/kitchen_blueprint.py): cooking
    uses up the pantry, the way a Workshop build uses its materials."""
    from core.kitchen_blueprint import plan

    recipe, batches, use = _cook_args(context, params)
    times = f" ×{batches:g}" if batches != 1 else ""
    when = parse(_DATE, params.get("date"))
    line = f"I made {recipe.name}{times}" + (f" on {when}" if when else " today")
    if not use:
        return line + " (the pantry stays as it is)"
    p = plan(recipe, context.kitchen.all_pantry_items(), batches)
    if p["said"]:
        line += ": uses " + ", ".join(p["said"]) + " from the pantry"
    if p["runs_out"]:
        line += f"; {', '.join(p['runs_out'])} {'runs' if len(p['runs_out']) == 1 else 'run'} out (goes on the grocery list)"
    return line


def _cook(context, params) -> str:
    """Does `meal.cook` once approved, and says what happened. It logs the meal and, unless told not to, takes the ingredients out of the pantry
    (core/kitchen_blueprint.use_up), listing anything that ran out on the grocery list.
    """
    from core.kitchen_blueprint import use_up

    recipe, batches, use = _cook_args(context, params)
    context.kitchen.log_meal(recipe.recipe_id, parse(_DATE, params.get("date")), parse(_NOTES, params.get("notes")))
    if not use:
        return f"{recipe.name} is in the meal log."
    done = use_up(context.kitchen, recipe, batches)
    bits = [f"{recipe.name} is in the meal log"]
    if done["takes"]:
        bits.append(f"the pantry is updated ({len(done['takes'])} item{'s' if len(done['takes']) != 1 else ''})")
    if done["listed"]:
        bits.append("on the grocery list: " + ", ".join(done["listed"]))
    return "; ".join(bits) + "."


def _meal(context, params):
    """The meal-log entry the params name and its recipe's name, or ActionError."""
    entry_id = str(params.get("entry_id", ""))
    entry = next((e for e in _need(context, "kitchen").all_meal_log_entries() if e.entry_id == entry_id), None)
    if entry is None:
        raise ActionError("That meal isn't in the log anymore.")
    recipe = context.kitchen.get_recipe(entry.recipe_id)
    return entry, recipe.name if recipe else "a meal"


def _describe_meal_delete(context, params) -> str:
    """The sentence the approval card shows for `meal.delete` (Propose); raises ActionError when it can't be done."""
    entry, name = _meal(context, params)
    return f"Remove {name} on {entry.date} from the meal log"


def _meal_delete(context, params) -> str:
    """Does `meal.delete` once approved, and says what happened."""
    entry, name = _meal(context, params)
    context.kitchen.delete_meal_log_entry(entry.entry_id)
    return f"{name} on {entry.date} is removed."


def _who(context) -> str:
    """Whose favorites and ratings these are (person_settings.person_id), or ActionError asking them to sign in."""
    from core.person_settings import person_id

    pid = person_id(context)
    if not pid:
        raise ActionError("Favorites and ratings belong to a person; sign in first.")
    return pid


def _describe_favorite(context, params) -> str:
    """The sentence the approval card shows for `recipe.favorite` (Propose); raises ActionError when it can't be done."""
    recipe = _recipe(context, params)
    on = params.get("favorite", True) not in (False, "false", 0, "0")
    return f"{'Add' if on else 'Remove'} {recipe.name} {'to' if on else 'from'} your favorites"


def _favorite(context, params) -> str:
    """Does `recipe.favorite` once approved, and says what happened. Favorites are the person's own."""
    recipe = _recipe(context, params)
    on = params.get("favorite", True) not in (False, "false", 0, "0")
    context.kitchen.set_recipe_favorite(_who(context), recipe.recipe_id, on)
    return f"{recipe.name} is {'a favorite' if on else 'no longer a favorite'}."


def _stars(params) -> Optional[int]:
    """The rating from the params, 1 to 5 stars (None clears it); ActionError for anything else."""
    raw = params.get("rating")
    if raw in (None, "", 0, "0"):
        return None  # clears the rating
    try:
        stars = int(float(str(raw)))
    except ValueError:
        raise ActionError("A rating is 1 to 5 stars.") from None
    if not 1 <= stars <= 5:
        raise ActionError("A rating is 1 to 5 stars.")
    return stars


def _describe_rate(context, params) -> str:
    """The sentence the approval card shows for `recipe.rate` (Propose); raises ActionError when it can't be done."""
    recipe, stars = _recipe(context, params), _stars(params)
    return f"Clear your rating of {recipe.name}" if stars is None else f"Rate {recipe.name} {'★' * stars}{'☆' * (5 - stars)}"


def _rate(context, params) -> str:
    """Does `recipe.rate` once approved, and says what happened. Ratings are the person's own."""
    recipe, stars = _recipe(context, params), _stars(params)
    context.kitchen.set_recipe_rating(_who(context), recipe.recipe_id, stars)
    return f"Rating cleared for {recipe.name}." if stars is None else f"{recipe.name}: {stars} star{'s' if stars != 1 else ''}."


# ------------------------------------------------------------------ the kinds


def _kinds() -> list[ActionType]:
    """Every kitchen action kind: the record kinds from the shared table plus the ones above, all child-safe except
    deleting a recipe.
    """
    kinds = []
    for record in RECORDS.values():
        kinds += record_kinds(record, child_ok=True)
    kinds = [k for k in kinds if k.kind != "recipe.delete"] + [
        ActionType("recipe.delete", "Delete", {"recipe_id": "the recipe"}, delete_describe(RECORDS["recipe"]),
                   delete_execute(RECORDS["recipe"])),
        ActionType("recipe.ingredients", "Ingredients", {"recipe_id": "the recipe", "ingredients": "one per line"},
                   _describe_ingredients, _set_ingredients, True),
        ActionType("grocery.add", "Add", {"name": "the item", "quantity": "optional", "unit": "optional"},
                   add_describe(GROCERY), add_execute(GROCERY), True),
        ActionType("grocery.delete", "Remove", {"item_id": "the item"}, delete_describe(GROCERY), delete_execute(GROCERY), True),
        ActionType("grocery.check", "Check off", {"item_id": "the item", "checked": "true or false"}, _describe_check, _check, True),
        ActionType("grocery.clear_checked", "Clear checked", {}, _describe_clear, _clear, True),
        ActionType("grocery.from_recipe", "Add what's missing", {"recipe_id": "the recipe"}, _describe_missing, _add_missing, True),
        ActionType("meal.log", "Log meal", {"recipe_id": "the recipe", "date": "optional", "notes": "optional"},
                   _describe_meal, _log_meal, True),
        ActionType("meal.cook", "I Made This", {"recipe_id": "the recipe", "batches": "how many (1 if left out)",
                                                "pantry": "Yes or No: take it out of the pantry", "date": "optional",
                                                "notes": "optional"}, _describe_cook, _cook, True),
        ActionType("meal.delete", "Remove", {"entry_id": "the meal"}, _describe_meal_delete, _meal_delete, True),
        ActionType("recipe.rate", "Rate", {"recipe_id": "the recipe", "rating": "1 to 5 stars (0 clears it)"},
                   _describe_rate, _rate, True),
        ActionType("recipe.favorite", "Favorite", {"recipe_id": "the recipe", "favorite": "true or false"},
                   _describe_favorite, _favorite, True),
    ]
    return kinds


KITCHEN_ACTIONS: dict[str, ActionType] = {k.kind: k for k in _kinds()}
ACTION_TYPES.update(KITCHEN_ACTIONS)


def form_spec() -> dict:
    """The forms the Kitchen screen uses: each record's fields, a grocery line, ingredients, a meal, and "I made this"."""
    forms = {key: record_form(r) for key, r in RECORDS.items()}
    forms["grocery"] = record_form(GROCERY)
    forms["ingredients"] = {"noun": "ingredients", "id_param": "recipe_id", "fields": [field_dict(_INGREDIENTS)]}
    forms["meal"] = {"noun": "meal", "id_param": "recipe_id", "fields": [field_dict(_DATE), field_dict(_NOTES)]}
    forms["cook"] = {"noun": "meal", "id_param": "recipe_id",
                     "fields": [field_dict(f) for f in (_BATCHES, _USE, _DATE, _NOTES)]}
    return forms
