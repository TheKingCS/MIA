"""
core.assistant_domain_actions
===============================

Assistant actions added by the 2026-09-27 conversational audit
(docs/ASSISTANT_AUDIT.md), so what the owner *says* updates the right
records: kitchen (recipes, meals, grocery list, pantry), debts and budget
targets, asset details and notes (including greenhouse/garden plants,
which are Maintenance assets in the Garden/Plant category), and
quantities for parts, materials and products.

Also registers each domain's everyday vocabulary and the names of the
user's own records with the registry (see
AssistantActionRegistry.register_domain_keywords()/register_entity_names()),
so "I watered the tomatoes" or "plywood costs $42 now" reaches the right
tools without the user knowing any trigger phrase.

Every handler is a pure function of (context, arguments) returning a
short sentence to speak back, same contract as core/application.py's
handlers. Record lookup goes through core.assistant_lookup.resolve_by_name()
(tolerant, but only acts on one unambiguous match). Nothing here deletes.
"What can I make with chicken and rice?" is his saved recipes that use them (`recipes_with`).
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.app_context import AppContext
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.assistant_lookup import resolve_by_name
from core.region import money

_NO_PARAMS = {"type": "object", "properties": {}, "required": []}

_UNIT_WORDS = {
    "lb", "lbs", "pound", "pounds", "oz", "ounce", "ounces", "g", "gram", "grams", "kg", "kgs",
    "cup", "cups", "tbsp", "tablespoon", "tablespoons", "tsp", "teaspoon", "teaspoons",
    "can", "cans", "jar", "jars", "bag", "bags", "box", "boxes", "bottle", "bottles",
    "dozen", "gallon", "gallons", "quart", "quarts", "pint", "pints", "liter", "liters",
    "clove", "cloves", "bunch", "bunches", "head", "heads", "pack", "packs", "loaf", "loaves",
    "stick", "sticks", "slice", "slices", "sheet", "sheets", "ft", "feet", "piece", "pieces",
}
_WORD_NUMBERS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12, "half": 0.5,
}


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


def _whats_in_the_freezer(context, arguments: dict) -> str:
    """Tool whats_in_the_freezer: the freezer's contents or its meat (core/kitchen_manager.say_freezer)."""
    from core.kitchen_manager import say_freezer

    return say_freezer(context, str(arguments.get("question") or ""))


def parse_quantity_phrase(text: str) -> tuple[float, str, str]:
    """Pure logic. "2 lb ground venison" -> (2.0, "lb", "ground venison");
    "a dozen eggs" -> (1.0, "dozen", "eggs"); "milk" -> (0.0, "", "milk").
    Handles fractions ("1/2 cup") and mixed numbers ("1 1/2 cups")."""
    words = str(text).strip().split()
    quantity = 0.0
    i = 0
    while i < len(words):
        w = words[i].lower().strip(",")
        if re.fullmatch(r"\d+(\.\d+)?", w):
            quantity += float(w)
        elif re.fullmatch(r"\d+/\d+", w):
            num, den = w.split("/")
            quantity += float(num) / float(den) if float(den) else 0.0
        elif w in _WORD_NUMBERS and i < len(words) - 1:
            quantity += _WORD_NUMBERS[w]
        else:
            break
        i += 1
    unit = ""
    if i < len(words) - 1 and words[i].lower().strip(",.") in _UNIT_WORDS:
        unit = words[i].lower().strip(",.")
        i += 1
        if i < len(words) - 1 and words[i].lower() == "of":
            i += 1
    name = " ".join(words[i:]).strip(" ,.")
    return quantity, unit, name


# Common one-word groceries (sweep 309: "add eggs bread and coffee" said with no commas became "eggs bread"): a run of
# them before "and" is split, word by word, only when every word is one (never "peanut butter", "ice cream" or "orange
# juice": a word that also names part of another food isn't here)
_ONE_WORD_GROCERIES = frozenset("""
eggs bread milk coffee tea butter cheese sugar flour rice pasta noodles oats cereal salt pepper garlic onions potatoes
carrots celery lettuce spinach tomatoes cucumbers apples bananas grapes lemons limes avocados berries strawberries
blueberries bacon sausage ham turkey chicken beef pork steak fish shrimp tuna yogurt honey jelly jam syrup ketchup
mustard mayo mayonnaise vinegar soap shampoo toothpaste napkins foil batteries tortillas bagels crackers chips salsa
beans corn peas broccoli mushrooms zucchini squash cabbage oranges peaches pears cinnamon vanilla yeast lard diapers
""".split())


def _unrun(items: list[str]) -> list[str]:
    """Items as said, with a run of one-word groceries said without commas ("eggs bread") split into each
    (`_ONE_WORD_GROCERIES`, sweep 309); anything else kept whole."""
    out = []
    for item in items:
        words = item.split()
        if 2 <= len(words) <= 6 and all(w.lower() in _ONE_WORD_GROCERIES for w in words):
            out.extend(words)
        else:
            out.append(item)
    return out


def _as_list(value) -> list[str]:
    """Tool arguments may arrive as a list or a comma/"and"-separated string.
    A list written as JSON ('["milk", "eggs"]') is its items; one-word groceries run together without commas
    ("eggs bread and coffee") each their own (`_unrun`, sweep 309).
    Single quotes, nulls and nested values are left out."""
    if value is None:
        return []
    if isinstance(value, str) and value.strip().startswith("["):
        try:  # a list written as JSON ('["milk", "eggs"]', the live sweep): its items, never the brackets
            import json

            parsed = json.loads(value)
            if isinstance(parsed, list):
                value = parsed
        except ValueError:
            value = value.strip("[]")
    if isinstance(value, str) and value.strip().startswith("[") and "'" in value:
        value = value.strip("[]")  # a list in single quotes ("['milk', 'eggs']"): its items, the quotes off below
    if isinstance(value, (list, tuple)):
        items = [str(v) for v in value if v is not None and not isinstance(v, (dict, list))]
    else:
        items = re.split(r",|\band\b", str(value))
    return _unrun([i.strip().strip("'\"").strip() for i in items if i and i.strip().strip("'\"").strip()])


def _num(value, default: Optional[float] = None) -> Optional[float]:
    """A number from what was said ("$42", "1,200", "18%" all read), or the default when there isn't one."""
    if value in (None, ""):
        return default
    try:
        return float(str(value).replace("$", "").replace(",", "").replace("%", "").strip())
    except ValueError:
        return default


def _money(amount: float) -> str:
    """An amount in the person's currency, with cents."""
    return f"{money(amount, ',.2f')}"


def _qty(quantity: float, unit: str) -> str:
    """A quantity with its unit ("2 cups")."""
    return f"{quantity:g}{(' ' + unit) if unit else ''}"


def _component_label(c) -> str:
    """How a part is called: its value and name ("10k resistor")."""
    return " ".join(part for part in (c.value, c.name) if part).strip() or c.name


# ---------------------------------------------------------------------------
# Maintenance / greenhouse: asset details and notes
# ---------------------------------------------------------------------------


def _find_asset(context: AppContext, name: str):
    """The tracked item a name means (resolve_by_name: one clear match, or the question to ask)."""
    return resolve_by_name(context.maintenance.all_assets(), name, lambda a: a.name, "tracked item")


