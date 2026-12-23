"""
core.recipe_said
================

What it is: a saved recipe read out, and his recipes found by what's in them (sweep 197): "show me the venison
chili recipe", "double the biscuit recipe", "halve the cornbread recipe", "what recipes use squash". Each had gone
to the model, which has no way to read his recipe book and could make one up.
What it does: `show(context, words)` reads the saved recipe his words name (core/assistant_tools.by_name, or the one
whose whole name is in his words) with its ingredients, scaled when he says double, triple, half or "for 8" (the
amounts worked out here, never by the model), its times and steps; a locked recipe stays locked. `using(context,
words)` lists the recipes whose ingredients include the food named. Both None when nothing of his fits (the model
then has it, for general ideas). `plan_said(context, what, when)` puts a saved recipe on a day's dinner in the meal
plan ("add tacos to Tuesday"), None when no recipe of his is named.
How: read only (show, using); plan_said through the plan_meal tool (meal.plan, undoable). Registered as the tools
show_recipe and recipes_using (`register_recipe_said_actions`), each taking his words.
"""

import re
from fractions import Fraction
from typing import Optional

_SCALE_WORDS = {"double": 2.0, "twice": 2.0, "triple": 3.0, "quadruple": 4.0, "half": 0.5, "halve": 0.5}
_SHOW = re.compile(r"^\s*(?:hey mia,?\s+)?(?:can you\s+|please\s+)?(?:(?:show|read|give|tell|pull up|bring up|open)\s+"
                   r"(?:me\s+)?(?:the\s+|my\s+|our\s+)?(?:recipe for\s+(?:the\s+|my\s+)?)?(?P<a>.+?)(?:\s+recipe)?"
                   r"|(?P<scale>double|triple|quadruple|halve|half)\s+(?:the\s+|my\s+|our\s+)?(?P<b>.+?)(?:\s+recipe)?"
                   r"|how do (?:i|we|you) make (?:the\s+|my\s+|our\s+)(?P<c>.+?)(?:\s+recipe)?"
                   r"|what(?:'s| is) (?:in|the recipe for) (?:the\s+|my\s+|our\s+)(?P<d>.+?)(?:\s+recipe)?)"
                   r"(?:\s+for\s+(?P<serves>\d{1,2})(?:\s+people)?)?\s*[?.!]*\s*$", re.I)
_USING = re.compile(r"^\s*(?:hey mia,?\s+)?(?:what|which) (?:of my |of our )?recipes (?:use|have|call for|need|"
                    r"include|are made with|with)\s+(?P<food>[a-z' -]{2,30}?)(?:\s+in (?:them|it))?\s*[?.!]*\s*$", re.I)
# "what can I make with chicken and rice" (sweep 326: the model's): his recipes using every food named
_MAKE_WITH = re.compile(r"^\s*(?:hey mia,?\s+)?what (?:can|could|should) (?:i|we) (?:make|cook) (?:with|using) (?:some |the )?"
                        r"(?P<food>[a-z' -]{2,30}? and [a-z' -]{2,30}?)\s*[?.!]*\s*$", re.I)
# "what can I make with ground beef" (sweep 340: the model's), one food; never "what I have" or "leftovers"
_MAKE_WITH_ONE = re.compile(r"^\s*(?:hey mia,?\s+)?what (?:can|could|should) (?:i|we) (?:make|cook) (?:with|using) (?:some |the "
                            r"|this |my )?(?!(?:what|whatever|stuff|things|leftovers|the leftovers|what's|this stuff|[a-z' -]*\b(?:wood|lumber|scraps?|pallets?|metal|steel|parts|junk|boards?|logs?|fabric|yarn|clay|resin|filament|plywood|leather|wire|pipe|tools?|an? \w+ printer)\b)\b)"
                            r"(?P<food>[a-z' -]{3,30}?)(?: tonight| for dinner| for supper| for lunch)?\s*[?.!]*\s*$", re.I)


def _named(context, words: str):
    """His saved recipe the words name, or None."""
    from core.assistant_tools import by_name

    kitchen = getattr(context, "kitchen", None)
    if kitchen is None:
        return None
    said = re.sub(r"^(?:the|my|our)\s+|\s+recipe$", "", " ".join(str(words or "").lower().split()))
    recipes = list(kitchen.all_recipes())
    found = by_name(recipes, said)
    if found is None:  # "the chili" for Venison Chili: one recipe whose name ends with the words
        ends = [r for r in recipes if said and (r.name.lower().endswith(" " + said) or r.name.lower() == said)]
        found = ends[0] if len(ends) == 1 else None
    return found


def _amount(quantity, factor: float) -> str:
    """A quantity times the factor, said plainly (1.5 is "1 1/2", 0.25 is "1/4")."""
    try:
        value = float(quantity) * factor
    except (TypeError, ValueError):
        return str(quantity or "").strip()
    whole, part = int(value), Fraction(value - int(value)).limit_denominator(8)
    if part == 0:
        return str(whole)
    if part.numerator == part.denominator:
        return str(whole + 1)
    return f"{whole} {part}" if whole else str(part)


