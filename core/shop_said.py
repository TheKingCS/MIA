"""
core.shop_said
==============

What it is: where his things are and how many he has, from his own records (sweep 199): "where did I put the post
hole digger?", "do I have any 3 inch screws?", "how many 2x4s do I have?". Each went to the model, which can't see
his inventory or workshop materials unless it picks the right tool.
What it does: `find(context, words)` looks the thing up in the household inventory (core/inventory_manager: how
many and where) and the workshop's materials (core/material_manager: how much on hand, in its unit, and where),
matching its words whole (never his animals, plants, feed, money or people, which have their own answers), a plural either way ("2x4s" is the 2x4 stud, "screws" Deck Screws). It answers only when
something of his matches: "do I have any eggs?" (the pantry's) or "where is my wife?" find nothing here and stay
with the rest of MIA.
How: read only; the tool find_in_shop, taking his words.
"""

import re
from typing import Optional

# not the shop's: his animals, plants, feed, money and people have their own answers (the flock, the herd, the
# orchard, the hay, money leaks), so these words never reach this route
_ASK = re.compile(r"^(?!.*\b(?:hens?|chickens?|roosters?|ducks?|geese|turkeys?|rabbits?|goats?|pigs?|hogs?|cows?|cattle|sheep|lambs?|horses?|bees|hives?|animals?|birds?|fish|trees?|plants?|seeds?|hay|feed|eggs?|money|cash|savings?|bills?|debts?|kids?|wife|husband|friends?|people|days?|hours?|time|calories|protein|followers|orders?|customers?)\b)"
                  r"\s*(?:hey mia,?\s+)?(?:where(?:'s| is| are| did (?:i|we) (?:put|leave|store|keep)| do (?:i|we) "
                  r"keep)\s+(?:the |my |our |that )?(?P<a>[a-z0-9][a-z0-9' x./-]{1,40}?)"
                  r"|do (?:i|we) (?:still )?have (?:any |a |an |some |enough )?(?P<b>[a-z0-9][a-z0-9' x./-]{1,40}?)"
                  r"(?: left| on hand| in the (?:shop|garage|barn))?"
                  r"|how (?:many|much) (?P<c>[a-z0-9][a-z0-9' x./-]{1,40}?) (?:do|have) (?:i|we) (?:got|have|got left|"
                  r"have left)(?: left| on hand)?)\s*[?.!]*\s*$", re.I)
_SMALL = {"the", "a", "an", "my", "our", "of", "inch", "in", "and"}
# a place said with its own word ("under the mat", "on the hook"): never put "in" before it
_PLACED = r"(?:in|on|under|behind|inside|above|below|next to|with|at|by)\b"


def _words(text: str) -> set:
    """The naming words, plurals as their singular ("screws" is screw, "2x4s" 2x4; "3 inch" keeps its 3)."""
    out = set()
    for w in re.findall(r"[a-z0-9.]+", str(text or "").lower().replace('"', " inch ")):
        if w in _SMALL:
            continue
        out.add(re.sub(r"(?<=[a-z0-9])(?:es|s)$", "", w) if len(w) > 3 or re.match(r"\d", w) else w)
    return out


def _fits(name: str, notes: str, wanted: set) -> bool:
    """Every word he said is in the record's name (or its notes, for a size like 3 inch)."""
    return bool(wanted) and wanted <= (_words(name) | _words(notes))


def find(context, words: str) -> Optional[str]:
    """His inventory items and workshop materials the words ask about, with how many and where (an item counted 0, a
    paper or a key kept by its place, just where; a place said as "under the mat" as it is); None when the words
    aren't that question or nothing of his matches."""
    found = _ASK.match(str(words or "").replace("’", "'"))
    if not found:
        return None
    thing = (found.group("a") or found.group("b") or found.group("c") or "").strip()
    wanted = _words(thing)
    lines = []
    inventory = getattr(context, "inventory", None)
    for item in (inventory.all_items() if inventory is not None else []):
        if _fits(item.name, f"{item.category} {item.notes}", wanted):
            loc = item.location.strip()
            where = (loc if re.match(_PLACED, loc, re.I) else f"in {loc}") if loc else "no place saved"
            # a paper or a key kept by its place has no count (sweep 221: "Spare key: 0, in under the mat")
            lines.append(f"{item.name}: " + (f"{item.quantity}, {where}" if item.quantity else where))
    materials = getattr(context, "materials", None)
    for m in (materials.all_materials() if materials is not None else []):
        if _fits(m.name, m.notes, wanted):
            amount = f"{m.quantity_on_hand:g}" + (f" {m.unit}" if m.unit else "")
            where = f", in {m.location}" if m.location else ""
            lines.append(f"{m.name}: {amount} on hand{where}")
    if not lines:
        return None
    return "; ".join(lines[:8]) + "."


def register_shop_said_actions(registry) -> None:
    """Registers find_in_shop (inventory, read only): where something of his is and how many he has; its one trigger
    phrase is "where did i put" ("do i have any" fires inside other apps' sentences: tests/test_trigger_hygiene)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="find_in_shop", domain="inventory",
        description="Where one of his things is and how many he has, from his inventory and workshop materials "
                    "(\"where did I put the post hole digger\", \"do I have any 3 inch screws\").",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        prompt_arg="question",
        handler=lambda c, a: find(c, str(a.get("question") or "")) or "I don't see that in your inventory or "
                                                                       "workshop materials.",
        trigger_phrases=("where did i put",)))
