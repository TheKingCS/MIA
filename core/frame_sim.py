"""
core.frame_sim
================

The framing simulator (the house plan's step 3, docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac, 2026-11-28: "Could
we make simulation for building structures and projects? And incorporate that with the missions and courses for it?
Like sizing and materials and assembly"). A gable shed at his size, built in the order a framer builds it, one step at
a time: each step asks him for the number or the choice the real build needs (the diagonals that prove the floor
square, the joists for the span, the subfloor, the studs' cut length, the door's header, what holds a wall up, a
rafter's length, what stops the rafters spreading, the drip edge's order), and code judges his answer against the
rules: the span table's rule of thumb (core/build_calcs.JOIST_SPANS), the subfloor's span rating, a stud's cut length
to 1/16 in, a header by its opening, the slope factor, the order of work. A wrong answer says why and the right one,
and names the carpentry course's lesson it belongs to (core/carpentry.py), so a miss sends him to the lesson.

Pure logic but for the end: nothing is kept between steps. Where he is rides in her own last message ("Framing sim
(10 x 12 shed), step 3 of 9, 2 right so far: ..."), read back from the conversation (`_where`), so a sim survives
nothing but the conversation and never touches a record. At the end, a finished run is logged as carpentry practice
when he's started the course (core/paths.PathBook.log_practice), which feeds the course's homework missions; like the
ESP32 lab, a run in the simulator is never a check's pass: the course's checks are passed on real wood.

`reply(context, conversation, words)` is the code route: "simulate building a 10 by 12 shed", "framing sim", then his
answers, "hint", "skip", "repeat" and "stop the sim". The rules are rules of thumb said as such, never a code
approval: a real building is checked against the span tables and the local code.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

STUD_WALL_IN = 97.125  # subfloor to the top of the top plates: a 92 5/8 in precut stud and three 1 1/2 in plates
PLATES_IN = 4.5
PITCH = 4
OVERHANG_IN = 12
RIDGE_IN = 1.5
SPACING_FACTOR = {12: 1.1, 16: 1.0, 19.2: 0.93, 24: 0.85}  # the span at 16 in on center, scaled (a rule of thumb)
HEADERS = ((4, "2x6"), (5, "2x8"), (6.5, "2x10"), (8, "2x12"))  # doubled, in a one-story bearing wall (rule of thumb)
_SIZES = ("2x4", "2x6", "2x8", "2x10", "2x12")


@dataclass(frozen=True)
class Shed:
    """The simulated building: width (the joists' span, the short side) and length in feet, its door in inches."""
    width: float
    length: float

    @property
    def door_in(self) -> int:
        """The door's rough opening: 48 in on a shed 10 ft wide or more, else 38 in (a 36 in door)."""
        return 48 if self.width >= 10 else 38

    @property
    def title(self) -> str:
        """"10 x 12 shed"."""
        return f"{self.width:g} x {self.length:g} shed"


def say_inches(value: float) -> str:
    """Pure logic. Inches said as a framer reads a tape: 92 5/8 in, or 15 ft 7 7/16 in from 10 ft (to 1/16); a whole
    number of feet as "20 ft"."""
    sixteenths = round(value * 16)
    feet, rest = divmod(sixteenths, 12 * 16) if value >= 120 else (0, sixteenths)
    whole, frac = divmod(rest, 16)
    part = f"{whole}" + (f" {Fraction(frac, 16)}" if frac else "") + " in"
    if feet and not rest:
        return f"{feet} ft"
    return f"{feet} ft {part}" if feet else part


def read_length(text: str, expect_in: float) -> Optional[float]:
    """Pure logic. A length he said, in inches: "15 ft 7 1/2 in", "15' 7 1/2\\"", "92 5/8", "187.5 inches", "15.6
    feet", "15 foot 7". A bare number is inches, unless it's under a third of what's expected (then feet: "15.6" for a
    187 in diagonal). None when there's no number."""
    words = (text or "").lower().replace("”", '"').replace("’", "'").replace("and a half", "1/2")
    words = re.sub(r"(\d)\s*-\s*(\d+/\d+)", r"\1 \2", words)
    number = r"(\d+(?:\.\d+)?)(?:\s+(\d+)/(\d+))?|(\d+)/(\d+)"

    def value(found, start: int) -> float:
        """The number a match holds from group `start`: a whole with a fraction, a decimal, or a bare fraction."""
        if found.group(start) is not None:
            out = float(found.group(start))
            if found.group(start + 1):
                out += int(found.group(start + 1)) / max(1, int(found.group(start + 2)))
            return out
        return int(found.group(start + 3)) / max(1, int(found.group(start + 4)))

    both = re.search(rf"(?:{number})\s*(?:ft|feet|foot|')\s*(?:{number})?\s*(?:in|inch|inches|\")?", words)
    if both and re.search(r"ft|feet|foot|'", both.group(0)):
        inches = value(both, 6) if (both.group(6) or both.group(9)) else 0.0
        return value(both, 1) * 12 + inches
    alone = re.search(rf"(?:{number})\s*(in|inch|inches|\")?", words)
    if not alone:
        return None
    found = value(alone, 1)
    if alone.group(6):
        return found
    return found * 12 if found < expect_in / 3 else found


def _size(text: str) -> Optional[str]:
    """A board size he said ("2x8", "2x8s", "2 by 8", "two by eights"), or None."""
    words = (text or "").lower().replace("two by ", "2x").replace(" by ", "x")
    for word, digit in (("four", "4"), ("six", "6"), ("eight", "8"), ("ten", "10"), ("twelve", "12")):
        words = re.sub(rf"\b2x{word}(s?)\b", rf"2x{digit}\1", words)
    found = re.search(r"\b2\s*x\s*(4|6|8|10|12)(?:'?s)?\b", words)
    return f"2x{found.group(1)}" if found else None


def _spacing(text: str) -> Optional[float]:
    """An on-center spacing he said ("at 16", "24 inches on center", "16 oc"), or None."""
    found = re.search(r"\b(12|16|19\.2|24)\s*(?:in|inch|inches|\"|o\.?c\.?|on cent(?:er|re))?\b(?!\s*(?:ft|feet|'))",
                      re.sub(r"\b2\s*x\s*(?:4|6|8|10|12)\b", " ", (text or "").lower()))
    return float(found.group(1)) if found else None


def joist_span(size: str, spacing: float) -> float:
    """Pure logic. The span a joist size carries at a spacing, in feet (core/build_calcs.JOIST_SPANS's rule of thumb
    at 16 in, scaled); 0 for a size it doesn't hold (a 2x4)."""
    from core.build_calcs import JOIST_SPANS

    at16 = dict(JOIST_SPANS).get(size, 0.0)
    return round(at16 * SPACING_FACTOR.get(spacing, 1.0), 1)


def header_for(opening_in: float) -> str:
    """Pure logic. The doubled header a one-story bearing wall's opening needs (a rule of thumb), "" past 8 ft."""
    return next((size for most_ft, size in HEADERS if opening_in <= most_ft * 12), "")


def rafter_run_in(shed: Shed) -> float:
    """A rafter's run: half the width, less half the ridge board, plus the overhang (level), in inches."""
    return shed.width * 12 / 2 - RIDGE_IN / 2 + OVERHANG_IN


def slope_factor(pitch: float = PITCH) -> float:
    """Pure logic. A rafter's length for each inch of run at a pitch (rise in 12)."""
    return math.sqrt(144 + pitch ** 2) / 12


@dataclass(frozen=True)
class Step:
    """One step of the build: its key, title, the course lesson it belongs to (core/carpentry.py's lesson id and
    title), the question (from the shed and his earlier answer), a hint, and the judge: (his words, the shed, the
    question asked) -> (right, what to say), or None when the words aren't an answer to it."""
    key: str
    title: str
    lesson: tuple
    ask: Callable
    hint: str
    judge: Callable


def _judge_square(words, shed, asked):
    """The floor's diagonals: the hypotenuse of width and length, within 1/2 in."""
    right = math.hypot(shed.width, shed.length) * 12
    said = read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 0.5:
        return True, f"Right: {say_inches(right)}. Equal diagonals mean the frame is square; nudge it until they match."
    return False, (f"Not quite: {say_inches(said)}. Each diagonal is the square root of width squared plus length "
                   f"squared: {shed.width:g} and {shed.length:g} ft give {say_inches(right)}. Equal diagonals are what "
                   "prove it square, whatever the size.")


def _judge_joists(words, shed, asked):
    """The floor joists: a size and spacing whose span (rule of thumb) covers the width."""
    size, spacing = _size(words), _spacing(words) or 16.0
    if size is None:
        return None
    carries = joist_span(size, spacing)
    least = next((s for s in _SIZES if joist_span(s, 16) >= shed.width), "a beam down the middle")
    if carries >= shed.width:
        heavy = _SIZES.index(size) - _SIZES.index(least) >= 2 if least in _SIZES else False
        return True, (f"That works: {size} at {spacing:g} in carries about {carries:g} ft, and the span is "
                      f"{shed.width:g} ft." + (f" It's heavier than it needs: {least} at 16 in would do." if heavy
                                                 else ""))
    return False, (f"That floor would sag: {size} at {spacing:g} in carries about {carries:g} ft by the rule of thumb, "
                   f"and the span is {shed.width:g} ft. {least} at 16 in on center would carry it.")


def _judge_subfloor(words, shed, asked):
    """The subfloor: 3/4 in (23/32) over any spacing to 24 in, 5/8 in (19/32) only to 16 in, thinner never."""
    spacing = float((re.search(r"joists at (\d+(?:\.\d+)?) in", asked) or [None, "16"])[1])
    found = re.search(r"\b(23/32|3/4|19/32|5/8|15/32|1/2|7/16|1 1/8)\b", (words or "").lower())
    if not found:
        return None
    thick = float(Fraction(found.group(1).split(" ")[-1])) + (1 if found.group(1).startswith("1 ") else 0)
    least = 19 / 32 if spacing <= 16 else 23 / 32
    if thick >= least - 0.001:
        return True, (f"Good: {found.group(1)} in over joists at {spacing:g} in. Glue it to the joists and screw or "
                      "ring-shank nail it, the tongue and groove across them, so it doesn't squeak.")
    return False, (f"Too thin: {found.group(1)} in bounces between joists at {spacing:g} in. A subfloor's span rating "
                   f"has to cover the spacing: {'5/8 in (19/32)' if spacing <= 16 else '3/4 in (23/32)'} tongue and "
                   "groove at the least, glued and screwed.")


def _judge_studs(words, shed, asked):
    """A stud's cut length: the wall's height less three plates, to 1/16 in."""
    right = STUD_WALL_IN - PLATES_IN
    said = read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 1 / 16 + 1e-9:
        return True, f"Right: {say_inches(right)}, the precut stud length; no cutting needed if you buy precuts."
    return False, (f"Not quite: {say_inches(said)}. Take the three plates off the height: {say_inches(STUD_WALL_IN)} "
                   f"less 3 x 1 1/2 in is {say_inches(right)}, the length sold as a precut stud.")


def _judge_header(words, shed, asked):
    """The door's header: a doubled size at least the rule of thumb's for the opening, and the jack studs (one a
    side to 6 ft, two past)."""
    size = _size(words)
    jacks = re.search(r"\b(one|two|1|2|single|double)\b(?:\s+jack|\s+on each|\s+each|\s+a side|\s+per side)",
                      (words or "").lower())
    if size is None:
        return None
    right, need = header_for(shed.door_in), 1 if shed.door_in <= 72 else 2
    said_jacks = None if not jacks else (2 if jacks.group(1) in ("two", "2", "double") else 1)
    size_ok = _SIZES.index(size) >= _SIZES.index(right)
    parts = []
    if size_ok:
        parts.append(f"{size} works for a {say_inches(shed.door_in)} opening (two of them, with a 1/2 in spacer in a "
                     "2x6 wall)")
    else:
        parts.append(f"A {size} header is too small for a {say_inches(shed.door_in)} opening holding up the rafters: "
                     f"two {right}s by the rule of thumb")
    if said_jacks is not None and said_jacks != need:
        parts.append(f"and it wants {need} jack stud{'s' if need > 1 else ''} each side, not {said_jacks}")
    elif said_jacks is None:
        parts.append(f"with {need} jack stud{'s' if need > 1 else ''} each side under it, beside a king stud")
    ok = size_ok and (said_jacks is None or said_jacks == need)
    return ok, ("Right: " if ok else "") + ", ".join(parts) + "."


def _judge_raise(words, shed, asked):
    """What holds a raised wall: temporary bracing (a diagonal brace staked or nailed off), and the bottom plate
    nailed down."""
    text = (words or "").lower()
    if re.search(r"\bbrac(e|es|ed|ing)\b|\bkicker", text):
        return True, ("Right: temporary diagonal braces, nailed to the wall and to a stake or the deck, hold it plumb "
                      "until the walls are tied together at the corners and the top plates lap. Nail the bottom plate "
                      "down first.")
    if len(text.split()) < 2 and not re.search(r"\w", text):
        return None
    return False, ("The answer is bracing: a 2x4 run diagonally from high on the wall to a stake or the deck, on each "
                   "wall, until the corners are nailed and the double top plate laps them. A wall stood up without "
                   "a brace is how walls fall on people.")


def _judge_rafter(words, shed, asked):
    """A rafter's length: its run (given) times the slope factor, within 1/2 in."""
    run = rafter_run_in(shed)
    right = run * slope_factor()
    said = read_length(words, right)
    if said is None:
        return None
    if abs(said - right) <= 0.5:
        return True, (f"Right: {say_inches(right)}. The run times the slope factor ({slope_factor():.3f} at "
                      f"{PITCH}/12) is the line length; mark one, check it on the building, then use it as the "
                      "pattern.")
    return False, (f"Not quite: {say_inches(said)}. At {PITCH}/12 a rafter is {slope_factor():.3f} in long for each "
                   f"inch of run (the square root of 12 squared plus {PITCH} squared, over 12): "
                   f"{say_inches(run)} x {slope_factor():.3f} is {say_inches(right)}. Cut one, try it, then copy it.")


def _judge_ties(words, shed, asked):
    """What stops rafters spreading the walls: rafter ties or ceiling joists low on them (a collar tie up high only
    holds the ridge)."""
    text = (words or "").lower()
    if re.search(r"ceiling joists?|rafter ties?|\bties?\b(?!.*collar)|tie (?:beam|rod)", text) and "collar" not in text:
        return True, ("Right: ties low on the rafters (ceiling joists or rafter ties in the lower third), nailed to "
                      "the rafters and the plate, keep the rafters from pushing the walls apart. Hurricane ties hold "
                      "them down in wind.")
    if "collar" in text:
        return False, ("Collar ties sit high and hold the ridge together; what stops the walls being pushed out is a "
                       "tie low on the rafters: ceiling joists or rafter ties in the lower third.")
    if len(text.split()) < 2:
        return None
    return False, ("Ties low on the rafters: ceiling joists or rafter ties in the lower third, nailed to each rafter "
                   "and the top plate. Without them a rafter roof pushes the walls apart.")


def _judge_drip(words, shed, asked):
    """Drip edge: under the underlayment at the eaves, over it at the rakes."""
    text = (words or "").lower()
    found = re.findall(r"\b(under|over|beneath|below|on top|above)\b", text)
    if not found:
        return None
    first = "under" if found[0] in ("under", "beneath", "below") else "over"
    second = None if len(found) < 2 else ("under" if found[1] in ("under", "beneath", "below") else "over")
    if first == "under" and second in (None, "over"):
        return True, ("Right: under at the eaves, so water running down the underlayment lands on the drip edge, and "
                      "over it at the rakes, so wind-blown rain can't get behind. Then the starter strip, then the "
                      "shingles from the bottom up.")
    return False, ("At the eaves it goes under the underlayment, so water on the underlayment runs off onto it; at the "
                   "rakes over the underlayment. Starter strip, then shingles, from the bottom up.")


def _ask_joists(shed, asked):
    """The joists' question."""
    return (f"The floor joists span the {shed.width:g} ft width. What size and spacing? Say it like \"2x8 at 16\".")


def _ask_subfloor(shed, asked):
    """The subfloor's question, with his joists' spacing in it (read back by the judge)."""
    spacing = _spacing(asked or "") or 16.0
    return f"Over your joists at {spacing:g} in on center, what thickness of subfloor?"


STEPS: tuple[Step, ...] = (
    Step("square", "Square the floor", ("chalk_layout", "Laying out with a chalk line and 3-4-5"),
         lambda s, a: (f"The floor frame is {s.width:g} by {s.length:g} ft. What should both diagonals measure when "
                       "it's square?"),
         "the square root of width squared plus length squared; or 3-4-5 on a corner", _judge_square),
    Step("joists", "Floor joists", ("lumber", "Lumber: nominal sizes and the crown"), _ask_joists,
         "the rule of thumb at 16 in: 2x6 about 8 1/2 ft, 2x8 11 1/2, 2x10 13 1/2, 2x12 16", _judge_joists),
    Step("subfloor", "Subfloor", ("lumber", "Lumber: nominal sizes and the crown"), _ask_subfloor,
         "5/8 in (19/32) tongue and groove to 16 in on center, 3/4 in (23/32) to 24", _judge_subfloor),
    Step("studs", "Cut the studs", ("wall_parts", "The parts of a framed wall"),
         lambda s, a: (f"The walls are {say_inches(STUD_WALL_IN)} from the subfloor to the top of the top plates, "
                       "with one bottom plate and two top plates. How long are the studs?"),
         "take three plates of 1 1/2 in off the height", _judge_studs),
    Step("header", "The door's header", ("wall_parts", "The parts of a framed wall"),
         lambda s, a: (f"The door's rough opening is {say_inches(s.door_in)} wide, in a wall that holds up the "
                       "rafters. What header, and how many jack studs each side?"),
         "doubled: 2x6 to 4 ft, 2x8 to 5 ft, 2x10 to 6 1/2 ft; one jack a side to 6 ft", _judge_header),
    Step("raise", "Raise the walls", ("build_raise", "Building and raising a wall"),
         lambda s, a: ("You've framed the first wall flat on the deck and stood it up. Before the other walls and the "
                       "roof, what holds it plumb and keeps it from falling?"),
         "something temporary, run diagonally", _judge_raise),
    Step("rafter", "Cut a rafter", ("cut_list", "Cutting to a cut list"),
         lambda s, a: (f"The roof is {PITCH}/12. A rafter's run is {say_inches(rafter_run_in(s))} (half the width, "
                       f"less half the ridge board, plus a {OVERHANG_IN} in overhang). How long is the rafter along "
                       "its line?"),
         f"the run times the slope factor: the square root of (144 + {PITCH} squared), over 12", _judge_rafter),
    Step("ties", "Tie the rafters", ("build_raise", "Building and raising a wall"),
         lambda s, a: ("The rafters are up and braced. What keeps them from pushing the walls apart?"),
         "something low on the rafters, across the building", _judge_ties),
    Step("drip", "Dry it in", ("", ""),
         lambda s, a: ("Roofing at the eaves: does the drip edge go under or over the underlayment, and at the "
                       "rakes?"),
         "think where the water runs", _judge_drip),
)
_HEAD = re.compile(r"^Framing sim \((?P<w>\d+(?:\.\d+)?) x (?P<l>\d+(?:\.\d+)?) shed\), step (?P<n>\d+) of "
                   r"(?P<of>\d+), (?P<right>\d+) right so far: (?P<rest>.*)$", re.S)


def head(shed: Shed, n: int, right: int) -> str:
    """The line a step starts with: where he is, for the next turn to read back."""
    return f"Framing sim ({shed.width:g} x {shed.length:g} shed), step {n} of {len(STEPS)}, {right} right so far: "


def ask(shed: Shed, n: int, right: int, before: str = "") -> str:
    """Step n (1-based) said: its head, title and question (`before` is the previous step's question, which the
    subfloor's reads its spacing from, or his answer)."""
    step = STEPS[n - 1]
    return head(shed, n, right) + f"{step.title}. " + step.ask(shed, before)


def _where(conversation) -> Optional[dict]:
    """Where a sim stands, from her last message: {shed, n, right, asked}, or None when her last message wasn't a
    sim's step."""
    for message in reversed(list(getattr(conversation, "messages", None) or [])):
        if getattr(message, "role", "") == "assistant":
            text = str(getattr(message, "content", "") or "")
            at = text.rfind("Framing sim (")
            found = _HEAD.match(text[at:]) if at >= 0 else None
            if not found:
                return None
            return {"shed": Shed(float(found["w"]), float(found["l"])), "n": int(found["n"]),
                    "right": int(found["right"]), "asked": found["rest"]}
    return None


_START = re.compile(r"\b(?:simulat\w*|sim|dry run|practi[cs]e)\b.*\b(?:build\w*|fram\w*|frame)\b"
                    r"|\b(?:build\w*|fram\w*|frame)\b.*\b(?:simulat\w*|sim|simulator)\b|\bframing sim\b")
_SIZE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:by|x)\s*(\d+(?:\.\d+)?)")
_CONTROL = {"hint": r"hint|help|a hint|give me a hint|i don't know|no idea|not sure|idk",
            "skip": r"skip(?: it| this(?: one)?)?|pass|next",
            "repeat": r"repeat(?: that)?|say (?:that|it) again|what was the question|again",
            "stop": r"stop(?: the)?(?: framing)?(?: sim(?:ulation|ulator)?)?|quit|end (?:it|the sim)|that's enough|i'm done"}


