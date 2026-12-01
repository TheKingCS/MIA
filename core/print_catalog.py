"""
core.print_catalog
====================

What MIA can print, homestead first (Zac, 2026-11-30: "I want to be able to see a catalog of parts and things she can
print too. Especially prints that would be useful for the homestead."). Each item is a part made in code at his sizes,
like core/print_parts.py's enclosure and spacer, written as an STL in his prints folder and sliced for his printer when
Bambu Studio is on the PC (core/slicing.py), so it lands in the Printer page's files, ready to print or queue.

**The catalog** (`ITEMS`, grouped by `AREAS`): each `Item` has what it's for, its sizes with their defaults and ranges
(`Size`: millimetres, or a count), the material to print it in (PETG outdoors and for water: it takes sun and
weather better than PLA; PLA indoors), and a maker (`build`) that returns its triangles, outside size and solid volume
(the most plastic it can take; infill makes it less). The shapes are boxes, rings, arcs and slats that touch or
overlap, which slicers merge, so every item prints with no supports flat on the bed.

- Greenhouse: a **hoop house film clip** (a C-clip that snaps over the hoop's pipe, holding the plastic), a **seed
  starting pot** (slatted floor for drainage).
- Garden: a **plant label stake**, a **garden twine winder**, a **seed dibber** (depth steps at 1 and 2 inches).
- Chickens: an **egg rack** (rows of rings an egg sits in).
- Water and irrigation: a **pipe wall clip** (a snap ring on a mounting tab).
- Workshop: a **tool hook** (screw-on, with a lip).
- Electronics: a **sensor enclosure** and a **spacer** (core/print_parts.py's own).

**Making one** (`make`, the action `printcatalog.make`: it writes files into his prints folder, his yes on the page or
by voice): his sizes checked against each one's range (a size out of range is said, never stretched), the bed's size
(256 mm on a P1P) checked, the files named so nothing earlier is overwritten. `page` lists the catalog for the Printer
page; `say` for voice ("what can you print for the homestead?"); `suggest` turns a need he says into the part that
answers it at his size ("the hose keeps falling off the post" is a pipe clip for a 5/8 inch hose).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from core.logger import get_logger
from core.print_parts import PLA_G_PER_CM3, _box, _cylinder, _tube, stl

log = get_logger(__name__)

BED = 256.0  # mm: a P1P's bed, each way
AREAS = (("greenhouse", "Greenhouse"), ("garden", "Garden"), ("chickens", "Chickens"), ("water", "Water and irrigation"),
         ("workshop", "Workshop"), ("electronics", "Electronics"))


@dataclass(frozen=True)
class Size:
    """One size of an item: its key, how it's said, its default, the least and most it can be, and its unit ("mm", or
    "" for a count)."""
    key: str
    label: str
    default: float
    least: float
    most: float
    unit: str = "mm"


@dataclass(frozen=True)
class Item:
    """One thing MIA can print: its id, name, area, what it's for, its sizes, the material and how to print it. Its
    maker is `_MAKERS[id]` (sizes -> {parts: [(name, triangles)], outside: (x, y, z), volume_cm3})."""
    id: str
    name: str
    area: str
    what: str
    sizes: tuple
    material: str
    how: str


class _Shape:
    """Pure logic. Triangles gathered with their solid volume (overlaps counted twice: the most it can be)."""

    def __init__(self) -> None:
        """Nothing yet."""
        self.tris, self.volume = [], 0.0

    def box(self, x0, y0, z0, x1, y1, z1) -> "_Shape":
        """Adds a box."""
        self.tris += _box(x0, y0, z0, x1, y1, z1)
        self.volume += abs((x1 - x0) * (y1 - y0) * (z1 - z0))
        return self

    def ring(self, cx, cy, z0, h, outer, bore) -> "_Shape":
        """Adds a ring (a tube; a solid post with no bore)."""
        self.tris += _tube(cx, cy, z0, h, outer, bore, 48)
        self.volume += math.pi * ((outer / 2) ** 2 - (bore / 2) ** 2) * h
        return self

    def arc(self, cx, cy, z0, h, outer, inner, start, end, segments=40) -> "_Shape":
        """Adds part of a ring, from one angle to another (degrees), with its two ends closed: a C-clip's body."""
        ro, ri, z1 = outer / 2, inner / 2, z0 + h
        angles = [math.radians(start + (end - start) * i / segments) for i in range(segments + 1)]
        pts = [(math.cos(a), math.sin(a)) for a in angles]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            oa, ob = (cx + ro * ax, cy + ro * ay), (cx + ro * bx, cy + ro * by)
            ia, ib = (cx + ri * ax, cy + ri * ay), (cx + ri * bx, cy + ri * by)
            self.tris += [((*oa, z0), (*ob, z0), (*ob, z1)), ((*oa, z0), (*ob, z1), (*oa, z1)),
                          ((*ia, z0), (*ib, z1), (*ib, z0)), ((*ia, z0), (*ia, z1), (*ib, z1)),
                          ((*oa, z1), (*ob, z1), (*ib, z1)), ((*oa, z1), (*ib, z1), (*ia, z1)),
                          ((*oa, z0), (*ib, z0), (*ob, z0)), ((*oa, z0), (*ia, z0), (*ib, z0))]
        for (x, y), flip in ((pts[0], True), (pts[-1], False)):  # the ends
            o, i = (cx + ro * x, cy + ro * y), (cx + ri * x, cy + ri * y)
            quad = [((*o, z0), (*i, z0), (*i, z1)), ((*o, z0), (*i, z1), (*o, z1))]
            self.tris += [(a, c, b) for a, b, c in quad] if flip else quad
        self.volume += math.pi * (ro * ro - ri * ri) * h * abs(end - start) / 360
        return self

    def post(self, cx, cy, z0, h, diameter) -> "_Shape":
        """Adds a round post standing at (cx, cy)."""
        self.tris += [tuple((x + cx, y + cy, z + z0) for x, y, z in tri) for tri in _cylinder(diameter / 2, h, 48)]
        self.volume += math.pi * (diameter / 2) ** 2 * h
        return self


