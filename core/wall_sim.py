"""
core.wall_sim
===============

The framing sim's house wall (the house plan's step 3, more structures; Zac, 2026-11-28: "help me build houses ...
steps to build to industry standard"). An exterior 2x6 wall, `width` ft tall (8, 9 or 10) and `length` ft long, with a
36 x 48 window, judged step by step in code the way core/frame_sim.py judges a shed: the studs' cut length, the
layout's first mark, the window's rough opening, a header as thick as a 2x6 wall, the sill's height, the cripples
under it, where the top plate's joints may fall, the sheathing's nailing, and how house wrap laps. The machinery
(reading his words, where he is, hint, skip, the screen, the mission) is core/frame_sim.py's; this holds the wall's
steps, its drawing and its mission.

Written from: the International Residential Code 2021, R602 (wood wall framing: R602.3 the top plate's splices at
least 24 in apart, Table R602.3(1) the fastening schedule, 8d nails at 6 in on panel edges and 12 in in the field for
wall sheathing; R602.7 headers), R703 (the water-resistive barrier lapped shingle-style); the window makers' rough
opening rule (a half inch over the window each way; their own sheet rules); and precut stud lengths (92 5/8, 104 5/8
and 116 5/8 in for 8, 9 and 10 ft walls with a single bottom and double top plate). Rules of thumb, said as such.
"""

from __future__ import annotations

import math
import re

from core import frame_sim as fs

WINDOW = (36, 48)  # the window itself, in inches (width, height)
HEADER_LINE_IN = 82.5  # the top of every rough opening, lined up with the doors' (6 ft 8 in doors)
LAYOUT_FIRST_IN = 15.25  # the first stud's edge from the end at 16 in on center, so 48 in falls on a stud's center
PRECUT = {8: 92.625, 9: 104.625, 10: 116.625}


def wall_height_in(wall) -> float:
    """The wall from the subfloor to the top of its double top plate: a precut stud and three plates."""
    return PRECUT.get(int(wall.width), wall.width * 12 - 3) + 4.5


def rough_opening() -> tuple[float, float]:
    """Pure logic. The window's rough opening: a half inch over the window each way."""
    return WINDOW[0] + 0.5, WINDOW[1] + 0.5


def sill_top_in() -> float:
    """The rough sill's top above the subfloor: the header line less the rough opening's height."""
    return HEADER_LINE_IN - rough_opening()[1]


def cripple_in() -> float:
    """A cripple under the sill: up to the sill's top, less one bottom plate and a single rough sill."""
    return sill_top_in() - 3.0


def _lengths(words: str, expect: float) -> list:
    """Every length said, in inches, in order ("36 1/2 by 48 1/2" is two)."""
    out = []
    for part in re.split(r"\b(?:by|x)\b|,|\band\b", fs._tidy(words)):
        if re.search(r"\d", part):
            got = fs.read_length(part, expect)
            if got is not None:
                out.append(got)
    return out


def _judge_studs(words, wall, asked):
    """A stud's cut length: the wall's height less three plates, to 1/16 in."""
    right = wall_height_in(wall) - 4.5
    said = fs.read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 1 / 16 + 1e-9:
        return True, f"Right: {fs.say_inches(right)}, the precut stud for a {wall.width:g} ft wall."
    return False, (f"Not quite: {fs.say_inches(said)}. The height less three 1 1/2 in plates: "
                   f"{fs.say_inches(wall_height_in(wall))} less 4 1/2 in is {fs.say_inches(right)}, sold as a precut.")