def start(size_words: str) -> str:
    """A new sim from his words' size (a 10 x 12 shed when none is said; the short side is the span), or why not."""
    found = _SIZE.search(size_words or "")
    width, length = (float(found.group(1)), float(found.group(2))) if found else (10.0, 12.0)
    width, length = min(width, length), max(width, length)
    if not (6 <= width <= 16 and 6 <= length <= 24):
        return ("The framing sim builds a shed from 6 to 16 ft wide and up to 24 ft long; a bigger building needs "
                "beams and engineering it doesn't do yet. Try \"simulate building a 12 by 16 shed\".")
    shed = Shed(width, length)
    return (f"Let's frame a {shed.title}, in the order a framer builds it: nine steps, each one a number or a choice "
            "the real build needs. Answer each, or say \"hint\", \"skip\" or \"stop the sim\". These are rules of "
            "thumb, not a code approval.\n\n" + ask(shed, 1, 0))


def _finish(context, shed: Shed, right: int) -> str:
    """The end of a run: the score, and the run logged as carpentry practice when he's started the course (never a
    check's pass)."""
    said = f"That's the {shed.title} framed and dried in: {right} of {len(STEPS)} right."
    book = getattr(context, "paths", None)
    try:
        from core import paths

        program = paths.program_of(context, "carpentry") if book is not None else None
        if program is not None and book.path("carpentry") is not None:
            book.log_practice(program, 15, f"framing sim: {shed.title}, {right} of {len(STEPS)} right")
            said += " Logged 15 minutes of carpentry practice; a sim run is practice, never a check's pass."
        elif program is not None:
            said += " Start the carpentry course (\"start the carpentry course\") and runs like this count as practice."
    except Exception:
        pass
    if right < len(STEPS):
        said += " Run it again any time; the ones you missed are the lessons to read."
    return said + " Building it for real: \"what do I need to build a " + f"{shed.width:g} by {shed.length:g} shed?\""


