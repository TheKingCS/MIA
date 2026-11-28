"""
core.stock_lookup
===================

"How much plywood do I have?" and "where's my drill?" across every store that holds his things (the workshop
conversation check, 2026-11-26: "I couldn't find any information about the plywood" with 10 sheets in the Workshop's
materials, and a made-up place for the drill). Read only.

- `on_hand(context, words)`: what each store holds of the thing his words name (products' stock, the Workshop's
  materials, components, the household inventory, the pantry), by its whole name as `assistant_tools.by_name` reads it
  (a plural is its one), each said with its count, unit and store; None when no store has it (the model's then).
- `where_is(context, words)`: where it's kept (the inventory's or a material's location), by its whole name or, when
  only one thing's name holds every word ("drill" for "DeWalt drill"), that one; a thing in none of them is said as
  not in his records (never a guessed place); None for a person, a pet, a parcel or money.
"""

from __future__ import annotations

import re
from typing import Optional

_NOT_A_THING = re.compile(r"\b(?:wife|husband|kids?|son|daughter|mom|dad|mother|father|brother|sister|friend|family|dog|cat|"
                         r"order|package|parcel|delivery|refund|money|paycheck|check|tax|car|truck|phone)\b", re.I)
_STORES = (  # (attribute, list method, count field, unit field, the store's name)
    ("products", "all_products", "quantity_in_stock", "", "products"),
    ("materials", "all_materials", "quantity_on_hand", "unit", "Workshop materials"),
    ("components", "all_components", "quantity", "", "components"),
    ("inventory", "all_items", "quantity", "", "inventory"),
    ("kitchen", "all_pantry_items", "quantity", "unit", "pantry"),
)


def _records(context):
    """(record, count field, unit field, store name) for every store this MIA has."""
    for attr, lister, count, unit, label in _STORES:
        store = getattr(context, attr, None)
        method = getattr(store, lister, None) if store is not None else None
        if not callable(method):
            continue
        try:
            rows = method()
        except Exception:  # noqa: BLE001 - a store that can't be read is left out
            continue
        for row in rows:
            yield row, count, unit, label


def _named(rows, words: str):
    """The records his words name whole (by_name per store), or the one record whose name holds every word."""
    from core.assistant_tools import by_name

    said = re.sub(r"^(?:the|my|our|some|any)\s+", "", (words or "").strip().lower())
    if not said:
        return []
    by_store: dict = {}
    for row, count, unit, label in rows:
        by_store.setdefault(label, []).append((row, count, unit))
    hits = []
    for label, items in by_store.items():
        found = by_name([r for r, _c, _u in items], said)
        if found is not None:
            count, unit = next((c, u) for r, c, u in items if r is found)
            hits.append((found, count, unit, label))
    return hits


def on_hand(context, words: str) -> Optional[str]:
    """What each store holds of the thing (see the module's opening), or None."""
    hits = _named(list(_records(context)), words)
    if not hits:
        return None
    parts = []
    for row, count, unit, label in hits:
        n = getattr(row, count, None)
        if not isinstance(n, (int, float)) or n != n:
            continue
        units = str(getattr(row, unit, "") or "") if unit else ""
        if units and n != 1 and not units.endswith("s"):
            units += "s"
        parts.append(f"{n:g}{' ' + units if units else ''} in {label}" if n else f"none left in {label}")
    if not parts:
        return None
    if len(hits) == 1 and hits[0][3] == "products" and parts[0].endswith(" in products"):
        return f"{hits[0][0].name}: {parts[0][:-len(' in products')]} on hand."  # his stock, as it was always said
    return f"{hits[0][0].name}: " + "; ".join(parts) + "."


def where_is(context, words: str) -> Optional[str]:
    """Where the thing is kept (see the module's opening), or None."""
    rows = list(_records(context))
    hits = _named(rows, words)
    if not hits:
        want = set(re.findall(r"[a-z0-9]+", re.sub(r"^(?:the|my|our)\s+", "", (words or "").lower())))
        holds = [(r, c, u, label) for r, c, u, label in rows
                 if want and want <= set(re.findall(r"[a-z0-9]+", str(getattr(r, "name", "")).lower()))]
        hits = holds if len(holds) == 1 else []
    places = [(row, label, str(getattr(row, "location", "") or "").strip()) for row, _c, _u, label in hits]
    places = [p for p in places if p[2]]
    if not places:
        if hits:
            return f"{hits[0][0].name} is in your {hits[0][3]}, but no place is saved for it. Add one there, and I'll know."
        thing = re.sub(r"^(?:the|my|our)\s+", "", (words or "").strip())
        if not thing or _NOT_A_THING.search(thing):
            return None  # a person, a pet, a parcel or money: never "not in your inventory"
        # never a made-up place (the workshop check: "on the pegboard near the toolbox" for a drill he never logged)
        return (f"I don't have your {thing} in your inventory or workshop, so I can't say where it is. Add it on the "
                f"Inventory page with where it's kept, and I'll know next time.")
    row, label, where = places[0]
    return f"{row.name}: {where} (from your {label})."