def _judge_layout(words, wall, asked):
    """The first layout mark: 15 1/4 in from the end, the stud's edge, so the centers fall on 16, 32, 48."""
    said = fs.read_length(words, LAYOUT_FIRST_IN)
    if said is None:
        return None
    if abs(said - LAYOUT_FIRST_IN) <= 1 / 16 + 1e-9:
        return True, ("Right: 15 1/4 in to the stud's edge (its center at 16), then every 16 in, so a 4 ft sheet's edge "
                      "lands on the middle of the stud at 48 with half a stud to nail to.")
    if abs(said - 16) <= 1 / 16:
        return False, ("16 in is the stud's center, not where the mark goes: mark 15 1/4 in to its edge (16 less half "
                       "a stud's 1 1/2 in), so a sheet's edge at 48 lands on the middle of a stud.")
    return False, ("The first mark goes at 15 1/4 in: half a stud (3/4 in) short of 16, so the stud's center is at 16 and "
                   "every 4 ft a sheet's edge lands on the middle of a stud.")


def _judge_opening(words, wall, asked):
    """The window's rough opening: a half inch over the window each way (36 1/2 x 48 1/2), unless the maker's sheet
    says otherwise."""
    width, height = rough_opening()
    if re.search(r"\bhalf (?:an )?inch (?:bigger|larger|more|over)\b|\b1/2 (?:in(?:ch)? )?(?:bigger|larger|more|over)\b",
                 (words or "").lower()):
        return True, (f"Right: {fs.say_inches(width)} by {fs.say_inches(height)}, a half inch over the window each way "
                      "so it can be shimmed plumb; the window maker's sheet has the last word.")
    said = _lengths(words, 40)
    if len(said) < 2:
        return None
    if abs(said[0] - width) <= 1 / 8 and abs(said[1] - height) <= 1 / 8:
        return True, (f"Right: {fs.say_inches(width)} by {fs.say_inches(height)}, a half inch over the window each way "
                      "so it can be shimmed plumb; the window maker's sheet has the last word.")
    return False, (f"The rough opening is {fs.say_inches(width)} by {fs.say_inches(height)}: a half inch over the window "
                   "each way, room to shim it plumb and square (the maker's sheet has the last word). Exactly the "
                   "window's size won't go in; much bigger leaves gaps to fill.")


def _judge_header(words, wall, asked):
    """The header in a 2x6 wall: two 2x boards and a spacer are only 3 1/2 in, so it's two plies with 2 in of foam
    between (an insulated header) or three plies, at least 2x6 deep for this opening."""
    text = (words or "").lower()
    size = fs._size(text)
    thick = re.search(r"\b(?:three|3|triple|tripled)\b|\bfoam\b|\binsulated\b|\bspacer\b|5 ?1/2|\bbox header\b|\blvl\b",
                      text)
    if size is None and not thick:
        return None
    right = fs.header_for(rough_opening()[0])
    deep = size is None or fs._SIZES.index(size) >= fs._SIZES.index(right)
    if not deep:
        return False, (f"A {size} isn't deep enough over a {fs.say_inches(rough_opening()[0])} opening in a bearing wall: "
                       f"{right} at the least by the rule of thumb.")
    if not thick or re.search(r"\bspacer\b", text) and not re.search(r"\bfoam\b|\b(?:three|3)\b", text):
        return False, ("Two boards and a 1/2 in spacer make 3 1/2 in, a 2x4 wall's thickness; a 2x6 wall is 5 1/2 in. "
                       "Use two plies with 2 in of rigid foam between (an insulated header) or three plies.")
    return True, ("Right: as thick as the wall (5 1/2 in), two plies with 2 in of rigid foam between keeps it warm, or "
                  "three plies; " + (f"{size}s" if size else f"{right}s at the least") + " for this opening.")


def _judge_sill(words, wall, asked):
    """The rough sill's top: the header line less the rough opening's height (82 1/2 less 48 1/2 is 34 in)."""
    right = sill_top_in()
    said = fs.read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 1 / 16 + 1e-9:
        return True, f"Right: {fs.say_inches(right)}, the header line less the opening's height."
    return False, (f"Not quite: {fs.say_inches(said)}. From the header line down the opening's height: "
                   f"{fs.say_inches(HEADER_LINE_IN)} less {fs.say_inches(rough_opening()[1])} is {fs.say_inches(right)}.")