def answer(context, where: dict, words: str) -> Optional[str]:
    """His words as the answer to the step he's on (or hint, skip, repeat, stop), and the next step; None when the
    words aren't an answer to it (a question about something else goes on to the rest of her)."""
    shed, n, right, asked = where["shed"], where["n"], where["right"], where["asked"]
    step = STEPS[n - 1]
    text = " ".join((words or "").lower().replace("’", "'").split()).strip(" .!")
    if re.fullmatch(_CONTROL["stop"], text):
        return f"Stopped at step {n} of {len(STEPS)}, {right} right. Say \"framing sim\" to start again."
    if re.fullmatch(_CONTROL["hint"], text):
        return head(shed, n, right) + f"Hint: {step.hint}. " + step.ask(shed, asked)
    if re.fullmatch(_CONTROL["repeat"], text):
        return head(shed, n, right) + f"{step.title}. " + step.ask(shed, asked)
    if re.fullmatch(_CONTROL["skip"], text):
        verdict = f"Skipped {step.title.lower()}."
        ok = False
    else:
        judged = step.judge(words, shed, asked)
        if judged is None:
            if text.endswith("?") or len(text.split()) > 12:
                return None
            return head(shed, n, right) + ("I didn't catch an answer there. " + step.ask(shed, asked)
                                           + " (Or \"hint\", \"skip\", \"stop the sim\".)")
        ok, verdict = judged
        if not ok and step.lesson[0]:
            verdict += f" (The carpentry course's lesson on this: {step.lesson[1]}.)"
    right += 1 if ok else 0
    if n >= len(STEPS):
        return verdict + "\n\n" + _finish(context, shed, right)
    return verdict + "\n\n" + ask(shed, n + 1, right, words if STEPS[n].key == "subfloor" else "")


def reply(context, conversation, words: str) -> Optional[str]:
    """The code route: a sim started ("simulate building a 10 by 12 shed", "framing sim", "let's practice framing in
    the simulator"), or his answer to the step her last message asked; None for other words. A plan's or a real
    build's words ("what do I need to build a shed?", "simulate the pot lab") aren't a start."""
    text = " ".join((words or "").lower().replace("’", "'").split())
    where = _where(conversation)
    if where is not None:
        said = answer(context, where, words)
        if said is not None:
            return said
    if _START.search(text) and re.search(r"\b(?:shed|framing|frame|wall|structure|building)\b", text) \
            and not re.search(r"\blab\b|\bgreenhouse\b|\bcircuit\b", text):
        return start(text)
    return None
