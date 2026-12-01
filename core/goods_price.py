"""
core.goods_price
==================

"How do I price my jam?" from his own recipe (a live sweep, 2026-12-01: the model gave a generic list of what to
count; Zac's goal: making money and producing things). For a homestead good he makes in batches (jam, soap, bread,
candles, salsa: a Workshop recipe, core/craft_recipes.py), one piece's cost and the price that covers it:

- **Ingredients and jars** (core/craft_recipes.check): the recipe's lines at what he paid for them, over the pieces a
  batch makes (`makes`: "12 jars").
- **His time** (`est_hours`, the batch's hours) at his labor rate (`workshop.labor_rate_per_hour`), over the pieces.
- **The price** (core/print_shop.price_for): what covers that cost and his margin (`printshop.margin`, 30% until he
  says) after the shop's fees, for selling in person and on Etsy; the recipe's own price, when he's set one, beside it
  with the margin it really makes. A part he hasn't given a figure for is said as not counted, never taken as zero.

`say(context, words)` answers for the recipe his words name (`recipe_named`: the most of its name's words, never
the question's own, "at the farmers market"); the route reaches it only when one does, so a service, a used couch or
his firewood stays with the model and the product plan. Selling food he makes at home is governed by his state's
cottage food rules, which the answer says to check for food (`_is_food`).
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


# the question's own words, never a recipe's name ("at the farmers market", "on etsy", "my old couch")
_QUESTION_WORDS = {"the", "and", "with", "for", "how", "what", "should", "price", "charge", "sell", "much", "market",
                   "farmers", "etsy", "online", "good", "old", "new", "our", "can", "put"}


def _stem(word: str) -> str:
    """Pure logic. A word without a plural ending ("candles" -> "candle", "loaves" -> "loaf", "boxes" -> "box")."""
    for end, back in (("ves", "f"), ("ies", "y"), ("xes", "x"), ("ches", "ch"), ("shes", "sh"), ("ses", "s")):
        if word.endswith(end) and len(word) > len(end) + 2:
            return word[: -len(end)] + back
    return word[:-1] if word.endswith("s") and not word.endswith("ss") and len(word) > 3 else word


def recipe_named(context, words: str):
    """The Workshop recipe his words name ("my jam" -> "Strawberry Jam"): the most of its name's words said (plural or
    not), then the longest; the question's own words ("market", "etsy", "old") never count. None for none."""
    book = getattr(context, "craft_recipes", None)
    if book is None:
        return None
    skip = {_stem(w) for w in _QUESTION_WORDS} | _QUESTION_WORDS
    said = {_stem(w) for w in re.findall(r"[a-z]{3,}", str(words or "").lower())} - skip
    best, score = None, (0, 0)
    for recipe in book.all_recipes():
        hits = [w for w in {_stem(x) for x in re.findall(r"[a-z]{3,}", recipe.name.lower())} - skip
                if w in said]
        got = (len(hits), sum(len(w) for w in hits))
        if hits and got > score:
            best, score = recipe, got
    return best


def unit_of(recipe) -> str:
    """Pure logic. One of what a batch makes ("jars" -> "jar", "loaves" -> "loaf", "glass" stays), or "piece"."""
    unit = str(getattr(recipe, "makes_unit", "") or "").strip().lower()
    return _stem(unit) if unit else "piece"


def _is_food(recipe) -> bool:
    """Whether a recipe is food (a shelf life, allergens, label ingredients, or a kitchen word): the cottage food
    rules are said only then."""
    if int(getattr(recipe, "shelf_days", 0) or 0) or getattr(recipe, "allergens", "") or \
            getattr(recipe, "label_ingredients", ""):
        return True
    return bool(re.search(r"\b(?:jams?|jelly|jellies|bread|loa(?:f|ves)|salsa|pickles?|sauce|honey|syrup|cookies?|"
                          r"pies?|cakes?|muffins?|granola|butter|preserves|relish|candy|fudge|eggs?)\b",
                          str(getattr(recipe, "name", "")).lower()))