def _done(parts: list, outside: tuple, volume: float) -> dict:
    """Pure logic. A maker's answer."""
    return {"parts": parts, "outside": tuple(round(v, 1) for v in outside), "volume_cm3": round(volume / 1000, 1)}


# ------------------------------------------------------------------ the makers (pure logic)


def _film_clip(s: dict) -> dict:
    """A C-clip over a hoop's pipe: a ring a little smaller than the pipe (it grips), open on one side so it snaps on."""
    inner = s["pipe"] - 0.6  # a little under the pipe: it grips the film against it
    outer = inner + 2 * s["wall"]
    gap = s["opening"]
    shape = _Shape().arc(0, 0, 0, s["width"], outer, inner, 90 + gap / 2, 450 - gap / 2)
    return _done([("clip", shape.tris)], (outer, outer, s["width"]), shape.volume)


def _seed_pot(s: dict) -> dict:
    """A round pot: a thin wall, and a floor of slats with gaps between for drainage."""
    d, h, wall, floor = s["diameter"], s["height"], 1.6, 1.6
    r = d / 2 - wall / 2
    shape = _Shape().ring(0, 0, 0, h, d, d - 2 * wall)
    slat, gap, y = 5.0, 2.0, -r
    while y < r:  # slats across the floor, each as long as the floor is wide there
        top = min(y + slat, r)
        far = max(abs(y), abs(top))  # the slat's end farthest from the middle: where the floor is narrowest
        half = math.sqrt(max(0.0, r * r - far * far)) + wall / 2
        shape.box(-half, y, 0, half, top, floor)
        y = top + gap
    return _done([("pot", shape.tris)], (d, d, h), shape.volume)