def _judge_cripples(words, wall, asked):
    """The cripples under the sill: up to the sill's top, less the bottom plate and the sill (31 in)."""
    right = cripple_in()
    said = fs.read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 1 / 16 + 1e-9:
        return True, f"Right: {fs.say_inches(right)}, {fs.say_inches(sill_top_in())} less the plate and the sill."
    return False, (f"Not quite: {fs.say_inches(said)}. Take the bottom plate and the rough sill (1 1/2 in each) off the "
                   f"sill's height: {fs.say_inches(sill_top_in())} less 3 in is {fs.say_inches(right)}.")


def _judge_splice(words, wall, asked):
    """Where the double top plate's joints go: at least 24 in from the joints in the plate under it (and lapped at
    corners and walls that meet)."""
    text = fs._tidy(words)
    lengths = []
    for found in re.finditer(r"(\d+(?:\.\d+)?)\s*(feet|foot|ft|')?", text):
        value = float(found.group(1))
        lengths.append(value * 12 if found.group(2) else value)
    if "two feet" in text or "2 feet" in text:
        lengths.append(24)
    if not lengths and not re.search(r"\b(?:over a stud|anywhere|same place|stagger\w*|offset|lap\w*)\b", text):
        return None
    if any(n >= 24 for n in lengths) and not re.search(r"\bless than\b", text):
        return True, ("Right: the top plate's joints sit at least 24 in from the ones below, and the top plate laps over "
                      "the corners and the walls that meet, tying them together.")
    return False, ("At least 24 in from the joints in the plate below (IRC R602.3.2), and lapped over the corners and "
                   "intersecting walls: a joint over a joint is a hinge.")


def _judge_nailing(words, wall, asked):
    """Wall sheathing's nailing: 8d nails 6 in apart on the panel edges and 12 in in the field."""
    numbers = [int(n) for n in re.findall(r"\b(\d{1,2})\b", fs._tidy(words).replace("8d", " "))]
    if len(numbers) < 2:
        return None
    if numbers[:2] == [6, 12]:
        return True, ("Right: 8d nails every 6 in on the edges and 12 in in the field, 3/8 in in from the edge; a "
                      "shear wall's nailing comes from its own schedule.")
    return False, ("6 in on the edges and 12 in in the field (8d nails, IRC Table R602.3(1)): the edges carry the load "
                   "from sheet to stud, so they're nailed closer.")


def _judge_wrap(words, wall, asked):
    """House wrap: each upper course laps over the one below (shingle-style), at least 6 in."""
    text = (words or "").lower()
    found = re.findall(r"\b(over|on top|outside|under|underneath|behind|beneath)\b", text)
    if not found:
        return None
    if found[0] in ("over", "on top", "outside"):
        return True, ("Right: each upper course over the one below, shingle-style, lapped at least 6 in, so water running "
                      "down never meets an edge it can get behind; at a window, the head flashing goes under the wrap "
                      "above it.")
    return False, ("Over: an upper course laps over the one below, like shingles, at least 6 in. Lapped under, every "
                   "seam funnels water in behind the wrap.")


_COMMON = r"the|a|an|it|its|it's|and|or|with|of|to|on|in|at|be|is|are|they|should|would|i|use|go|so|about|least|" \
          r"each|one|that|this|yes|no|not|only|zero|two|three|four|five|six|seven|eight|nine|ten|twelve|half|quarter"
