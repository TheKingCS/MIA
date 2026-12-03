"""
core.assistant_plan_actions
=============================

The Library's plans by voice (core/plan_library.py): "do we have plans for
a chicken coop?", "what do I need for a 10 by 12 shed?", "make me a cut
list for a 4 by 8 raised bed", "what do I still need to buy for the
fence?", "where can I get free barn plans?", "start the shed as a
project". The numbers come from core/build_calcs.py; the model only says
them.

- `find_plans`, `show_plan`: search the shelf and read a plan (its
  materials, cuts, tools, steps, or where its file is).
- `material_list`: what a project needs at a size (every calculator in
  core/build_calcs.py: walls, floors, decks, stairs, sheds, a lean-to, a
  coop, beds, frames, bins, shelving, a bookshelf, tables, racks), kept
  as a plan when asked.
- `cut_list`: the person's own parts, said plainly (`parse_parts()`),
  worked out into boards and sheets.
- `plan_shopping_list`: a plan's materials against the workshop's stock.
- `forget_plan`: lets a kept plan go (the plan page's `plan.delete`).
- `farm_fence_reply`: a farm fence's materials (woven wire, barbed or electric on T-posts, core/build_calcs.
  farm_fence) for the run his words give.
- `plan_sources`, `keep_plan`, `start_plan_project`.
- `cost_reply` and `build_wanted_reply`: "how much would a 10 by 12 shed cost?" and "I want to build a 10 by 12
  shed" (a build he plans, with its size: its cost and what to do next; the twenty-first live sweep).

Tools travel in three domains: `plans` for asking, `plan_buying` only on
buying words, and `plan_saving` (keep a plan, start a project) only when
the person says to, so a question never saves anything.

`materials_reply(context, words)`: a materials question naming a structure and its size, answered in code before the
model (core/assistant_turn.py), so a list's quantities are never the model's. `cost_reply(context, words)`: "how much
would it cost to build a 10 by 12 chicken coop?", the same list priced (core/build_cost.say); "how much should I
charge to build it for someone?" is `charge_for`: the materials, his hours at his rate when he says them, and
`MARGIN` on top, never a job's hours guessed. `buy_or_build(context, words)`: "should I buy or build a chicken
coop?", the same priced list at his size or its usual one against what one usually costs bought (`BOUGHT`).
"""

from __future__ import annotations

import re
from typing import Optional

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.logger import get_logger
from core.plan_library import KINDS, OLD_PLAN_NOTE, SOURCES, calculate, shopping_list

log = get_logger(__name__)

DOMAIN = "plans"
BUYING = "plan_buying"  # the shopping list's own domain (see register_plan_actions)
SAVING = "plan_saving"  # keeping a plan and starting a project: only when the person says so

# Words a person uses for a structure -> the calculator that works it out.
STRUCTURES = (  # in order: "deck stairs" is stairs, "bookshelf" isn't shelving, "woodshed" is a lean-to
    (("hoop house", "hoophouse", "high tunnel", "greenhouse", "poly tunnel"), "hoop_house"),
    (("cold room", "walk-in cooler", "walk in cooler", "produce cooler"), "cold_room"),
    (("raised bed", "garden bed", "planter", "raised garden"), "raised_bed"),
    (("cold frame", "coldframe", "hot box"), "cold_frame"),
    (("compost",), "compost_bin"),
    # a run on its own, before the coop ("a run for my coop" is the run's)
    (("chicken run", "hen run", "run for my chickens", "run for the chickens", "chicken pen", "run for my coop",
      "run for the coop", "chicken enclosure"), "chicken_run"),
    (("chicken coop", "coop", "hen house", "henhouse", "chicken house"), "chicken_coop"),
    (("bookshelf", "bookcase", "book shelf"), "bookshelf"),
    (("shelving", "shelves", "shelf", "storage rack"), "shelving"),
    (("picnic table",), "picnic_table"),
    (("workbench", "work bench", "bench"), "workbench"),
    (("firewood rack", "wood rack", "log rack", "firewood"), "firewood_rack"),
    (("lean-to", "lean to", "shelter", "carport", "woodshed", "wood shed", "run-in"), "lean_to"),
    (("stairs", "steps", "stair", "stringer"), "stairs"),
    (("stud wall", "wall", "partition"), "stud_wall"),
    (("deck",), "deck"),
    (("floor", "platform", "subfloor"), "floor"),
    (("fence",), "fence"),
    (("slab", "concrete pad", "pad", "patio"), "slab"),
    (("shed", "shop building", "outbuilding"), "shed"),
    # never a dog house, a birdhouse, an outhouse or a playhouse; a hen house and a greenhouse are theirs above
    (("dog house", "doghouse", "bird house", "birdhouse", "outhouse", "playhouse", "play house", "house wrap",
      "house plant", "houseplant"), ""),
    (("house", "home", "cabin", "cottage", "bungalow", "ranch"), "house"),
)
UPRIGHT = ("shelving", "bookshelf", "firewood_rack")  # a size said for these is width (or length) by height


def structure_for(words: str) -> str:
    """Pure logic. The calculator a structure's name means; "" for one MIA can't work out. "A run for 12 chickens" is
    a chicken run; "a firewood shed" or "a lean-to for firewood" the building named, never a firewood rack."""
    text = (words or "").lower()
    if re.search(r"\brun for (?:\d+|my|the|our)\s+(?:\w+\s+)?(?:hens|chickens|birds|layers|ducks)\b", text):
        return "chicken_run"
    found = [calc for names, calc in STRUCTURES if any(n in text for n in names)]
    if len(found) > 1 and found[0] == "firewood_rack" and "rack" not in text:
        return found[1]  # "a firewood shed", "a lean-to for firewood": the building, never a rack (the review)
    return found[0] if found else ""


def _number(value) -> Optional[float]:
    """Pure logic. A number from a tool argument ("12", 12, "12 ft"); None when there isn't one, or it's 0 (a small
    model fills sizes it wasn't given with 0)."""
    found = re.search(r"\d+(\.\d+)?", str(value if value is not None else ""))
    number = float(found.group()) if found else None
    return number if number else None


def _yes(value) -> bool:
    """Pure logic. A true/false tool argument, which a small model may send as the string "false"."""
    return str(value).strip().lower() in ("true", "1", "yes")


_NOMINAL = r"\b[1-6]\s*(?:x|by|-by-|-)\s*(?:2|3|4|6|8|10|12)"  # a nominal lumber size: 2x4, 2 by 6, 4x4


def size_words(text: str) -> tuple:
    """Pure logic. The numbers in a size as said ("10 by 12", "4x8x2", "8' x 10'"), in order: width, length, then
    height. Lumber's nominal size said as lumber is never a size ("how many 2x4s for an 8 foot wall?" had been a 4 ft
    wall: a sweep, 2026-12-02): plural ("2x4s", "2 by 4s"), or before a lumber word ("2x6 joists", "2x6 floor joists", "4x4 posts");
    "a 2x4 for an 8 foot wall" only when it's a 1x or 2x and another size is still said. A structure's own size
    stays, whatever follows it ("a shed 6x8 on skids", "a raised bed 4x8 for tomatoes", "a 2x8 bed": the review)."""
    # "2x6 floor joists" is lumber too (the review, 2026-12-03: it had been a 2 by 6 floor)
    said = re.sub(_NOMINAL + r"(?:'?s\b|\s+(?=(?:(?:floor|deck|ceiling|roof|wall|stud|rim) )?(?:studs?|boards?|"
                  r"lumber|joists?|rafters?|framing|plates?|blocking|"
                  r"lengths?|posts?|beams?|headers?|sticks?)\b))", " ", text or "", flags=re.I)
    loose = re.sub(r"\b[12]\s*(?:x|by|-by-|-)\s*(?:2|3|4|6|8|10|12)\s+(?=(?:for|to|in|on)\b)", " ", said, flags=re.I)
    if re.search(r"\d", loose):  # another size still said: the 1x or 2x before "for" was its lumber
        said = loose
    return tuple(float(n) for n in re.findall(r"\d+(?:\.\d+)?", said) if float(n))