def _label(s: dict) -> dict:
    """A flat tag to write on, on a spike that goes in the soil (its last third narrower, to push in easily)."""
    w, tag, spike, t = s["width"], s["tag"], s["spike"], 2.4
    shape = _Shape().box(0, spike, 0, w, spike + tag, t)
    shape.box(w / 2 - 5, spike / 3, 0, w / 2 + 5, spike + 1, t)
    shape.box(w / 2 - 2.5, 0, 0, w / 2 + 2.5, spike / 3 + 1, t)
    return _done([("label", shape.tris)], (w, spike + tag, t), shape.volume)


def _winder(s: dict) -> dict:
    """An H: two end bars across, and one bar between their middles that the twine winds round (the end bars keep it
    from sliding off)."""
    length, wide, t, bar = s["length"], 50.0, 4.0, 12.0
    shape = _Shape().box(0, 0, 0, bar, wide, t).box(length - bar, 0, 0, length, wide, t)
    shape.box(bar - 0.2, wide / 2 - 8, 0, length - bar + 0.2, wide / 2 + 8, t)
    return _done([("winder", shape.tris)], (length, wide, t), shape.volume)


def _dibber(s: dict) -> dict:
    """A round handle with a stepped tip: the steps at 1 and 2 inches from the tip are the depths seeds go in. Made
    handle down, narrowing upward, so it prints with nothing hanging in the air; each step sinks 0.2 mm into the one
    below, so the slicer joins them."""
    length, d = s["length"], s["diameter"]
    handle = max(10.0, length - 50.8)
    shape = _Shape().post(0, 0, 0, handle, d)  # the handle, on the bed
    shape.post(0, 0, handle - 0.2, 25.6, d * 0.75)  # the second inch
    shape.post(0, 0, handle + 25.2, 25.6, d * 0.5)  # the tip: the last inch
    return _done([("dibber", shape.tris)], (d, d, handle + 50.8), shape.volume)


def _egg_rack(s: dict) -> dict:
    """A plate with rows of rings, each an egg's seat, sunk 0.2 mm into the plate so the slicer joins them."""
    cols, rows, pitch, seat = int(s["columns"]), int(s["rows"]), 48.0, 38.0
    w, d, t = cols * pitch, rows * pitch, 2.4
    shape = _Shape().box(0, 0, 0, w, d, t)
    for i in range(cols):
        for j in range(rows):
            shape.ring(pitch / 2 + i * pitch, pitch / 2 + j * pitch, t - 0.2, 10.2, seat + 4.0, seat)  # sunk in
    return _done([("rack", shape.tris)], (w, d, t + 10.0), shape.volume)


def _pipe_clip(s: dict) -> dict:
    """A snap ring the pipe presses into, on a flat tab to screw to a post or wall (the tab overlapping the ring 2 mm,
    so they join)."""
    inner = s["pipe"] + 0.3
    wall, width = 3.0, s["width"]
    outer = inner + 2 * wall
    shape = _Shape().arc(0, 0, 0, width, outer, inner, 90 + 50, 450 - 50)  # open 100 degrees at the top
    tab = outer / 2 + 14
    shape.box(-tab, -outer / 2 - 4, 0, tab, -outer / 2 + 2, width)  # overlaps the ring by 2 mm, so they join
    return _done([("clip", shape.tris)], (2 * tab, outer + 4, width), shape.volume)


def _cross_clamp(s: dict) -> dict:
    """Half of a hoop house cross connector: a sleeve that snaps round the pipe (open 100 degrees at the front) on a
    square back plate as tall as the sleeve, so it prints standing, nothing in the air. Two halves bolted back to back
    through the plate's four corners, one turned a quarter turn, hold a hoop and a purlin crossed at 90 degrees (the
    plate is square, so the holes meet either way)."""
    inner = s["pipe"] + 0.4  # a sliding fit: the bolts do the clamping
    wall = s["wall"]
    outer = inner + 2 * wall
    side = outer + 24  # room for a bolt outside the sleeve at each corner
    shape = _Shape().arc(0, 0, 0, side, outer, inner, 90 + 50, 450 - 50)
    shape.box(-side / 2, -outer / 2 - 5, 0, side / 2, -outer / 2 + 2, side)  # the plate, overlapping the sleeve 2 mm
    return _done([("clamp", shape.tris)], (side, outer + 5, side), shape.volume)