def costing(context, recipe) -> dict:
    """One piece's cost: {parts [{what, amount, from}], not_counted [what], total, makes}."""
    from core import craft_recipes
    from core.print_shop import _number, _setting

    materials = getattr(context, "materials", None)
    makes = max(float(recipe.makes or 1), 1.0)
    checked = craft_recipes.check(recipe, materials.all_materials() if materials is not None else [])
    parts, not_counted = [], []
    if checked["est_material_cost"] and not checked["unpriced"]:
        parts.append({"what": "ingredients and jars", "amount": round(checked["est_material_cost"] / makes, 2),
                      "from": "the recipe's lines at what you paid"})
    else:
        not_counted.append("ingredients (give each line of the recipe its price, \"4 lb strawberries @ 3.50\")")
    labor = _number(_setting(context, "workshop.labor_rate_per_hour"))
    hours = float(recipe.est_hours or 0)
    if hours > 0 and labor is not None:
        parts.append({"what": "your time", "amount": round(hours * labor / makes, 2),
                      "from": f"{hours:g} h a batch at your {labor:g} an hour"})
    elif hours > 0:
        not_counted.append("your time (say your labor rate, \"my time is worth $20 an hour\")")
    else:
        not_counted.append("your time (say how long a batch takes)")
    return {"parts": parts, "not_counted": not_counted, "total": round(sum(p["amount"] for p in parts), 2),
            "makes": makes}


def say(context, words: str = "") -> str:
    """For "how do I price my jam?": the recipe's cost a piece and the price that covers it in person and on Etsy, at
    his margin (0 is his too), his own price's real margin (or what each loses under cost; "of what's counted" when
    a part isn't), and the cottage food rules for food; with no recipe named, how to save one."""
    from core import print_shop
    from core.region import money

    recipe = recipe_named(context, words)
    if recipe is None:
        return ("Save it as a recipe in the Workshop with its ingredients and their prices (\"4 lb strawberries @ 3.50\", "
                "\"12 half-pint jars @ 1.10\"), how many a batch makes and how long it takes, and I'll work out what one "
                "costs you and the price that covers it. Selling food you make at home falls under your state's "
                "cottage food rules: check what they allow and what the label needs.")
    got = costing(context, recipe)
    unit = unit_of(recipe)
    margin = print_shop._number(print_shop._setting(context, "printshop.margin"))
    margin = print_shop.DEFAULT_MARGIN if margin is None else margin
    said = f"{recipe.name}: "
    if got["parts"]:
        said += (f"about {money(got['total'])} a {unit} (" + ", ".join(f"{p['what']} {money(p['amount'])}"
                                                                       for p in got["parts"]) + ")")
        prices = []
        for shop in ("local", "etsy"):
            try:
                prices.append(f"{money(print_shop.price_for(got['total'], shop, margin))} "
                              f"{'in person' if shop == 'local' else 'on Etsy, after its fees'}")
            except ValueError:
                pass
        if prices:
            said += f". At your {margin:g}% margin that's " + " or ".join(prices)
        if float(recipe.price or 0) > 0:
            real = print_shop.margin_at(got["total"], float(recipe.price), "local")
            partial = " of what's counted" if got["not_counted"] else ""
            if real is not None and real < 0:
                said += (f". Your price, {money(float(recipe.price))}, is under what it costs you{partial}: each one "
                         f"loses {money(got['total'] - float(recipe.price))}")
            elif real is not None:
                said += f". Your price, {money(float(recipe.price))}, makes {real:g}% in person{partial}"
        said += "."
    else:
        said += "I can't cost it yet."
    if got["not_counted"]:
        said += " Not counted yet: " + "; ".join(got["not_counted"]) + "."
    return said + " Check what the same sells for at your market" + (
        ", and your state's cottage food rules." if _is_food(recipe) else ".")


def _tool(context, arguments: dict) -> str:
    """Tool price_my_goods."""
    return say(context, str(arguments.get("question") or ""))


def register_goods_price_actions(registry) -> None:
    """Registers price_my_goods: the price for a homestead good from his own recipe (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="price_my_goods", domain="business",
        description="How to price something he makes in batches (jam, soap, bread, candles) from his own Workshop "
                    "recipe: its cost a piece and the price that covers it in person and on Etsy.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_tool, prompt_arg="question",
        trigger_phrases=("how do i price my", "what should i charge for my", "how much should i sell my",
                         "price my jam", "price my soap"),
    ))