def _house_words(arguments: dict) -> dict:
    """Pure logic. A house's own words from the tool's arguments or his sentence: stories ("two story"), the
    foundation ("crawlspace"), the roof ("rafters"), the climate zone ("zone 5"); only the ones said."""
    text = " ".join(str(arguments.get(k) or "") for k in ("structure", "size", "stories", "foundation", "roof",
                                                          "climate_zone")).lower()
    out = {}
    story = re.search(r"\b(one|two|three|1|2|3)[- ]stor(?:y|ies)\b", text)
    if story:
        out["stories"] = {"one": 1, "two": 2, "three": 3}.get(story.group(1), None) or int(story.group(1))
    if re.search(r"\bcrawl ?space\b", text):
        out["foundation"] = "crawlspace"
    if re.search(r"\brafters?\b|\bstick[- ]framed? roof\b", text):
        out["roof"] = "rafters"
    zone = re.search(r"\b(?:climate )?zone (\d)\b", text)
    if zone:
        out["climate_zone"] = int(zone.group(1))
    return out


def sizes_for(calc: str, arguments: dict) -> dict:
    """Pure logic. The calculator's arguments from what the tool was given: a size as said, which wins ("10 by 12":
    width, length, then height; for shelving, a bookshelf or a firewood rack, width by height; one number alone is
    the length), else length, width, height in feet or inches; and thickness, gates, a count (hens, shelves, bays),
    depth and the rise of stairs; a house's own words too (stories, a crawlspace, rafters, the climate zone:
    `_house_words`). Only the ones given. For a coop or a run, "for 12 hens" is the count, never a size."""
    length, width = _number(arguments.get("length_ft")), _number(arguments.get("width_ft"))
    height_ft, height_in = _number(arguments.get("height_ft")), _number(arguments.get("height_in"))
    size_text = str(arguments.get("size") or "")
    birds = re.search(r"\b(\d{1,4})\s+(?:\w+\s+)?(?:hens|chickens|birds|layers|chicks)\b", size_text, re.I) \
        if calc in ("chicken_coop", "chicken_run") else None
    if birds:
        arguments = {**arguments, "count": arguments.get("count") or birds.group(1)}
        size_text = size_text[:birds.start()] + size_text[birds.end():]
    said = size_words(size_text)
    if len(said) == 1:
        length = said[0]
    elif len(said) >= 2 and calc in UPRIGHT:
        width, length, height_ft, height_in = said[0], said[0], said[1], None
    elif len(said) >= 2:
        width, length = said[0], said[1]
        if len(said) >= 3:
            height_ft, height_in = said[2], None
    if height_in is None and height_ft is not None and calc == "raised_bed":
        height_in = height_ft * 12
    if height_ft is None and height_in is not None and calc != "raised_bed":
        height_ft = height_in / 12
    count, depth_in = _number(arguments.get("count")), _number(arguments.get("depth_in"))

    def inches_of(feet):
        """A bookshelf's sizes are in inches: a number up to 12 was said in feet."""
        return None if feet is None else feet if feet > 12 else feet * 12

    table = {
        "shed": {"width_ft": width, "length_ft": length, "wall_height_ft": height_ft},
        "house": {"width_ft": width, "length_ft": length, "wall_height_ft": height_ft, **_house_words(arguments)},
        "deck": {"span_ft": width, "length_ft": length},
        "floor": {"span_ft": width, "length_ft": length},
        "fence": {"length_ft": length, "height_ft": height_ft, "gates": _number(arguments.get("gates"))},
        "slab": {"length_ft": length, "width_ft": width, "thickness_in": _number(arguments.get("thickness_in"))},
        "raised_bed": {"length_ft": length, "width_ft": width, "height_in": height_in},
        "stud_wall": {"length_ft": length, "height_ft": height_ft},
        "workbench": {},
        "chicken_coop": {"width_ft": width, "length_ft": length, "hens": count, "height_ft": height_ft},
        "chicken_run": {"width_ft": width, "length_ft": length, "hens": count, "height_ft": height_ft},
        "shelving": {"width_ft": width or length, "height_ft": height_ft, "depth_in": depth_in, "shelves": count},
        "bookshelf": {"width_in": inches_of(width or length), "height_in": inches_of(height_ft), "depth_in": depth_in,
                      "shelves": count},
        "lean_to": {"depth_ft": width, "length_ft": length, "high_ft": height_ft},
        "compost_bin": {"bays": count, "size_ft": width, "height_ft": height_ft},
        "cold_frame": {"width_ft": width, "length_ft": length},
        "hoop_house": {"width_ft": width, "length_ft": length},
        "cold_room": {"width_ft": width, "length_ft": length, "height_ft": height_ft},
        "picnic_table": {"length_ft": length},
        "firewood_rack": {"length_ft": length or width, "height_ft": height_ft, "depth_in": depth_in},
        "stairs": {"rise_in": _number(arguments.get("rise_in")) or _number(arguments.get("height_in"))
                   or (height_ft * 12 if height_ft else None), "width_in": inches_of(width)},
    }.get(calc, {})
    out = {k: v for k, v in table.items() if v is not None}
    for whole in ("gates", "hens", "shelves", "bays"):
        if whole in out:
            out[whole] = int(out[whole])
    return out


# ------------------------------------------------------------------ a cut list of the person's own parts

_SHEET = re.compile(r"(?:\d/\d+\s*(?:in(?:ch)?\s*)?)?(?:plywood|ply|mdf|osb|hardboard|melamine|particleboard|"
                    r"polycarbonate)", re.I)
_LUMBER = re.compile(r"\b[1-6]x\d{1,2}\b", re.I)
_DIM = r"(\d+(?:\.\d+)?(?:\s+\d+/\d+)?|\d+/\d+)\s*(ft|feet|foot|'|in|inches|inch|\")?"
_DIMS = re.compile(_DIM + r"(?:\s*(?:x|by|×)\s*" + _DIM + r")?", re.I)
_FILLER = {"at", "of", "from", "pieces", "piece", "x", "by", "in", "ft", "cut", "and", "the", "a", "an", "long",
           "wide", "each", "@"}


def _length(number: str, unit: str) -> float:
    """Pure logic. A measurement in inches: "30", "30 1/2", "3/4", in feet when its unit says so."""
    parts = number.split()
    value = 0.0
    for part in parts:
        if "/" in part:
            top, bottom = part.split("/")
            value += float(top) / float(bottom)
        else:
            value += float(part)
    return value * 12 if (unit or "").lower() in ("ft", "feet", "foot", "'") else value


def parse_parts(text: str) -> list[dict]:
    """Pure logic. Parts as a person lists them, one per line or semicolon: "4 legs at 30 in 2x4", "2 sides 11 1/4 x
    72 in 3/4 plywood", "6 slats 3 ft 1x4". Each: how many, its name, its length in inches (and width, for sheet
    goods), and its material (2x4 when none is said). A line without a size is skipped."""
    parts = []
    for line in re.split(r"[\n;]+", text or ""):
        line = line.strip(" -*\t")
        sheet = _SHEET.search(line)
        lumber = _LUMBER.search(line)
        material = (sheet or lumber).group().lower() if (sheet or lumber) else "2x4"
        rest = line.replace((sheet or lumber).group(), " ") if (sheet or lumber) else line
        qty_found = re.match(r"\s*(\d+)\b(?!\s*/)", rest)
        qty = int(qty_found.group(1)) if qty_found else 1
        rest = rest[qty_found.end():] if qty_found else rest
        dims = _DIMS.search(rest)
        if not dims:
            continue
        unit = dims.group(2) or dims.group(4) or ""
        first = _length(dims.group(1), dims.group(2) or unit)
        second = _length(dims.group(3), dims.group(4) or unit) if dims.group(3) else None
        name = " ".join(w for w in re.findall(r"[a-zA-Z]+", rest[:dims.start()] + " " + rest[dims.end():])
                        if w.lower() not in _FILLER)
        part = {"name": name or "part", "qty": qty, "material": material}
        if sheet and second:
            part["width_in"], part["length_in"] = min(first, second), max(first, second)
        else:
            part["length_in"] = max(first, second or 0)
        parts.append(part)
    return parts