def _hook(s: dict) -> dict:
    """A plate to screw on, an arm out, and a lip at the end so a tool's handle stays on: its profile drawn flat and
    as thick as the hook is wide, so it prints on its side with nothing hanging in the air."""
    w, reach, height, t = s["width"], s["reach"], s["height"], 5.0
    shape = _Shape().box(0, 0, 0, t, height, w)  # the plate against the wall
    shape.box(0, 0, 0, reach, t, w)  # the arm out from its lower edge
    shape.box(reach - t, 0, 0, reach, 18, w)  # the lip turned up at the end
    return _done([("hook", shape.tris)], (reach, height, w), shape.volume)


def _enclosure(s: dict) -> dict:
    """core/print_parts.enclosure: a box and its lid at this inside size."""
    from core.print_parts import enclosure

    got = enclosure(s["length"], s["width"], s["height"])
    return {"parts": [("box", got["box"]), ("lid", got["lid"])], "outside": got["outside"],
            "volume_cm3": got["volume_cm3"]}


def _spacer(s: dict) -> dict:
    """core/print_parts.spacer: a round standoff."""
    from core.print_parts import spacer

    got = spacer(s["height"], s["diameter"])
    return {"parts": [("spacer", got["part"])], "outside": got["outside"], "volume_cm3": got["volume_cm3"]}


