"""
core.junk_pile
================

What he could build with what he's got (DEC-0310; Zac, 2026-12-10: "be intelligent about how I could use different
aspects of my environment"): the salvaged parts he has, read from his household inventory and from his words ("I've
got an old bike, a treadmill motor and a car battery"), matched against the salvage builds MIA knows, with his land
from his records. Worked out here, never by the model:

- **What he has** (`on_hand`): each inventory item's name and notes, and his words, through core/salvage_parts.find,
  so "truck water pump" is the coolant pump and "55 gallon drum" the barrel. Each part once, and where it was found.
- **The builds** (`BUILDS`): each a few roles, each role filled by any of a set of parts (a windmill wants a
  generator, blade stock and a battery), the things a junk pile rarely has said apart (`also`: a diode, sand and
  gravel, pipe), the walkthrough to start (core/paths, "teach me to build ...") and the question that gets the numbers
  (core/improvise and its neighbours).
- **Matching** (`matches`): a build is ready when every role is filled, one short when one isn't; builds that need
  more are left out. A role is filled by the first part he has that fits, never one part for two roles.
- **Its words** (`short`): a part said without its article or explanation, so "your bicycle and car battery".
- **His land** (`_land_note`): a windmill below about 7 mph average wind is said to make little; a creek generator
  without a creek's fall in his records says to measure it first.

`say(context, words)` is the whole answer: what he has and where it was read, what's ready (with what each also
needs, the walkthrough and the question to ask), what's one part short, a part two ready builds would share, and the parts whose dangers come first.
`answers(words)` is the route's gate: his words name two parts or more, or ask about his junk, scrap or salvage
("what can I build with what I have?" is the plans shelf's, core/buildable.py).
Read only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from core import salvage_parts as sp

PUMPS = frozenset({"well_submersible", "jet_pump", "pitcher_pump", "rv_pump", "washer_pump_12v", "sump_pump",
                   "pool_pump", "coolant_pump", "washer_drain_pump"})
GENERATORS = frozenset({"treadmill_motor", "washer_direct_drive", "car_alternator"})
BATTERIES = frozenset({"car_battery", "golf_cart_batteries"})
LOW_WIND_MPH = 7.0


@dataclass(frozen=True)
class Build:
    """One salvage build: its key, name, the roles it needs (label, the parts that fill it), what a junk pile rarely
    has, the words that start its walkthrough ("" when it has none), the question that gets its numbers ({part} is
    the part filling role `ask_role`, with its article)."""
    key: str
    name: str
    roles: tuple[tuple[str, frozenset], ...]
    also: str
    teach: str
    ask: str
    ask_role: int = 0


BUILDS: tuple[Build, ...] = (
    Build("water", "water pumped from your well or creek", (("a pump", PUMPS),),
          "pipe or hose to reach the water and a tank to pump into", "teach me to rig water from salvage",
          "could I pump my well with {part}"),
    Build("cellar", "a root cellar", (("a drum, a trash can or an old chest freezer",
                                       frozenset({"barrel", "trash_can", "old_freezer"})),),
          "a shovel, gravel for drainage, straw and a vent pipe", "teach me to build a root cellar",
          "how do I make a root cellar out of {part}"),
    Build("filter", "a sand water filter", (("a food-grade drum or tote", frozenset({"barrel", "ibc_tote"})),),
          "washed sand and gravel and a tap", "teach me to build a sand filter",
          "how would I build a sand filter out of {part}"),
    Build("rocket", "a rocket cookstove", (("cans, bricks or an old tank", frozenset({"steel_can", "bricks",
                                                                                      "propane_tank"})),),
          "wood ash or perlite to insulate it", "teach me to build a rocket stove",
          "could I build a rocket stove out of {part}"),
    Build("dryer", "a solar food dryer", (("glass (an old window or a door)", frozenset({"glass_door"})),),
          "food-safe trays, screen for the vents and flat black paint", "teach me to build a solar dryer",
          "how would I build a solar dryer out of {part}"),
    Build("hot_water", "a solar water heater",
          (("a tank or drum", frozenset({"water_heater_tank", "barrel"})), ("glass", frozenset({"glass_door"}))),
          "a relief valve, a mixing valve, flat black paint and insulation", "teach me to build a solar water heater",
          "could I make a solar water heater out of {part}"),
    Build("pedal", "a pedal generator",
          (("a bike", frozenset({"bicycle"})), ("a generator", GENERATORS | {"bike_dynamo"}), ("a battery", BATTERIES)),
          "a diode, a fuse and a stand", "teach me to build a bike generator",
          "could I make a bike generator with {part}", ask_role=1),
    Build("wind", "a windmill",
          (("a generator", GENERATORS), ("blade stock", frozenset({"pvc_pipe"})), ("a battery", BATTERIES)),
          "a pole or tower, a diode, a brake switch, a dump load and a fuse", "teach me to build a windmill",
          "could I build a windmill out of {part}"),
    Build("creek", "a creek generator", (("a generator", GENERATORS), ("a battery", BATTERIES)),
          "pressure-rated pipe, a cup wheel, a dump load and a fuse", "teach me to build a creek generator",
          "could I build a water wheel generator out of {part}"),
    Build("solar", "a small solar battery bank", (("a solar panel", frozenset({"solar_panel"})),
                                                  ("a battery", BATTERIES)),
          "a charge controller and a fuse", "", "what can I use a solar panel for"),
)

ASKS_PILE = re.compile(r"\b(?:junk|salvage|spare parts|parts pile|scrap(?!\s+(?:wood|lumber|boards?|plywood|pallets?|"
                       r"fabric|cloth|yarn|paper|leather|quilt\w*|food|meat)\b))\b", re.I)  # scrap wood is woodworking's


def _texts(context) -> list[tuple[str, str]]:
    """His household inventory as (the item's name, what to read for parts: its name and notes); [] without one."""
    inventory = getattr(context, "inventory", None)
    try:
        items = inventory.all_items() if inventory is not None else []
    except Exception:  # noqa: BLE001 - an unreadable inventory is read as empty
        items = []
    return [(str(i.name), f"{i.name} {getattr(i, 'notes', '') or ''}") for i in items
            if getattr(i, "quantity", 1) != 0]


def on_hand(context, words: str = "") -> list[tuple[sp.Part, str]]:
    """The salvage parts he has, each once with where it was read ("you said", or the inventory item's name): his
    words first, then his inventory."""
    seen: dict[str, tuple[sp.Part, str]] = {}
    for part in sp.find(words or ""):
        seen.setdefault(part.key, (part, "you said"))
    for name, text in _texts(context):
        for part in sp.find(text):
            seen.setdefault(part.key, (part, f"your inventory's {name}"))
    return list(seen.values())


def matches(keys: list[str]) -> list[tuple[Build, list[tuple[str, str]], list[str]]]:
    """Pure logic. Each build he's at most one part short of, as (build, [(role, the part key filling it)], [the
    roles missing]): the ready ones first, those needing more roles before fewer (a pedal generator before a rocket
    stove); a part fills one role only."""
    found = []
    for build in BUILDS:
        free = list(keys)
        filled, missing = [], []
        for label, fits in build.roles:
            part = next((k for k in free if k in fits), None)
            if part is None:
                missing.append(label)
            else:
                free.remove(part)
                filled.append((label, part))
        if filled and len(missing) <= 1:
            found.append((build, filled, missing))
    found.sort(key=lambda m: (len(m[2]), -len(m[0].roles)))
    return found


def _land_note(build: Build, records: dict) -> str:
    """Pure logic. What his land says about this build, or ""."""
    if build.key == "wind" and records.get("average_wind_mph") is not None \
            and records["average_wind_mph"] < LOW_WIND_MPH:
        return (f" Your average wind of {records['average_wind_mph']:g} mph is below about {LOW_WIND_MPH:g}, so a "
                f"windmill would make little there.")
    if build.key == "creek" and not records.get("creek_fall_ft"):
        return " Only if you have a creek: measure its fall and flow first."
    return ""


SHORT = {  # the name he'd say, where the catalogue's explains too much to read back
    "coolant_pump": "truck water pump", "washer_drain_pump": "washing machine pump", "rv_pump": "RV water pump", "washer_pump_12v": "windshield washer pump",
    "pool_pump": "pool pump", "car_alternator": "alternator", "bike_dynamo": "bike dynamo", "glass_door":
    "sliding glass door", "steel_can": "steel cans", "propane_tank": "old propane tank", "small_engine": "small engine", "washer_motor": "washing machine motor",
    "golf_cart_batteries": "golf cart batteries",
}


def short(part: sp.Part) -> str:
    """Pure logic. A part's name as he'd say it, without its article or its explanation (`SHORT` where the
    catalogue's needs it): "a car or truck alternator" is "alternator", "lithium cells from laptop, drill or e-bike
    batteries" is "lithium cells"."""
    if part.key in SHORT:
        return SHORT[part.key]
    name = re.sub(r"^(?:an?|the) ", "", part.name)
    return re.split(r" \(| from ", name)[0]


def _a(name: str) -> str:
    """Pure logic. The name with "a" or "an" before it (none for a plural: "bricks", "steel cans")."""
    if name.endswith("s") and not name.endswith("ss"):
        return name
    return ("an " if name[:1].lower() in "aeiou" else "a ") + name


def _and(items: list) -> str:
    """Pure logic. "a", "a and b", "a, b and c"."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def answers(words: str) -> bool:
    """Pure logic. Whether his words are for this: two parts or more named, or his junk, scrap or salvage."""
    return len(sp.find(words or "")) >= 2 or bool(ASKS_PILE.search(words or ""))


def say(context, words: str = "", records: Optional[dict] = None) -> str:
    """The whole answer: what he has (and where it was read), the builds it's ready for and one part short of, with
    what each also needs, its walkthrough and its question; dangerous parts said first. Without parts, how to tell
    her what he has."""
    if records is None:
        from core.improvise import land_records

        records = land_records(context)
    have = on_hand(context, words)
    if not have:
        return ("I don't see any salvage parts yet. Tell me what you've got (\"I have an old bike, a treadmill motor "
                "and a car battery, what can I build?\"), or add them to your inventory and ask again.")
    names = {p.key: short(p) for p, _ in have}
    read = [f"{p.name} ({where})" if where != "you said" else p.name for p, where in have]
    lines = [f"What you have: {_and(read)}."]
    danger = [p for p, _ in have if p.extras.get("danger_first")]
    if danger:
        lines.append("Careful first: " + " ".join(f"{p.name}: {p.dangers[0].rstrip('.')}." for p in danger if p.dangers))
    found = matches([p.key for p, _ in have])
    ready = [m for m in found if not m[2]]
    close = [m for m in found if m[2]]
    for build, filled, _ in ready:
        parts = _and([names[k] for _, k in filled])
        teach = f" Say \"{build.teach}\" for the step-by-step build." if build.teach else ""
        ask = build.ask.format(part=_a(names[filled[min(build.ask_role, len(filled) - 1)][1]]))
        lines.append(f"Ready: {build.name}, from your {parts}; you'd also want {build.also}.{teach} Ask \"{ask}\" "
                     f"for the numbers.{_land_note(build, records)}")
    for build, filled, missing in close:
        parts = _and([names[k] for _, k in filled])
        lines.append(f"One part short: {build.name}: you have your {parts}, and need {missing[0]}."
                     f"{_land_note(build, records)}")
    used = [k for _, filled, _ in ready for _, k in filled]
    shared = sorted({names[k] for k in used if used.count(k) > 1})
    if shared:
        lines.append(f"Some of these share your {_and(shared)}: each can go in one build at a time.")
    if not found:
        lines.append("None of the builds I know fits these yet. Ask me about any one of them "
                     "(\"what can I do with " + have[0][0].name + "?\").")
    return "\n".join(lines)