def _library(context):
    """The household's plans."""
    return getattr(context, "plans", None)


def _where(plan: dict) -> str:
    """Pure logic. Where a plan comes from, in a few words."""
    if plan["id"].startswith("builtin:"):
        return "built in, any size"
    if plan["id"].startswith("file:"):
        return "your file"
    return "kept by the household"


def _action_find_plans(context, arguments: dict) -> str:
    """Tool find_plans: plans on the shelf matching the words, each with what it is and where it's from; with none,
    what MIA can work out and where free plans are."""
    library = _library(context)
    if library is None:
        return "The plans shelf isn't on this device."
    query = str(arguments.get("query") or "")
    found = library.find(query)
    if not found:
        calc = structure_for(query)
        lines = [f"No plans for \"{query}\" on the shelf yet."]
        if calc:
            lines.append("I can work out the materials for one at your size: tell me the size.")
        lines.append("Free plans to fetch: " + "; ".join(f"{s['name']} ({s['url']})" for s in SOURCES[:4]) + ".")
        return " ".join(lines)
    return "Plans: " + "; ".join(f"{p['title']}: {p.get('summary', '')} ({_where(p)})" for p in found) + "."


def _action_show_plan(context, arguments: dict) -> str:
    """Tool show_plan: one plan's materials, cuts, tools, steps (or all of them), or where its file is."""
    library = _library(context)
    plan = library.best(str(arguments.get("name") or "")) if library is not None else None
    if plan is None:
        return "I couldn't find that plan. Ask me to find plans, or tell me what you want to build and its size."
    if plan["id"].startswith("file:"):
        return f"{plan['title']} is a file: {plan['path']}. Open it from the Library."
    part = str(arguments.get("part") or "all").lower()
    sizes = sizes_for(plan.get("calc", ""), arguments)
    worked = library.worked_out(plan, **sizes) if sizes else None
    materials = worked.as_dict() if worked is not None else plan.get("materials") or {}
    lines = [f"{plan['title']} ({_where(plan)})" + (f": {plan['summary']}" if plan.get("summary") else "")]
    if part in ("all", "materials", "cuts", "cut list"):
        lines.append(_materials_text(materials, cuts=part != "materials"))
    if part in ("all", "tools") and plan.get("tools"):
        lines.append("Tools: " + ", ".join(plan["tools"]) + ".")
    if part in ("all", "steps") and plan.get("steps"):
        lines.append("Steps:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(plan["steps"], 1)))
    if plan.get("source", {}).get("url"):
        lines.append(f"From {plan['source']['name']} ({plan['source']['url']}). {OLD_PLAN_NOTE}")
    return "\n".join(lines)


def _materials_text(materials: dict, cuts: bool = True) -> str:
    """Pure logic. A material list as lines: what to buy, the cuts when asked, and its notes."""
    if not materials.get("items"):
        return "No material list with this one."
    lines = [(materials.get("title") or "Materials") + ":"]
    lines += [f"- {_qty(i['qty'])} {i['unit'] + ' ' if i.get('unit') else ''}{i['name']}"
              + (f" ({i['note']})" if i.get("note") else "") for i in materials["items"]]
    if cuts and materials.get("cuts"):
        from core.build_calcs import inches

        lines.append("Cuts:")
        lines += [f"- {c['qty']} x {c['part']} at {inches(c['length_in'])}" for c in materials["cuts"]]
    lines += [f"Note: {n}" for n in materials.get("notes", [])]
    return "\n".join(lines)


def _qty(value) -> str:
    """Pure logic. A quantity without a needless .0."""
    value = float(value)
    return str(int(value)) if value.is_integer() else f"{value:g}"


def _action_material_list(context, arguments: dict) -> str:
    """Tool material_list: what a structure needs at a size, worked out in code; kept as a plan when asked. A list of
    the person's own parts goes to cut_list instead. One she can't work out yet goes in the Fix-It Log, where it
    becomes a capability gap. A house's shell is one of them (build_calcs.house)."""
    if str(arguments.get("parts") or "").strip():  # a list of their own parts is a cut list, whatever it's called
        return _action_cut_list(context, {**arguments, "title": arguments.get("title") or arguments.get("structure")})
    structure = str(arguments.get("structure") or "")
    calc = structure_for(structure)
    if not calc:
        book = getattr(context, "failures", None)  # a structure she can't work out yet becomes a capability gap
        if book is not None and structure.strip():
            book.record("no_tool", prompt=f"material list for {structure.strip()}", tool="material_list")
        return ("I can work out materials for a house's shell, a stud wall, floor, deck, deck stairs, raised bed, cold frame, compost bin, chicken coop, fence, concrete slab, gable shed, lean-to, garage shelving, bookshelf, workbench, picnic table or firewood rack, or a cut list of your own parts. Which, and what size?")
    sizes = sizes_for(calc, arguments)
    try:
        result = calculate(calc, **sizes)
    except TypeError:
        return "What size? Give me the length and width (and height where it matters) in feet."
    said = result.to_text()
    if _yes(arguments.get("keep")):
        library = _library(context)
        if library is not None:
            kind = {"raised_bed": "garden", "fence": "fencing", "slab": "concrete", "workbench": "woodworking"}.get(
                calc, "structure")
            library.keep(result.title[:1].upper() + result.title[1:], kind, "Worked out by MIA for your size.",
                         result.as_dict(), calc=calc, args=sizes)
            said += "\nKept on the plans shelf."
    return said


# A materials question with its structure and size in the words, answered in code (live check, 2026-11-25: "how many
# fence posts for 200 feet?" went to find_plans, and once the model said "2 posts" for 100 feet)
_MATERIALS_ASK = re.compile(r"\bhow many (?:fence posts|posts|t-? ?posts|rails|pickets|bags of concrete|studs|2x4s|2x6s|"
                            r"joists|rafters|sheets(?: of plywood)?|boards)\b|\bwhat do (?:i|we) need to build\b|"
                            r"\bhow much (?:lumber|wood|concrete) (?:for|to build|do i need)\b|"
                            # a run's wire (a sweep, 2026-12-01: it went to the model)
                            r"\bhow much (?:wire|fencing|hardware cloth|chicken wire|netting|welded wire|mesh) "
                            r"(?:for|to build|to fence|do i need)\b|"
                            # a farm fence's wire (a sweep, 2026-12-02: it went to the model)
                            r"\bhow (?:much|many rolls of) (?:barbed|electric|woven|field|high[- ]tensile|poly) ?(?:fence )?"
                            r"(?:wire|fencing|fence|tape)\b|"
                            r"\bmaterials?(?: list)? for (?:a|an|the|my|\d)", re.I)


# Not a materials question for the calculators (the sixth review): something done or paid ("I built 200 feet of
# fence, how many posts did that take", "what did the fence guy charge"), a count of parts given as if it were a size
# ("for 26 fence posts"), or a perimeter ("around the 100 by 200 garden")
_NOT_MATERIALS = re.compile(r"\b(?:did|built|charged?|paid|bought|used|took|cost me|forum|reply|replied)\b|"
                            r"\b(?:drywall|sheetrock|gypsum|wallboard)\b|"  # a room's drywall is core/house_sums's
                            r"\b\d+\s+(?:fence\s+)?posts\b|\baround\b|\bperimeter\b", re.I)
_OTHER_FENCE = re.compile(r"\b(?:barbed|barb|electric|hot wire|woven wire|field fence|rail|split rail|horse|goat|"
                          r"cattle|chain[- ]link|t-? ?posts?|wire)\b", re.I)


_COST_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:would|will|does|did|should) (?:it|a|an) .{0,40}?cost(?: me)?"
                       r"(?: to build)?|what (?:would|will|does) (?:it|a|an) .{0,40}?cost(?: me)?(?: to build)?|how much "
                       r"to build|what(?:'s| is) the cost (?:of|to build))\b", re.I)