PETG, PLA = "PETG (it takes sun, water and cold better)", "PLA"
ITEMS = (
    Item("film-clip", "Hoop house film clip", "greenhouse",
         "Snaps over a hoop's pipe to hold the greenhouse plastic tight; print a dozen for a small hoop house.",
         (Size("pipe", "Pipe's outside diameter (3/4 in EMT 23.4, 1/2 in EMT 17.9, 3/4 in PVC 26.7)", 23.4, 12, 60),
          Size("width", "Clip width", 25, 10, 60), Size("wall", "Wall", 3, 2, 5), Size("opening", "Opening (degrees)",
                                                                                     100, 70, 140, "°")),
         PETG, "Flat on the bed, no supports; 4 walls for strength."),
    Item("seed-pot", "Seed starting pot", "greenhouse",
         "A round pot with a slatted floor that drains; reuse it every spring.",
         (Size("diameter", "Top diameter", 50, 30, 100), Size("height", "Height", 60, 30, 120)),
         PETG, "Upright; 2 walls is plenty."),
    Item("label", "Plant label stake", "garden",
         "A tag to write the variety on, on a spike that pushes into the soil.",
         (Size("width", "Tag width", 25, 15, 60), Size("tag", "Tag height", 40, 20, 80),
          Size("spike", "Spike length", 80, 40, 150)),
         PETG, "Flat on the bed; print a batch at once."),
    Item("winder", "Garden twine winder", "garden", "Keeps twine for staking tomatoes from tangling.",
         (Size("length", "Length", 100, 60, 200),), PLA, "Flat on the bed."),
    Item("dibber", "Seed dibber", "garden",
         "Pokes planting holes; the steps mark 1 and 2 inches deep, the depths most seeds want.",
         (Size("length", "Length", 120, 70, 200), Size("diameter", "Handle diameter", 20, 14, 30)),
         PLA, "Upright, handle down (no supports); a brim helps it stand."),
    Item("egg-rack", "Egg rack", "chickens", "Rows of seats that hold eggs on the counter or in the fridge, oldest first.",
         (Size("columns", "Eggs across", 4, 1, 5, ""), Size("rows", "Rows", 3, 1, 5, "")),
         PLA, "Flat on the bed, no supports."),
    Item("pipe-clip", "Pipe wall clip", "water",
         "Holds a water or irrigation pipe to a post or wall; the pipe snaps in.",
         (Size("pipe", "Pipe's outside diameter (1/2 in PVC 21.3, 3/4 in PVC 26.7, 1/2 in PEX 15.9)", 21.3, 10, 60),
          Size("width", "Clip width", 15, 8, 40)),
         PETG, "As it's made, its profile flat on the bed (no supports); drill the screw holes, or add them in the "
               "slicer."),
    Item("cross-clamp", "Hoop house cross connector (half)", "greenhouse",
         "Joins a ridge purlin to each hoop at 90 degrees: print two halves, turn one a quarter turn, and bolt them back "
         "to back through the four corners (1/4 in or M6 bolts and nylock nuts). For a purlin a different size from "
         "the hoops, print one half at each size.",
         (Size("pipe", "Pipe's outside diameter (3/4 in EMT 23.4, 1 in EMT 29.5, 1/2 in EMT 17.9, 3/4 in PVC 26.7)",
               23.4, 12, 60), Size("wall", "Wall", 4, 3, 6)),
         PETG, "Standing on its plate's edge as it's made (no supports); 5 walls and 40% infill: it takes wind load. "
               "Drill the four corner holes 1/4 in (6.5 mm), 7 mm in from each corner."),
    Item("hook", "Tool hook", "workshop", "Screws to a wall or a post: hangs a rake, hose or tool by its handle.",
         (Size("width", "Width", 20, 12, 50), Size("reach", "Reach", 40, 20, 100), Size("height", "Plate height", 50,
                                                                                         30, 120)),
         PETG, "On its side, as it's made; drill the screw holes."),
    Item("enclosure", "Sensor enclosure", "electronics",
         "A box and lid for a greenhouse sensor, a relay or a board, at its inside size.",
         (Size("length", "Inside length", 80, 20, 220), Size("width", "Inside width", 50, 20, 220),
          Size("height", "Inside height", 30, 10, 150)),
         PETG, "Box and lid each flat on the bed."),
    Item("spacer", "Spacer", "electronics", "A round standoff to lift a board or part.",
         (Size("height", "Height", 10, 2, 100), Size("diameter", "Diameter", 8, 4, 40)),
         PLA, "Upright; drill or set the hole in the slicer."),
)
BY_ID = {item.id: item for item in ITEMS}
_MAKERS = {"film-clip": _film_clip, "seed-pot": _seed_pot, "label": _label, "winder": _winder, "dibber": _dibber,
           "egg-rack": _egg_rack, "pipe-clip": _pipe_clip, "hook": _hook, "enclosure": _enclosure,
           "cross-clamp": _cross_clamp,
           "spacer": _spacer}


def sizes_for(item: Item, given: Optional[dict]) -> dict:
    """Pure logic. An item's sizes: each given one checked against its range (ValueError naming the size and its
    range when it's out), the rest at their defaults."""
    out = {}
    for size in item.sizes:
        raw = (given or {}).get(size.key)
        if raw in (None, ""):
            out[size.key] = size.default
            continue
        try:
            value = float(raw)
        except (TypeError, ValueError):
            raise ValueError(f"The {size.label.split(' (')[0].lower()} is a number.") from None
        if not size.least <= value <= size.most:
            raise ValueError(f"The {size.label.split(' (')[0].lower()} is from {size.least:g} to {size.most:g}"
                             f"{(' ' + size.unit) if size.unit not in ('', '°') else size.unit}.")
        out[size.key] = value
    return out


