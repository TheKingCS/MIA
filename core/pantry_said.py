"""
core.pantry_said
==================

One thing in his pantry asked plainly (sweep 165, 2026-12-07: "how many jars of salsa do I have?" went to the model,
which can only guess): read from the Kitchen's pantry (core/kitchen_manager.PantryItem), never made up.

- "how many jars (cans, quarts, pints, bags...) of salsa do I have?" names a container, so it is always the pantry's:
  the items whose name holds his words with their amounts, or that none is in his records.
- "how much flour do I have (left)?" and "do I have any salsa?" are the pantry's only when one of its items holds his
  words: "how much money do I have?" or "do I have any appointments?" stay with their own answers.
- Meat none of whose items holds his words is never said as none: it is more often in the freezer.

`said(context, text)` returns the answer or None; the turn asks it in `core/assistant_turn._own_tool_reply`.
"""

from __future__ import annotations

import re
from typing import Optional

_CONTAINERS = (r"jars?|cans?|quarts?|pints?|gallons?|bags?|boxes|box|bottles?|pounds?|lbs?|packages?|packs?|"
               r"cartons?|bushels?|sacks?|tins?")
_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how many (?P<cont>" + _CONTAINERS + r") of (?P<a>[a-z][a-z' -]{1,30}?) "
                  r"(?:do|have) (?:i|we) (?:have|got)(?: left)?(?: in (?:the|my|our) pantry)?|how much (?P<b>[a-z]"
                  r"[a-z' -]{1,30}?) (?:do|have) (?:i|we) (?:have|got)(?: left)?(?: in (?:the|my|our) pantry)?|do (?:i|we) "
                  r"have any (?P<c>[a-z][a-z' -]{1,30}?)(?: left)?(?: in (?:the|my|our) pantry)?)\s*[?.!]*\s*$", re.I)


_MEAT = re.compile(r"\b(?:meat|beef|pork|venison|chicken|turkey|lamb|goat|rabbit|sausage|bacon|ham|steaks?|"
                   r"roasts?|ground)\b", re.I)


def _singular(word: str) -> str:
    """Pure logic. A word without its plural ending ("tomatoes" tomato, "jars" jar), for matching names."""
    word = word.lower()
    if word.endswith("oes"):
        return word[:-2]
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _words(text: str) -> set:
    """Pure logic. The words of a name or a question, each singular, without "the", "my" and the like."""
    return {_singular(w) for w in re.findall(r"[a-z']+", str(text or "").lower())
            if w not in ("the", "my", "our", "a", "an", "of", "some")}


def matching(context, words: str) -> list:
    """The pantry items whose name holds every one of his words (a plural the same as one), fullest amount first."""
    kitchen = getattr(context, "kitchen", None)
    if kitchen is None:
        return []
    want = _words(words)
    if not want:
        return []
    try:
        items = kitchen.all_pantry_items()
    except Exception:  # noqa: BLE001 - a pantry that can't be read is no answer
        return []
    return sorted((p for p in items if want <= _words(p.name)), key=lambda p: -float(p.quantity or 0))


def _amount(item) -> str:
    """Pure logic. "6 jars", "2.5 lb", "4" from an item's quantity and unit."""
    qty = float(item.quantity or 0)
    unit = str(item.unit or "").strip()
    return f"{qty:g} {unit}".strip() if unit else f"{qty:g}"


def said(context, text: str) -> Optional[str]:
    """The answer to a pantry question (see the module's opening), or None when the words aren't one or (without a
    container named) no pantry item holds them."""
    asked = _ASK.match(text or "")
    if not asked:
        return None
    words = asked.group("a") or asked.group("b") or asked.group("c")
    found = matching(context, words)
    if not found:
        if not asked.group("cont"):
            return None  # "how much money do I have?", "do I have any appointments?": never the pantry's
        if getattr(context, "kitchen", None) is None or _MEAT.search(words):
            return None  # no kitchen, or meat (the freezer's, more often than the pantry's): never "none" said
        cont = asked.group("cont").lower()
        cont = "boxes" if cont == "box" else cont if cont.endswith("s") else cont + "s"
        return (f"No {words} in your pantry records. Add it as you put it up (\"add 6 {cont} of {words} to the "
                "pantry\") and I'll keep the count.")
    rows = [f"{p.name}: {_amount(p)}" + (" (run out)" if not float(p.quantity or 0) else "") +
            (f", use by {p.expiration_date}" if p.expiration_date else "") for p in found[:5]]
    return "In the pantry: " + "; ".join(rows) + "."
