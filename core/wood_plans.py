"""
core.wood_plans
=================

Furniture and woodworking plans with lettered parts and an exploded drawing (Zac, 2026-11-29, from the Woodsense app:
"I would like to see something like this added to MIA": hundreds of practical plans by room, each part lettered A, B,
C in an exploded drawing, step by step). Each plan is data, not code: its parts are boxes placed in the piece, each a
formula of the piece's width, depth and height (inches), with the stock it's cut from and the way it pulls out in the
exploded view. From that one description, at any size he asks:

- **the parts** (`worked`): lettered A, B, C in the order they go together, each with its count and its sizes
  (thickness, width, length), and the cut list;
- **what to buy**: 3/4 and 1/4 in plywood by the sheet (core/build_calcs.sheets_for), boards by the stock length
  (core/build_calcs.buy_boards), and glue, screws and finish;
- **the steps**, each naming its parts by letter and size ("Glue and screw the bottom (C) between the sides (A)");
- **the drawing** (`exploded`): every part as a box in an isometric view, pulled apart along its own direction and
  labelled with its letter, worked out here as polygons the page only draws.

The plans join the Library's plans shelf (core/plan_library.BUILT_IN, kind "woodworking", grouped by `room`), so
"Keep This Size", "Start A Project" and the shopping list work for them as for every built-in plan. A new plan is a
new entry in `PLANS`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Optional

STOCK = {  # material: (what it's called, thickness in inches, a board's actual width or None for a sheet)
    "ply": ("3/4 in plywood", 0.75, None),
    "ply14": ("1/4 in plywood", 0.25, None),
    "1x2": ("1x2", 0.75, 1.5), "1x3": ("1x3", 0.75, 2.5), "1x4": ("1x4", 0.75, 3.5), "1x6": ("1x6", 0.75, 5.5),
    "1x8": ("1x8", 0.75, 7.25), "1x10": ("1x10", 0.75, 9.25), "1x12": ("1x12", 0.75, 11.25),
    "2x2": ("2x2", 1.5, 1.5), "2x4": ("2x4", 1.5, 3.5),
    "cedar1x6": ("cedar 1x6", 0.75, 5.5), "cedar2x2": ("cedar 2x2", 1.5, 1.5),
}
T = 0.75  # 3/4 in stock


@dataclass(frozen=True)
class Part:
    """One kind of part: its name, its stock (`STOCK` key), its boxes in the assembled piece (a function of W, D, H
    giving [(x, y, z, dx, dy, dz)], x across, y from the back (0) to the front (D), z up), the way it pulls out in the
    drawing (each box away from the piece's middle along that axis: a left side left, a right side right), and the
    axis its grain runs along ("x", "y" or "z"; "" the longest), so a leg panel's grain runs up, never across where it
    would split (the Fable review)."""
    name: str
    stock: str
    boxes: Callable
    out: tuple = (0, 0, 0)
    grain: str = ""


@dataclass(frozen=True)
class WoodPlan:
    """A plan: its id, title, room, what it is, its default size (W, D, H in inches) and the least and most of each,
    its parts in the order they go together, its steps ({A}, {B}... the parts' letters; {A_at} the heights a part's
    pieces sit at), tools, extra items, the size each axis comes in whole steps of (`snap`, 0 any: a planter's height
    in whole 1x6 courses), and whether it lives outdoors (exterior screws, no interior finish)."""
    id: str
    title: str
    room: str
    summary: str
    size: tuple
    least: tuple
    most: tuple
    parts: tuple
    steps: tuple
    tools: tuple = ("circular or table saw", "drill/driver", "clamps", "square", "sander")
    extras: tuple = ()
    snap: tuple = (0, 0, 0)
    outdoor: bool = False


def _sides(W, D, H, z0=0.0):
    """Two side panels, full depth, from z0 to the top."""
    return [(0, 0, z0, T, D, H - z0), (W - T, 0, z0, T, D, H - z0)]


def _between(W, D, z, inset=0.0):
    """A shelf between two sides at height z (full depth less an inset at the back)."""
    return [(T, inset, z, W - 2 * T, D - inset, T)]


PLANS: tuple = (
    WoodPlan("nightstand", "Nightstand", "Bedroom", "A plywood box with a top, a shelf, a bottom and a toe kick.",
             (18, 16, 24), (12, 12, 18), (30, 24, 32), (
                 Part("side", "ply", lambda W, D, H: [(x, 0.25, 0, T, D - 0.25, H - T) for x in (0, W - T)],
                      (-1, 0, 0), "z"),
                 Part("bottom", "ply", lambda W, D, H: _between(W, D, 3, 0.25), (0, 0, -1)),
                 Part("shelf", "ply", lambda W, D, H: _between(W, D, round(H * 0.5), 0.25), (0, 1, 0)),
                 Part("top", "ply", lambda W, D, H: [(0, 0, H - T, W, D, T)], (0, 0, 1)),
                 Part("back", "ply14", lambda W, D, H: [(0, 0, 0, W, 0.25, H - T)], (0, -1, 0), "z"),
                 Part("toe kick", "1x4", lambda W, D, H: [(T, D - 1.5, 0, W - 2 * T, T, 3)], (0, 1, 0)),
             ), ("Cut the sides {A}, bottom {B}, shelf {C}, top {D}, back {E} and toe kick {F}; sand them to 150 grit.",
                 "Mark the bottom {B} {B_at} and the shelf {C} {C_at} on both sides {A} together, so they match.",
                 "Glue and screw (or pocket-screw) the bottom {B} and shelf {C} between the sides {A}, checking square.",
                 "Glue and screw the toe kick {F} under the bottom's front, set back 1 1/2 in.",
                 "Square the box by its diagonals, then glue and nail the back {E} over the back edges of the sides "
                 "{A}, bottom {B} and shelf {C}.",
                 "Fasten the top {D} with figure-8 clips or pocket screws from inside the sides {A}.",
                 "Fill the screw holes, sand, and finish (two coats)."), extras=(("wood glue", 1, "bottle"),)),
    WoodPlan("entry-bench", "Entry bench with a shoe shelf", "Living room",
             "Two solid leg panels, a two-board top and a lower shelf for shoes; screws hidden from the top.",
             (42, 13.25, 18), (24, 11, 16), (48, 20, 22), (  # longer than 48 in, one stretcher is too little
                 Part("leg panel", "1x12", lambda W, D, H: [(2, 1, 0, T, D - 2, H - T), (W - 2 - T, 1, 0, T, D - 2,
                                                                                            H - T)], (-1, 0, 0), "z"),
                 Part("shoe shelf", "1x12", lambda W, D, H: [(2 + T, 1, 3, W - 4 - 2 * T, D - 2, T)], (0, 0, -1)),
                 Part("stretcher", "1x4", lambda W, D, H: [(2 + T, D / 2 - T / 2, H - T - 3.5, W - 4 - 2 * T, T, 3.5)],
                      (0, 1, 0)),
                 Part("top board", "1x8", lambda W, D, H: [(0, i * D / 2, H - T, W, D / 2, T) for i in range(2)],
                      (0, 0, 1)),
             ), ("Cut the leg panels {A}, the shoe shelf {B}, the stretcher {C} and the top boards {D}.",
                 "Glue and screw the shoe shelf {B} between the leg panels {A}, 3 in up.",
                 "Fit the stretcher {C} under the top, between the legs, to keep them from racking.",
                 "Lay the top boards {D} face down, set the frame on them centered with 2 in of overhang at each "
                 "end, and fasten it with pocket screws from inside the leg panels and up through the stretcher (no "
                 "screws in the top).",
                 "Break the edges, sand, and finish with a hard-wearing finish."), extras=(("wood glue", 1, "bottle"),)),
    WoodPlan("shoe-rack", "Shoe rack", "Closet", "Two sides and three slatted shelves, open at the back.",
             (30, 11.25, 18), (16, 10, 16), (48, 16, 36), (
                 Part("side", "1x12", lambda W, D, H: _sides(W, D, H), (-1, 0, 0), "z"),
                 Part("slat", "1x4", lambda W, D, H: [(T, y, z, W - 2 * T, 3.5, T) for z in (2, H / 2, H - T)
                                                      for y in (0.5, D - 4)], (0, 0, 1)),
             ), ("Cut the sides {A} and the slats {B}.", "Mark the three shelf heights, {B_at}, on both sides {A} "
                 "together.",
                 "Glue and screw two slats {B} at each height between the sides {A}, front and back.",
                 "Check it square by its diagonals; sand and finish."), extras=(("wood glue", 1, "bottle"),)),
    WoodPlan("over-toilet-shelf", "Over-the-toilet shelf", "Bathroom",
             "Two sides and three shelves, screwed to the wall studs over the toilet.",
             (24, 7.25, 30), (18, 6, 18), (32, 10, 40), (
                 Part("side", "1x8", lambda W, D, H: _sides(W, D, H), (-1, 0, 0), "z"),
                 Part("shelf", "1x8", lambda W, D, H: [(T, 0, z, W - 2 * T, D, T) for z in (0, (H - T) / 2, H - T)],
                      (0, 1, 0)),
                 Part("hanging rail", "1x3", lambda W, D, H: [(T, 0, H - T - 2.5, W - 2 * T, T, 2.5)], (0, -1, 0)),
             ), ("Cut the sides {A}, shelves {B} and the hanging rail {C}.",
                 "Glue and screw the shelves {B} between the sides {A}, {B_at}.",
                 "Glue the hanging rail {C} under the top shelf at the back; screw through the sides {A} into its "
                 "ends and down through the top shelf into it.",
                 "Finish it with a moisture-resistant finish (bathrooms are damp).",
                 "Screw through the rail {C} into two wall studs, the bottom shelf at least 24 in above the toilet's "
                 "tank lid; where the rail can't reach two studs, use toggle anchors rated for the loaded weight."), extras=(("wood glue", 1, "bottle"), ("2 1/2 in screws for the studs", 4, ""))),
    WoodPlan("coffee-table", "Coffee table with a lower shelf", "Living room",
             "Four 2x2 legs, 1x4 aprons, a board top and a plywood shelf below.",
             (44, 22, 18), (30, 16, 14), (48, 30, 20), (  # past 48 in the top boards want a middle apron
                 Part("leg", "2x2", lambda W, D, H: [(x, y, 0, 1.5, 1.5, H - T) for x in (1, W - 2.5)
                                                     for y in (1, D - 2.5)], (-1, 0, 0), "z"),
                 Part("long apron", "1x4", lambda W, D, H: [(2.5, y, H - T - 3.5, W - 5, T, 3.5) for y in (1.4, D - 2.15)],
                      (0, 1, 0)),
                 Part("short apron", "1x4", lambda W, D, H: [(x, 2.5, H - T - 3.5, T, D - 5, 3.5) for x in (1.4, W - 2.15)],
                      (1, 0, 0)),
                 Part("shelf cleat", "1x2", lambda W, D, H: [(2.5, y, 2.5, W - 5, T, 1.5) for y in (1, D - 1 - T)],
                      (0, 1, 0)),
                 Part("lower shelf", "ply", lambda W, D, H: [(2.5, 1, 4, W - 5, D - 2, T)], (0, 0, -1)),
                 Part("top board", "1x6", lambda W, D, H: [(0, i * D / math.ceil(D / 5.5), H - T, W,
                                                            D / math.ceil(D / 5.5), T) for i in range(math.ceil(D / 5.5))],
                      (0, 0, 1)),
             ), ("Cut the legs {A}, long aprons {B}, short aprons {C}, shelf cleats {D}, the lower shelf {E} and the "
                 "top boards {F}.",
                 "Pocket-screw a long apron {B} between two legs {A}, flush with the legs' tops; make two such ends.",
                 "Join the two with the short aprons {C}, checking square.",
                 "Pocket-screw the shelf cleats {D} between the long sides' legs {A}, their tops 4 in up; lay the "
                 "lower shelf {E} on them, between the legs, and screw down into the cleats.",
                 "Lay the top boards {F} and fasten them from below with figure-8 clips to the aprons, so they can "
                 "move with the seasons.",
                 "Sand and finish."), tools=("miter saw", "drill/driver", "pocket-hole jig", "clamps", "square",
                                             "sander"), extras=(("wood glue", 1, "bottle"),)),
    WoodPlan("planter-box", "Cedar planter box", "Outdoor", "A cedar box of whole 1x6 courses, a slatted floor on "
             "cleats, drained; it lasts outside.", (24, 12, 11), (12, 8, 5.5), (72, 24, 22), (
                 Part("long side", "cedar1x6", lambda W, D, H: [(0, y, z, W, T, 5.5) for y in (0, D - T)
                                                                for z in _rows(H)], (0, 1, 0), "x"),
                 Part("end", "cedar1x6", lambda W, D, H: [(x, T, z, T, D - 2 * T, 5.5) for x in (0, W - T)
                                                          for z in _rows(H)], (1, 0, 0), "y"),
                 Part("corner post", "cedar2x2", lambda W, D, H: [(x, y, 2.25, 1.5, 1.5, H - 2.25)
                                                                  for x in (T, W - T - 1.5) for y in (T, D - T - 1.5)],
                      (0, 0, 1), "z"),
                 Part("floor cleat", "cedar2x2", lambda W, D, H: [(T, y, 0, W - 2 * T, 1.5, 1.5)
                                                                  for y in (T, D - T - 1.5)], (0, 1, 0), "x"),
                 Part("floor slat", "cedar1x6", lambda W, D, H: [(T + i * (_slat(W) + 0.25), T, 1.5, _slat(W),
                                                                  D - 2 * T, T) for i in range(_slats(W))],
                      (0, 0, -1), "y"),
             ), ("Cut the long sides {A}, ends {B}, corner posts {C}, floor cleats {D} and floor slats {E}, all "
                 "cedar (never pressure-treated wood against soil you'll grow food in).",
                 "Screw the ends {B} to two corner posts {C} each, the posts 2 1/4 in up from the bottom edge, with "
                 "exterior screws.",
                 "Screw the long sides {A} to the posts {C}, making the box.",
                 "Screw a floor cleat {D} inside each long side {A}, flush with its bottom edge.",
                 "Lay the floor slats {E} across the cleats {D}, 1/4 in apart to drain, and screw them down.",
                 "Leave it bare (cedar weathers grey) or seal the outside only; line it with landscape fabric."),
             extras=(("exterior screws (1 5/8 in)", 1, "box"),), snap=(0, 0, 5.5), outdoor=True),
    WoodPlan("toy-box", "Toy box with a safe lid", "Kids", "A plywood box with a lid on a lid-support hinge that holds it "
             "open, so it can't fall on small fingers or heads.", (30, 16, 18), (20, 12, 12), (40, 20, 24), (
                 Part("front and back", "ply", lambda W, D, H: [(0, y, 0, W, T, H - T) for y in (0, D - T)], (0, 1, 0)),
                 Part("end", "ply", lambda W, D, H: [(x, T, 0, T, D - 2 * T, H - T) for x in (0, W - T)], (1, 0, 0)),
                 Part("bottom", "ply", lambda W, D, H: [(T, T, 1, W - 2 * T, D - 2 * T, T)], (0, 0, -1)),
                 Part("lid", "ply", lambda W, D, H: [(0, 0, H - T, W, D, T)], (0, 0, 1)),
             ), ("Cut the front and back {A}, ends {B}, bottom {C} and lid {D}; round every edge and corner.",
                 "Glue and screw the ends {B} between the front and back {A}.",
                 "Glue and screw the bottom {C} inside, 1 in up, on cleats or screwed through the sides.",
                 "Drill two 1 in air holes in each end {B}, where a wall can't cover them (a child can climb in).",
                 "Hang the lid {D} with a piano hinge and a lid-support hinge rated for its weight, so it stays open "
                 "where it stops and never slams.",
                 "Sand smooth and finish with a finish that's safe for toys once cured."),
             extras=(("piano hinge", 1, ""), ("lid-support (soft-close) hinge", 1, ""), ("wood glue", 1, "bottle"))),
    WoodPlan("closet-tower", "Closet shelf tower", "Closet", "A plywood tower with five fixed shelves, screwed to the "
             "wall so it can't tip.", (24, 14, 72), (12, 10, 36), (36, 24, 96), (
                 Part("side", "ply", lambda W, D, H: _sides(W, D, H), (-1, 0, 0), "z"),
                 Part("shelf", "ply", lambda W, D, H: [(T, 0, z, W - 2 * T, D, T) for z in _shelves(H, 5)], (0, 1, 0)),
                 Part("wall rail", "1x3", lambda W, D, H: [(T, 0, H - T - 2.5, W - 2 * T, T, 2.5)], (0, -1, 0)),
             ), ("Cut the sides {A}, five shelves {B} and the wall rail {C}; band the front edges if you like.",
                 "Mark the shelf heights, {B_at}, on both sides {A} together.",
                 "Glue and screw the shelves {B} between the sides {A}, top and bottom first, checking square.",
                 "Glue the wall rail {C} under the top shelf at the back; screw through the sides {A} into its ends "
                 "and down through the top shelf into it.",
                 "Stand it in place and screw through the rail {C} into a wall stud (toggle anchors rated for the "
                 "load where no stud can be reached): a tall unit must never be able to tip."), extras=(("wood glue", 1, "bottle"), ("2 1/2 in screws for the studs", 2, ""))),
    WoodPlan("step-stool", "Step stool", "Kitchen", "A sturdy two-panel stool with a stretcher; stands about 9 in.",
             (16, 11, 9), (12, 9, 6), (20, 14, 12), (
                 Part("leg panel", "1x12", lambda W, D, H: [(1.5, 0, 0, T, D, H - T), (W - 1.5 - T, 0, 0, T, D, H - T)],
                      (-1, 0, 0), "z"),
                 Part("stretcher", "1x4", lambda W, D, H: [(1.5 + T, D / 2 - T / 2, H - T - 3.5, W - 3 - 2 * T, T, 3.5)],
                      (0, 1, 0)),
                 Part("top", "1x12", lambda W, D, H: [(0, 0, H - T, W, D, T)], (0, 0, 1)),
             ), ("Cut the leg panels {A}, the stretcher {B} and the top {C}; cut an arch in each leg's foot so it "
                 "stands on four points.", "Glue and screw the stretcher {B} between the leg panels {A}, under the top.",
                 "Glue and screw the top {C} down onto the legs and stretcher, 1 1/2 in of overhang at each end.",
                 "Round the top's edges, sand, and finish with something not slippery."),
             extras=(("wood glue", 1, "bottle"),)),
    WoodPlan("spice-rack", "Wall spice rack", "Kitchen", "Two sides, three shallow shelves with front rails to keep jars "
             "on.", (16, 3.5, 20), (10, 3, 12), (30, 6, 36), (
                 Part("side", "1x4", lambda W, D, H: _sides(W, D, H), (-1, 0, 0), "z"),
                 Part("shelf", "1x4", lambda W, D, H: [(T, 0, z, W - 2 * T, D, T) for z in _shelves(H - 2.25, 3)],
                      (0, 0, 1)),  # the top shelf low enough that its rail ends flush with the sides
                 Part("front rail", "1x2", lambda W, D, H: [(T, D - T, z + 1.5, W - 2 * T, T, 1.5)
                                                            for z in _shelves(H - 2.25, 3)], (0, 1, 0)),
                 Part("hanging rail", "1x2", lambda W, D, H: [(T, 0, H - 1.5, W - 2 * T, T, 1.5)], (0, -1, 0)),
             ), ("Cut the sides {A}, shelves {B}, front rails {C} and the hanging rail {D}.",
                 "Glue and nail the shelves {B} between the sides {A}, {B_at}.",
                 "Glue and brad-nail the front rails {C} between the sides {A}, their bottom edge 3/4 in above each "
                 "shelf; the top rail ends flush with the top of the sides.",
                 "Glue and nail the hanging rail {D} between the sides {A} at the top of the back.",
                 "Finish it, then hang it by two screws through the hanging rail {D} into a stud, or anchors rated "
                 "for its loaded weight."),
             extras=(("wood glue", 1, "bottle"),)),
)
BY_ID = {p.id: p for p in PLANS}
ROOMS = ("Living room", "Bedroom", "Bathroom", "Closet", "Kitchen", "Kids", "Outdoor")


def _rows(H: float) -> list:
    """Pure logic. The heights of 1x6 courses stacked to a height (whole courses: the plan snaps its height to them;
    rounded, so 16.5 / 5.5 a hair over 3 is three, never four)."""
    return [i * 5.5 for i in range(max(1, round(H / 5.5)))]


def _slats(W: float) -> int:
    """Pure logic. How many 1x6 floor slats cross a planter W wide inside, 1/4 in apart."""
    return max(1, math.ceil((W - 2 * T + 0.25) / (5.5 + 0.25)))


def _slat(W: float) -> float:
    """Pure logic. Each floor slat's width, ripped equal so they fill the floor with 1/4 in gaps."""
    n = _slats(W)
    return round((W - 2 * T - (n - 1) * 0.25) / n, 3)


def _shelves(H: float, n: int) -> list:
    """Pure logic. n shelf heights from the bottom to the top, evenly spaced."""
    return [round(i * (H - T) / (n - 1), 3) for i in range(n)]


def letter(i: int) -> str:
    """Pure logic. The i-th part's letter: A to Z, then AA."""
    return chr(65 + i) if i < 26 else chr(64 + i // 26) + chr(65 + i % 26)


def size_of(box: tuple, stock: str, grain: str = "") -> tuple:
    """Pure logic. A box's sizes as a woodworker says them: (thickness, width, length), the stock's thickness first;
    the length along the grain's axis when it's given ("z": a leg panel's grain runs up, however wide it is), else the
    longest."""
    thick = STOCK[stock][1]
    dims = list(box[3:6])
    if grain:
        length = dims.pop("xyz".index(grain))
        nearest = min(range(2), key=lambda k: abs(dims[k] - thick))
        dims.pop(nearest)
        return thick, round(dims[0], 3), round(length, 3)
    rest = sorted(dims)
    nearest = min(range(3), key=lambda k: abs(rest[k] - thick))
    rest.pop(nearest)
    return thick, round(rest[0], 3), round(rest[1], 3)


def clamp(plan: WoodPlan, W: float, D: float, H: float) -> tuple:
    """The sizes he asked for, kept within the plan's least and most (a size outside said by `worked`), and in whole
    steps where the plan has them (`snap`: the nearest whole step within its range)."""
    out = []
    for v, lo, hi, step in zip((W, D, H), plan.least, plan.most, plan.snap):
        v = min(max(v, lo), hi)
        if step:
            v = min(max(round(v / step) * step, math.ceil(lo / step) * step), math.floor(hi / step) * step)
        out.append(v)
    return tuple(out)


def _at(zs: list) -> str:
    """Pure logic. The heights pieces sit at, said: "at 3 in", "at the bottom, 14 5/8 in and 29 1/4 in up"."""
    from core import build_calcs

    said = ["the bottom" if z < 0.01 else build_calcs.inches(z).removeprefix("0 ") for z in sorted(set(zs))]
    words = said[0] if len(said) == 1 else ", ".join(said[:-1]) + " and " + said[-1]
    return "at " + words + ("" if said == ["the bottom"] else " up")


def _finite(value) -> Optional[float]:
    """Pure logic. A size given as a number, or None for none, nothing or one that isn't finite ("nan")."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) and value > 0 else None


def worked(plan_id: str, W: Optional[float] = None, D: Optional[float] = None, H: Optional[float] = None) -> dict:
    """A plan at a size: {plan, size, parts: [{letter, name, count, thickness, width, length, stock, glued}], steps
    (naming the parts by letter, the heights they sit at where a step says so), buy: [(name, qty, unit)], cuts, notes,
    boxes}. A size not given, or not a finite number, is the plan's own; one outside its range is kept in it, and
    snapped to whole steps where it has them, each said. A part wider than its board is said as edge-glued from more
    than one, and bought that way. KeyError for no such plan."""
    from core import build_calcs

    plan = BY_ID[plan_id]
    asked = tuple(_finite(v) or d for v, d in zip((W, D, H), plan.size))
    W, D, H = clamp(plan, *asked)
    notes = []
    if (W, D, H) != tuple(asked) and all(lo <= v <= hi for v, lo, hi in zip(asked, plan.least, plan.most)):
        notes.append(f"Sized to {W:g} x {D:g} x {H:g} in: whole 5 1/2 in courses of 1x6, no ripped sliver.")
    elif (W, D, H) != tuple(asked):
        notes.append(f"Sized to {W:g} x {D:g} x {H:g} in: this plan works from {plan.least[0]:g} x {plan.least[1]:g} x "
                     f"{plan.least[2]:g} to {plan.most[0]:g} x {plan.most[1]:g} x {plan.most[2]:g} in.")
    parts, boxes, by_stock = [], [], {}
    for i, part in enumerate(plan.parts):
        placed = part.boxes(W, D, H)
        sizes = [size_of(b, part.stock, part.grain) for b in placed]
        thick, width, length = max(sizes, key=lambda s: s[2])
        board = STOCK[part.stock][2]
        glued = board is not None and width > board + 0.01
        if glued:  # wider than its board: edge-glued from two (or more), each bought
            pieces = math.ceil(width / board)
            notes.append(f"The {part.name} ({letter(i)}) is {width:g} in wide, more than a {STOCK[part.stock][0]}'s "
                         f"{board:g} in: edge-glue {pieces} boards for each, then rip it to width.")
            sizes = [s for s in sizes for _ in range(pieces)]
        parts.append({"letter": letter(i), "name": part.name, "count": len(placed), "thickness": thick,
                      "width": width, "length": length, "stock": STOCK[part.stock][0], "glued": glued})
        boxes += [{"letter": letter(i), "box": b, "out": part.out} for b in placed]
        by_stock.setdefault(part.stock, []).extend(sizes)
    buy = []
    for stock, sizes in by_stock.items():
        name, thick, board = STOCK[stock]
        if board is None:
            sheets = build_calcs.sheets_for([(w, l) for _, w, l in sizes])
            buy.append((f"{name} 4x8", sheets, "sheet" if sheets == 1 else "sheets"))
        else:
            length_ft, count = build_calcs.buy_boards([l for _, _, l in sizes])
            buy.append((f"{name} x {length_ft} ft", count, ""))
    if not plan.outdoor:  # an outdoor piece takes its own exterior screws (its extras) and no interior finish
        buy.append(("wood screws (1 1/4 and 1 5/8 in)", 1, "box"))
    buy += [tuple(e) for e in plan.extras]
    buy.append(("sandpaper (120 grit)", 1, "") if plan.outdoor else ("sandpaper (120 and 150 grit) and a finish", 1, ""))
    names = {p["letter"]: f"({p['letter']})" for p in parts}
    for p in parts:  # {A_at}: the heights a part's pieces sit at
        names[p["letter"] + "_at"] = _at([b["box"][2] for b in boxes if b["letter"] == p["letter"]])
    steps = [s.format(**names) for s in plan.steps]
    cuts = [build_calcs.Cut(f"{p['letter']}: {p['name']}", p["count"], p["length"], p["stock"]) for p in parts]
    return {"plan": plan, "size": (W, D, H), "parts": parts, "steps": steps, "buy": buy, "cuts": cuts,
            "notes": notes, "boxes": boxes}


COS30, SIN30 = math.cos(math.radians(30)), 0.5


def _project(x: float, y: float, z: float) -> tuple:
    """Pure logic. A point in the piece to the drawing: isometric, looking from the front right and above (the
    viewer toward +x, +y, +z: the front is +y), so a box's top, front (+y) and right side (+x) are the faces seen, and
    a larger x + y + z is nearer."""
    return round((x - y) * COS30, 2), round((x + y) * SIN30 - z, 2)


def exploded(result: dict, spread: float = 0.35) -> dict:
    """The exploded drawing: each part's box moved out along its part's axis by `spread` of the piece's size, away
    from the piece's middle (a left side left, a right side right; one in the middle its part's own way), as the
    three faces seen (top, front, side) of polygons in drawing units, nearest drawn last, and each part's letter at
    its center. {polygons: [{points, face, letter}], labels: [{x, y, letter}], box: [minx, miny, maxx, maxy]}."""
    W, D, H = result["size"]
    reach = spread * max(W, D, H)
    middle = (W / 2, D / 2, H / 2)
    shapes = []
    for item in result["boxes"]:
        x, y, z, dx, dy, dz = item["box"]
        move = []
        for k, (o, start, size) in enumerate(zip(item["out"], (x, y, z), (dx, dy, dz))):
            away = start + size / 2 - middle[k]
            move.append(0 if not o else (abs(o) if away > 0.01 else -abs(o) if away < -0.01 else o))
        x, y, z = x + move[0] * reach, y + move[1] * reach, z + move[2] * reach
        corners = {
            "top": [(x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)],
            "front": [(x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)],
            "side": [(x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)],
        }
        depth = (x + dx / 2) + (y + dy / 2) + (z + dz / 2)
        shapes.append((depth, item["letter"], corners, (x + dx / 2, y + dy / 2, z + dz / 2)))
    shapes.sort(key=lambda s: s[0])
    polygons, labels, xs, ys = [], [], [], []
    for _, mark, corners, center in shapes:
        for face, pts in corners.items():
            flat = [list(_project(*p)) for p in pts]
            polygons.append({"points": flat, "face": face, "letter": mark})
            xs += [p[0] for p in flat]
            ys += [p[1] for p in flat]
    seen = set()
    for _, mark, _, center in reversed(shapes):  # one label a part, on its nearest box
        if mark not in seen:
            seen.add(mark)
            cx, cy = _project(*center)
            labels.append({"x": cx, "y": cy, "letter": mark})
    return {"polygons": polygons, "labels": labels,
            "box": [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)] if xs else [0, 0, 1, 1]}


def material_list(plan_id: str, width_in: float = 0, depth_in: float = 0, height_in: float = 0):
    """The plan as the Library's calculators give one (core/build_calcs.MaterialList): what to buy, the lettered cut
    list and the notes, so the plans shelf (keep, start a project, the shopping list) works for it."""
    from core import build_calcs

    got = worked(plan_id, width_in or None, depth_in or None, height_in or None)
    W, D, H = got["size"]
    out = build_calcs.MaterialList(f"{got['plan'].title}, {W:g} x {D:g} x {H:g} in",
                                   {"width_in": W, "depth_in": D, "height_in": H})
    for name, qty, unit in got["buy"]:
        out.add(name, qty, unit)
    out.cuts = got["cuts"]
    out.notes = got["notes"] + ["Sizes are width x depth x height. Check every cut against the piece as you go; "
                                "measure twice, cut once."]
    return out


def shelf_entries() -> list:
    """The plans as the Library's built-in plans (core/plan_library.BUILT_IN): id, title, kind "woodworking", its
    room, summary, its calculator and default size, tools and steps (lettered at the default size)."""
    out = []
    for plan in PLANS:
        W, D, H = plan.size
        out.append({"id": f"wood-{plan.id}", "title": plan.title, "kind": "woodworking", "room": plan.room,
                    "calc": f"wood:{plan.id}", "args": {"width_in": W, "depth_in": D, "height_in": H},
                    "summary": plan.summary, "tools": list(plan.tools), "steps": worked(plan.id)["steps"]})
    return out