def build(item_id: str, given: Optional[dict] = None) -> dict:
    """Pure logic. An item made at these sizes (`sizes_for`): {parts, outside, volume_cm3, sizes}. KeyError for an
    item that isn't in the catalog; ValueError for a size out of range or a part bigger than the bed."""
    item = BY_ID[item_id]
    sizes = sizes_for(item, given)
    got = _MAKERS[item_id](sizes)
    if max(got["outside"][0], got["outside"][1]) > BED or got["outside"][2] > BED:
        raise ValueError(f"At those sizes the {item.name.lower()} is bigger than the printer's bed ({BED:g} mm).")
    got["sizes"] = sizes
    return got


@__import__("functools").lru_cache(maxsize=64)
def _default_picture(item_id: str) -> str:
    """Pure logic. An item's picture at its default sizes, made once (the page asks for every item each time)."""
    return preview(item_id)


def preview(item_id: str, given: Optional[dict] = None, size: int = 160) -> str:
    """Pure logic. A small picture of an item at its sizes: its triangles seen from above at an angle, the farthest
    drawn first and each shaded by which way it faces, as an SVG in the theme's own colour (`currentColor` at
    different strengths, never a colour of its own). "" for an item that can't be built."""
    try:
        got = build(item_id, given)
    except (KeyError, ValueError):
        return ""
    yaw, pitch = math.radians(35), math.radians(30)
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    light = (0.3, -0.5, 0.8)
    faces = []
    for _, tris in got["parts"]:
        for tri in tris:
            pts = []
            for x, y, z in tri:  # turn about the vertical, then tilt toward the viewer
                x1, y1 = x * cy - y * sy, x * sy + y * cy
                pts.append((x1, y1 * sp + z * cp, y1 * cp - z * sp))
            (ax, ay, az), (bx, by, bz), (qx, qy, qz) = pts
            nz = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
            if nz >= 0:  # facing away
                continue
            u = [tri[1][i] - tri[0][i] for i in range(3)]
            v = [tri[2][i] - tri[0][i] for i in range(3)]
            n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            length = math.sqrt(sum(c * c for c in n)) or 1.0
            shade = max(0.0, sum(n[i] / length * light[i] for i in range(3)))
            faces.append((-(az + bz + qz) / 3, [(p[0], -p[1]) for p in pts], 0.35 + 0.55 * shade))
    if not faces:
        return ""
    xs = [p[0] for _, ps, _ in faces for p in ps]
    ys = [p[1] for _, ps, _ in faces for p in ps]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
    scale = (size - 12) / span
    ox, oy = 6 - min(xs) * scale + (size - 12 - (max(xs) - min(xs)) * scale) / 2,         6 - min(ys) * scale + (size - 12 - (max(ys) - min(ys)) * scale) / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
           f'role="img" aria-label="{BY_ID[item_id].name}">']
    for _, ps, shade in sorted(faces, key=lambda f: f[0]):
        d = " ".join(f"{ox + x * scale:.1f},{oy + y * scale:.1f}" for x, y in ps)
        out.append(f'<polygon points="{d}" fill="currentColor" fill-opacity="{shade:.2f}" stroke="currentColor" '
                   f'stroke-opacity="{min(1.0, shade + 0.1):.2f}" stroke-width="0.3"/>')
    out.append("</svg>")
    return "".join(out)


def make(context, item_id: str, given: Optional[dict] = None) -> str:
    """Makes a catalog item's STL files in his prints folder at his sizes (never over an earlier one), sliced for his
    printer when Bambu Studio is on the PC; says what was made, its size, its plastic and what to print it in.
    ValueError for an item that isn't in the catalog or a size that can't be."""
    from core.print_parts import _folder, _free, _slug
    from core.slicing import slice_files

    item = BY_ID.get(str(item_id or ""))
    if item is None:
        raise ValueError("That isn't in the print catalog.")
    got = build(item.id, given)
    folder = _folder(context)
    slug = _free(folder, _slug(item.name))
    made = []
    for part, tris in got["parts"]:
        path = folder / (f"{slug}.stl" if len(got["parts"]) == 1 else f"{slug}-{part}.stl")
        path.write_bytes(stl(tris, f"{item.name} {part}"))
        made.append(path)
    x, y, z = got["outside"]
    grams = got["volume_cm3"] * PLA_G_PER_CM3
    sliced = slice_files(made, slug)
    return (f"Made {', '.join(p.name for p in made)}: {x:g} x {y:g} x {z:g} mm, at most about {got['volume_cm3']:g} cm³ "
            f"({grams:.0f} g solid; infill makes it less). Print it in {item.material.split(' (')[0]}: "
            f"{item.how} {sliced}")