STEPS: tuple = (
    fs.Step("studs", "Cut the studs", ("wall_parts", "The parts of a framed wall"),
            lambda w, a: (f"The wall is {w.width:g} ft: {fs.say_inches(wall_height_in(w))} from the subfloor to the top "
                          "of the double top plate, with one bottom plate. How long are the studs?"),
            "take three plates of 1 1/2 in off the height", _judge_studs, fs._LENGTH_WORDS + r"|less|minus|" + _COMMON),
    fs.Step("layout", "Lay out the plates", ("plate_layout", "Plate layout at 16 in on center"),
            lambda w, a: ("Laying out the plates at 16 in on center: where does your first mark go from the end, the "
                          "edge you set the stud on?"),
            "a stud's center at 16, so its edge is half a stud short", _judge_layout,
            fs._LENGTH_WORDS + r"|mark|marks|edge|end|first|from|center|centre|" + _COMMON),
    fs.Step("opening", "The window's rough opening", ("wall_parts", "The parts of a framed wall"),
            lambda w, a: (f"The window is {WINDOW[0]} by {WINDOW[1]} in. What rough opening do you frame for it?"),
            "a little room to shim it plumb", _judge_opening,
            fs._LENGTH_WORDS + r"|by|wide|tall|high|bigger|larger|more|over|opening|rough|window|than|" + _COMMON),
    fs.Step("header", "The window's header", ("wall_parts", "The parts of a framed wall"),
            lambda w, a: (f"This is a 2x6 bearing wall, one story. What header goes over the "
                          f"{fs.say_inches(rough_opening()[0])} opening, and how is it built to the wall's thickness?"),
            "a 2x6 wall is 5 1/2 in thick; two boards are 3", _judge_header,
            fs._SIZE_WORDS + r"|header|plies|ply|triple|tripled|double|doubled|foam|rigid|insulated|spacer|plywood|box|"
                             r"lvl|between|thick|built|up|boards?|" + _COMMON),
    fs.Step("sill", "The sill's height", ("cut_list", "Cutting to a cut list"),
            lambda w, a: (f"The top of the rough opening is at {fs.say_inches(HEADER_LINE_IN)}, lined up with the doors. "
                          "How high off the subfloor is the top of the rough sill?"),
            "the header line less the opening's height", _judge_sill,
            fs._LENGTH_WORDS + r"|high|off|up|sill|subfloor|floor|" + _COMMON),
    fs.Step("cripples", "Cripples under the sill", ("cut_list", "Cutting to a cut list"),
            lambda w, a: ("One bottom plate and a single rough sill. How long are the cripples under the sill?"),
            "the sill's height less two plates' thickness", _judge_cripples,
            fs._LENGTH_WORDS + r"|less|minus|cripples?|" + _COMMON),
    fs.Step("splice", "The top plate's joints", ("build_raise", "Building and raising a wall"),
            lambda w, a: ("The double top plate needs joints along the wall. How far must its joints be from the joints "
                          "in the plate below?"),
            "a joint over a joint is a hinge", _judge_splice,
            fs._LENGTH_WORDS + r"|feet|apart|from|offset|stagger\w*|lap\w*|over|stud|anywhere|same|place|than|less|"
                               r"more|away|minimum|" + _COMMON),
    fs.Step("nailing", "Nail the sheathing", ("", ""),
            lambda w, a: ("Nailing the wall sheathing with 8d nails: how far apart on the edges, and in the field?"),
            "the edges carry the load", _judge_nailing,
            fs._LENGTH_WORDS + r"|d|apart|edges?|field|middle|every|nails?|on|center|" + _COMMON),
    fs.Step("wrap", "Wrap the wall", ("", ""),
            lambda w, a: ("Wrapping the wall in courses from the bottom up: does each upper course lap over or under the "
                          "one below?"),
            "think of shingles", _judge_wrap,
            r"over|on|top|outside|under|underneath|behind|beneath|upper|course|courses|lap|laps|lapped|below|above|"
            r"shingle|style|like|shingles|inches|in|six|6|" + _COMMON),
)


def mission_steps(wall) -> list:
    """The real wall's steps, in a framer's order, with this wall's numbers."""
    width, height = rough_opening()
    return [
        f"Cut the studs: {fs.say_inches(wall_height_in(wall) - 4.5)} (or buy precuts)",
        "Lay out the plates together at 16 in on center: the first mark at 15 1/4 in to the stud's edge",
        f"Frame the window's rough opening {fs.say_inches(width)} by {fs.say_inches(height)} (the maker's sheet first)",
        "Build the header as thick as the wall: two plies with 2 in of rigid foam between, or three plies",
        f"Set the rough sill's top at {fs.say_inches(sill_top_in())}, cripples {fs.say_inches(cripple_in())} under it",
        "Lap the top plate's joints at least 24 in from the ones below, and over the corners",
        "Sheathe it, 8d nails 6 in apart on the edges and 12 in in the field",
        "Wrap it from the bottom up, each course over the one below by 6 in, the window flashed shingle-style",
    ]