# a cost that isn't building it new: repairing, painting, heating, feeding, tearing down, running power to, a kit
# (the review, 2026-12-01: "how much would it cost to repair a 10x12 deck" got a new deck's materials)
_NOT_BUILDING = re.compile(r"\b(?:(?:repair|fix|paint|stain|heat|cool|feed|tear|demolish|remove|wire|insure|clean|"
                           r"maintain|rent)(?:s|es|ing)?|run (?:power|electricity|water|a line)|running (?:power|"
                           r"electricity|water)|kits?)\b", re.I)
# firewood itself, never a place to keep it (a sweep, 2026-12-02: "charge for firewood delivery" was asked "a 10 by 12
# firewood's" size; the review: only when no structure is named, so a woodshed "for 4 cords" or a shed "delivered"
# keeps its quote)
_FIREWOOD_STORE = re.compile(r"\b(?:racks?|sheds?|lean-?tos?|bins?|carts?|box(?:es)?|holders?|shelters?|storage|"
                             r"store|stack(?:er)?s?|cribs?)\b", re.I)


def cost_reply(context, words: str) -> Optional[str]:
    """"How much would it cost to build a 10 by 12 chicken coop?" in code (a live check, 2026-12-01: it took 90 s and
    the model said there was nothing to price): the calculator's list at his size priced by core/build_cost.say (his
    own prices, his price book, then typical prices said as estimates). A house is build_cost.say_house's; no size, the
    size asked for in his own structure's words ("a 10 by 12 shed", a coop's or run's hens too); what to charge to build it
    for someone (`charge_for`, "should I charge": the word "charge" alone let past the past-job words); None when the words aren't a build's cost (repairing, painting, heating, feeding, tearing down,
    running power to one, a kit: `_NOT_BUILDING`), for firewood itself with no rack, shed or lean-to named
    (`_FIREWOOD_STORE`: "charge for firewood delivery"), or name nothing she works out. A fence by the
    running foot is core/build_cost.fence_per_foot's (a sweep, 2026-12-02)."""
    said = str(words or "")
    charging = bool(_CHARGE_ASK.search(said))  # building it for someone else: materials, his hours, a margin
    # a new fence's price, never painting or mending one, his own past one, a charger or where it runs (the review)
    if not charging and re.search(r"\bfenc(?:e|es|ing)\b", said, re.I) and re.search(
            r"\b(?:per|by the) (?:linear |running )?(?:foot|ft)\b|\bcosts? a (?:linear |running )?foot\b", said,
            re.I) and re.search(r"\b(?:cost|costs|price|prices)\b", said, re.I) and not _NOT_BUILDING.search(said) \
            and not re.search(r"\b(?:did|was|were|paid|my|our|chargers?|energi[sz]ers?|paint\w*|repair\w*)\b", said,
                              re.I):
        from core.build_cost import fence_per_foot

        return fence_per_foot(context)  # a fence by the foot (a sweep, 2026-12-02: "a 10 by 12 fence" was asked)
    calc = structure_for(said) if (_COST_ASK.search(said) or charging) and not _NOT_BUILDING.search(said) else ""
    if calc == "firewood_rack" and not _FIREWOOD_STORE.search(said):
        return None  # firewood itself (sold, delivered, split), never a rack to build
    # charging: only the word "charge" passes; a post count, "around" or a perimeter still don't (the review)
    if not calc or calc == "house" or _NOT_MATERIALS.search(re.sub(r"\bcharge\b", "", said, flags=re.I) if charging
                                                           else said):
        return None
    if not size_words(said):
        name = next((n for names, c in STRUCTURES if c == calc for n in names if n in said.lower()), "")
        name = name or next(names[0] for names, c in STRUCTURES if c == calc)  # his own word: "a shed", never a coop
        if calc in ("chicken_coop", "chicken_run"):
            return (f"Tell me its size or how many hens it's for and I'll price it, like \"a 6 by 8 {name}\" or \"a "
                    f"{name} for 8 hens\".")
        return f"Tell me its size and I'll price it, like \"a 10 by 12 {name}\"."
    from core import build_cost

    try:
        result = calculate(calc, **sizes_for(calc, {"structure": said, "size": said}))
    except TypeError:
        return "What size? Give me the length and width (and height where it matters) in feet."
    if charging:
        return charge_for(context, said, result)
    return build_cost.say(context, result) + " Ask for its materials and I'll give you the whole list and the cuts."