def page(context) -> dict:
    """The catalog for the Printer page: each area with its items (id, name, what, material, how, sizes with their
    defaults and ranges, and a picture at its default sizes: `preview`), homestead areas first."""
    return {"areas": [{"id": area, "name": name, "items": [
        {"id": i.id, "name": i.name, "what": i.what, "material": i.material, "how": i.how,
         "sizes": [{"key": s.key, "label": s.label, "default": s.default, "least": s.least, "most": s.most,
                    "unit": s.unit} for s in i.sizes], "picture": _default_picture(i.id)} for i in ITEMS if i.area == area]}
        for area, name in AREAS]}


def named(words: str) -> Optional[Item]:
    """The catalog item his words name (every word of its name, or its id; "film clip", "egg rack"), or None."""
    said = " ".join(str(words or "").lower().replace("-", " ").split())
    best, length = None, 0
    for item in ITEMS:
        for name in (item.name.lower(), item.id.replace("-", " ")):
            core = [w for w in name.split() if w not in ("garden", "house", "hoop")] or name.split()
            if all(w in said for w in core) and len(name) > length:
                best, length = item, len(name)
    return best


# What he might say he needs, and the part that answers it (Jarvis round 20: "the hose keeps falling off the post"
# is a pipe clip at the hose's size). Each a pattern over his words, the most particular first.
NEEDS = (
    (r"\b(?:purlins?|cross ?connectors?|pipe connectors?|connect(?:or|ing)? (?:the )?(?:hoops|pipes))\b|"
     r"\b(?:hoop ?house|greenhouse|high tunnel)\b.*\bconnect\w*\b", "cross-clamp"),
    (r"\b(?:greenhouse|hoop ?house|high tunnel)\b.*\b(?:plastic|film|cover|sheeting)\b|\b(?:plastic|film|cover|"
     r"sheeting)\b.*\b(?:greenhouse|hoop ?house|hoops?)\b", "film-clip"),
    (r"\b(?:hose|pipe|drip ?line|irrigation|water line|pex|pvc)\b", "pipe-clip"),
    (r"\b(?:start(?:ing)? seeds?|seedlings?|seed (?:pots?|starting)|pots? for (?:seeds|starts))\b", "seed-pot"),
    (r"\b(?:labels?|which (?:plant|row|variety)|mark(?:ing)? (?:the )?(?:rows?|plants?))\b", "label"),
    (r"\b(?:twine|string)\b.*\b(?:tangl\w*|wind\w*|mess)\b|\b(?:tangl\w*)\b.*\btwine\b", "winder"),
    (r"\b(?:dibb\w*|holes? for (?:seeds|planting)|planting holes?)\b", "dibber"),
    (r"\beggs?\b", "egg-rack"),
    (r"\b(?:rake|shovel|hoe|tools?|extension cord)\b.*\b(?:hang\w*|wall|floor|hook)\b|\bhang (?:up )?(?:my |the )?"
     r"(?:rake|shovel|hoe|tools?)\b", "hook"),
    (r"\b(?:sensor|relay|esp32|board|arduino)\b.*\b(?:box|case|enclosure|weather|protect\w*)\b", "enclosure"),
)
# A pipe or hose said by its trade size, as its outside diameter in mm.
TRADE_SIZES = (
    (r"\b(?:1/2|half)[- ]?(?:inch|in|\")?\s*pex\b", 15.9), (r"\b(?:3/4|three quarter)[- ]?(?:inch|in|\")?\s*pex\b", 22.2),
    (r"\b(?:1/2|half)[- ]?(?:inch|in|\")?\s*emt\b", 17.9), (r"\b(?:3/4|three quarter)[- ]?(?:inch|in|\")?\s*emt\b", 23.4),
    (r"\b1[- ]?(?:inch|in|\")\s*emt\b", 29.5),
    (r"\b(?:1/2|half)[- ]?(?:inch|in|\")?\s*(?:pvc|pipe)\b", 21.3), (r"\b(?:3/4|three quarter)[- ]?(?:inch|in|\")?\s*(?:pvc|pipe)\b", 26.7),
    (r"\b1[- ]?(?:inch|in|\")\s*(?:pvc|pipe)\b", 33.4),
    (r"\b(?:5/8|five eighths?)[- ]?(?:inch|in|\")?\s*(?:garden )?hose\b", 22.0),
    (r"\b(?:3/4|three quarter)[- ]?(?:inch|in|\")?\s*(?:garden )?hose\b", 26.0),
    (r"\b(?:1/2|half)[- ]?(?:inch|in|\")?\s*(?:drip|poly) ?(?:line|tubing)?\b", 16.0),
    (r"\bgarden hose\b|\bhose\b", 22.0),  # a garden hose with no size: 5/8 inch, the usual one
)