def drawing(wall, upto: int, steps: list) -> dict:
    """The wall as it stands after `upto` steps, to scale in inches, in one elevation (x along the wall, y up from the
    subfloor): plates, studs on their layout, the window's kings, jacks, header, sill and cripples, the top plate's
    joints, the sheathing and the wrap. Parts as core/frame_sim.drawing's."""
    L, H = wall.length * 12, wall_height_in(wall)
    parts = []

    def line(role, step, x1, y1, x2, y2):
        """A line part, kept when its step is done."""
        if step <= upto:
            parts.append({"kind": "line", "role": role, "step": step, "x1": round(x1, 2), "y1": round(y1, 2),
                          "x2": round(x2, 2), "y2": round(y2, 2)})

    def rect(role, step, x, y, w, h):
        """A rectangle part, kept when its step is done."""
        if step <= upto and w > 0 and h > 0:
            parts.append({"kind": "rect", "role": role, "step": step, "x": round(x, 2), "y": round(y, 2),
                          "w": round(w, 2), "h": round(h, 2)})

    rw, rh = rough_opening()
    left = round((L / 2 - rw / 2) / 16) * 16 + 1.5  # the opening between layout marks, near the middle
    left = min(max(left, 6), L - rw - 6)
    kings = (left - 3, left + rw + 1.5)
    rect("plate", 1, 0, 0, L, 1.5)
    rect("plate", 1, 0, H - 3, L, 3)
    xs = [0.0] + [16 * k - 0.75 for k in range(1, int(L // 16) + 1) if 16 * k + 0.75 < L - 1.5] + [L - 1.5]
    for x in xs:
        if x + 1.5 <= kings[0] or x >= kings[1] + 1.5:
            rect("stud", 2, x, 1.5, 1.5, H - 4.5)
    for x in kings:
        rect("king", 3, x, 1.5, 1.5, H - 4.5)
    for x in (left - 1.5, left + rw):
        rect("jack", 3, x, 1.5, 1.5, HEADER_LINE_IN - 1.5)
    depth = {"2x6": 5.5, "2x8": 7.25, "2x10": 9.25, "2x12": 11.25}.get(fs.header_for(rw), 5.5)
    rect("header", 4, left - 1.5, HEADER_LINE_IN, rw + 3, depth)
    for x in [x for x in xs if kings[0] + 1.5 < x < kings[1]]:
        if HEADER_LINE_IN + depth < H - 3:
            rect("cripple", 4, x, HEADER_LINE_IN + depth, 1.5, H - 3 - HEADER_LINE_IN - depth)
    rect("sill", 5, left, sill_top_in() - 1.5, rw, 1.5)
    for x in [x for x in xs if kings[0] + 1.5 < x < kings[1]]:
        rect("cripple", 6, x, 1.5, 1.5, cripple_in())
    bottom_joint = min(L - 24, 96.0) if L > 120 else None
    if bottom_joint:
        line("joint", 7, bottom_joint, H - 3, bottom_joint, H - 1.5)
        line("joint", 7, bottom_joint + 32, H - 1.5, bottom_joint + 32, H)
    for k in range(math.ceil(L / 48)):  # sheets 4 ft wide, stood up
        rect("sheet", 8, k * 48, 0, min(48, L - k * 48), H)
    for row in range(math.ceil(H / 108)):  # wrap courses 9 ft tall, each over the one below by 6 in
        rect("wrap", 9, 0, row * 102, L, min(108, H - row * 102))
    return {"plan": {"w": L, "h": H, "below": 0, "parts": parts,
                     "label": f"The wall, {wall.length:g} ft long, {wall.width:g} ft tall, the {WINDOW[0]} x {WINDOW[1]} "
                              f"window's rough opening {fs.say_inches(rw)} by {fs.say_inches(rh)}", "up": True}}