# "how much should I charge to build a coop for someone?" (a selling sweep, 2026-12-01: it went to the model)
_CHARGE_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:should|do|would|can|could) (?:i|we) charge (?:(?:someone|a "
                         r"customer|a neighbou?r|them|him|her) )?(?:to build|for building|for)|what (?:should|do|would) "
                         r"(?:i|we) (?:charge|quote|bid) (?:(?:someone|a customer|a neighbou?r|them) )?(?:to build|for "
                         r"building|for))\b", re.I)
MARGIN = 0.15  # tools, travel, the trips to the store, and a profit, on top of materials and time


def charge_for(context, words: str, result) -> str:
    """What to charge to build it for someone: the materials at his size (core/build_cost, with its contingency),
    his hours at his rate when he says the hours ("40 hours", or "3 days at 8 hours a day": 24) at his
    `workshop.labor_rate_per_hour`, and `MARGIN` on the whole; asks for the hours or the rate when one's missing,
    never guessing a job's hours."""
    from core import build_cost
    from core.region import money

    materials = build_cost.total_with_contingency(context, result)
    said = str(words or "")
    # "3 days at 8 hours a day" is 24 hours, never 8 (the review); a day count alone isn't hours: asked
    per_day = re.search(r"\b(\d{1,2})\s*days?\b[^?]{0,20}?\b(\d{1,2}(?:\.\d)?)\s*(?:hours?|hrs?)\s*(?:a|per|each)\s*day\b",
                        said, re.I)
    hours = None if per_day else re.search(r"\b(\d{1,3}(?:\.\d)?)\s*(?:hours?|hrs?)\b", said, re.I)
    total_hours = (float(per_day.group(1)) * float(per_day.group(2)) if per_day else
                   float(hours.group(1)) if hours else None)
    rate = 0.0
    try:
        from core.print_shop import _number, _setting

        rate = _number(_setting(context, "workshop.labor_rate_per_hour")) or 0.0
    except Exception:  # noqa: BLE001 - asked for instead
        log.exception("Charging: his rate couldn't be read")
    head = (f"For a {result.title}: materials about {money(materials, ',.0f')} at today's prices (with a 10% "
            "contingency).")
    if not rate:
        return (head + f" Then your time: set your rate (\"my rate is {money(35)} an hour\") and tell me the hours "
                "you expect, and I'll put the price together.")
    if not total_hours:
        return (head + f" Then your time at your {money(rate)} an hour: how many hours do you expect? Ask again with "
                "them (\"...a 6 by 8 coop, about 20 hours\") and I'll put the price together.")
    time_cost = total_hours * rate
    total = (materials + time_cost) * (1 + MARGIN)
    return (head + f" Your time: {total_hours:g} hours at {money(rate)} is {money(time_cost, ',.0f')}. With "
            f"{MARGIN:.0%} on the whole for tools, travel, the store runs and profit: charge about "
            f"{money(total, ',.0f')}. Ask for the materials money up front, and put the price and what's included in "
            "writing.")


# "should I buy or build a chicken coop?" (a whole-turn sweep, 2026-12-03: the deals finder had said nothing met his
# projects' needs): each structure's usual size when he names none, and what one usually costs bought (typical
# late-2026 US prices, said as typical: a kit or a prefab, delivered, unassembled where that's the norm)
BOUGHT = {
    "chicken_coop": ("a chicken coop for 6 hens", 300, 2000, "a prefab coop for about 6 hens; the cheap ones are thin "
                     "wood that rots in a few years and that a raccoon can open, so a well-built one runs the higher "
                     "end"),
    "shed": ("an 8 by 10 shed", 1500, 4500, "an 8 by 10 wood shed kit, or more delivered prebuilt"),
    "raised_bed": ("a 4 by 8 raised bed", 60, 200, "a 4 by 8 raised bed kit, galvanized or cedar"),
    "hoop_house": ("a 10 by 20 greenhouse", 600, 2500, "a 10 by 20 hoop house kit with its plastic"),
    "cold_frame": ("a 3 by 6 cold frame", 80, 250, "a cold frame kit"),
    "compost_bin": ("a 3-bay compost bin", 70, 250, "a plastic or wire compost bin of about the same volume"),
    "chicken_run": ("a 10 by 20 chicken run", 300, 1200, "a covered walk-in run kit of about the same size"),
}


def buy_or_build(context, words: str) -> Optional[str]:
    """For "should I buy or build a chicken coop?": the structure his words name (`structure_for`) at its usual size
    (`BOUGHT`), its materials priced as cost_reply prices them (core/build_cost, his prices first, with the
    contingency) against what one that size usually costs bought, and the time it takes him; his own size said is
    priced too, ahead of it, never weighed against another size's price (the review); None for a structure with no
    usual bought price (the model's)."""
    from core import build_cost
    from core.region import money

    said = str(words or "")
    calc = structure_for(said)
    if calc not in BOUGHT:
        return None
    usual, low, high, what = BOUGHT[calc]

    def built_at(size_said: str):
        """The structure's materials priced at the size these words give, or None."""
        try:
            return build_cost.total_with_contingency(context, calculate(calc, **sizes_for(
                calc, {"structure": size_said, "size": size_said})))
        except TypeError:
            return None

    built = built_at(usual)  # the bought price is for the usual size, so the verdict is too (the review)
    if built is None:
        return None
    yours = built_at(said) if size_words(said) else None
    verdict = ("Building it saves money" if built < low else "Buying is likely cheaper" if built > high else
               "Built costs about what a bought one does, so build it when you'd rather have it your size and sturdier")
    animals = calc in ("chicken_coop", "chicken_run")
    head = (f"Yours as you said it: about {money(yours, ',.0f')} in materials to build. Bought ones are priced at the "
            "usual size, so weighed at that: " if yours is not None and round(yours) != round(built) else "")
    return (head + f"Built ({usual}): about {money(built, ',.0f')} in materials at today's prices (with a 10% "
            f"contingency), plus a weekend or two of your time. Bought: usually {money(low, ',.0f')} to "
            f"{money(high, ',.0f')} for {what}. {verdict}" + ("; building also lets you make it predator-proof (hardware cloth, not chicken "
                                     "wire, and latches a raccoon can't open)" if animals else "")
            + ". Ask for its materials and I'll give you the list and the cuts.")


# "I want to build a 10 by 12 shed": a build he's planning, said with its size (the twenty-first live sweep: the
# project picture had answered with a month of no money, and "what will it cost?" with the money sheet again)
_BUILD_WANT = re.compile(r"^\s*(?:hey mia,? )?(?:(?:i|we)(?: (?:want|need|plan|am going|are going|would like|hope)|'d like|"
                         r"'m going|'re going|'m planning|'m thinking about|'re planning) to build|i'?m (?:planning|"
                         r"thinking) (?:on|about|of) building|(?:i|we) (?:will|'ll) build) (?:a|an|my|our|the) (?P<what>[^?]{3,60}?)"
                         r"(?: (?:this|next) (?:spring|summer|fall|year|month|week)| soon)?\s*[.!]?\s*$", re.I)


_SIZED_THING = re.compile(r"\d+(?:\.\d+)?\s*(?:'|ft|foot|feet)?\s*(?:x|by)\s*\d+(?:\.\d+)?\s*(?:'|ft|foot|feet)?"
                          r"(?:\s*(?:x|by)\s*\d+(?:\.\d+)?\s*(?:'|ft|foot|feet)?)?\s+[a-z][a-z -]{1,30}", re.I)


def build_wanted_reply(context, words: str) -> Optional[str]:
    """For "I want to build a 10 by 12 shed": its cost at his size (`cost_reply`), with how to get its materials or
    make it a project; None when his words don't plan a build she works out with its size (no size: the model's or
    the project picture's)."""
    found = _BUILD_WANT.match(str(words or ""))
    if not found:
        return None
    # the build alone: a clause after it ("for under 1500", "on a slab", "in 3 weeks", "and a fence", "but...") is
    # never read as a size or another structure (the review: "for under 1500" had been a 1500 ft tall shed)
    what = re.split(r"\s+(?:for|with|on|in|and|but|next to|like|to|under|over|so|because|that|which|before|after|"
                    r"near|behind|beside|using|out of|from)\b", found.group("what"), maxsplit=1)[0].strip(" ,")
    if not _SIZED_THING.fullmatch(what) or not structure_for(what) or _NOT_BUILDING.search(what):
        return None
    said = cost_reply(context, f"how much would it cost to build a {what}")
    if not said or said.startswith(("Tell me its size", "What size")) or "No price for" in said:
        return None  # a list mostly unpriced (a hoop house's bows and plastic) is no figure to plan on
    return said[: -len(" Ask for its materials and I'll give you the whole list and the cuts.")] \
        if said.endswith(" Ask for its materials and I'll give you the whole list and the cuts.") else said


def build_wanted_tail() -> str:
    """What to say after a planned build's cost: only what's answered in code after it ("make it a project", and its
    materials asked with its size)."""
    return (" Say \"make it a project\" to plan the steps with its materials on the list, or ask for its materials "
            "(\"materials for a 10 by 12 shed\") for the whole list and the cuts.")


_MILE_FEET = {"a quarter": 1320, "a half": 2640, "half a": 2640, "three quarters": 3960, "a": 5280, "one": 5280,
              "two": 10560, "three": 15840, "four": 21120, "five": 26400}
_MILES = re.compile(r"\b(a quarter|a half|half a|three quarters|\d+/\d+|\d+(?:\.\d+)?|a|one|two|three|four|five)"
                    r"(?: of a)?\s+miles?\b", re.I)
# a farm fence asked by its wire, or its posts with its kind named ("how many t-posts for 300 feet of barbed wire")
_FARM_ASK = re.compile(r"\bhow (?:much|many rolls of) (?:barbed|electric|woven|field|high[- ]tensile|poly) ?(?:fence )?"
                       r"(?:wire|fencing|fence|tape)\b|\bhow many (?:t-? ?posts|fence posts|posts)\b[^?]*\b(?:barbed|"
                       r"electric|hot ?wire|woven|field fence|high[- ]tensile|poly ?(?:wire|tape))\b", re.I)
# a farm fence's wire on hand, bought, priced or a charger's, never a list to build (the review)
_NOT_FARM = re.compile(r"\b(?:have|left|bought|buy|cost|costs|price|prices|charger|energi[sz]er|handle|stock|on hand|"
                       r"store|supply)\b", re.I)


def _run_feet(said: str) -> float:
    """Pure logic. The run his words give, in feet: the longest of the lengths said ("a 4 ft woven fence 300 feet" is
    300, never its height), a mile's fraction counted ("a 1/4 mile", "a quarter of a mile"), never a spacing ("12 ft
    apart"); 0 for none."""
    found = [float(m.group(1).replace(",", "")) for m in re.finditer(
        r"\b(\d[\d,]*(?:\.\d+)?)\s*-?\s*(?:feet|foot|ft)\b(?!\s*apart)", said, re.I)
        if not re.match(r"\s*(?:on cent(?:er|re)|o\.?c\.?)\b", said[m.end():], re.I)
        and not re.search(r"\bevery\s*$", said[:m.start()], re.I)]
    for m in _MILES.finditer(said):
        raw = m.group(1).lower()
        if "/" in raw:
            top, bottom = raw.split("/")
            miles = float(top) / float(bottom) if float(bottom) else 0.0
            found.append(miles * 5280)
        else:
            found.append(_MILE_FEET.get(raw) or float(raw) * 5280)
    return max(found, default=0.0)
_SMALL = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def farm_fence_reply(words: str) -> Optional[str]:
    """Pure logic. A farm fence's materials (core/build_calcs.farm_fence) for the run his words give ("300 feet", "a
    quarter mile", "2 miles"), its kind (barbed; electric, hot wire, polywire or high-tensile; else woven wire, a
    goat's or sheep's too), its strands, corners and gates; its post spacing and the length asked for when none is
    said; None for a rail, board or chain-link fence (not hers to list)."""
    from core.build_calcs import farm_fence

    said = str(words or "")
    if re.search(r"\b(?:rail|split rail|board|chain[- ]link|privacy|picket)\b", said, re.I):
        return None
    kind = ("barbed" if re.search(r"\bbarb", said, re.I) else "electric" if re.search(
        r"\b(?:electric|hot ?wire|poly ?(?:wire|tape|rope)|high[- ]tensile)\b", said, re.I) else "woven")
    length = _run_feet(said)
    if not length:
        return ("Woven wire goes on T-posts every 10 ft, barbed every 12, electric every 20 or so on level ground, with "
                "a wood H-brace at each end, corner and gate. How long is the run? Tell me, like \"a 300 foot barbed "
                "wire fence\" or \"a quarter mile of electric\", and I'll list it all.")
    if not 10 <= length <= 50_000:
        return None

    def count(noun):
        """How many of `noun` his words say, 0 when none."""
        found = re.search(rf"\b(\d+|a|an|one|two|three|four|five|six)\s+{noun}s?\b", said, re.I)
        return 0 if not found else (int(found.group(1)) if found.group(1).isdigit() else _SMALL[found.group(1).lower()])

    strands = (count("strand") or count("wire")) if kind != "woven" else 0
    apart = re.search(r"\b(\d{1,3})\s*-?\s*(?:feet|foot|ft) apart\b|\bevery (\d{1,3})\s*-?\s*(?:feet|foot|ft)\b", said, re.I)
    spacing = float(apart.group(1) or apart.group(2)) if apart else 0
    return farm_fence(length, kind, strands=min(strands, 10), corners=count("corner"), gates=count("gate"),
                      spacing_ft=spacing).to_text()


def materials_reply(context, words: str) -> Optional[str]:
    """Pure logic but for the plans shelf. A materials question naming a structure MIA can work out and its size
    ("how many fence posts for 200 feet?", "what do I need to build a 10 by 12 shed?") answered by material_list in
    code, never saved (her own offer's words, "materials for a 10 by 12 shed", too, but never said as a statement:
    "materials for the shed are in the garage"); with no size, the size asked for (and a fence's post spacing: the model had said "2-3 posts
    per 8-foot section"); None when the words aren't a question, name no structure she knows, say something done or
    paid, give a count of posts or a perimeter, or ask posts of anything but a fence. A farm fence (barbed, electric,
    woven wire, T-posts: `_OTHER_FENCE`) and a farm fence's wire are `farm_fence_reply`'s (a sweep, 2026-12-02). Wire is asked only of a run, a coop or a fence, never
    electrical ("wire for the coop light", a shed's: None); "hardware cloth for a 10 by 20 run" is a chicken run; a
    run's or a coop's wire with no size asks its size or its hens."""
    said = str(words or "")
    calc = structure_for(said) if _MATERIALS_ASK.search(said) or re.search(r"\bhow many posts\b", said, re.I) else ""
    wire = re.search(r"\bhow much (?:wire|fencing|hardware cloth|chicken wire|netting|welded wire|mesh)\b", said, re.I)
    if wire is None and _FARM_ASK.search(said):
        # a farm fence's wire or posts (a sweep, 2026-12-02), asked as a question to build, never what he has, bought,
        # paid or a charger can carry (the review)
        if _NOT_MATERIALS.search(said) or _NOT_FARM.search(said) or not re.match(r"\s*(?:hey mia,? )?how\b", said,
                                                                                    re.I):
            return None
        return farm_fence_reply(said)
    if wire and not calc and re.search(r"\brun\b", said, re.I) and re.search(r"\b(?:hardware cloth|chicken wire|welded "
                                                                             r"wire|netting|mesh)\b", said, re.I):
        calc = "chicken_run"  # "hardware cloth for a 10 by 20 run" (the review)
    if wire and (calc not in ("chicken_run", "chicken_coop", "fence") or re.search(
            r"\b(?:lights?|lamps?|electric\w*|outlets?|heaters?|wiring|power|circuit|volts?|amps?)\b", said, re.I)):
        return None  # a shed's or a light's wire is electrical, never a lumber list (the review)
    # a question, or her own offer's words said back ("materials for a 10 by 12 shed": the conversation check,
    # 2026-11-26, where the phrase she'd suggested got nothing in code)
    if not calc or _NOT_MATERIALS.search(said) or not re.match(
            r"\s*(?:how|what|can you|could you|(?:give me |show me |work out |make )?(?:the |a )?materials?(?: list)? for)\b",
            said, re.I):
        return None
    if not re.match(r"\s*(?:how|what|can you|could you)\b", said, re.I) and re.search(
            r"\b(?:are|were|was|is|came|arrived|cost|costs|got here|showed up)\b", said, re.I):
        return None  # her offer's words as a statement ("materials for the shed are in the garage": the Fable review)
    if re.search(r"\bposts?\b", said, re.I) and calc != "fence":
        return None  # "how many posts for the deck": the deck's list has no posts (the sixth review)
    if calc == "fence" and _OTHER_FENCE.search(said):
        return farm_fence_reply(said)  # woven, barbed or electric on T-posts; rail and chain link aren't hers
    if not size_words(said):  # no size: what the plan's spacing is, for a fence, and the size asked for
        spacing = ("A wood fence's posts go every 8 ft, with one more at the end (so 26 for 200 ft), for a 6 ft fence "
                   "10 ft posts set 2.5 ft deep in concrete. " if calc == "fence" else "")
        if calc in ("chicken_run", "chicken_coop"):  # a run's or coop's size comes from the hens too
            return ("Tell me its size or how many hens it's for (\"a 10 by 20 run\", \"a run for 8 hens\": 10 square feet "
                    "a hen in the run, 4 in the coop) and I'll work out the whole list.")
        return spacing + "Tell me its size and I'll work out the whole list, like \"a 200 foot fence\" or \"a 10 by 12 shed\"."
    named = said if structure_for(said) == calc else next(names[0] for names, c in STRUCTURES if c == calc)
    return _action_material_list(context, {"structure": named, "size": said})


def _action_shopping_list(context, arguments: dict) -> str:
    """Tool plan_shopping_list: a plan's materials (at a size, when given) against the workshop's stock: what's on
    hand, what to buy, and its cost where prices are known."""
    from core.region import money

    library = _library(context)
    plan = library.best(str(arguments.get("name") or "")) if library is not None else None
    if plan is None:
        return "Which plan? Ask me to find plans first."
    sizes = sizes_for(plan.get("calc", ""), arguments)
    worked = library.worked_out(plan, **sizes) if sizes else None
    materials = worked.as_dict() if worked is not None else plan.get("materials") or {}
    if not materials.get("items"):
        return f"{plan['title']} has no material list to check."
    found = shopping_list(context, materials)
    if not found["to_buy"]:
        return f"You have everything on hand for {plan['title']}."
    lines = [f"To buy for {materials.get('title') or plan['title']}:"]
    for row in found["to_buy"]:
        have = f" (you have {_qty(row['have'])})" if row["have"] else ""
        cost = f", about {money(row['cost'])}" if row.get("cost") else ""
        lines.append(f"- {_qty(row['buy'])} {row['unit'] + ' ' if row['unit'] else ''}{row['item']}{have}{cost}")
    if found["priced"]:
        lines.append(f"Known cost: about {money(found['known_cost'])} for the {found['priced']} items with prices in "
                     "your materials.")
    else:
        lines.append("No prices yet: add materials with their unit costs and I'll total it.")
    return "\n".join(lines)


def _action_cut_list(context, arguments: dict) -> str:
    """Tool cut_list: the person's own parts worked out into boards and sheets to buy (core/build_calcs.custom_cuts);
    kept as a woodworking plan when asked.
    Its own description's example sent back is no parts.
    Only the example exactly: a real list with 30 in legs is his."""
    from core.build_calcs import custom_cuts

    given = re.sub(r"[^a-z0-9/ ]+", " ", str(arguments.get("parts") or "").lower())
    # the description's own example sent back, exactly, as his parts is no parts (live sweep, 2026-11-25: "how do I
    # write a quote for a deck job?" got a cut list of 4 legs and 2 sides); a real list with 30 in legs is his
    example = "4 legs at 30 in 2x4 2 sides 11 1/4 x 72 in 3/4 plywood"
    parts = [] if " ".join(given.split()) == example else parse_parts(str(arguments.get("parts") or ""))
    if not parts:
        return ("List the parts with their sizes, one per line: \"4 legs at 30 in 2x4\", \"2 sides 11 1/4 x 72 in "
                "3/4 plywood\".")
    title = " ".join(str(arguments.get("title") or "your project").split())[:80]
    result = custom_cuts(parts, title)
    said = result.to_text()
    library = _library(context)
    if _yes(arguments.get("keep")) and library is not None:
        library.keep(title[:1].upper() + title[1:], "woodworking", "A cut list of your own parts.", result.as_dict())
        said += "\nKept on the plans shelf."
    return said


_CUT_PLACES: dict = {}  # (plan id, size) -> the next cut's place, and "_last": what he's cutting; this run only, never saved
_PLAN_STOP = {"the", "a", "an", "my", "for", "of", "cuts", "cut", "plan", "plans", "list", "read", "me", "next",
              "start", "over", "to", "build", "make", "this", "that", "one", "first"}


def _plan_named(library, said: str):
    """The plan his words name, by a word of its title (never the first plan on the shelf for "the plan", nor a
    workbench for "potting bench" because its summary says bench); None when none matches."""
    words = {w for w in re.findall(r"[a-z]+", (said or "").lower()) if w not in _PLAN_STOP}
    if not words:
        return None
    plan = library.best(said)
    if plan is None:
        return None
    title = set(re.findall(r"[a-z]+", plan["title"].lower()))
    return plan if words <= title or (words & title and len(words & title) >= max(1, len(words) - 1)) else None


def _action_next_cut(context, arguments: dict) -> str:
    """Tool next_cut: a plan's cut list read one cut at a time, for the shop ("next cut", "read me the cuts for the
    potting bench", "start the cuts over"): the plan his words name by its title, else the one he was cutting; at
    the size he's building ("the 10 by 12 shed", kept with his place), else the plan's own, said in the reply. His
    place in each plan (and size) is kept for this run of MIA only, never saved: going back to a plan carries on,
    naming one he's finished starts it again. Read-only."""
    from core.build_calcs import inches

    library = _library(context)
    if library is None:
        return "The plans shelf isn't on this MIA."
    named = " ".join(str(arguments.get("plan") or "").split())
    if not {w for w in re.findall(r"[a-z]+", named.lower()) if w not in _PLAN_STOP}:
        named = ""  # "the plan", "my cuts": no name at all, so the one he's cutting
    last = _CUT_PLACES.get("_last")
    plan, size = None, {}
    if named:
        plan = _plan_named(library, named)
        if plan is None and last is None:
            return f"I don't have a plan called {named}. Ask me to find plans, or name one on the shelf."
    if plan is None and last is not None:
        plan, size = library.get(last[0]), dict(last[1])
    if plan is None:
        return "Which plan's cuts? Say its name, like \"the cuts for the potting bench\"."
    asked = sizes_for(plan.get("calc", ""), arguments) if plan.get("calc") else {}
    size = asked or (size if last is not None and last[0] == plan["id"] else {})
    worked = library.worked_out(plan, **size) if size else None
    materials = worked.as_dict() if worked is not None else plan.get("materials") or {}
    cuts = list(materials.get("cuts") or [])
    if not cuts:
        return f"{plan['title']} has no cut list."
    key = (plan["id"], tuple(sorted(size.items())))
    place = 0 if _yes(arguments.get("start_over")) or str(arguments.get("start_over") or "").lower().startswith(
        ("start", "from", "over", "y")) else _CUT_PLACES.get(key, 0)
    if place >= len(cuts):
        if named:  # naming a plan he's finished starts it again
            place = 0
        else:
            return f"That's every cut for {plan['title']} ({len(cuts)} in all). Say \"start the cuts over\" to go again."
    cut = cuts[place]
    stock = f" from {cut['stock']}" if cut.get("stock") else ""
    _CUT_PLACES[key], _CUT_PLACES["_last"] = place + 1, (plan["id"], tuple(sorted(size.items())))
    left = len(cuts) - place - 1
    at = f" at {', '.join(f'{k.replace('_ft', '').replace('_', ' ')} {v:g} ft' if k.endswith('_ft') else f'{k} {v}' for k, v in size.items())}" if size else ""
    return (f"Cut {place + 1} of {len(cuts)} for {plan['title']}{at}: {cut['qty']} x {cut['part']} at "
            f"{inches(float(cut['length_in']))}{stock}." + (f" {left} more; say \"next cut\"." if left else
                                                            " That's the last one."))


def _action_sources(context, arguments: dict) -> str:
    """Tool plan_sources: where free plans and references are, to fetch while online."""
    kind = str(arguments.get("kind") or "").lower()
    chosen = [s for s in SOURCES if not kind or s["kind"] == kind] or list(SOURCES)
    return ("Free plans and references: " + "; ".join(f"{s['name']}: {s['what']} ({s['url']})" for s in chosen)
            + f". Save the files into the Library's plans folder and I'll find them. {OLD_PLAN_NOTE}")


def _parse_items(text: str) -> list[dict]:
    """Pure logic. Materials as said ("12 2x4 x 8 ft, 3 sheets plywood"), one per line or comma: a leading number
    is the quantity."""
    items = []
    for part in re.split(r"[\n;,]+", text or ""):
        part = part.strip(" -*\t")
        if not part:
            continue
        found = re.match(r"^(\d+(?:\.\d+)?)\s+(.*)$", part)
        items.append({"name": found.group(2) if found else part, "qty": float(found.group(1)) if found else 1,
                      "unit": "", "note": ""})
    return items


def _action_keep_plan(context, arguments: dict) -> str:
    """Tool keep_plan: keeps a plan the person describes (its kind, what it is, materials, steps, where it's from)."""
    library = _library(context)
    title = str(arguments.get("title") or "").strip()
    if library is None or not title:
        return "What's the plan called?"
    items = _parse_items(str(arguments.get("materials") or ""))
    steps = [s.strip() for s in re.split(r"\n+|(?<=\.)\s+(?=\d+\.)", str(arguments.get("steps") or "")) if s.strip()]
    source = {"name": str(arguments.get("source") or "the household")}
    kind = str(arguments.get("kind") or "other").lower()
    plan = library.keep(title, kind if kind in KINDS else "other", str(arguments.get("summary") or ""),
                        {"title": title, "items": items, "cuts": [], "notes": []} if items else {},
                        steps=steps, source=source)
    return f"Kept \"{plan['title']}\" on the plans shelf" + (f" with {len(items)} materials" if items else "") + "."


def _action_start_project(context, arguments: dict) -> str:
    """Tool start_plan_project: starts a project from a plan, its materials and steps in the description and its
    materials on its needs list."""
    library, projects = _library(context), getattr(context, "projects", None)
    plan = library.best(str(arguments.get("name") or "")) if library is not None else None
    if plan is None or projects is None:
        return "Which plan? Ask me to find plans first."
    sizes = sizes_for(plan.get("calc", ""), arguments)
    worked = library.worked_out(plan, **sizes) if sizes else None
    materials = worked.as_dict() if worked is not None else plan.get("materials") or {}
    title = materials.get("title") or plan["title"]
    description = f"From the plan \"{plan['title']}\" (plan:{plan['id']}).\n" + _materials_text(materials)
    if plan.get("steps"):
        description += "\nSteps:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(plan["steps"], 1))
    project = projects.add_project(name=title[:1].upper() + title[1:], description=description)
    from core.plan_actions import _needs_from

    needs = _needs_from(context, project, materials, plan)
    return f"Started the project \"{project.name}\" with the plan's materials and steps." + (
        f" Its {needs} materials are on its needs list." if needs else "")


def _action_forget_plan(context, arguments: dict) -> str:
    """Tool forget_plan: lets a kept plan go by its name (the `plan.delete` action, so "undo that" brings it back);
    built-in plans and files stay."""
    from core.actions import ACTION_TYPES, ActionError

    library = _library(context)
    words = str(arguments.get("name") or "")
    kept = [p for p in library.find(words, limit=60) if p["id"] in library.plans] if library is not None else []
    if not kept:
        return "I don't have a kept plan by that name. Built-in plans and files stay on the shelf."
    params = {"plan_id": kept[0]["id"]}
    try:
        ACTION_TYPES["plan.delete"].describe(context, params)
        return ACTION_TYPES["plan.delete"].execute(context, params)
    except ActionError as problem:
        return str(problem)


def register_plan_actions(registry: AssistantActionRegistry) -> None:
    """Registers the plans shelf's tools: asking in domain plans (next_cut reads a plan's cuts one at a time, for the
    shop, at the size he's building; never on the first cut of hay), the shopping list in plan_buying, and keeping a plan,
    starting a project or letting a kept plan go in plan_saving (each domain brought only by its own words).
    "Shelf" and "shelves" bring the plans tools too.
    Fence posts, posts and rails bring material_list too."""
    sizes = {"size": {"type": "string", "description": "The size as they said it, e.g. '10 by 12' or '4x8x2' (feet)."},
             "length_ft": {"type": "number", "description": "Length in feet."},
             "width_ft": {"type": "number", "description": "Width in feet (a deck or floor: the joist span)."},
             "height_ft": {"type": "number", "description": "Height in feet (walls, fences, a shed's walls)."},
             "height_in": {"type": "number", "description": "Height in inches (a raised bed)."},
             "thickness_in": {"type": "number", "description": "A slab's thickness in inches."},
             "gates": {"type": "integer", "description": "A fence's gates."},
             "count": {"type": "integer", "description": "Hens in a coop, shelves, or compost bays."},
             "depth_in": {"type": "number", "description": "Depth in inches (shelves, a firewood rack)."},
             "rise_in": {"type": "number", "description": "Stairs: the height to climb, in inches."}}
    name = {"name": {"type": "string", "description": "The plan's name, as found by find_plans."}}
    registry.register_domain_keywords(DOMAIN, (
        "blueprint", "blueprints", "cut list", "material list", "materials list", "lumber", "2x4",
        "2x4s", "studs", "joists", "rafters", "plywood", "woodworking", "shed", "deck", "fence", "raised bed", "slab",
        "workbench", "coop", "barn", "chicken coop", "hen house", "compost bin", "cold frame", "bookshelf",
        "bookcase", "shelving", "shelves", "shelf", "lean-to", "picnic table", "firewood rack", "deck stairs",
        "stair stringers", "build stairs", "potting bench", "planter box", "cut list"))
    tools = (
        ("find_plans", "Find plans in MIA's Library (woodworking plans, structure blueprints, material lists, the "
                       "household's own and files they saved).", {"query": {"type": "string", "description":
                       "What the plan is for, e.g. 'chicken coop', 'shed', 'bookshelf'."}}, ["query"],
         _action_find_plans, ("plans for", "blueprint for", "blueprints for", "do we have plans", "find a plan",
                              "woodworking plans", "building plans", "any plans")),
        ("show_plan", "Show one plan: its materials, cut list, tools or steps, optionally at a different size.",
         {**name, "part": {"type": "string", "description": "all, materials, cuts, tools or steps."}, **sizes},
         ["name"], _action_show_plan, ("show me the plan", "the cut list", "steps for the", "show the plan")),
        ("material_list", "Work out the materials and cuts for a project at a size: a stud wall, floor, deck, deck stairs, raised bed, cold frame, compost bin, chicken coop, fence, concrete slab, gable shed, lean-to, garage shelving, bookshelf, workbench, picnic table or firewood rack. "
                          "keep=true saves it as a plan.",
         {"structure": {"type": "string", "description": "What to build, e.g. 'shed', 'raised bed', 'fence'."},
          **sizes, "keep": {"type": "boolean", "description": "Save it to the plans shelf."}}, ["structure"],
         _action_material_list, ("material list", "materials list", "materials for", "what do i need to build",
                                 "how much lumber", "how many 2x4", "how many studs", "cut list", "how much concrete",
                                 "how many bags of concrete", "how many pickets", "what would it take to build",
                                 "how many fence posts", "fence posts for", "how many posts for", "how many t-posts",
                                 "how many rails for")),
        ("plan_shopping_list", "What's still to buy for a plan already on the shelf, by its name: its materials "
                               "against what the workshop has on hand, with costs. For 'what do I need to build X', "
                               "use material_list instead.", {**name, **sizes}, ["name"], _action_shopping_list,
         ("what do i need to buy for", "shopping list for the", "what do i still need for", "what's left to buy")),
        ("next_cut", "Read a plan's cut list one cut at a time in the shop: the next cut, or start over; the plan "
                     "he names, else the one he's cutting.",
         {"plan": {"type": "string", "description": "the plan's name, if he named one"},
          "start_over": {"type": "string", "description": "yes to start from the first cut"}, **sizes}, [],
         _action_next_cut,
         # never "the first cut of hay" or "the cuts for the hay": only a cut list's own words
         ("next cut", "read me the cuts", "start the cuts over", "what's the next cut", "cut by cut",
          "one cut at a time", "cuts one at a time")),
        ("cut_list", "A cut list for the person's own project: the parts they list (how many, name, size, material: "
                     "'4 legs at 30 in 2x4; 2 sides 11 1/4 x 72 in 3/4 plywood'), worked out into boards and sheets "
                     "to buy.", {"parts": {"type": "string", "description": "The parts, one per line or semicolon."},
                                 "title": {"type": "string", "description": "What the project is."},
                                 "keep": {"type": "boolean", "description": "Save it to the plans shelf."}},
         ["parts"], _action_cut_list, ("cut list for my", "how many boards for", "how many sheets of plywood",
                                       "optimize my cuts", "what lumber for these parts", "my own design")),
        ("plan_sources", "Where to get free plans and building references (extension services, public-domain "
                         "handbooks, offline packs).", {"kind": {"type": "string", "description":
                         "homestead, structure, woodworking or other (optional)."}}, [], _action_sources,
         ("where can i get plans", "free plans", "where to find plans", "free blueprints")),
        ("keep_plan", "Keep a plan the person describes on the plans shelf: its title, kind, summary, materials (one "
                      "per line or comma, a number first), steps and source.",
         {"title": {"type": "string"}, "kind": {"type": "string", "description": ", ".join(KINDS)},
          "summary": {"type": "string"}, "materials": {"type": "string"}, "steps": {"type": "string"},
          "source": {"type": "string", "description": "Where it came from."}}, ["title"], _action_keep_plan,
         ("save this plan", "keep this plan", "add a plan", "save a plan")),
        ("start_plan_project", "Start a project from a plan, with its materials and steps.", {**name, **sizes},
         ["name"], _action_start_project, ("start the project", "make it a project", "start a project from")),
        ("forget_plan", "Let a plan the household kept go from the plans shelf (built-in plans and files stay).",
         name, ["name"], _action_forget_plan, ("delete the plan", "remove the plan", "forget the plan",
                                               "let the plan go")),
    )
    # The shopping list travels apart: only buying words bring it, so "what do I need to build" reaches material_list.
    registry.register_domain_keywords(BUYING, ("shopping list", "still need", "left to buy", "need to buy"))
    # So do the tools that save something: a question about building never starts a project by itself.
    registry.register_domain_keywords(SAVING, ("as a project", "a project from", "start the project", "save this plan", "keep this plan", "add a plan",
                                               "save a plan", "save the plan", "keep the plan", "delete the plan",
                                               "remove the plan", "forget the plan"))
    homes = {"plan_shopping_list": BUYING, "keep_plan": SAVING, "start_plan_project": SAVING, "forget_plan": SAVING}
    for tool_name, description, props, required, handler, phrases in tools:
        registry.register(AssistantAction(
            name=tool_name, domain=homes.get(tool_name, DOMAIN), description=description,
            parameters={"type": "object", "properties": props, "required": required},
            handler=handler, trigger_phrases=phrases))