def suggest(words: str) -> Optional[dict]:
    """Pure logic. The part his need calls for (Jarvis round 20): {item, sizes, why}, from what he says is wrong or
    wanted ("the hose keeps falling off the post", "the greenhouse plastic blows loose", "my seedlings get mixed up"),
    with a pipe or hose's trade size read as its outside diameter for any part sized by its pipe (the clips and the
    hoop house cross connector); None when no part answers it."""
    import re

    said = " ".join(str(words or "").lower().replace("’", "'").split())
    for pattern, item_id in NEEDS:
        if re.search(pattern, said):
            item, sizes = BY_ID[item_id], {}
            if any(size.key == "pipe" for size in item.sizes):  # any part sized by its pipe
                diameter = next((mm for p, mm in TRADE_SIZES if re.search(p, said)), None)
                if diameter is not None:
                    sizes["pipe"] = diameter
            why = item.what
            if sizes.get("pipe"):
                why += f" Made for a {sizes['pipe']:g} mm pipe, from the size you said."
            return {"item": item, "sizes": sizes, "why": why}
    return None


def say(context, area: str = "") -> str:
    """The catalog in words: each area (or the one asked about) and its items."""
    lines = []
    for area_id, name in AREAS:
        if area and area_id != area:
            continue
        items = [i.name.lower() for i in ITEMS if i.area == area_id]
        lines.append(f"{name}: {', '.join(items)}")
    return ("I can make and print: " + "; ".join(lines) + ". Say \"make a hoop house film clip for 3/4 inch EMT\", or "
            "choose one on the Printer page's catalog with your sizes.")


# ------------------------------------------------------------------ the action


def _describe(context, params) -> str:
    """The approval sentence for printcatalog.make: the item, its sizes and its outside size."""
    from core.actions import ActionError

    item = BY_ID.get(str((params or {}).get("item") or ""))
    if item is None:
        raise ActionError("That isn't in the print catalog.")
    try:
        got = build(item.id, (params or {}).get("sizes") or {})
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    x, y, z = got["outside"]
    return f"Make a {item.name.lower()} ({x:g} x {y:g} x {z:g} mm) in your prints folder, sliced for your printer"


def _do(context, params) -> str:
    """Does printcatalog.make."""
    from core.actions import ActionError

    try:
        return make(context, str((params or {}).get("item") or ""), (params or {}).get("sizes") or {})
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Puts printcatalog.make on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["printcatalog.make"] = ActionType("printcatalog.make", "Make It",
                                                   {"item": "a catalog item's id", "sizes": "its sizes"},
                                                   _describe, _do)


_register()