def _action_update_maintenance_asset(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_maintenance_asset`: saves details stated about a tracked item (make, model, model year, serial, purchase date, a known category,
    a new name), or asks what to update when none are given. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    asset, error = _find_asset(context, str(arguments.get("asset_name", "")))
    if error:
        return error
    from core.maintenance_manager import ASSET_CATEGORIES

    fields = {}
    for key in ("manufacturer", "model", "serial_number", "purchase_date"):
        value = str(arguments.get(key, "") or "").strip()
        if value:
            fields[key] = value
    year = str(arguments.get("year", "") or "").strip()
    if re.fullmatch(r"(?:19|20)\d\d(?:\.0)?", year):
        fields["year"] = int(float(year))
    category = str(arguments.get("category", "") or "").strip()
    if category:
        match = next((c for c in ASSET_CATEGORIES if c.lower() == category.lower()), None)
        if match:
            fields["category"] = match
    new_name = str(arguments.get("new_name", "") or "").strip()
    if new_name:
        fields["name"] = new_name
    if not fields:
        return f"What should I update about {asset.name}? I can store its make, model, year, serial number, purchase date, category or name."
    context.maintenance.update_asset(asset.asset_id, **fields)
    described = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in fields.items())
    return f"Updated {asset.name}: {described}."


def _action_get_maintenance_asset(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_maintenance_asset`: everything about one tracked item: make and model, serial, purchase and warranty, each task with
    when it's due, the latest meter readings, documents attached and the last three notes. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    asset, error = _find_asset(context, str(arguments.get("asset_name", "")))
    if error:
        return error
    from core.maintenance_manager import days_until_due

    parts = [f"{asset.name} ({asset.category})"]
    make = " ".join(p for p in (asset.manufacturer, asset.model) if p)
    if make:
        parts.append(f"a {make}")
    if asset.serial_number:
        parts.append(f"serial {asset.serial_number}")
    if asset.purchase_date:
        parts.append(f"bought {asset.purchase_date}")
    if getattr(asset, "warranty_until", ""):
        ended = asset.warranty_until < date.today().isoformat()
        parts.append(f"warranty {'ended' if ended else 'until'} {asset.warranty_until}")
    lines = [", ".join(parts) + "."]

    task_bits = []
    today = date.today()
    for task in context.maintenance.tasks_for_asset(asset.asset_id):
        remaining = days_until_due(task, today) if task.trigger_type == "calendar" else None
        if remaining is None:
            task_bits.append(task.title)
        elif remaining < 0:
            task_bits.append(f"{task.title} (overdue {-remaining} days)")
        else:
            task_bits.append(f"{task.title} (due in {remaining} days)")
    if task_bits:
        lines.append("Maintenance: " + "; ".join(task_bits) + ".")
    for meter in context.maintenance.asset_meter_names(asset.asset_id):
        readings = context.maintenance.asset_readings(asset.asset_id, meter)
        if readings:
            latest = readings[-1]
            lines.append(f"Latest {meter}: {latest.value:g}{(' ' + latest.unit) if latest.unit else ''}.")
    if asset.documents:
        lines.append(f"{len(asset.documents)} document(s) attached.")
    if asset.notes.strip():
        recent = [n for n in asset.notes.strip().splitlines() if n.strip()][-3:]
        lines.append("Notes: " + " / ".join(recent))
    return " ".join(lines)


def _action_add_asset_note(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_asset_note`: adds a dated note line to a tracked item (plants included: "I watered the tomatoes"). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    asset, error = _find_asset(context, str(arguments.get("asset_name", "")))
    if error:
        return error
    note = str(arguments.get("note", "") or "").strip()
    if not note:
        return f"What should I note about {asset.name}?"
    line = f"{date.today().isoformat()}: {note}"
    notes = f"{asset.notes.rstrip()}\n{line}" if asset.notes.strip() else line
    context.maintenance.update_asset(asset.asset_id, notes=notes)
    return f"Noted on {asset.name}: {note}"


# ---------------------------------------------------------------------------
# Debts & budget targets
# ---------------------------------------------------------------------------


def _find_debt(context: AppContext, name: str):
    """The debt a name means, or the question to ask."""
    return resolve_by_name(context.budget.all_debts(), name, lambda d: d.name, "debt")


def _action_add_debt(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_debt`: starts tracking a debt (balance, APR, minimum, type, a promo rate with its end date); asks for the rate when
    it's missing, since debts rank by it. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    A zero balance asks, never a $0.00 debt.
    """
    from core.budget_manager import DEBT_TYPES

    name = str(arguments.get("name", "") or "").strip()
    balance = _num(arguments.get("balance"))
    if not name or balance is None or balance <= 0:
        return "I need the debt's name and current balance."  # never a $0.00 debt (the Fable re-audit)
    rate = _num(arguments.get("interest_rate"), 0.0)
    debt_type = str(arguments.get("debt_type", "") or "").strip()
    debt_type = next((t for t in DEBT_TYPES if t.lower() == debt_type.lower()), "Other" if debt_type else "Credit Card")
    promo = _num(arguments.get("promo_apr"))
    promo_expires = str(arguments.get("promo_expires_date", "") or "").strip() or None
    debt = context.budget.add_debt(
        name=name, balance=max(0.0, balance), interest_rate=max(0.0, rate),
        minimum_payment=max(0.0, _num(arguments.get("minimum_payment"), 0.0)),
        debt_type=debt_type, promo_apr=promo if promo_expires else None, promo_expires_date=promo_expires,
    )
    promo_note = f", {promo:g}% promo until {promo_expires}" if promo is not None and promo_expires else ""
    missing = "" if rate else " What's its interest rate? I'll rank it better once I know."
    return f"Added {debt.name}: {_money(debt.balance)} at {debt.interest_rate:g}% APR{promo_note}.{missing}"


def _action_update_debt(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_debt`: changes a debt's balance, rate, minimum or promo; a bank-synced debt's balance is said to be reset by the
    next sync. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    debt, error = _find_debt(context, str(arguments.get("debt_name", "")))
    if error:
        return error
    fields = {}
    for key in ("balance", "interest_rate", "minimum_payment", "promo_apr"):
        value = _num(arguments.get(key))
        if value is not None:
            fields[key] = max(0.0, value)
    promo_expires = str(arguments.get("promo_expires_date", "") or "").strip()
    if promo_expires:
        fields["promo_expires_date"] = promo_expires
    if not fields:
        return f"What changed on {debt.name}? I can update the balance, interest rate, minimum payment or promo rate."
    if debt.plaid_account_id and "balance" in fields:
        note = " (It's bank-synced, so the next sync will set the balance from your bank.)"
    else:
        note = ""
    context.budget.update_debt(debt.debt_id, **fields)
    described = ", ".join(f"{k.replace('_', ' ')} {v:g}" if isinstance(v, float) else f"{k.replace('_', ' ')} {v}" for k, v in fields.items())
    return f"Updated {debt.name}: {described}.{note}"


def _action_list_debts(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_debts`: the open debts with their effective APR today, the total owed and the monthly minimums. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    from core.budget_manager import effective_apr

    debts = [d for d in context.budget.all_debts() if d.balance > 0]
    if not debts:
        return "You don't have any debts tracked. Nice, or tell me about one to start tracking it."
    today = date.today()
    lines = [f"{d.name}: {_money(d.balance)} at {effective_apr(d, today):g}%" for d in debts]
    total = context.budget.total_debt_balance()
    minimums = context.budget.total_minimum_debt_payments()
    return f"You owe {_money(total)} across {len(debts)} debts, with {_money(minimums)} a month in minimums. " + "; ".join(lines) + "."


def _action_record_debt_payment(context: AppContext, arguments: dict) -> str:
    """Assistant tool `record_debt_payment`: records a payment toward a debt and says what's left (or that it's paid off). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    debt, error = _find_debt(context, str(arguments.get("debt_name", "")))
    if error:
        return error
    amount = _num(arguments.get("amount"))
    if amount is None or amount <= 0:
        return f"How much did you pay toward {debt.name}?"
    paid_on = str(arguments.get("date", "") or "").strip() or None
    context.budget.record_debt_payment(debt.debt_id, amount, date=paid_on)
    remaining = context.budget.get_debt(debt.debt_id).balance
    tail = " That one's paid off!" if remaining <= 0 else f" {_money(remaining)} left."
    return f"Recorded a {_money(amount)} payment on {debt.name}.{tail}"


def _action_get_debt_payoff_plan(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_debt_payoff_plan`: the top five debts in payoff order (hybrid by default, or the strategy asked for), each with why, by name (never "#1": the live sweep, 2026-11-26); two his words name ("the card or the truck first?") are compared. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    strategy = str(arguments.get("strategy", "") or "hybrid").strip().lower()
    ranked = context.budget.debt_payoff_priority(strategy=strategy)
    if not ranked:
        return "You don't have any open debts to plan around."
    asked = str(arguments.get("question") or "")
    named = _debts_named(ranked, asked)
    if len(named) == 2:  # "the card or the truck first?": those two, by name
        first, second = named
        return (f"{first.debt.name} first: {first.reason[:1].lower() + first.reason[1:]}, against {second.debt.name} at "
                f"{second.effective_apr:g}%. Pay the minimums on both and put any extra on {first.debt.name}.")
    first = ranked[0]
    said = (f"Pay the minimums on everything, then put extra toward {first.debt.name} ({_money(first.debt.balance)}): "
            f"{first.reason[:1].lower() + first.reason[1:]}.")
    if len(ranked) > 1:
        said += " After it: " + "; then ".join(f"{p.debt.name} ({p.reason[:1].lower() + p.reason[1:]})"
                                               for p in ranked[1:5]) + "."
    return said


_DEBT_WORDS = {"card": ("credit card",), "truck": ("auto", "vehicle", "car"), "car": ("auto", "vehicle"),
               "house": ("mortgage",), "mortgage": ("mortgage",), "student": ("student",), "loan": ("loan",)}


def _debts_named(ranked: list, words: str) -> list:
    """The ranked debts his words name, in payoff order: by a word of the debt's name ("truck" in "Truck Loan"), or its
    type ("the card" for a Credit Card), each word naming one debt only; [] unless two are named."""
    said = set(re.findall(r"[a-z]+", (words or "").lower()))
    found = []
    for word in said:
        hits = [p for p in ranked if word in set(re.findall(r"[a-z]+", p.debt.name.lower()))
                or any(f" {t} " in f" {(p.debt.debt_type or '').lower()} " for t in _DEBT_WORDS.get(word, ()))]
        if len(hits) == 1 and hits[0] not in found and word not in ("loan", "the", "or", "first", "pay", "off"):
            found.append(hits[0])
    return sorted(found, key=lambda p: p.rank) if len(found) == 2 else []


def _action_set_budget_target(context: AppContext, arguments: dict) -> str:
    """Assistant tool `set_budget_target`: sets a category's monthly budget (the category matched to the known ones). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    from core.budget_manager import EXPENSE_CATEGORIES

    wanted = str(arguments.get("category", "") or "").strip()
    amount = _num(arguments.get("monthly_amount"))
    if amount is None:
        return "How much per month should I budget?"
    category, error = resolve_by_name(EXPENSE_CATEGORIES, wanted, str, "budget category")
    if error:
        return error
    context.budget.set_budget_target(category, max(0.0, amount))
    return f"Set your {category} budget to {_money(amount)} a month."


# ---------------------------------------------------------------------------
# Kitchen: recipes & meals
# ---------------------------------------------------------------------------


def _find_recipe(context: AppContext, name: str):
    """The recipe a name means, or the question to ask."""
    return resolve_by_name(context.kitchen.all_recipes(), name, lambda r: r.name, "recipe")


def _action_add_recipe(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_recipe`: saves a new recipe (a known category, servings, instructions) and its ingredients read from phrases like
    "2 cups flour"; a name already used is refused. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    from core.kitchen_manager import RECIPE_CATEGORIES

    name = str(arguments.get("name", "") or "").strip()
    if not name:
        return "What's the recipe called?"
    existing = next((r for r in context.kitchen.all_recipes() if r.name.lower() == name.lower()), None)
    if existing is not None:
        return f"You already have a recipe called {existing.name}."
    category = str(arguments.get("category", "") or "").strip()
    category = next((c for c in RECIPE_CATEGORIES if c.lower() == category.lower()), "Dinner")
    servings = int(_num(arguments.get("servings"), 4) or 4)
    recipe = context.kitchen.add_recipe(
        name=name, category=category, servings=servings,
        instructions=str(arguments.get("instructions", "") or "").strip(),
    )
    ingredients = _as_list(arguments.get("ingredients"))
    for line in ingredients:
        quantity, unit, ingredient = parse_quantity_phrase(line)
        if ingredient:
            context.kitchen.add_ingredient(recipe.recipe_id, ingredient, quantity=quantity, unit=unit)
    detail = f" with {len(ingredients)} ingredients" if ingredients else ". Tell me the ingredients whenever you're ready"
    return f"Saved {recipe.name} as a {category.lower()} recipe{detail}."


def _action_list_recipes(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_recipes`: the recipes (by name or category), marking locked ones, at most 15 named ("1 recipe", "2 recipes", never "recipe(s)": sweep 215). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    query = str(arguments.get("query", "") or "").strip().lower()
    recipes = [r for r in context.kitchen.all_recipes() if not query or query in r.name.lower() or query == r.category.lower()]
    if not recipes:
        return "No recipes match that." if query else "You haven't saved any recipes yet."
    names = ", ".join(f"{r.name}{' (locked)' if r.locked else ''}" for r in recipes[:15])
    more = f", and {len(recipes) - 15} more" if len(recipes) > 15 else ""
    return f"You have {len(recipes)} recipe{'' if len(recipes) == 1 else 's'}: {names}{more}."


_MADE_WITH = re.compile(r"\b(?:make|cook|fix|do)\b[^?]*?\bwith (?!what\b)(?!(?:my |our |the )?(?:pantry|fridge|kitchen|freezer|"
                        r"leftovers)\b)(?:some |the |my |our )?(?P<items>[a-z' ,-]{3,60}?)"
                        r"\s*[?.!]*\s*$", re.I)


def recipes_with(context: AppContext, words: str) -> Optional[str]:
    """"What can I make with chicken and rice?" (a whole-turn sweep, 2026-12-03: it went to the model): his saved
    recipes (never a locked one) that use every food his words name, each as a whole word with its plural either way
    (`uses`; never his pantry or fridge named), whether his pantry covers the rest; None when his
    words name no foods this way, or no saved recipe uses them all (the model has general ideas)."""
    found = _MADE_WITH.search(str(words or ""))
    kitchen = getattr(context, "kitchen", None)
    if not found or kitchen is None:
        return None
    items = [w.strip() for w in re.split(r",|\band\b|\bor\b|&", found.group("items")) if w.strip()]
    items = [re.sub(r"^(?:some|the|my|our|a|an)\s+", "", w, flags=re.I) for w in items]
    if not items or len(items) > 5:
        return None

    def uses(recipe, item: str) -> bool:
        """Whether a recipe's ingredients name the item as a whole word, a plural said either way ("eggs" never
        Eggplant, "rice" never licorice, "tomatoes" is tomato: the review)."""
        word = item.lower().strip()
        stem = word[:-2] if word.endswith("oes") else word[:-1] if word.endswith("s") and not word.endswith("ss") else word
        pattern = re.compile(rf"\b{re.escape(stem)}(?:e?s)?\b", re.I)
        return any(pattern.search(str(i.get("name", ""))) for i in (recipe.ingredients or []))

    makeable = {r.name: missing for r, missing in kitchen.recipes_makeable_now()}
    hits = [r for r in kitchen.all_recipes() if not r.locked and all(uses(r, i) for i in items)]
    if not hits:
        return None
    said = []
    for r in hits[:5]:
        missing = makeable.get(r.name)
        said.append(f"{r.name}" + ("" if missing == [] else f" (needs {', '.join(missing)})" if missing else ""))
    listed = items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]
    return f"With {listed}, from your recipes: " + "; ".join(said) + "."


def _action_suggest_recipes(context: AppContext, arguments: dict) -> str:
    """Assistant tool `suggest_recipes`: what can be made from the pantry now, and recipes missing only one or two things (locked recipes left
    out). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes. His words
    naming foods ("with chicken and rice") are his recipes that use them (`recipes_with`).
    """
    named = recipes_with(context, str(arguments.get("question") or ""))
    if named:
        return named
    options = [(r, missing) for r, missing in context.kitchen.recipes_makeable_now() if not r.locked]
    if not options:
        return "I don't have any recipes to suggest yet. Save a few and keep your pantry updated, and I'll match them up."
    ready = [r.name for r, missing in options if not missing]
    close = [(r.name, missing) for r, missing in options if 0 < len(missing) <= 2]
    parts = []
    if ready:
        parts.append("You can make " + ", ".join(ready[:5]) + " with what you have.")
    if close:
        parts.append(" ".join(f"{name} just needs {', '.join(missing)}." for name, missing in close[:3]))
    if not parts:
        return "Nothing's fully covered by your pantry right now. Want me to add a recipe's ingredients to the grocery list?"
    return " ".join(parts)


def needs_for(context: AppContext, dish: str) -> Optional[str]:
    """"What do I need for the chili?" (the live sweep, 2026-11-26: it had asked for the meat's weight to work out a
    cure): a saved recipe his words name, what it still needs beyond his pantry, and the offer to put that on the
    grocery list (add_recipe_ingredients_to_grocery_list, on his yes). None when no recipe of his is named."""
    kitchen = getattr(context, "kitchen", None)
    if kitchen is None or not dish.strip():
        return None
    recipe, error = _find_recipe(context, dish)
    if error or recipe is None:
        return None
    wanted = set(re.findall(r"[a-z]+", dish.lower())) - {"the", "my", "a", "some", "that"}
    if not wanted or not wanted <= set(re.findall(r"[a-z]+", recipe.name.lower())):
        return None  # every word of the dish in the recipe's name: "the coop" is never "Coop Cleaner"
    missing = next((m for r, m in kitchen.recipes_makeable_now() if r.recipe_id == recipe.recipe_id), None)
    if missing is None:
        names = [str(i.get("name", "")) for i in recipe.ingredients if i.get("name")]
        return f"{recipe.name} takes: {', '.join(names)}." if names else f"{recipe.name} has no ingredients saved."
    if not missing:
        return f"You have everything for {recipe.name}."
    short = recipe.name.lower()
    return (f"For {recipe.name} you still need: {', '.join(missing)}; the rest is in your pantry. Say \"add what I need "
            f"for the {short} to my grocery list\" and I'll put {'it' if len(missing) == 1 else 'them'} on.")


def _action_log_meal(context: AppContext, arguments: dict) -> str:
    """Assistant tool `log_meal`: records that a recipe was made (the kitchen's log_meal: XP, the unlock mission, the history) and how many
    times it has been, in words ("the first time", never "1 time(s)"; the day said when it isn't today: sweep 281). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    recipe, error = _find_recipe(context, str(arguments.get("recipe_name", "")))
    if error:
        return error
    when = str(arguments.get("date", "") or "").strip() or None
    context.kitchen.log_meal(recipe.recipe_id, date_str=when, notes=str(arguments.get("notes", "") or ""))
    times = context.kitchen.times_made(recipe.recipe_id)
    day = ""
    if when and when != date.today().isoformat():
        from core.calendar_move import day_said

        day = f" for {day_said(date.fromisoformat(when))}"
    return (f"Logged {recipe.name}{day}. " + ("That's the first time you've made it." if times == 1 else
                                              f"That's {times} times you've made it."))


# ---------------------------------------------------------------------------
# Groceries & pantry
# ---------------------------------------------------------------------------


def _action_add_grocery_item(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_grocery_item`: adds items to the grocery list from phrases ("2 lb ground beef"), skipping ones already on it (said as already on the grocery list when nothing was added). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    Given his words, it asks before adding when they don't ask for the list ("I want to start selling eggs").
    Only a sentence clearly about something else (selling, a price, a recipe) asks first; "milk too" and "yes" are
    the list's. An item said with its amount is said back with it ("Added 2 bags of layer feed"); one already there
    is "Eggs are", a plural name never "is" (sweep 340)."""
    items = _as_list(arguments.get("items")) or _as_list(arguments.get("name"))
    if not items:
        return "What should I add to the grocery list?"
    said = str(arguments.get("question") or "")
    # only a sentence that's clearly about something else asks first: "I want to start selling eggs" (the live sweep);
    # "milk", "milk too", "don't forget the milk" and "yes" are the list's (the Fable review)
    if said and re.search(r"\b(?:sell|selling|sold|price|prices|recipe|list (?:my|them|it) for sale|get rid of|raise|"
                          r"hatch\w*|laid|laying|collected)\b", said, re.I) \
            and not re.search(r"\b(?:grocery|shopping) list\b|\bon the list\b", said, re.I):
        return f"Should I add {', '.join(items)} to the grocery list?"
    open_names = {g.name.lower() for g in context.kitchen.all_grocery_items() if not g.checked}
    added, skipped = [], []
    for line in items:
        quantity, unit, name = parse_quantity_phrase(line)
        if not name:
            continue
        if name.lower() in open_names:
            skipped.append(name)
            continue
        context.kitchen.add_grocery_item(name, quantity=quantity, unit=unit)
        open_names.add(name.lower())
        # an amount said goes into the reply too ("2 bags of layer feed", never just "layer feed": a review)
        added.append(line.strip() if re.match(r"\s*\d", line) else name)
    reply = f"Added {', '.join(added)} to the grocery list." if added else ""
    if skipped:
        names = ", ".join(skipped)
        names = names[:1].upper() + names[1:]  # a sentence of its own when nothing was added ("Milk is ...")
        one = len(skipped) == 1 and not re.search(r"[^su]s$", str(skipped[0]).strip())  # "eggs" are (sweep 340)
        reply += (f" {names} {'was' if one else 'were'} already on it." if added else
                  f" {names} {'is' if one else 'are'} already on the grocery list.")
    return reply.strip() or "Nothing new to add."


def _action_list_grocery_list(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_grocery_list`: what's on the grocery list and not checked off. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    open_items = [g for g in context.kitchen.all_grocery_items() if not g.checked]
    if not open_items:
        return "Your grocery list is empty."
    names = [f"{_qty(g.quantity, g.unit)} {g.name}" if g.quantity else g.name for g in open_items]
    return f"On the grocery list: {', '.join(names)}."


def _action_check_off_grocery_item(context: AppContext, arguments: dict) -> str:
    """Assistant tool `check_off_grocery_item`: checks items off the grocery list, each matched to one open line, or
    every open line with `everything` ("clear the grocery list", sweep 237). Returns the sentence to say back; an
    unclear or ambiguous name is asked about, nothing changes."""
    items = _as_list(arguments.get("items")) or _as_list(arguments.get("name"))
    open_items = [g for g in context.kitchen.all_grocery_items() if not g.checked]
    if str(arguments.get("everything") or "").strip().lower() in ("yes", "true", "1", "all"):
        if not open_items:
            return "The grocery list is already empty."
        for item in open_items:
            context.kitchen.set_grocery_item_checked(item.item_id, True)
        return f"Checked off all {len(open_items)} item{'s' if len(open_items) != 1 else ''} on the grocery list."
    if not items:
        return "Which item did you get?"
    done, problems = [], []
    for wanted in items:
        item, error = resolve_by_name(open_items, parse_quantity_phrase(wanted)[2] or wanted, lambda g: g.name, "grocery list item")
        if error:
            problems.append(error)
            continue
        context.kitchen.set_grocery_item_checked(item.item_id, True)
        open_items.remove(item)
        done.append(item.name)
    reply = f"Checked off {', '.join(done)}." if done else ""
    return " ".join(p for p in [reply, *problems] if p)


def _action_add_recipe_ingredients_to_grocery_list(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_recipe_ingredients_to_grocery_list`: adds what a recipe needs that the pantry and list don't already have. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    recipe, error = _find_recipe(context, str(arguments.get("recipe_name", "")))
    if error:
        return error
    if not recipe.ingredients:
        return f"{recipe.name} doesn't have any ingredients saved yet."
    added = context.kitchen.add_missing_ingredients_to_grocery_list(recipe.recipe_id)
    if not added:
        return f"You already have (or have listed) everything for {recipe.name}."
    return f"Added what you need for {recipe.name}: {', '.join(g.name for g in added)}."


def _find_pantry(context: AppContext, name: str):
    """The pantry item a name means, or the question to ask."""
    return resolve_by_name(context.kitchen.all_pantry_items(), name, lambda p: p.name, "pantry item")


def _action_add_pantry_item(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_pantry_item`: adds a pantry item, or sets the quantity of one already there. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    Out of something, by his words ("we're out of milk"), is the grocery list's (add_grocery_item).
    Only "out of" the item itself, never with what he has or put away said beside it ("out of town", "not low on
    rice")."""
    from core.kitchen_manager import PANTRY_CATEGORIES

    raw_name = str(arguments.get("name", "") or "").strip()
    if not raw_name:
        return "What should I add to the pantry?"
    said = str(arguments.get("question") or "")
    name_words = re.escape(raw_name.split()[-1].lower().rstrip("s"))
    if re.search(rf"\b(?:out of|ran out of|run out of|running out of|almost out of|low on|need (?:more|some)|used up "
                 rf"the|used the last of the)\s+(?:\w+\s+){{0,2}}{name_words}", said, re.I) \
            and not re.search(r"\b(?:not|bought|have|got|put|there'?s|added|add|pantry|fridge|freezer|town)\b", said, re.I):
        # "we're out of milk" is the grocery list's, never milk added to the pantry (the live sweep, 2026-11-25)
        return _action_add_grocery_item(context, {"items": raw_name, "question": said})
    parsed_qty, parsed_unit, parsed_name = parse_quantity_phrase(raw_name)
    name = parsed_name or raw_name
    quantity = _num(arguments.get("quantity"), parsed_qty or 0.0)
    unit = str(arguments.get("unit", "") or parsed_unit).strip()
    existing = next((p for p in context.kitchen.all_pantry_items() if p.name.lower() == name.lower()), None)
    if existing is not None:
        context.kitchen.update_pantry_item(existing.item_id, quantity=quantity, unit=unit or existing.unit)
        return f"Updated {existing.name} in the pantry to {_qty(quantity, unit or existing.unit)}."
    category = str(arguments.get("category", "") or "").strip()
    category = next((c for c in PANTRY_CATEGORIES if c.lower() == category.lower()), "Pantry/Dry Goods")
    item = context.kitchen.add_pantry_item(name, quantity=quantity, unit=unit, category=category)
    return f"Added {_qty(item.quantity, item.unit)} {item.name} to the pantry." if item.quantity else f"Added {item.name} to the pantry."


def _action_put_up_jars(context: AppContext, arguments: dict) -> str:
    """Assistant tool `put_up_jars`: a batch of home-canned jars onto the canning shelf (core/canning_shelf.put_up),
    dated today unless he says when, best by a year on; a count may be spoken ("a dozen"). Each batch grants 5 XP
    toward the Preserving (Canning) skill. Returns the sentence to say back; a missing food or count is asked about,
    nothing changes."""
    from core import canning_shelf

    when = None
    if arguments.get("date"):
        try:
            when = date.fromisoformat(str(arguments["date"])[:10])
        except ValueError:
            return "Which day did you put them up?"
    try:
        item = canning_shelf.put_up(context.kitchen, str(arguments.get("food", "") or ""),
                                    canning_shelf.count_of(arguments.get("jars")), str(arguments.get("size", "") or ""),
                                    when)
    except ValueError as problem:
        return str(problem)
    from core.gamification import SkillWeight, grant_xp

    # Canning is a skill (2026-11-24, brainstorm round 9): each batch grows Preserving, as eggs grow Animal Care.
    grant_xp(context, 5, "🫙 Jars up!", f"{item.name} on the shelf.", skill_weights=[SkillWeight("preserving", 5)])
    return (f"On the canning shelf: {item.name}, {_qty(item.quantity, item.unit)}, best by {item.expiration_date}. "
            f"I'll say when it nears a year.")


def _action_canned_this_year(context: AppContext, arguments: dict) -> str:
    """Assistant tool `canned_this_year`: the jars put up this year still on the shelf (core/canning_shelf.this_year)."""
    from core import canning_shelf

    return canning_shelf.this_year(context)


def _action_canning_shelf(context: AppContext, arguments: dict) -> str:
    """Assistant tool `canning_shelf`: what's on the canning shelf, oldest first, the ones past or nearing a year
    said first (core/canning_shelf.say)."""
    from core import canning_shelf

    return canning_shelf.say(context)


def _action_update_pantry_item(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_pantry_item`: sets how much of a pantry item is left; at 0 it's marked out and offered for the grocery list. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    item, error = _find_pantry(context, str(arguments.get("name", "")))
    if error:
        return error
    quantity = _num(arguments.get("quantity"))
    if quantity is None:
        return f"How much {item.name} do you have now?"
    unit = str(arguments.get("unit", "") or item.unit).strip()
    context.kitchen.update_pantry_item(item.item_id, quantity=max(0.0, quantity), unit=unit)
    if quantity <= 0:
        return f"Marked {item.name} as out. Want me to add it to the grocery list?"
    return f"{item.name} is now at {_qty(quantity, unit)}."


def _action_list_pantry(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_pantry`: what's in the pantry and what's run out. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    items = context.kitchen.all_pantry_items()
    if not items:
        return "Your pantry list is empty."
    have = [f"{_qty(p.quantity, p.unit)} {p.name}" if p.quantity else p.name for p in items if p.quantity > 0]
    out = [p.name for p in items if p.quantity <= 0]
    reply = f"In the pantry: {', '.join(have)}." if have else ""
    if out:
        reply += f" You're out of {', '.join(out)}."
    return reply.strip()


# ---------------------------------------------------------------------------
# Parts, materials, products: quantities & details
# ---------------------------------------------------------------------------


def _action_adjust_component_quantity(context: AppContext, arguments: dict) -> str:
    """Assistant tool `adjust_component_quantity`: adds or uses whole parts (matched by value and name, "10k resistor"). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    component, error = resolve_by_name(context.components.all_components(), str(arguments.get("name", "")), _component_label, "part")
    if error:
        return error
    delta = _num(arguments.get("delta"))
    if delta is None or delta == 0:
        return f"How many {_component_label(component)} did you use or add?"
    updated = context.components.adjust_quantity(component.component_id, int(delta))
    verb = "Added" if delta > 0 else "Used"
    return f"{verb} {abs(int(delta))} {_component_label(component)}. You have {updated.quantity} now."


def _action_adjust_material_quantity(context: AppContext, arguments: dict) -> str:
    """Assistant tool `adjust_material_quantity`: adds or uses an amount of a material and says what's on hand. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    material, error = resolve_by_name(context.materials.all_materials(), str(arguments.get("name", "")), lambda m: m.name, "material")
    if error:
        return error
    delta = _num(arguments.get("delta"))
    if delta is None or delta == 0:
        return f"How much {material.name} did you use or add?"
    updated = context.materials.adjust_quantity(material.material_id, delta)
    verb = "Added" if delta > 0 else "Used"
    low = " That's at or below your reorder level." if updated.reorder_threshold and updated.quantity_on_hand <= updated.reorder_threshold else ""
    return f"{verb} {_qty(abs(delta), material.unit)} of {material.name}. {_qty(updated.quantity_on_hand, material.unit)} on hand.{low}"


def _action_update_material(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_material`: changes a material's cost, unit, supplier, location, amount on hand or reorder level. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    material, error = resolve_by_name(context.materials.all_materials(), str(arguments.get("name", "")), lambda m: m.name, "material")
    if error:
        return error
    fields = {}
    for key in ("unit_cost", "reorder_threshold", "quantity_on_hand"):
        value = _num(arguments.get(key))
        if value is not None:
            fields[key] = max(0.0, value)
    for key in ("unit", "supplier", "location"):
        value = str(arguments.get(key, "") or "").strip()
        if value:
            fields[key] = value
    if not fields:
        return f"What changed about {material.name}? I can update its cost, unit, supplier, location, amount on hand or reorder level."
    context.materials.update_material(material.material_id, **fields)
    described = ", ".join(
        f"{k.replace('_', ' ')} {_money(v) if k == 'unit_cost' else (f'{v:g}' if isinstance(v, float) else v)}"
        for k, v in fields.items()
    )
    return f"Updated {material.name}: {described}."


def _action_adjust_product_stock(context: AppContext, arguments: dict) -> str:
    """Assistant tool `adjust_product_stock`: changes a finished product's stock (made more, or given away); sales go through record_sale. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    product, error = resolve_by_name(context.products.all_products(), str(arguments.get("name", "")), lambda p: p.name, "product")
    if error:
        return error
    delta = _num(arguments.get("delta"))
    if delta is None or delta == 0:
        return f"How many {product.name} did you make or remove?"
    updated = context.products.adjust_stock(product.product_id, delta)
    verb = "Added" if delta > 0 else "Removed"
    return f"{verb} {abs(delta):g} {product.name}. {updated.quantity_in_stock:g} in stock."


def _action_set_product_price(context: AppContext, arguments: dict) -> str:
    """Assistant tool `set_product_price`: sets a finished product's own selling price (its listings keep theirs), as
    the Workshop screen's product edit does. Returns the sentence to say back; an unclear name or a price below zero
    is asked about, nothing changes."""
    product, error = resolve_by_name(context.products.all_products(), str(arguments.get("name", "")), lambda p: p.name, "product")
    if error:
        return error
    price = _num(arguments.get("price"))
    if price is None or price < 0:
        return f"What should {product.name} sell for?"
    from core.region import money

    was = product.base_price
    context.products.update_product(product.product_id, base_price=float(price))
    before = f" (was {money(was, ',.2f')})" if was else ""
    return f"{product.name} now sells for {money(price, ',.2f')}{before}."


_SHOP_MATERIALS = re.compile(r"\b(?:wood|lumber|boards?|walnut|maple|cherry|oak|pine|cedar|ash|birch|plywood|sandpaper|"
                             r"sanding|finish|oil|wax|glue|epoxy|resin|stain|screws?|nails?|hardware|leather|yarn|fabric|"
                             r"clay|glaze|paint|blanks?)\b", re.I)


def _action_add_shop_expense(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_shop_expense`: a cost for his shop, kept in the shop's ledger (never the household budget),
    as the Workshop screen's Add Cost (`shop_expense.add`). The kind is one of the ledger's (Materials, Tools,
    Shipping, Fees, Overhead, Other); not said, postage and labels are Shipping, a booth or listing fee Fees, and
    wood, sandpaper, finish, glue and the like Materials. Returns the
    sentence to say back; an amount that isn't above zero is asked about, nothing changes."""
    from core.ledger_manager import EXPENSE_CATEGORIES
    from core.region import money

    amount = _num(arguments.get("amount"))
    if amount is None or amount <= 0:
        return "How much was it?"
    what = " ".join(str(arguments.get("description") or "").split()).strip(" .")
    said = str(arguments.get("category") or "").strip().title()
    kind = said if said in EXPENSE_CATEGORIES else (
        "Shipping" if re.search(r"\b(?:shipping|postage|labels?|boxes|mailers?|packaging)\b", what, re.I) else
        "Fees" if re.search(r"\b(?:fees?|commission|booth|table fee|listing)\b", what, re.I) else
        "Materials" if _SHOP_MATERIALS.search(what) else "Other")
    done = _run_action(context, "shop_expense.add", {"amount": amount, "category": kind, "description": what})
    if not str(done).startswith("Added"):
        return done
    return f"Added {money(amount, ',.2f')} to the shop's costs ({kind}){' for ' + what if what else ''}." + \
        (" (Say “undo that” to take it back.)" if "undo that" in str(done) else "")


def _run_action(context, kind: str, params: dict) -> str:
    """Runs an action kind as its screen would (its describe checks it first); a refusal is said back."""
    from core.actions import run_as_tool

    return run_as_tool(context, kind, params)


def _action_list_product(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_product`: lists a product somewhere (Etsy, a web store, local) at a price, the Workshop
    screen's `listing.add`. Returns the sentence to say back; an unclear name is asked about, nothing changes."""
    product, error = resolve_by_name(context.products.all_products(), str(arguments.get("name", "")), lambda p: p.name, "product")
    if error:
        return error
    return _run_action(context, "listing.add", {"product_id": product.product_id, "platform": arguments.get("platform"),
                                                "price": arguments.get("price") or 0,
                                                "status": arguments.get("status") or "Active"})


def _action_unlist_product(context: AppContext, arguments: dict) -> str:
    """Assistant tool `unlist_product`: takes a product off a platform it's listed on (`listing.remove`). Returns the
    sentence to say back; an unclear name or a platform it isn't on is said, nothing changes."""
    product, error = resolve_by_name(context.products.all_products(), str(arguments.get("name", "")), lambda p: p.name, "product")
    if error:
        return error
    where = str(arguments.get("platform") or "").strip().lower()
    listing = next((li for li in product.listings if li.platform.lower() == where), None) or \
        next((li for li in product.listings if where and where in li.platform.lower()), None)
    if listing is None:
        on = ", ".join(li.platform for li in product.listings)
        return f"{product.name} isn't listed there." + (f" It's on {on}." if on else " It isn't listed anywhere.")
    return _run_action(context, "listing.remove", {"product_id": product.product_id, "listing_id": listing.listing_id})


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def _obj(properties: dict, required: list[str]) -> dict:
    """A JSON-schema object for a tool's parameters."""
    return {"type": "object", "properties": properties, "required": required}


def _s(description: str) -> dict:
    """A JSON-schema string parameter."""
    return {"type": "string", "description": description}


def _n(description: str) -> dict:
    """A JSON-schema number parameter."""
    return {"type": "number", "description": description}


def _list(description: str) -> dict:
    """A JSON-schema list-of-strings parameter."""
    return {"type": "array", "items": {"type": "string"}, "description": description}


def _action_who_owes_me(context, arguments: dict) -> str:
    """Assistant tool `who_owes_me`: what's still unpaid on his orders, oldest due first, the overdue and the
    delivered-but-unpaid named (core/receivables.say)."""
    from core import receivables

    return receivables.say(context)


def _action_draft_invoice(context, arguments: dict) -> str:
    """A card to draft an order's invoice (`order.invoice`): the order the words name (its title, else its customer's
    name, by whole name words however short: that customer's newest open order, else newest), else with no words the
    newest open one; words that name no order are said so, never another customer's (the review)."""
    from core.actions import ActionError

    actions, book = getattr(context, "actions", None), getattr(context, "business", None)
    if actions is None or book is None:
        return "I can't put that to you from here: it's on the Business page, Orders."
    said = str((arguments or {}).get("order") or "").lower()
    raw = [w for w in re.findall(r"[a-z0-9']+", said) if w not in ("the", "a", "an", "for", "to", "my", "his", "her")]
    words = [w for w in raw if len(w) > 2]
    orders = [o for o in book.orders if o.status != "Cancelled"]
    names = {c.customer_id: c.name.lower().split() for c in getattr(book, "customers", []) if getattr(c, "name", "")}
    named = [o for o in orders if words and all(w in o.title.lower() for w in words)]
    if not named and raw:  # "send an invoice to Sarah": her open order, else her newest; "Ann" never Joanne's (the review)
        hers = sorted((o for o in orders if all(w in names.get(o.customer_id, []) for w in raw)),
                      key=lambda o: o.created_at, reverse=True)
        named = [o for o in hers if o.status != "Delivered"] or hers
    order = (named or ([] if raw else sorted(orders, key=lambda o: o.created_at, reverse=True)) or [None])[0]
    if order is None:
        return "I don't see that order. Its name, or check the Business page's Orders."
    try:
        card = actions.propose(context, "order.invoice", {"order_id": order.order_id})
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _action_debt_payoff_mission(context, arguments: dict) -> str:
    """A card to make the payoff plan a mission (core/debt_missions.py, `debts.missions`): his press makes it."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't put that to you from here: it's on the Money page, Debts."
    params = {k: v for k, v in (arguments or {}).items() if k in ("strategy", "extra") and v not in ("", None)}
    try:
        card = actions.propose(context, "debts.missions", params)
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _action_money_ahead(context, arguments: dict) -> str:
    """The next 13 weeks of money, week by week (core/money_ahead.say)."""
    from core import money_ahead

    return money_ahead.say(context)


# What he'd call a budget, to the categories budgets are kept in (core/budget_manager.EXPENSE_CATEGORIES)
_BUDGET_WORDS = {"grocery": "groceries", "food": "groceries", "gas": "transportation", "fuel": "transportation",
                 "car": "transportation", "truck": "transportation", "eating out": "entertainment",
                 "dining": "entertainment", "restaurants": "entertainment", "fun": "entertainment",
                 "power": "utilities", "electric": "utilities", "rent": "mortgage/rent", "mortgage": "mortgage/rent"}


def _action_budget_left(context, arguments: dict) -> str:
    """Assistant tool `budget_left`: this month's budget targets, spent against each and what's left (the Money page's
    own figures, core/finance_summary.py), the one he named (exact or whole words, with the words he'd use mapped
    first: "grocery", "gas", "eating out") or all of them, the most spent first; over a target said plainly."""
    from core.finance_summary import build_finance_summary

    summary = build_finance_summary(context)
    targets = summary.get("budget_targets") or []
    if not summary.get("available") or not targets:
        return ("You haven't set any monthly budgets yet. Say one, like \"set my grocery budget to $400\", and I'll "
                "keep count against it.")
    said = " ".join(str((arguments or {}).get("category") or "").lower().split())
    if said:
        said = _BUDGET_WORDS.get(said, said)
        # exact, or his words as whole words of the category: never "other" inside "brother"
        found = next((t for t in targets if t["category"].lower() == said), None) or next(
            (t for t in targets if re.search(rf"(?<![a-z]){re.escape(said)}(?![a-z])", t["category"].lower())), None)
        if found is None:
            return (f"I don't have a budget for {said}. Your budgets are: "
                    + ", ".join(t["category"] for t in targets) + ".")
        targets = [found]

    def line(t) -> str:
        """One target in words."""
        left = round(t["budget"] - t["spent"], 2)
        if left < 0:
            return (f"{t['category']}: {money(t['spent'], ',.2f')} of {money(t['budget'], ',.2f')}, "
                    f"{money(-left, ',.2f')} over")
        return (f"{t['category']}: {money(t['spent'], ',.2f')} of {money(t['budget'], ',.2f')}, "
                f"{money(left, ',.2f')} left")

    return f"{summary['month']['label']}: " + "; ".join(line(t) for t in targets) + "."


def _action_get_net_worth(context, arguments: dict) -> str:
    """Assistant tool `get_net_worth`: his net worth as the Money page works it out (core/finance_summary._net_worth:
    linked accounts' latest totals and the equity in his properties), each part named, and, since his other debts
    (cards, loans) aren't taken off that figure, the figure with them too; what isn't known is said, never a made-up
    zero."""
    from core.finance_summary import _net_worth

    found = _net_worth(context)
    budget = getattr(context, "budget", None)
    debts = [d for d in (budget.all_debts() if budget is not None else []) if float(d.balance or 0) > 0]
    owed = round(sum(float(d.balance or 0) for d in debts), 2)
    if found["total"] is None:
        said = ("I can't work out a net worth yet: no linked accounts or properties are tracked, so there's nothing "
                "to add up.")
        return said + (f" Your debts come to {money(owed, ',.2f')}." if debts else "")
    parts = "; ".join(f"{s['label']} {money(s['value'], ',.2f')}" for s in found["sources"])
    said = f"From what I track, your net worth is {money(found['total'], ',.2f')} ({parts})."
    if debts:
        said += (f" That doesn't take off your other debts, {money(owed, ',.2f')} across {len(debts)} "
                 f"(cards and loans); with them it's {money(round(found['total'] - owed, 2), ',.2f')}.")
    return said + " Savings or cash in accounts that aren't linked aren't counted."


def register_domain_actions(registry: AssistantActionRegistry) -> None:
    # -- maintenance (assets incl. greenhouse/garden plants) --------------
    """Registers every tool above with the Assistant's registry, with its description, parameters and trigger
    phrases, plus each domain's everyday words and the names of the person's own records (assets, debts, recipes,
    pantry, parts, materials, products), so plain speech reaches the right tools without a trigger phrase.
    set_product_price sets a product's own price (sweep 251); add_shop_expense keeps a shop cost in the ledger (sweep
    253).
    check_off_grocery_item takes `everything` for the whole list (sweep 237), so its items are no longer required.
    add_grocery_item and add_pantry_item are given his words (their guards read them); whats_in_the_freezer reads the
    freezer (core/kitchen_manager.say_freezer). Among
    them money_ahead, the next 13 weeks of money (core/money_ahead.py), budget_left ("am I over budget"; this month's budgets, spent and
    left, from core/finance_summary.py; "over my budget", never a build's; its description says it isn't bills or
    what's due, which the model confused it with), get_net_worth (the Money page's figure, each
    part named, and with his other debts taken off; reached only by "my net worth", never "what am I worth?"), and debt_payoff_mission, the payoff plan as a
    mission on his yes (core/debt_missions.py), and draft_invoice, an order's invoice drafted on his yes, and who_owes_me, his unpaid orders (core/receivables.py), and put_up_jars and canning_shelf, his home-canned
    batches by date (core/canning_shelf.py). Their trigger phrases cover the everyday ways he'd ask ("has anyone
    not paid me?", "which canned stuff should I use first?", "send Lee a bill for the bench", "what subscriptions am I paying
    for?",
    "will I be short next month?": tests/test_everyday_phrasing_routing.py).
    Where the live model picked a neighbouring tool (2026-11-24), a description names the one to use instead
    (list_inventory and list_materials, list_trips and get_trip_route...).
    add_grocery_item is given his words.
    add_grocery_item's schema carries his words ("question"), filled in by core/tool_loop.his_words.
    """
    registry.register(AssistantAction(
        name="update_maintenance_asset", domain="maintenance",
        description="Save details the user states about one of their tracked vehicles, tools, appliances or plants: make, model, model year, serial number, purchase date, category, or a new name.",
        parameters=_obj({
            "asset_name": _s("The item as the user referred to it, e.g. 'mower' or 'truck'."),
            "manufacturer": _s("Make/brand, e.g. 'John Deere'."), "model": _s("Model, e.g. 'Z315E'."),
            "year": _s("Model year, e.g. '2015'."),
            "serial_number": _s("Serial number or VIN."), "purchase_date": _s("ISO date YYYY-MM-DD."),
            "category": _s("Vehicle, Power Equipment, Appliance, Property, Garden/Plant, Tool or Other."),
            "new_name": _s("A new name, if the user is renaming it."),
        }, ["asset_name"]),
        handler=_action_update_maintenance_asset,
        trigger_phrases=("serial number", "is a john deere", "model number", "vin is", "bought it in", "rename my", "model year"),
    ))
    registry.register(AssistantAction(
        name="get_maintenance_asset", domain="maintenance",
        description="Tell the user everything MIA knows about one tracked vehicle, tool, appliance or plant: details, maintenance status, latest readings and notes.",
        parameters=_obj({"asset_name": _s("The item as the user referred to it.")}, ["asset_name"]),
        handler=_action_get_maintenance_asset,
        trigger_phrases=("tell me about my", "what do you know about", "details on my"),
    ))
    registry.register(AssistantAction(
        name="add_asset_note", domain="maintenance",
        description="Record an observation about a tracked item or plant (e.g. 'deck belt is fraying', 'peppers are flowering'). Saved with today's date.",
        parameters=_obj({"asset_name": _s("The item or plant."), "note": _s("The observation, in plain words.")}, ["asset_name", "note"]),
        handler=_action_add_asset_note,
        trigger_phrases=("make a note on", "is fraying", "are flowering", "is leaking"),
    ))
    # Deliberately specific: generic words ("plant", "equipment") would
    # pull tools into ordinary conversation, and a too-broad gate has
    # already caused a live-model hallucination here once (see the
    # log_maintenance_reading comment in core/application.py). The user's
    # own asset names (entity matching below) cover "the mower", "the
    # tomatoes", etc.
    # The general "system" tools (accounts, theme, birthday, health) come only
    # when the words point at them (core/assistant_actions.py, 2026-10-13).
    registry.register_domain_keywords("system", (
        "profile", "profiles", "account", "accounts", "theme", "dark mode", "light mode", "birthday",
        "battery", "system health", "wifi", "wi-fi", "internet", "connectivity", "offline",
    ))
    # 2026-10-30: the calendar had only exact phrases, so "add it to your calendar" found no calendar tool.
    registry.register_domain_keywords("calendar", ("calendar", "appointment", "appointments"))
    registry.register_domain_keywords("maintenance", (
        "maintenance", "oil change", "changed the oil", "mileage", "odometer", "miles on", "hours on",
        "engine hours", "serviced", "tune-up", "greenhouse", "watered", "fertilized", "pruned",
        "raised bed",
    ))
    registry.register_entity_names("maintenance", lambda ctx: [a.name for a in ctx.maintenance.all_assets()] if ctx.maintenance else [])

    # -- debts --------------------------------------------------------------
    registry.register(AssistantAction(
        name="add_debt", domain="debts",
        description="Start tracking a credit card, loan or other debt (not a mortgage, which lives with Real Estate). Needs a name and balance; interest rate and minimum payment help rank payoff.",
        parameters=_obj({
            "name": _s("e.g. 'Chase Freedom', 'Truck Loan'."), "balance": _n("Current balance owed."),
            "interest_rate": _n("Standard APR percent, e.g. 24.99."), "minimum_payment": _n("Monthly minimum."),
            "debt_type": _s("Credit Card, Personal Loan, Auto Loan, Student Loan, Medical Debt or Other."),
            "promo_apr": _n("Promotional APR percent, if any."), "promo_expires_date": _s("Promo end date YYYY-MM-DD."),
        }, ["name", "balance"]),
        handler=_action_add_debt,
        trigger_phrases=("i owe", "add a debt", "track a debt", "add my loan", "add my credit card", "new debt"),
    ))
    registry.register(AssistantAction(
        name="update_debt", domain="debts",
        description="Change a tracked debt's balance, interest rate, minimum payment, or promo rate/end date.",
        parameters=_obj({
            "debt_name": _s("The debt as the user referred to it."), "balance": _n("New balance."),
            "interest_rate": _n("New APR percent."), "minimum_payment": _n("New monthly minimum."),
            "promo_apr": _n("Promo APR percent."), "promo_expires_date": _s("Promo end date YYYY-MM-DD."),
        }, ["debt_name"]),
        handler=_action_update_debt,
        trigger_phrases=("balance is now", "rate went up", "rate is now", "minimum payment is"),
    ))
    registry.register(AssistantAction(
        name="list_debts", domain="debts",
        description="Summarize every open debt: balances, current interest rates, total owed and monthly minimums.",
        parameters=_NO_PARAMS, handler=_action_list_debts,
        trigger_phrases=("list my debts", "how much debt", "how much do i owe", "what do i owe", "my debts"),
    ))
    registry.register(AssistantAction(
        name="record_debt_payment", domain="debts",
        description="Record a payment the user made toward a tracked debt; reduces its balance and logs the expense.",
        parameters=_obj({
            "debt_name": _s("The debt as the user referred to it."), "amount": _n("Amount paid."),
            "date": _s("YYYY-MM-DD if not today."),
        }, ["debt_name", "amount"]),
        handler=_action_record_debt_payment,
        trigger_phrases=("paid toward", "toward my", "toward the", "payment on my", "loan payment", "card payment", "paid down", "paid off"),
    ))
    registry.register(AssistantAction(
        name="budget_left", domain="budget",
        description="How much is left to spend this month in his budget categories (targets he set, like groceries "
                    "or gas): spent against each and what's left. Not bills, what's due or overdue (list_bills).",
        parameters=_obj({"category": _s("The budget's category, e.g. 'groceries', if he named one.")}, []),
        handler=_action_budget_left,
        trigger_phrases=("left in my budget", "budget left", "left in the budget", "over my budget", "over budget this",
                         "am i over budget", "over budget anywhere", "over budget in",
                         "over budget on", "under budget",
                         "still spend on", "can i still spend", "my budgets", "grocery budget", "gas budget",
                         "food budget", "fuel budget", "feed budget"),
    ))
    registry.register(AssistantAction(
        name="get_net_worth", domain="budget",
        description="His net worth from what MIA tracks (linked accounts and property equity), each part named, and "
                    "with his other debts taken off too.",
        parameters=_NO_PARAMS, handler=_action_get_net_worth,
        # Never "what am I worth?" (a person feeling low gets a dollar figure) nor someone else's net worth or what
        # net worth means: only his own, said as his.
        trigger_phrases=("my net worth", "our net worth", "what i own minus what i owe", "my assets minus my debts"),
    ))
    registry.register(AssistantAction(
        name="money_ahead", domain="budget",
        description="The next 13 weeks of money from the budget's bills, income and debt minimums: totals, the "
                    "tightest weeks with what's in them, and anything overdue or late now (no bank balance).",
        parameters=_obj({}, []),
        handler=_action_money_ahead,
        trigger_phrases=("next 90 days", "next few months", "next three months", "money ahead", "cash flow",
                         "tight weeks", "tight week", "money coming up", "can i cover", "short this month",
                         "be short", "short next month", "have enough for", "enough for rent", "enough to cover"),
    ))
    registry.register(AssistantAction(
        name="who_owes_me", domain="business",
        description="Who owes the user money: what's still unpaid on his orders (price less payments taken), oldest "
                    "due first, the overdue and the delivered-but-unpaid named, and the total.",
        parameters=_NO_PARAMS, handler=_action_who_owes_me,
        trigger_phrases=("who owes me", "owe me", "owes me", "still owed", "unpaid orders", "outstanding invoices",
                         "outstanding on my orders", "outstanding orders", "money owed to me", "who hasn't paid",
                         "not paid me", "hasn't paid me", "haven't paid me"),
    ))
    registry.register(AssistantAction(
        name="draft_invoice", domain="business",
        description="Put up a card to draft an order's invoice email (what's paid, what's left, when it's due; a "
                    "receipt once paid). Only drafted: he presses Send.",
        parameters=_obj({"order": _s("words from the order's name; empty for the newest open one")}, []),
        handler=_action_draft_invoice,
        trigger_phrases=("draft the invoice", "invoice for", "send an invoice", "bill the customer", "make an invoice",
                         "a bill for the", "an invoice", "bill them for", "bill him for", "bill her for"),
    ))
    registry.register(AssistantAction(
        name="debt_payoff_mission", domain="debts",
        description="Put up a card to make the debt payoff plan a mission: one step a debt in payoff order with the "
                    "month each is paid off, ticked as each balance reaches zero. Strategy: hybrid (default), "
                    "avalanche or snowball; extra: more a month toward debt.",
        parameters=_obj({"strategy": _s("hybrid, avalanche or snowball."), "extra": _n("Extra a month toward debt.")}, []),
        handler=_action_debt_payoff_mission,
        trigger_phrases=("payoff mission", "make my payoff plan a mission", "debt free mission", "track my payoff",
                         "mission to pay off"),
    ))
    registry.register(AssistantAction(
        name="get_debt_payoff_plan", domain="debts",
        description="Rank debts in the order to pay them off and explain why (interest rates, expiring promo rates). Strategy: hybrid (default), avalanche or snowball.",
        parameters=_obj({"strategy": _s("hybrid, avalanche or snowball.")}, []),
        handler=_action_get_debt_payoff_plan,
        trigger_phrases=("pay off first", "payoff plan", "pay off plan", "which debt", "debt strategy", "snowball", "avalanche"),
    ))
    registry.register_domain_keywords("debts", ("debt", "debts", "loan", "loans", "credit card", "apr", "payoff", "owe", "interest rate"))
    registry.register_entity_names(
        "debts", lambda ctx: [d.name for d in ctx.budget.all_debts()] if ctx.budget else [], match_all_words=True,
    )

    # -- budget targets -----------------------------------------------------
    registry.register(AssistantAction(
        name="set_budget_target", domain="budget",
        description="Set the monthly budget for one spending category (e.g. Groceries $600).",
        parameters=_obj({
            "category": _s("Spending category, e.g. Groceries, Utilities, Transportation."),
            "monthly_amount": _n("Planned monthly amount."),
        }, ["category", "monthly_amount"]),
        handler=_action_set_budget_target,
        trigger_phrases=("budget to", "set my budget", "budget for", "monthly budget"),
    ))
    # Not "budget"/"paycheck"/"spent": "what's a good way to budget my paycheck?" is advice, not a record.
    registry.register_domain_keywords("budget", ("bill", "bills", "expense", "expenses", "subscription",
                                                 "subscriptions", "paying for"))

    # -- savings goals (core/savings_goals.py) --------------------------------
    from core import savings_goals

    registry.register(AssistantAction(
        name="add_savings_goal", domain="savings",
        description="Start a savings goal: what it's for, the target amount and the date he'd like it by. With a "
                    "house size and no amount ('for a 24 by 32 house'), the target is that house's materials "
                    "estimate with its contingency. Says what it means a month and a paycheck.",
        parameters=_obj({"name": _s("What it's for, e.g. 'the house', 'a truck'."),
                         "amount": _n("The target amount."),
                         "by": _s("When he'd like it by, e.g. 'June 2028', 'in 18 months'.")}, ["name"]),
        handler=savings_goals.action_add,
        trigger_phrases=("savings goal", "save up for", "start saving for", "saving for a", "saving for the"),
    ))
    registry.register(AssistantAction(
        name="add_to_savings_goal", domain="savings",
        description="Count money he put into one of his savings goals (or took out, a negative amount). Only the "
                    "count changes; MIA never moves money.",
        parameters=_obj({"goal": _s("Which goal, e.g. 'the house'."),
                         "amount": _n("What he put in; negative for what he took out.")}, ["amount"]),
        handler=savings_goals.action_put_in,
        trigger_phrases=("into the house fund", "into my savings goal", "toward the house", "towards the house",
                         "put in savings for", "saved toward", "saved towards"),
    ))
    registry.register(AssistantAction(
        name="get_savings_goals", domain="savings",
        description="His savings goals: saved, to go, and what each needs a month and a paycheck by its date, and "
                    "whether it's on pace.",
        parameters=_obj({"goal": _s("One goal, or blank for all.")}, []),
        handler=savings_goals.action_list,
        trigger_phrases=("my savings goals", "how much should i save", "on pace to save", "save each paycheck",
                         "save every paycheck"),
    ))
    from core import paycheck_plan

    registry.register(AssistantAction(
        name="get_paycheck_plan", domain="savings",
        description="A plan for his next paycheck: the bills and debt minimums due before the one after, his "
                    "budgets' share for those days, each savings goal's share, and what's left free (or how short). "
                    "MIA never moves money.",
        parameters=_obj({}, []),
        handler=paycheck_plan.action_plan,
        trigger_phrases=("plan my paycheck", "split my paycheck", "paycheck plan", "do with my paycheck",
                         "do with my next paycheck", "divide my paycheck"),
    ))
    registry.register_domain_keywords("savings", ("savings goal", "savings goals"))

    # -- kitchen: recipes & meals ------------------------------------------
    registry.register(AssistantAction(
        name="add_recipe", domain="kitchen",
        description="Save a new recipe. Ingredients are optional, as a list like '2 lb ground venison'.",
        parameters=_obj({
            "name": _s("Recipe name."), "category": _s("Breakfast, Lunch, Dinner, Dessert, Snack, Side, Drink or Other."),
            "servings": _n("Number of servings."), "ingredients": _list("Ingredient lines, e.g. '2 cups flour'."),
            "instructions": _s("Steps, if the user gave them."),
        }, ["name"]),
        handler=_action_add_recipe,
        trigger_phrases=("add a recipe", "save a recipe", "new recipe", "recipe for"),
    ))
    registry.register(AssistantAction(
        name="list_recipes", domain="kitchen", description="List saved recipes, optionally filtered by name or category.",
        parameters=_obj({"query": _s("Optional word to filter by.")}, []), handler=_action_list_recipes,
        trigger_phrases=("what recipes", "list my recipes", "show my recipes", "my recipes"),
    ))
    registry.register(AssistantAction(
        name="suggest_recipes", domain="kitchen",
        description="Suggest recipes the user can make from what's in the pantry, and ones that need only an item or two.",
        parameters=_NO_PARAMS, handler=_action_suggest_recipes,
        trigger_phrases=("what can i make", "what can i cook", "what should i make", "what should i cook", "for dinner tonight", "cook tonight"),
    ))
    registry.register(AssistantAction(
        name="log_meal", domain="kitchen", description="Record that the user made/ate a saved recipe.",
        parameters=_obj({"recipe_name": _s("The recipe as the user referred to it."), "date": _s("YYYY-MM-DD if not today."),
                         "notes": _s("Optional notes.")}, ["recipe_name"]),
        handler=_action_log_meal,
        trigger_phrases=("i made the", "we made the", "i cooked", "we cooked", "we had the", "we ate"),
    ))
    registry.register_domain_keywords("kitchen", ("recipe", "recipes"))
    registry.register_entity_names("kitchen", lambda ctx: [r.name for r in ctx.kitchen.all_recipes()] if ctx.kitchen else [])

    # -- groceries & pantry -------------------------------------------------
    registry.register(AssistantAction(
        name="add_grocery_item", domain="groceries",
        description="Add one or more items to the grocery/shopping list.",
        parameters=_obj({"items": _list("Items, e.g. ['eggs', '2 gallons milk']."),
                         "question": _s("his words")}, ["items"]),
        handler=_action_add_grocery_item, prompt_arg="question",
        trigger_phrases=("grocery list", "shopping list", "need to buy", "pick up some"),
    ))
    registry.register(AssistantAction(
        name="list_grocery_list", domain="groceries", description="Read back what's still on the grocery list.",
        parameters=_NO_PARAMS, handler=_action_list_grocery_list,
        trigger_phrases=("on my grocery list", "on the grocery list", "on my shopping list", "what do i need to buy"),
    ))
    registry.register(AssistantAction(
        name="check_off_grocery_item", domain="groceries",
        description="Check items off the grocery list once the user has bought them.",
        parameters=_obj({"items": _list("Items bought."),
                          "everything": _s("'yes' to check off the whole list (\"clear the grocery list\").")}, []),
        handler=_action_check_off_grocery_item,
        trigger_phrases=("check off", "i bought the", "cross off"),
    ))
    registry.register(AssistantAction(
        name="add_recipe_ingredients_to_grocery_list", domain="groceries",
        description=("Add what a saved recipe needs (the venison chili, the bread) that isn't in the pantry to the "
                     "grocery list. Use this whenever they name a recipe or dish; add_grocery_item is for items they "
                     "name one by one."),
        parameters=_obj({"recipe_name": _s("The recipe.")}, ["recipe_name"]),
        handler=_action_add_recipe_ingredients_to_grocery_list,
        trigger_phrases=("what i need for", "ingredients for", "everything for the"),
    ))
    registry.register(AssistantAction(
        name="add_pantry_item", domain="groceries",
        description="Record something the user has in the pantry/fridge and how much (updates the amount if it's already listed).",
        parameters=_obj({"name": _s("Item, e.g. 'flour'."), "quantity": _n("Amount on hand."), "unit": _s("e.g. lb, cans."),
                         "category": _s("Produce, Dairy, Meat, Frozen, Pantry/Dry Goods, Spices, Condiments, Beverages or Other."),
                         "question": _s("his words")}, ["name"]),
        handler=_action_add_pantry_item, prompt_arg="question",
        trigger_phrases=("in the pantry", "in the fridge", "in the freezer", "to the pantry"),
    ))
    registry.register(AssistantAction(
        name="update_pantry_item", domain="groceries",
        description="Change how much of a pantry item is left. Use quantity 0 when the user is out of it.",
        parameters=_obj({"name": _s("Pantry item."), "quantity": _n("Amount left (0 if out)."), "unit": _s("Optional unit.")}, ["name", "quantity"]),
        handler=_action_update_pantry_item,
        trigger_phrases=("out of", "ran out", "running low", "used up the", "only have"),
    ))
    registry.register(AssistantAction(
        name="put_up_jars", domain="groceries",
        description="Record a batch of jars the user home-canned (put up): the food, how many jars, the jar size.",
        parameters=_obj({"food": _s("What was canned, e.g. 'tomatoes'."), "jars": _n("How many jars."),
                         "size": _s("Jar size: half-pints, pints, quarts or half-gallons."),
                         "date": _s("YYYY-MM-DD if not today.")}, ["food", "jars"]),
        handler=_action_put_up_jars,
        trigger_phrases=("i put up", "we put up", "i canned", "we canned", "jars of"),
    ))
    registry.register(AssistantAction(
        name="canned_this_year", domain="groceries",
        description="How many jars he put up this year, still on the canning shelf, by batch.",
        parameters=_NO_PARAMS, handler=_action_canned_this_year,
        trigger_phrases=("jars did i can", "canned this year", "put up this year"),
    ))
    registry.register(AssistantAction(
        name="canning_shelf", domain="groceries",
        description="Read back the home-canned jars on the shelf, oldest first, and which to use next (nearing or past a year).",
        parameters=_NO_PARAMS, handler=_action_canning_shelf,
        trigger_phrases=("canning shelf", "canned goods", "canned stuff", "canned food", "home canned", "my jars",
                         "how many jars", "jars of"),
    ))
    registry.register(AssistantAction(
        name="whats_in_the_freezer", domain="groceries",
        description="What's in the freezer, or how much meat: the pantry's Frozen and Meat items and the inventory "
                    "kept in a freezer, the pounds, and the days of meat that makes.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_whats_in_the_freezer, prompt_arg="question",
        trigger_phrases=("in the freezer", "in my freezer", "meat in the freezer", "meat do i have"),
    ))
    registry.register(AssistantAction(
        name="list_pantry", domain="groceries", description="Read back what's in the pantry and what's run out.",
        parameters=_NO_PARAMS, handler=_action_list_pantry,
        trigger_phrases=("in the pantry", "what's in the pantry", "what food do i have", "pantry"),
    ))
    registry.register_domain_keywords("groceries", ("grocery list", "shopping list", "pantry", "fridge", "freezer"))
    registry.register_entity_names("groceries", lambda ctx: (
        [p.name for p in ctx.kitchen.all_pantry_items()] + [g.name for g in ctx.kitchen.all_grocery_items() if not g.checked]
    ) if ctx.kitchen else [])

    # -- parts, materials, products -----------------------------------------
    registry.register(AssistantAction(
        name="adjust_component_quantity", domain="components",
        description="Change how many of an electronics part the user has: negative when they used some, positive when they got more.",
        parameters=_obj({"name": _s("The part, e.g. '10k resistor'."), "delta": _n("Change in count, e.g. -2 or 20.")}, ["name", "delta"]),
        handler=_action_adjust_component_quantity,
        trigger_phrases=("resistors", "capacitors", "transistors"),
    ))
    registry.register_domain_keywords("components", (
        "part", "parts", "component", "components", "resistor", "resistors", "capacitor", "capacitors",
        "transistor", "transistors", "diode", "diodes", "led", "leds", "555", "timers", "microcontroller", "arduino",
    ))
    registry.register_entity_names("components", lambda ctx: [_component_label(c) for c in ctx.components.all_components()] if ctx.components else [])

    registry.register(AssistantAction(
        name="adjust_material_quantity", domain="materials",
        description="Change how much of a fabrication material is on hand: negative when used, positive when bought.",
        parameters=_obj({"name": _s("The material, e.g. 'plywood'."), "delta": _n("Change, e.g. 4 or -1.5.")}, ["name", "delta"]),
        handler=_action_adjust_material_quantity,
        trigger_phrases=("more sheets", "sheets of"),
    ))
    registry.register(AssistantAction(
        name="update_material", domain="materials",
        description="Update a material's details: cost per unit, unit, supplier, storage location, amount on hand, or reorder level.",
        parameters=_obj({
            "name": _s("The material."), "unit_cost": _n("Cost per unit."), "unit": _s("e.g. sheet, ft, kg."),
            "supplier": _s("Where it's bought."), "location": _s("Where it's stored."),
            "quantity_on_hand": _n("Exact amount on hand now."), "reorder_threshold": _n("Reorder when at or below this."),
        }, ["name"]),
        handler=_action_update_material,
        trigger_phrases=("a sheet now", "price of", "reorder"),
    ))
    registry.register_domain_keywords("materials", (
        "materials", "plywood", "lumber", "2x4", "2x4s", "board feet", "filament", "acrylic", "sheet goods",
    ))
    registry.register_entity_names("materials", lambda ctx: [m.name for m in ctx.materials.all_materials()] if ctx.materials else [])

    registry.register(AssistantAction(
        name="adjust_product_stock", domain="products",
        description="Change how many of a finished product are in stock: positive when the user made more, negative for giveaways/losses. Use record_sale for sales.",
        parameters=_obj({"name": _s("The product."), "delta": _n("Change in stock, e.g. 5 or -1.")}, ["name", "delta"]),
        handler=_action_adjust_product_stock,
        trigger_phrases=("made more", "in stock", "more cutting boards"),
    ))
    registry.register(AssistantAction(
        name="add_shop_expense", domain="products",
        description="Add a cost for his shop or craft business to the shop's ledger (wood, sandpaper, shipping, fees), "
                    "not a household expense (that's add_expense).",
        parameters=_obj({"amount": _n("How much."), "description": _s("What it was for."),
                         "category": _s("Materials, Tools, Shipping, Fees, Overhead or Other, only if he says.")},
                        ["amount"]),
        handler=_action_add_shop_expense,
        trigger_phrases=("shop expense", "shop cost", "business expense", "for the shop", "shop expenses"),
    ))
    registry.register(AssistantAction(
        name="set_product_price", domain="products",
        description="Set a finished product's own selling price (not a listing's price on one platform).",
        parameters=_obj({"name": _s("The product."), "price": _n("The new price.")}, ["name", "price"]),
        handler=_action_set_product_price,
        trigger_phrases=("sells for", "set the price", "change the price", "raise the price", "lower the price"),
    ))
    registry.register(AssistantAction(
        name="list_product", domain="products",
        description="List a product for sale somewhere (Etsy, a web store, local) at a price.",
        parameters=_obj({"name": _s("The product."), "platform": _s("Where, e.g. 'Etsy'."), "price": _n("Its price there."),
                         "status": _s("Active (default), Inactive or Sold Out.")}, ["name", "platform"]),
        handler=_action_list_product,
        trigger_phrases=("list it on", "listed on", "on etsy for", "for sale on", "add a listing"),
    ))
    registry.register(AssistantAction(
        name="unlist_product", domain="products",
        description="Take a product's listing off a platform (the product itself stays).",
        parameters=_obj({"name": _s("The product."), "platform": _s("Where it's listed.")}, ["name", "platform"]),
        handler=_action_unlist_product,
        trigger_phrases=("unlist", "off etsy", "remove the listing", "take the listing down"),
    ))
    registry.register_domain_keywords("products", ("product", "products", "in stock", "listing", "etsy"))
    registry.register_entity_names("products", lambda ctx: [p.name for p in ctx.products.all_products()] if ctx.products else [])