def show(context, words: str) -> Optional[str]:
    """The saved recipe his words name, scaled when asked; None when they name none of his."""
    found = _SHOW.match(str(words or "").replace("’", "'"))
    if not found:
        return None
    name = next(g for g in (found.group("a"), found.group("b"), found.group("c"), found.group("d")) if g)
    recipe = _named(context, name)
    if recipe is None:
        return None
    if getattr(recipe, "locked", False):
        return f"{recipe.name} is locked: finish the mission that unlocks it, and I'll read it to you."
    factor = _SCALE_WORDS.get((found.group("scale") or "").lower(), 1.0)
    servings = int(getattr(recipe, "servings", 0) or 0)
    if found.group("serves") and servings:
        factor = int(found.group("serves")) / servings
    lines = []
    for item in recipe.ingredients or []:
        qty = _amount(item.get("quantity"), factor) if item.get("quantity") not in (None, "") else ""
        bits = " ".join(b for b in (qty, str(item.get("unit") or "").strip(), str(item.get("name") or "").strip()) if b)
        notes = str(item.get("notes") or "").strip()
        lines.append(bits + (f" ({notes})" if notes else ""))
    head = recipe.name
    if factor != 1.0:
        head += f", times {_amount(factor, 1)}" + (f" (serves {round(servings * factor)})" if servings else "")
    elif servings:
        head += f" (serves {servings})"
    said = head + ": " + ("; ".join(lines) if lines else "no ingredients saved") + "."
    minutes = int(recipe.prep_time_minutes or 0) + int(recipe.cook_time_minutes or 0)
    if minutes:
        said += f" About {minutes} minutes in all."
    steps = " ".join(str(recipe.instructions or "").split())
    if steps:
        said += " Steps: " + steps
        if factor != 1.0:
            said += " (The times stay the same; a bigger pan or batch may need a little longer.)"
    return said


def using(context, words: str) -> Optional[str]:
    """His recipes with the food named among their ingredients, or with every food named in "what can I make with
    chicken and rice" (`_MAKE_WITH`, sweep 326), or one food, "what can I make with ground beef" (`_MAKE_WITH_ONE`,
    sweep 340); None when the words aren't that question."""
    said = str(words or "").replace("’", "'")
    found = _USING.match(said) or _MAKE_WITH.match(said) or _MAKE_WITH_ONE.match(said)
    kitchen = getattr(context, "kitchen", None)
    if not found or kitchen is None:
        return None
    food = found.group("food").strip().lower()
    foods = [f.strip() for f in re.split(r",? and |, ", food) if f.strip()] if found.re is _MAKE_WITH else [food]

    def _has(recipe, one):
        """Whether a recipe's ingredients name the food (its plural too)."""
        stem = re.sub(r"(?:es|s)$", "", one)
        pattern = re.compile(rf"\b{re.escape(stem)}(?:s|es)?\b", re.I)
        return any(pattern.search(str(i.get("name") or "")) for i in (recipe.ingredients or []))

    hits = [r for r in kitchen.all_recipes() if not getattr(r, "locked", False) and all(_has(r, f) for f in foods)]
    if not hits:
        if len(foods) > 1:
            return (f"None of your saved recipes use both {' and '.join(foods)}. Say \"what recipes use "
                    f"{foods[0]}\" for the ones with {foods[0]} alone.")
        if found.re is _MAKE_WITH_ONE:  # sweep 340: what he can make, said with the way to find more
            return (f"None of your saved recipes use {food}. Save one with it, or say \"what can I make\" for what "
                    "your pantry covers.")
        return f"None of your saved recipes use {food}."
    return f"Your recipes with {food}: " + ", ".join(r.name for r in hits[:12]) + "."


def plan_said(context, what: str, when: str) -> Optional[str]:
    """"Add tacos to Tuesday": a saved recipe his words name put on that day's dinner (plan_meal); None when the words
    name no recipe of his (then it's a calendar event, as before)."""
    recipe = _named(context, what)
    actions = getattr(context, "assistant_actions", None)
    if recipe is None or actions is None:
        return None
    meal = next((m for m in ("breakfast", "lunch", "dinner", "supper", "snack") if m in when.lower()), "dinner")
    day = re.sub(r"\b(?:breakfast|lunch|dinner|supper|snack|for|at)\b", "", when, flags=re.I).strip()
    meal = "dinner" if meal == "supper" else meal
    done = str(actions.execute(context, "plan_meal", {"recipe": recipe.name, "day": day, "meal": meal}))
    if done.startswith("Planned"):  # the action says only "Planned": what and when, then how to take it back
        from datetime import date

        from core.calendar_move import day_of

        on = day_of(day)
        when_said = f"{date.fromisoformat(on):%A}'s" if on else "that day's"
        return f"{recipe.name} is on {when_said} {meal} in the meal plan." + done[len("Planned."):]
    return done


def register_recipe_said_actions(registry) -> None:
    """Registers show_recipe and recipes_using (kitchen, read only), each taking his words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="show_recipe", domain="kitchen",
        description="Read one of his saved recipes (ingredients, times, steps), doubled, halved or for a number of "
                    "people when he says so.",
        parameters=words, prompt_arg="question",
        handler=lambda c, a: show(c, str(a.get("question") or "")) or "I don't have a saved recipe by that name.",
        trigger_phrases=("show me the recipe", "read me the recipe", "double the", "halve the")))
    registry.register(AssistantAction(
        name="recipes_using", domain="kitchen",
        description="Which of his saved recipes use a food (\"what recipes use squash\").",
        parameters=words, prompt_arg="question",
        handler=lambda c, a: using(c, str(a.get("question") or "")) or "Which food? Like \"what recipes use squash\".",
        trigger_phrases=("what recipes use", "which recipes use", "recipes with")))
