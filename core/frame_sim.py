"""
core.frame_sim
================

The framing simulator (the house plan's step 3, docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac, 2026-11-28: "Could
we make simulation for building structures and projects? And incorporate that with the missions and courses for it?
Like sizing and materials and assembly"). A gable shed at his size (or a deck: core/deck_sim.py holds its steps, drawing
and mission on this module's machinery, `Shed.kind`), built in the order a framer builds it, one step at a time: each step asks him for the number or the choice the real build needs (the diagonals that prove the floor
square, the joists for the span, the subfloor, the studs' cut length, the door's header, what holds a wall up, a
rafter's length, what stops the rafters spreading, the drip edge's order), and code judges his answer against the
rules: the span table's rule of thumb (core/build_calcs.JOIST_SPANS, scaled by spacing under southern pine No. 2's
numbers), the subfloor's span rating, a stud's cut length to 1/16 in, a header by its opening, the slope factor, the
order of work. A wrong answer says why and the right one, and names the carpentry course's lesson it belongs to
(core/carpentry.py), so a miss sends him to the lesson.

**Only an answer is judged.** Each step has the words an answer to it uses (`Step.words`); a sentence with others
("remind me to call mom at 5", "add 2x8 lumber to my shopping list", "I'm under the weather") isn't an answer and
goes on to the rest of her, and the step waits. A negated answer ("I don't brace it") is wrong, never right.

**Where he is** rides in her own messages ("Framing sim (10 x 12 shed), step 3 of 9, 2 right so far: ..."), read
back from the conversation (`_where`): the latest step, looking past her replies to other questions, until a stop or
a finish. Nothing is kept between steps and no record is touched.

**The end**: a finished run is logged as carpentry practice when he's started the course
(core/paths.PathBook.log_practice), which feeds the course's homework missions; like the ESP32 lab, a run in the
simulator is never a check's pass. "Make it a mission" then puts the real build's steps into Missions with this
shed's numbers (`make_mission`; "undo that" takes it back).

`reply(context, conversation, words)` is the code route: "simulate building a 10 by 12 shed", "framing sim", then his
answers, "hint", "skip", "repeat", "start over" and "stop the sim".

**On screen** (web/framing.html): `run(width, length, answers)` replays the page's answers through the same judges
(POST /api/framing/sim, nothing kept, the voice path's own test of what's an answer) with the next question and
`drawing`: the floor plan, the side wall with the door and the gable end, to scale, each part tagged with the step
that put it up, his right answers drawn as he said them. The finished run's button is the action `framing.mission`. The rules are rules of thumb said as such, never a
code approval: a real building is checked against the span tables and the local code.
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
# the span at 16 in on center, scaled for other spacings (a rule of thumb kept under southern pine No. 2's table)
SPACING_FACTOR = {12: 1.1, 16: 1.0, 19.2: 0.9, 24: 0.81}
HEADERS = ((4, "2x6"), (5, "2x8"), (6.5, "2x10"), (8, "2x12"))  # doubled, in a one-story bearing wall (rule of thumb)
_SIZES = ("2x4", "2x6", "2x8", "2x10", "2x12")
_NUMBER_WORDS = {"twelve": "12", "sixteen": "16", "twenty four": "24", "twenty-four": "24", "nineteen point two": "19.2",
                 "two": "2", "one": "1"}
_NEGATED = re.compile(r"\b(?:no|not|don't|dont|do not|without|never|needn't|no need|won't|wouldn't|skip the)\b")


@dataclass(frozen=True)
class Shed:
    """The simulated building: width (the joists' span, the short side) and length in feet, and its kind: a "shed"
    (this module's steps), a "deck" (core/deck_sim.py's) or a house "wall" (core/wall_sim.py's: `width` its height);
    a shed's door in inches."""
    width: float
    length: float
    kind: str = "shed"

    @property
    def door_in(self) -> int:
        """The door's rough opening: 48 in on a shed 10 ft wide or more, else 38 in (a 36 in door)."""
        return 48 if self.width >= 10 else 38

    @property
    def title(self) -> str:
        """"10 x 12 shed", "12 x 16 deck"."""
        return f"{self.width:g} x {self.length:g} {self.kind}"


KINDS = ("shed", "deck", "wall")
# the most width (a shed's or deck's span; a wall's height) and length each kind's sim works out
LIMITS = {"shed": (16, 24), "deck": (16, 40), "wall": (10, 24)}
LEAST = {"shed": 6, "deck": 6, "wall": 8}  # the least width each kind's sim works out (a wall from 8 ft tall)


def steps_for(shed: "Shed") -> tuple:
    """The steps a kind's run takes: a shed's (this module's `STEPS`), a deck's (core/deck_sim.STEPS) or a house
    wall's (core/wall_sim.STEPS)."""
    if shed.kind == "deck":
        from core import deck_sim

        return deck_sim.STEPS
    if shed.kind == "wall":
        from core import wall_sim

        return wall_sim.STEPS
    return STEPS


def say_inches(value: float) -> str:
    """Pure logic. Inches said as a framer reads a tape: 92 5/8 in, 1/2 in, or 15 ft 7 7/16 in from 10 ft (to 1/16); a
    whole number of feet as "20 ft"."""
    sixteenths = round(value * 16)
    feet, rest = divmod(sixteenths, 12 * 16) if value >= 120 else (0, sixteenths)
    whole, frac = divmod(rest, 16)
    part = (f"{whole}" if whole or not frac else "") + (f" {Fraction(frac, 16)}" if frac else "") + " in"
    part = part.strip()
    if feet and not rest:
        return f"{feet} ft"
    return f"{feet} ft {part}" if feet else part


_WORDS_AS_DIGITS = (("one hundred four", "104"), ("one hundred and four", "104"), ("forty eight", "48"),
                 ("forty-eight", "48"), ("thirty six", "36"), ("thirty-six", "36"), ("thirty four", "34"),
                 ("thirty one", "31"), ("twenty four", "24"), ("twenty-four", "24"), ("sixteen", "16"),
                 ("fifteen", "15"), ("twelve", "12"), ("ten", "10"), ("nine", "9"), ("eight", "8"), ("six", "6"),
                 ("four", "4"), ("three", "3"), ("two", "2"))


def _tidy(text: str) -> str:
    """His words with lengths made readable: numbers and fractions said in words ("fifteen and a quarter", "104 and
    five eighths") as figures, "and 5/8" and "and a half" joined to their number, "16 minus 3/4" worked out, "15-7
    1/2" as feet and inches, "1-1/8" as one and an eighth, and an answer worked out ("71 1/4 times 1.054 is 75.1")
    cut to what it came to."""
    words = (text or "").lower().replace("”", '"').replace("’", "'").replace("″", '"').replace("′", "'")
    for said, fraction in (("seven eighths", "7/8"), ("five eighths", "5/8"), ("three eighths", "3/8"),
                           ("an eighth", "1/8"), ("one eighth", "1/8"), ("three quarters", "3/4"),
                           ("a quarter", "1/4"), ("one quarter", "1/4"), ("a half", "1/2"), ("one half", "1/2")):
        words = re.sub(rf"\band {said}\b", " " + fraction, words)
        words = re.sub(rf"\b{said}\b", fraction, words)
    for said, digit in _WORDS_AS_DIGITS:
        words = re.sub(rf"\b{said}\b", digit, words)
    minus = re.search(r"(\d+(?:\.\d+)?)(?:\s+(\d+)/(\d+))?\s*(?:minus|less)\s*(\d+)/(\d+)", words)
    if minus:  # "16 minus 3/4": what it comes to
        whole = float(minus.group(1)) + (int(minus.group(2)) / int(minus.group(3)) if minus.group(2) else 0)
        left = whole - int(minus.group(4)) / int(minus.group(5))
        sixteenths = round(left * 16)
        words = words[:minus.start()] + (f"{sixteenths // 16} {Fraction(sixteenths % 16, 16)}" if sixteenths % 16
                                         else str(sixteenths // 16)) + words[minus.end():]
    words = re.sub(r"\band a half\b", " 1/2", words)
    words = re.sub(r"\band a quarter\b", " 1/4", words)
    words = re.sub(r"\band three quarters\b", " 3/4", words)
    words = re.sub(r"(\d)\s+and\s+(\d+/\d+)", r"\1 \2", words)
    words = re.sub(r"(\d)\s*-\s*(\d+/\d+)", r"\1 \2", words)
    words = re.sub(r"\b(\d{1,2})-(\d{1,2})(?=[\s\d/]|$)", r"\1 ft \2", words)  # 15-7 1/2: feet and inches
    worked = re.split(r"\s(?:is|=|equals|comes to|gives)\s", words)
    return worked[-1] if len(worked) > 1 and re.search(r"\d", worked[-1]) else words


def read_length(text: str, expect_in: float) -> Optional[float]:
    """Pure logic. A length he said, in inches: "15 ft 7 1/2 in", "15' 7 1/2\\"", "15 feet, 7 and a half", "15-7 1/2",
    "92 5/8", "92 and 5/8", "1/2 in" (a half, never 1), "187.5 inches", "15.6 feet", numbers in words, and a worked
    answer's result. A bare number is inches, unless
    it's under a third of what's expected (then feet: "15.6" for a 187 in diagonal). None when there's no number."""
    words = _tidy(text)
    number = r"(\d+(?:\.\d+)?)(?![\d/.])(?:\s+(\d+)/(\d+))?|(\d+)/(\d+)"  # "1/2" is a half, never 1

    def value(found, start: int) -> float:
        """The number a match holds from group `start`: a whole with a fraction, a decimal, or a bare fraction."""
        if found.group(start) is not None:
            out = float(found.group(start))
            if found.group(start + 1):
                out += int(found.group(start + 1)) / max(1, int(found.group(start + 2)))
            return out
        return int(found.group(start + 3)) / max(1, int(found.group(start + 4)))

    both = re.search(rf"(?:{number})\s*(?:ft|feet|foot|')[\s,]*(?:{number})?\s*(?:in|inch|inches|\")?", words)
    if both:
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


def _spacing(text: str) -> tuple[Optional[float], bool]:
    """The on-center spacing he said, and whether he said one: ("at 16" 16, True), (none, None False), or a number
    that isn't a spacing (48: (48, True), judged wrong). A board's length ("12 foot 2x8") is never its spacing."""
    words = (text or "").lower()
    for said, digit in _NUMBER_WORDS.items():
        if said not in ("two", "one"):
            words = re.sub(rf"\b{said}\b", digit, words)
    words = re.sub(r"\b2\s*x\s*(?:4|6|8|10|12)(?:'?s)?\b|\btwo by \w+", " ", words)
    words = re.sub(r"\b\d+(?:\.\d+)?\s*(?:ft|feet|foot|')", " ", words)
    found = re.search(r"\b(\d+(?:\.\d+)?)\b", words)
    return (float(found.group(1)), True) if found else (None, False)


def joist_span(size: str, spacing: float) -> float:
    """Pure logic. The span a joist size carries at a spacing, in feet (core/build_calcs.JOIST_SPANS's rule of thumb
    at 16 in, scaled); 0 for a size it doesn't hold (a 2x4) or a spacing that isn't one."""
    from core.build_calcs import JOIST_SPANS

    at16 = dict(JOIST_SPANS).get(size, 0.0)
    return round(at16 * SPACING_FACTOR.get(spacing, 0.0), 1)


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
    title), the question (from the shed and his earlier answer), a hint, the judge ((his words, the shed, the question
    asked) -> (right, what to say), or None when the words aren't an answer to it), and the words an answer to it
    may use beyond numbers (`words`, a pattern; None for a step whose judge looks for its own words)."""
    key: str
    title: str
    lesson: tuple
    ask: Callable
    hint: str
    judge: Callable
    words: Optional[str] = None


_FILLER = (r"i|i'd|i'll|i'm|it|it's|its|they|they're|the|a|an|is|are|be|should|would|will|about|roughly|around|"
           r"exactly|approximately|maybe|probably|think|guess|say|so|um|uh|um,|ok|okay|well|and|of|each|both|that's|"
           r"thats|go|with|use|using|answer|my|then|just|like|for|at|on|to|times|x|equals|comes|gives|=|point")
_LENGTH_WORDS = (r"ft|feet|foot|in|inch|inches|half|quarter|diagonals?|corners?|length|long|measure|measures|"
                 r"measurement|studs?|precuts?|precut|rafters?|line|cut|cuts|from|corner|across")


def _only(words: str, allowed: str) -> bool:
    """Pure logic. Whether every word is a number, a fraction, filler or one of `allowed`: an answer, not another
    request."""
    text = re.sub(r"\b2\s*x\s*\d+(?:'?s)?\b", " ", _tidy(words))  # board sizes ("2x6s") are an answer's own words
    tokens = re.findall(r"[a-z][a-z'&.-]*", re.sub(r"\d+(?:\.\d+)?(?:/\d+)?", " ", text))
    pattern = re.compile(rf"(?:{_FILLER}|{allowed})")
    return all(pattern.fullmatch(t.strip(".'-")) for t in tokens if t.strip(".'-"))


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
    """The floor joists: a size and a real spacing (12, 16, 19.2 or 24 in; 16 when none is said) whose span by the
    rule of thumb covers the width."""
    size = _size(words)
    if size is None:
        return None
    spacing, said = _spacing(words)
    spacing = spacing if said else 16.0
    least = next((s for s in _SIZES if joist_span(s, 16) >= shed.width), "a beam down the middle")
    if spacing not in SPACING_FACTOR:
        return False, (f"{spacing:g} in isn't a joist spacing: floors are framed at 12, 16, 19.2 or 24 in on center, "
                       f"so the subfloor's edges land on joists. {least} at 16 in would carry this {shed.width:g} ft "
                       "span.")
    carries = joist_span(size, spacing)
    if carries >= shed.width:
        heavy = least in _SIZES and _SIZES.index(size) - _SIZES.index(least) >= 2
        return True, (f"That works: {size} at {spacing:g} in carries about {carries:g} ft, and the span is "
                      f"{shed.width:g} ft." + (f" It's heavier than it needs: {least} at 16 in would do." if heavy
                                                 else ""))
    return False, (f"That floor would sag: {size} at {spacing:g} in carries about {carries:g} ft by the rule of thumb, "
                   f"and the span is {shed.width:g} ft. {least} at 16 in on center would carry it.")


_THICK_WORDS = {"three quarter": "3/4", "three-quarter": "3/4", "three quarters": "3/4", "five eighths": "5/8",
                "five-eighths": "5/8", "half inch": "1/2", "half an inch": "1/2", "one and an eighth": "1 1/8",
                "seven sixteenths": "7/16"}


def _judge_subfloor(words, shed, asked):
    """The subfloor: 3/4 in (23/32) over any spacing to 24 in, 5/8 in (19/32) only to 16 in, thinner never; a
    thickness past 1 1/4 in isn't a subfloor's."""
    spacing = float((re.search(r"joists at (\d+(?:\.\d+)?) in", asked) or [None, "16"])[1])
    text = (words or "").lower()
    for said, fraction in _THICK_WORDS.items():
        text = text.replace(said, fraction)
    text = re.sub(r"(\d)\s*-\s*(\d+/\d+)", r"\1 \2", text)
    found = re.search(r"(?:\b(\d)\s+)?\b(\d+/\d+)\b|\b(0?\.\d+)\b", text)
    if not found:
        return None
    thick = float(Fraction(found.group(2))) + int(found.group(1) or 0) if found.group(2) else float(found.group(3))
    named = (f"{found.group(1)} " if found.group(1) else "") + (found.group(2) or found.group(3))
    if thick > 1.25:
        return False, (f"{named} in is thicker than any subfloor: over joists at {spacing:g} in it's "
                       f"{'5/8 in (19/32)' if spacing <= 16 else '3/4 in (23/32)'} tongue and groove at the least.")
    least = 19 / 32 if spacing <= 16 else 23 / 32
    if thick >= least - 0.001:
        return True, (f"Good: {named} in over joists at {spacing:g} in. Glue it to the joists and screw or ring-shank "
                      "nail it, the tongue and groove across them, so it doesn't squeak.")
    return False, (f"Too thin: {named} in bounces between joists at {spacing:g} in. A subfloor's span rating has to "
                   f"cover the spacing: {'5/8 in (19/32)' if spacing <= 16 else '3/4 in (23/32)'} tongue and groove at "
                   "the least, glued and screwed.")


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
    """The door's header: doubled (never a single board), a size at least the rule of thumb's for the opening, and
    the jack studs (one a side to 6 ft, two past; more is never wrong, none always is)."""
    text = (words or "").lower()
    size = _size(text)
    if size is None:
        return None
    single = re.search(r"\b(?:a single|single|one|1|a)\s+2\s*x\s*\d+(?!'?s)\b", text) and \
        not re.search(r"\b(?:two|2|double|doubled|pair)\b[^,;]*2\s*x", text)
    jacks = re.search(r"\b(no|zero|0|one|two|three|1|2|3|single|double)\s+(?:jacks?|trimmers?)"
                      r"|\b(one|two|three|1|2|3|a|single|double)\s+(?:jack|trimmer)?s?\s*(?:studs?\s*)?(?:on each|each"
                      r"|a side|per side|on both)", text)
    count = None
    if jacks:
        word = jacks.group(1) or jacks.group(2)
        count = {"no": 0, "zero": 0, "0": 0, "one": 1, "1": 1, "a": 1, "single": 1, "two": 2, "2": 2, "double": 2,
                 "three": 3, "3": 3}[word]
    right, need = header_for(shed.door_in), 1 if shed.door_in <= 72 else 2
    size_ok = _SIZES.index(size) >= _SIZES.index(right)
    parts = []
    if single:
        parts.append(f"A header over a door in a bearing wall is doubled: two {right}s at the least, never one board")
    elif size_ok:
        parts.append(f"two {size}s work for a {say_inches(shed.door_in)} opening (with a 1/2 in plywood spacer "
                     "between them they make a 2x4 wall's 3 1/2 in; a 2x6 wall takes a third board or more spacer)")
    else:
        parts.append(f"A {size} header is too small for a {say_inches(shed.door_in)} opening holding up the rafters: "
                     f"two {right}s by the rule of thumb")
    if count is not None and count < need:
        parts.append(f"and it wants {need} jack stud{'s' if need > 1 else ''} each side under it" +
                     (": with none the header has nothing holding it up" if count == 0 else f", not {count}"))
    elif count is not None and count > need:
        parts.append(f"with {count} jacks a side, more than the {need} it needs, which is fine")
    elif count is None:
        parts.append(f"with {need} jack stud{'s' if need > 1 else ''} each side under it, beside a king stud")
    ok = not single and size_ok and (count is None or count >= need)
    return ok, ("Right: " if ok else "") + ", ".join(parts) + "."


def _judge_raise(words, shed, asked):
    """What holds a raised wall: temporary bracing (a diagonal brace staked or nailed off), and the bottom plate
    nailed down; a negated brace is wrong. None for words that don't answer it."""
    text = (words or "").lower()
    if not re.search(r"\bbrac\w*|\bkickers?\b|\bstakes?\b|\bprops?\b|\bsupports?\b|\bdiagonal|\bnail\w*|\bhold\w*"
                     r"|\bplumb\b|\blean\w*|\bnothing\b|\bscrews?\b|\b2\s*x\s*4s?\b", text):
        return None
    if re.search(r"\bbrac\w*|\bkickers?\b", text) and not _NEGATED.search(text):
        return True, ("Right: temporary diagonal braces, nailed to the wall and to a stake or the deck, hold it plumb "
                      "until the walls are tied together at the corners and the top plates lap. Nail the bottom plate "
                      "down first.")
    return False, ("The answer is bracing: a 2x4 run diagonally from high on the wall to a stake or the deck, on each "
                   "wall, until the corners are nailed and the double top plate laps them. A wall stood up without "
                   "a brace is how walls fall on people.")


def _judge_ties(words, shed, asked):
    """What stops rafters spreading the walls: ties low on them (rafter ties or ceiling joists in the lower third),
    or a structural ridge beam carried on posts; a collar tie up high, hurricane ties or sheathing don't. None for
    words that don't answer it."""
    text = (words or "").lower()
    if not re.search(r"\bties?\b|\btied\b|\bjoists?\b|\bcollars?\b|\bridge\b|\bbeam\b|\bstraps?\b|\bsheath\w*"
                     r"|\bgussets?\b|\bplates?\b", text):
        return None
    low = re.search(r"rafter ties?|ceiling joists?|ties? (?:low|across)|lower third|tie (?:beam|rod)s?", text)
    ridge = re.search(r"(?:structural|load-bearing|bearing) ridge|ridge beam", text) and re.search(r"\bposts?\b", text)
    collar_only = re.search(r"\bcollars?\b", text) and not re.search(r"not (?:a |the )?collar|no collar", text)
    if (low or ridge) and not (collar_only and not low and not ridge):
        said = ("Right: a structural ridge beam carried on posts to the ground takes the roof's weight, so the "
                "rafters don't push out." if ridge and not low else
                "Right: ties low on the rafters (ceiling joists or rafter ties in the lower third), nailed to the "
                "rafters and the plate, keep the rafters from pushing the walls apart.")
        return True, said + " Hurricane ties hold them down in wind; that's a different job."
    if collar_only:
        return False, ("Collar ties sit high and hold the ridge together; what stops the walls being pushed out is a "
                       "tie low on the rafters: ceiling joists or rafter ties in the lower third.")
    if re.search(r"hurricane", text):
        return False, ("Hurricane ties hold the rafters down in wind; what stops them pushing the walls apart is a tie "
                       "low on the rafters: ceiling joists or rafter ties in the lower third.")
    return False, ("Ties low on the rafters: ceiling joists or rafter ties in the lower third, nailed to each rafter "
                   "and the top plate. Without them (or a ridge beam on posts) a rafter roof pushes the walls apart.")


_UNDER = r"under|underneath|beneath|below|first"
_OVER = r"over|on top|above|outside"


def _judge_drip(words, shed, asked):
    """Drip edge: under the underlayment at the eaves, over it at the rakes, each word read with the place it's said
    with ("over at the rakes and under at the eaves" is right; "under both" isn't). None for words that don't answer
    it."""
    text = (words or "").lower().replace("eave ", "eaves ").replace("rake ", "rakes ")
    if not _only(text, r"under|underneath|beneath|below|first|over|top|above|outside|eaves?|rakes?|sides?|bottom|"
                       r"edges?|drip|underlayment|felt|paper|goes|both|places|ends?|gables?|along|there|but"):
        return None
    if not re.search(rf"\b(?:{_UNDER}|{_OVER})\b", text):
        return None
    where: dict = {}
    for part in re.split(r",|;|\band\b|\bbut\b|\bthen\b", text):
        word = "under" if re.search(rf"\b(?:{_UNDER})\b", part) else "over" if re.search(rf"\b(?:{_OVER})\b", part) \
            else None
        place = "eaves" if re.search(r"\beaves?\b|\bbottom\b", part) else "rakes" if re.search(
            r"\brakes?\b|\bsides?\b|\bgables?\b|\bends?\b", part) else None
        if word and re.search(r"\bboth\b", part):
            where.setdefault("eaves", word)
            where.setdefault("rakes", word)
        elif word and place:
            where.setdefault(place, word)
        elif word:
            where.setdefault("eaves" if "eaves" not in where else "rakes", word)  # said in the asked order
    if where.get("eaves") == "under" and where.get("rakes", "over") == "over":
        return True, ("Right: under at the eaves, so water running down the underlayment lands on the drip edge, and "
                      "over it at the rakes, so wind-blown rain can't get behind. Then the starter strip, then the "
                      "shingles from the bottom up.")
    return False, ("At the eaves it goes under the underlayment, so water on the underlayment runs off onto it; at the "
                   "rakes over the underlayment. Starter strip, then shingles, from the bottom up.")


def _judge_rafter(words, shed, asked):
    """A rafter's length: its run (given) times the slope factor, within 1/2 in (a worked answer read at its
    result)."""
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


def _ask_joists(shed, asked):
    """The joists' question."""
    return (f"The floor joists span the {shed.width:g} ft width. What size and spacing? Say it like \"2x8 at 16\".")


def _ask_subfloor(shed, asked):
    """The subfloor's question, with his joists' spacing in it (read back by the judge); 16 in when his answer gave
    none or a spacing that isn't one."""
    spacing, said = _spacing(asked or "")
    spacing = spacing if said and spacing in SPACING_FACTOR else 16.0
    return f"Over your joists at {spacing:g} in on center, what thickness of subfloor?"


_SIZE_WORDS = r"2x\d+s?|two|by|fours?|sixes|eights?|tens?|twelves?|joists?|on|center|centre|oc|o\.c\.?|spaced|spacing|" \
              r"every|inch|inches|in|ft|feet|foot|apart|twenty|sixteen|nineteen|board|boards|lumber"
STEPS: tuple[Step, ...] = (
    Step("square", "Square the floor", ("chalk_layout", "Laying out with a chalk line and 3-4-5"),
         lambda s, a: (f"The floor frame is {s.width:g} by {s.length:g} ft. What should both diagonals measure when "
                       "it's square?"),
         "the square root of width squared plus length squared; or 3-4-5 on a corner", _judge_square, _LENGTH_WORDS),
    Step("joists", "Floor joists", ("lumber", "Lumber: nominal sizes and the crown"), _ask_joists,
         "the rule of thumb at 16 in: 2x6 about 8 1/2 ft, 2x8 11 1/2, 2x10 13 1/2, 2x12 16", _judge_joists,
         _SIZE_WORDS),
    Step("subfloor", "Subfloor", ("lumber", "Lumber: nominal sizes and the crown"), _ask_subfloor,
         "5/8 in (19/32) tongue and groove to 16 in on center, 3/4 in (23/32) to 24", _judge_subfloor,
         r"in|inch|inches|thick|plywood|osb|tongue|groove|t&g|t-and-g|advantech|sheathing|subfloor|sheets?|glued|"
         r"screwed|nailed|three|quarters?|five|eighths?|half|one|seven|sixteenths?|-"),
    Step("studs", "Cut the studs", ("wall_parts", "The parts of a framed wall"),
         lambda s, a: (f"The walls are {say_inches(STUD_WALL_IN)} from the subfloor to the top of the top plates, "
                       "with one bottom plate and two top plates. How long are the studs?"),
         "take three plates of 1 1/2 in off the height", _judge_studs, _LENGTH_WORDS + r"|less|minus|plates?"),
    Step("header", "The door's header", ("wall_parts", "The parts of a framed wall"),
         lambda s, a: (f"The door's rough opening is {say_inches(s.door_in)} wide, in a wall that holds up the "
                       "rafters. What header, and how many jack studs each side?"),
         "doubled: 2x6 to 4 ft, 2x8 to 5 ft, 2x10 to 6 1/2 ft; one jack a side to 6 ft", _judge_header,
         _SIZE_WORDS + r"|header|headers|double|doubled|pair|single|one|three|no|zero|jacks?|trimmers?|studs?|kings?|"
         r"side|sides|per|each|both|spacer|plywood|built-up|nailed|together|under|it|beside|over|door"),
    Step("raise", "Raise the walls", ("build_raise", "Building and raising a wall"),
         lambda s, a: ("You've framed the first wall flat on the deck and stood it up. Before the other walls and the "
                       "roof, what holds it plumb and keeps it from falling?"),
         "something temporary, run diagonally", _judge_raise),
    Step("rafter", "Cut a rafter", ("cut_list", "Cutting to a cut list"),
         lambda s, a: (f"The roof is {PITCH}/12. A rafter's run is {say_inches(rafter_run_in(s))} (half the width, "
                       f"less half the ridge board, plus a {OVERHANG_IN} in overhang). How long is the rafter along "
                       "its line?"),
         f"the run times the slope factor: the square root of (144 + {PITCH} squared), over 12", _judge_rafter,
         _LENGTH_WORDS + r"|run|slope|factor|pitch|squared|root"),
    Step("ties", "Tie the rafters", ("build_raise", "Building and raising a wall"),
         lambda s, a: ("The rafters are up and braced. What keeps them from pushing the walls apart?"),
         "something low on the rafters, across the building", _judge_ties),
    Step("drip", "Dry it in", ("", ""),
         lambda s, a: ("Roofing at the eaves: does the drip edge go under or over the underlayment, and at the "
                       "rakes?"),
         "think where the water runs", _judge_drip),
)
_HEAD = re.compile(r"Framing sim \((?P<w>\d+(?:\.\d+)?) x (?P<l>\d+(?:\.\d+)?) (?P<kind>shed|deck|wall)\), step (?P<n>\d+) of "
                   r"(?P<of>\d+), (?P<right>\d+) right so far: (?P<rest>.*)$", re.S)
_DONE = re.compile(r"Framing sim done \((?P<w>\d+(?:\.\d+)?) x (?P<l>\d+(?:\.\d+)?) (?P<kind>shed|deck|wall)\)")
_STOPPED = "Framing sim stopped"
LOOK_BACK = 8  # her messages looked back through for a run's step, past her replies to other things


def head(shed: Shed, n: int, right: int) -> str:
    """The line a step starts with: where he is (the structure, its kind and size, the step of its steps), for the
    next turn to read back."""
    return f"Framing sim ({shed.title}), step {n} of {len(steps_for(shed))}, {right} right so far: "


def ask(shed: Shed, n: int, right: int, before: str = "") -> str:
    """Step n (1-based) said: its head, title and question (`before` is the previous step's question, which the
    subfloor's reads its spacing from, or his answer)."""
    step = steps_for(shed)[n - 1]
    return head(shed, n, right) + f"{step.title}. " + step.ask(shed, before)


def _where(conversation) -> Optional[dict]:
    """Where a run stands, from her messages, newest first, looking past her replies to other things (up to
    `LOOK_BACK`): {kind: "step", shed, n, right, asked, latest} for a step, {kind: "done", shed, latest} after a
    finish; None after a stop, or with no run. `latest` is whether it's her last message."""
    seen = 0
    for message in reversed(list(getattr(conversation, "messages", None) or [])):
        if getattr(message, "role", "") != "assistant":
            continue
        text = str(getattr(message, "content", "") or "")
        latest = seen == 0
        seen += 1
        if text.startswith(_STOPPED):
            return None
        done = _DONE.search(text)
        at = text.rfind("Framing sim (")
        found = _HEAD.match(text[at:]) if at >= 0 else None
        if done and (not found or done.start() > at):
            return {"kind": "done", "shed": Shed(float(done["w"]), float(done["l"]), done["kind"]), "latest": latest}
        if found:
            n = int(found["n"])
            shed = Shed(float(found["w"]), float(found["l"]), found["kind"])
            if not 1 <= n <= len(steps_for(shed)):
                return None  # a garbled step: no run to follow
            return {"kind": "step", "shed": shed, "n": n,
                    "right": min(int(found["right"]), n - 1), "asked": found["rest"], "latest": latest}
        if seen >= LOOK_BACK:
            return None
    return None


# a start names the sim ("simulate", "sim", "simulator") with a build word, or "framing sim"; never a question about
# one ("did I finish the framing sim?") or another sim ("sim city building game", "simulate the pot lab")
_START = re.compile(r"\bsimulat\w*\b.*\b(?:build\w*|fram\w*|frame)\b|\b(?:build\w*|fram\w*|frame)\b.*\bsim(?:ulat\w*"
                    r"|ulator)?\b|\bframing sim\b")
_NOT_A_START = re.compile(r"^(?:did|have|has|was|were|is|when|how many|how long|what was)\b|\bsim ?city\b|\blab\b"
                          r"|\bgreenhouse\b|\bcircuit\b|\bgame\b|\bbackup\b|\bmy score\b|slide ?deck|\bcards?\b|shuffl\w*"
                          r"|presentation|powerpoint|\bdeck of\b")
_SIZE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:by|x)\s*(\d+(?:\.\d+)?)")
_CONTROL = {"stop": r"stop(?: it| the| this)?(?: framing)?(?: sim(?:ulation|ulator)?)?|quit|cancel|never ?mind|end "
                    r"(?:it|the sim)|that's enough|i'm done|enough",
            "restart": r"start (?:it )?over|restart(?: it| the sim)?|start again|from the top",
            "hint": r"hint|help|a hint|give me a hint|hint please|i don't know|i dont know|no idea|not sure|i'm not "
                    r"sure|idk",
            "skip": r"skip(?: it| this(?: one)?)?|pass|next|next one",
            "repeat": r"repeat(?: that| it| the question)?|say (?:that|it) again|what was the question|again|come again"}
# words that open another request, never an answer: those go on to the rest of her and the step waits
_IDIOM = re.compile(r"screw it|nail(?:ed)? it(?: down)?|forget it|whatever|i'm at work|that works for me|deck the halls")
_OTHER = re.compile(r"^(?:remind|set|add|play|turn|open|show|call|text|send|schedule|order|buy|log|put|search|find|look"
                    r"|check|what|what's|whats|when|where|who|how|why|can|could|would you|will you|tell me|please|"
                    r"i spent|i bought|i paid|i got|i need|i want|thanks|thank you|cool|great|nice|lol|good "
                    r"(?:morning|night|evening|afternoon)|hi|hello|hey)\b")


def wall_size(words: str) -> tuple[float, float]:
    """Pure logic. A house wall's height and length from his words: "9 ft tall", "a wall 20 ft long", "a 24 ft
    garage wall" (over 10 ft before "wall" is its length; 8 to 10 its height, as in "9 foot walls"), "9 by 20"; a
    board size ("a 2x6 wall") is never its size. 9 ft tall and 16 ft long when unsaid."""
    text = re.sub(r"\b2\s*x\s*(?:4|6|8|10|12)\b", " ", (words or "").lower())
    height, length = 9.0, 16.0
    size = _SIZE.search(text)
    if size:
        a, b = float(size.group(1)), float(size.group(2))
        return min(a, b), max(a, b)
    tall = re.search(r"\b(\d{1,2})\s*(?:ft|feet|foot|')\s*(?:tall|high)\b", text)
    long = re.search(r"\b(\d{1,2})\s*(?:ft|feet|foot|')\s*long\b", text)
    before = re.search(r"\b(\d{1,2})\s*(?:ft|feet|foot|'|-foot|-ft)?\s*(?:[a-z]+ ){0,2}walls?\b", text)
    if tall:
        height = float(tall.group(1))
    if long:
        length = float(long.group(1))
    if before and not (tall and before.start() == tall.start()) and not (long and before.start() == long.start()):
        n = float(before.group(1))
        if n <= 10 and not tall:
            height = n
        elif n > 10 and not long:
            length = n
    return height, length


def start(words: str) -> str:
    """A new run from his words' kind (a deck when he says one and no shed, a house wall when he says "wall" and no
    shed, never a retaining, stone or block wall and never "a house with 9 ft walls", else a shed; a wall's height from "9 ft tall", its length from "a 16 ft wall") and size (10 x 12 when none is
    said; a shed's short side is the span, a deck's first number how far out it goes unless only the second fits),
    or why not: a house, or a size out of the kind's range."""
    kind = "deck" if re.search(r"\bdecks?\b", words or "") and not re.search(r"\bsheds?\b", words or "") else "shed"
    if kind == "shed" and re.search(r"\bwalls?\b", words or "") and not re.search(r"\bsheds?\b", words or ""):
        kind = "wall"  # "simulate framing a 16 ft house wall"
    if kind == "wall" and re.search(r"\b(?:retaining|stone|block|brick|garden|concrete|privacy) walls?\b", words or ""):
        return ("The framing sim frames a wood-framed house wall; a retaining, stone or block wall is a different build "
                "(it holds back soil or stands on its own footing). Try \"simulate framing a 16 ft house wall\".")
    if kind == "wall" and re.search(r"\b(?:house|home|cabin)\b(?! wall)", words or ""):
        kind = "shed"  # "a house with 9 ft walls" is a house: said as one below
    if kind == "shed" and re.search(r"\b(?:house|home|cabin|garage|barn)\b", words or ""):
        return ("The framing sim builds sheds and decks for now; a house's frame is bigger work it doesn't do yet. Say "
                "\"simulate building a 12 by 16 shed\" or \"... deck\" to build one, or ask what a house needs (\"what "
                "do I need to build a 24 by 32 house?\").")
    found = _SIZE.search(words or "")
    width, length = (float(found.group(1)), float(found.group(2))) if found else (10.0, 12.0)
    if kind == "wall":
        width, length = wall_size(words or "")
    elif kind == "shed" or width > LIMITS["deck"][0] >= length:
        width, length = min(width, length), max(width, length)  # a deck's first number is how far out it goes
    most_wide, most_long = LIMITS[kind]
    if not (LEAST[kind] <= width <= most_wide and 6 <= length <= most_long):
        if kind == "wall":
            return ("The framing sim frames a house wall 8, 9 or 10 ft tall and up to 24 ft long. Try \"simulate framing "
                    "a 16 ft house wall\".")
        return (f"The framing sim builds a {kind} from 6 to {most_wide} ft {'out' if kind == 'deck' else 'wide'} and up "
                f"to {most_long} ft long; bigger needs beams and engineering it doesn't do yet. Try \"simulate building "
                f"a 12 by 16 {kind}\".")
    shed = Shed(width, length, kind)
    verb = "build" if kind == "deck" else "frame"
    where = (f" ({width:g} ft out from the house, {length:g} ft along it)" if kind == "deck" else
             f" ({width:g} ft tall, {length:g} ft long, 2x6, with a window)" if kind == "wall" else "")
    article = "an" if re.match(r"(?:8|11|18)\b", shed.title) else "a"
    return (f"Let's {verb} {article} {shed.title}{where}, in the order a builder works: {len(steps_for(shed))} steps, each one a "
            "number or a choice the real build needs. Answer each, or say \"hint\", \"skip\", \"start over\" or \"stop "
            "the sim\". These are rules of thumb, not a code approval.\n\n" + ask(shed, 1, 0))


def _finish(context, shed: Shed, right: int) -> str:
    """The end of a run (a shed's, a deck's or a house wall's): the score, the run logged as carpentry practice when he's started the
    course (never a check's pass), and the offer to make the real build a mission."""
    count = len(steps_for(shed))
    built = {"deck": "built, guarded and with its stairs", "wall": "framed, sheathed and wrapped"}.get(
        shed.kind, "framed and dried in")
    said = f"Framing sim done ({shed.title}): {built}, {right} of {count} right."
    book = getattr(context, "paths", None)
    try:
        from core import paths

        program = paths.program_of(context, "carpentry") if book is not None else None
        if program is not None and book.path("carpentry") is not None:
            book.log_practice(program, 15, f"framing sim: {shed.title}, {right} of {count} right")
            said += " Logged 15 minutes of carpentry practice; a sim run is practice, never a check's pass."
        elif program is not None:
            said += " Start the carpentry course (\"start the carpentry course\") and runs like this count as practice."
    except Exception:
        pass
    if right < count:
        said += " Run it again any time; the ones you missed are the lessons to read."
    return said + (" Say \"make it a mission\" to put the real build's steps into Missions with these numbers, or \"what "
                   f"do I need to build a {shed.width:g} by {shed.length:g} {shed.kind}?\" for its materials.")


def mission_steps(shed: Shed) -> list[str]:
    """The real build's steps, in the sim's order, each with this shed's own numbers (a deck's from core/deck_sim, a
    house wall's from core/wall_sim)."""
    if shed.kind == "deck":
        from core import deck_sim

        return deck_sim.mission_steps(shed)
    if shed.kind == "wall":
        from core import wall_sim

        return wall_sim.mission_steps(shed)
    least = next((s for s in _SIZES if joist_span(s, 16) >= shed.width), "")
    need = 1 if shed.door_in <= 72 else 2
    return [
        f"Lay out the floor frame and square it: both diagonals {say_inches(math.hypot(shed.width, shed.length) * 12)}",
        f"Frame the floor: {least} joists at 16 in on center, crowns up, with rim joists",
        "Glue and screw the subfloor: 3/4 in (23/32) tongue and groove, across the joists",
        f"Cut the studs: {say_inches(STUD_WALL_IN - PLATES_IN)} (or buy precuts)",
        f"Frame the walls, the door's header two {header_for(shed.door_in)}s over {need} jack stud"
        f"{'s' if need > 1 else ''} a side",
        "Raise each wall and brace it plumb, then lap the double top plate at the corners",
        f"Cut a pattern rafter ({say_inches(rafter_run_in(shed) * slope_factor())} at {PITCH}/12), check it, cut the rest",
        "Set the ridge and rafters, with rafter ties low on them and hurricane ties at the plate",
        "Sheathe the roof, drip edge under the underlayment at the eaves and over it at the rakes, then shingle",
    ]


def make_mission(context, shed: Shed) -> str:
    """"Make it a mission" after a run, by voice: `_add_mission` inside an undo record, so "undo that" takes it
    back."""
    from core import undo_log
    from core.person_settings import person_id

    if getattr(context, "missions", None) is None:
        return "Missions aren't on this MIA."
    with undo_log.recording("framing_mission", person_id(context)) as change:
        said = _add_mission(context, shed)
    undo = getattr(context, "undo", None)
    if undo is not None and said.startswith("Made"):
        undo.add(change)
    return said


def _add_mission(context, shed: Shed) -> str:
    """The mission itself (`make_mission` by voice, `framing.mission` from the screen): "Build the 10 x 12 shed"
    with the real build's steps as its objectives, his own; an open one of that name is said, not doubled."""
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        return "Missions aren't on this MIA."
    name = f"Build the {shed.title}"
    if any(m.name == name and getattr(m, "status", "") not in ("completed", "abandoned")
           for m in missions.all_missions()):
        return f"\"{name}\" is already in your Missions."
    mission = missions.add_mission(name, icon="\U0001F528", profile_id=person_id(context),
                                   summary=(f"The real build, in the order a builder works, with this {shed.kind}'s "
                                            "numbers. Rules of thumb: check the span tables, your local code and "
                                            "whether it needs a permit."))
    steps = mission_steps(shed)
    for step in steps:
        missions.add_objective(mission.mission_id, step, "tally", 1)
    return f"Made the mission \"{name}\" with {len(steps)} steps, one for each step of the build, in Missions."


_MAKE_IT = re.compile(r"(?:yes,? |sure,? |ok(?:ay)?,? |please )?(?:make (?:it|that|this|the build|the shed|the deck|the wall) (?:a |into a )?"
                      r"missions?|add it to (?:my )?missions|put it in (?:my )?missions)(?: please)?")
_YES = re.compile(r"yes|yeah|yep|sure|ok|okay|please|do it|go ahead|sounds good")


def answer(context, where: dict, words: str) -> Optional[str]:
    """His words as the answer to the step he's on (or a control: hint, skip, repeat, start over, stop), and the next
    step (the subfloor's question takes his joists' spacing only from a right answer); None when the words aren't an
    answer to it (another request, an idiom like "screw it", anything its judge can't read: the rest of her answers
    it, and the step waits)."""
    shed, n, right, asked = where["shed"], where["n"], where["right"], where["asked"]
    steps = steps_for(shed)
    step = steps[n - 1]
    text = " ".join((words or "").lower().replace("’", "'").split()).strip(" .!")
    if re.fullmatch(_CONTROL["stop"], text):
        return f"{_STOPPED} at step {n} of {len(steps)}, {right} right. Say \"framing sim\" to start again."
    if re.fullmatch(_CONTROL["restart"], text):
        return f"Starting the {shed.title} over.\n\n" + ask(shed, 1, 0)
    if re.fullmatch(_CONTROL["hint"], text):
        return head(shed, n, right) + f"Hint: {step.hint}. " + step.ask(shed, asked)
    if re.fullmatch(_CONTROL["repeat"], text):
        return head(shed, n, right) + f"{step.title}. " + step.ask(shed, asked)
    if re.fullmatch(_CONTROL["skip"], text):
        verdict, ok = f"Skipped: {step.title}.", False
    else:
        if _OTHER.match(text) or text.endswith("?") or (step.words and not _only(text, step.words)):
            return None
        judged = None if _IDIOM.fullmatch(text) else step.judge(words, shed, asked)
        if judged is None:
            return None  # not an answer to this step: the rest of her answers it, and the step waits
        ok, verdict = judged
        if not ok and step.lesson[0]:
            verdict += f" (The carpentry course's lesson on this: {step.lesson[1]}.)"
    right += 1 if ok else 0
    if n >= len(steps):
        return verdict + "\n\n" + _finish(context, shed, right)
    return verdict + "\n\n" + ask(shed, n + 1, right, words if steps[n].key == "subfloor" and ok else "")


def reply(context, conversation, words: str) -> Optional[str]:
    """The code route: a run started ("simulate building a 10 by 12 shed", "... a 12 by 16 deck", "framing sim"; a new
    start mid-run starts over), his answer to the step a recent message of hers asked (looking past her replies to other things), or
    "make it a mission" after a finish ("yes" too, right after it); None for other words."""
    text = " ".join((words or "").lower().replace("’", "'").split()).strip(" .!?")
    if _START.search(text) and not _NOT_A_START.search(text) and \
            re.search(r"\b(?:shed|deck|framing|frame|wall|structure|building|house|home|cabin|garage|barn)\b", text):
        return start(text)
    where = _where(conversation)
    if where is None:
        return None
    if where["kind"] == "done":
        if _MAKE_IT.fullmatch(text) or (where["latest"] and _YES.fullmatch(text)):
            return make_mission(context, where["shed"])
        return None
    return answer(context, where, words)


# ------------------------------------------------------------------ the screen (web/framing.html)


def shed_for(width, length, kind: str = "shed") -> Shed:
    """A shed, a deck or a house wall from the screen's sizes (a shed's short side the span; a deck's width as given,
    how far out it goes; a wall's width its height, 8 to 10 ft; each to the half foot); ValueError for a kind it doesn't build, or a size that isn't a number or is
    outside the kind's range (`LIMITS`)."""
    if kind not in KINDS:
        raise ValueError("The framing sim builds a shed, a deck or a house wall.")
    try:
        width, length = float(width), float(length)
    except (TypeError, ValueError):
        raise ValueError("Give the shed's width and length in feet.") from None
    if not (math.isfinite(width) and math.isfinite(length)):
        raise ValueError("Give the shed's width and length in feet.")
    if kind == "shed":
        width, length = min(width, length), max(width, length)  # a deck's width is how far out it goes, as labelled
    width, length = round(width * 2) / 2, round(length * 2) / 2  # to the half foot
    if kind == "wall":
        width = float(round(width))  # a wall stands 8, 9 or 10 ft: the precut stud's own heights
    most_wide, most_long = LIMITS[kind]
    if kind == "wall" and not (8 <= width <= 10 and 6 <= length <= most_long):
        raise ValueError("The framing sim frames a house wall 8, 9 or 10 ft tall and up to 24 ft long.")
    if not (LEAST[kind] <= width <= most_wide and 6 <= length <= most_long):
        raise ValueError(f"The framing sim builds a {kind} from 6 to {most_wide} ft wide and up to {most_long} ft long.")
    return Shed(width, length, kind)


def run(width, length, answers, kind: str = "shed") -> dict:
    """The screen's run: his answers so far (one a step, "skip" to skip one), each judged as by voice, then the next
    question and the frame drawn for the steps done. Pure: the page keeps the answers, nothing here is kept.
    {shed, steps: [{n, title, answer, ok, verdict, lesson}], next: {n, title, question, hint} or None, right, done,
    of, unread, drawing}. Words that aren't an answer to their step (another request, a question, words the step
    doesn't use; the voice path's own test, `_is_answer`) stop the replay there, with `unread` saying so: the page
    drops them."""
    shed = shed_for(width, length, kind)
    STEPS = steps_for(shed)  # noqa: N806 (the kind's own)
    steps, right, unread = [], 0, ""
    for n, said in enumerate(list(answers or [])[:len(STEPS)], 1):
        step = STEPS[n - 1]
        question = step.ask(shed, _subfloor_before(steps) if step.key == "subfloor" else "")
        text = " ".join(str(said or "").lower().replace("’", "'").split()).strip(" .!")
        if re.fullmatch(_CONTROL["skip"], text):
            ok, verdict = False, f"Skipped: {step.title}."
        else:
            judged = step.judge(str(said or ""), shed, question) if _is_answer(step, text) else None
            if judged is None:
                unread = (f"\"{str(said)[:60]}\" isn't an answer to \"{step.title}\": say it like the question asks, "
                          "or press Skip.")
                break
            ok, verdict = judged
        right += 1 if ok else 0
        steps.append({"n": n, "title": step.title, "answer": str(said)[:200], "ok": ok, "verdict": verdict,
                      "lesson": step.lesson[1] if not ok else ""})
    done = len(steps) == len(STEPS)
    following = None
    if not done:
        n = len(steps) + 1
        step = STEPS[n - 1]
        following = {"n": n, "title": step.title, "hint": step.hint,
                     "question": step.ask(shed, _subfloor_before(steps) if step.key == "subfloor" else "")}
    return {"shed": {"width": shed.width, "length": shed.length, "title": shed.title, "kind": shed.kind},
            "steps": steps,
            "next": following, "right": right, "of": len(STEPS), "done": done, "unread": unread,
            "drawing": drawing(shed, len(steps), steps),
            "note": "Rules of thumb, not a code approval: a real building is checked against the span tables and "
                    "the local code."}


def _subfloor_before(steps: list) -> str:
    """What the subfloor's question reads its spacing from: his joists answer when it was right, else nothing (the
    joists that would carry it are at 16 in, and that's what's drawn)."""
    return steps[1]["answer"] if len(steps) > 1 and steps[1]["ok"] else ""


def _is_answer(step: Step, text: str) -> bool:
    """Pure logic. Whether words could be an answer to a step at all: not another request, not a question, and only
    the step's own words (`Step.words`)."""
    return not (_OTHER.match(text) or text.endswith("?") or (step.words and not _only(text, step.words)))


def _joists_used(shed: Shed, said: str, ok: bool) -> tuple[str, float, bool]:
    """The joists the drawing shows: (size, spacing, his): his when they were right, else the rule of thumb's."""
    size = _size(said or "")
    spacing, given = _spacing(said or "")
    spacing = spacing if given and spacing in SPACING_FACTOR else 16.0
    if ok and size and joist_span(size, spacing) >= shed.width:
        return size, spacing, True
    return next((s for s in _SIZES if joist_span(s, 16) >= shed.width), "2x12"), 16.0, False


_DEPTH = {"2x4": 3.5, "2x6": 5.5, "2x8": 7.25, "2x10": 9.25, "2x12": 11.25}
DOOR_HEIGHT_IN = 82.5  # a door's rough opening, from the subfloor


def drawing(shed: Shed, upto: int, steps: list) -> dict:
    """The frame as it stands after `upto` steps, to scale in inches (a deck's is core/deck_sim.drawing, a house
    wall's core/wall_sim.drawing), in three views: the floor plan (x along the
    length, y across the width), the side wall that carries the rafters, with the door (x along the length, y up),
    and the gable end (x across the width, y up). What he answered right is what's drawn (his joists, his header and
    jacks, a ridge beam on posts); a wrong answer draws the rule of thumb's, and the label says so. Each part is
    {kind: line|rect, role, step, x1, y1, x2, y2 | x, y, w, h}; the page only scales and draws them."""
    if shed.kind == "deck":
        from core import deck_sim

        return deck_sim.drawing(shed, upto, steps)
    if shed.kind == "wall":
        from core import wall_sim

        return wall_sim.drawing(shed, upto, steps)
    L, W, H = shed.length * 12, shed.width * 12, STUD_WALL_IN
    plan, side, end = [], [], []
    said = {s["n"]: s for s in steps}

    def line(view, role, step, x1, y1, x2, y2):
        """A line part, kept when its step is done."""
        if step <= upto:
            view.append({"kind": "line", "role": role, "step": step, "x1": round(x1, 2), "y1": round(y1, 2),
                         "x2": round(x2, 2), "y2": round(y2, 2)})

    def rect(view, role, step, x, y, w, h):
        """A rectangle part, kept when its step is done."""
        if step <= upto and w > 0 and h > 0:
            view.append({"kind": "rect", "role": role, "step": step, "x": round(x, 2), "y": round(y, 2),
                         "w": round(w, 2), "h": round(h, 2)})

    # ---- the floor plan: joists along the length at the spacing, the last at the end, sheets jointed on joists
    rect(plan, "outline", 1, 0, 0, L, W)
    line(plan, "diagonal", 1, 0, 0, L, W)
    line(plan, "diagonal", 1, 0, W, L, 0)
    joists = said.get(2, {})
    size, spacing, his = _joists_used(shed, joists.get("answer", ""), joists.get("ok", False))
    xs, x = [], 0.0
    while x < L - 3:  # a joist only where it clears the end joist
        xs.append(x)
        x += spacing
    xs.append(L - 1.5)
    for x in xs:
        rect(plan, "joist", 2, x, 0, 1.5, W)
    rect(plan, "rim", 2, 0, 0, L, 1.5)
    rect(plan, "rim", 2, 0, W - 1.5, L, 1.5)
    centers = [x + 0.75 for x in xs[1:-1]]
    for row in range(math.ceil(W / 48)):  # 4x8 sheets across the joists, each joint on a joist, rows staggered
        y, start = row * 48.0, 0.0
        reach = 48.0 if row % 2 else 96.0
        while start < L - 0.01:
            stops = [c for c in centers if start + 0.01 < c <= start + reach]
            stop = L if start + reach >= L - 0.01 or not stops else stops[-1]
            rect(plan, "sheet", 3, start, y, stop - start, min(48.0, W - y))
            start, reach = stop, 96.0
    plan_label = f"Floor plan, {shed.length:g} x {shed.width:g} ft"
    if upto >= 2:
        plan_label += f": {size} joists at {spacing:g} in" + ("" if his else ", the ones that would carry it")
    # ---- the side wall: the door in the wall that carries the rafters
    header_said = said.get(5, {})
    door = shed.door_in
    header = _size(header_said.get("answer", "")) if header_said.get("ok") else None
    header = header if header and _SIZES.index(header) >= _SIZES.index(header_for(door)) else header_for(door)
    jacks = 1 if door <= 72 else 2
    count = re.search(r"\b(two|2|three|3|double)\s+(?:jacks?|trimmers?)|\b(two|2|three|3)\s+(?:jack )?(?:studs? )?(?:on "
                      r"each|each|a side|per side)", header_said.get("answer", "").lower()) if header_said.get("ok") \
        else None
    if count:
        jacks = max(jacks, {"two": 2, "2": 2, "double": 2, "three": 3, "3": 3}[count.group(1) or count.group(2)])
    left = round((L - door) / 2 * 2) / 2  # the opening near the middle of the wall
    rect(side, "plate", 4, 0, 0, left, 1.5)  # the bottom plate is cut out of the doorway
    rect(side, "plate", 4, left + door, 0, L - left - door, 1.5)
    rect(side, "plate", 4, 0, H - 3, L, 3)
    opening = (left - 1.5 * jacks - 1.5, left + door + 1.5 * jacks + 1.5)  # kings' outer faces
    x = 0.0
    while x < L - 3:
        if x + 1.5 <= opening[0] or x >= opening[1]:
            rect(side, "stud", 4, x, 1.5, 1.5, H - 4.5)
        x += 16
    rect(side, "stud", 4, L - 1.5, 1.5, 1.5, H - 4.5)
    rect(side, "king", 5, opening[0], 1.5, 1.5, H - 4.5)
    rect(side, "king", 5, opening[1] - 1.5, 1.5, 1.5, H - 4.5)
    for j in range(jacks):
        rect(side, "jack", 5, left - 1.5 * (j + 1), 1.5, 1.5, DOOR_HEIGHT_IN - 1.5)
        rect(side, "jack", 5, left + door + 1.5 * j, 1.5, 1.5, DOOR_HEIGHT_IN - 1.5)
    depth = _DEPTH[header]
    rect(side, "header", 5, left - 1.5 * jacks, DOOR_HEIGHT_IN, door + 3 * jacks, depth)
    for cx in [c for c in range(int(opening[0]) + 16, int(opening[1]) - 1, 16)]:
        if DOOR_HEIGHT_IN + depth < H - 3:
            rect(side, "cripple", 5, cx, DOOR_HEIGHT_IN + depth, 1.5, H - 3 - DOOR_HEIGHT_IN - depth)
    line(side, "brace", 6, L * 0.2, H - 6, L * 0.2 - 72, -12)
    side_label = (f"Side wall, {shed.length:g} ft, the door {say_inches(door)} wide: two {header}s over {jacks} jack"
                  f"{'s' if jacks > 1 else ''} a side" if upto >= 5 else f"Side wall, {shed.length:g} ft")
    # ---- the gable end: the end wall, rafters to the ridge, the tie low on them (or a ridge beam on posts)
    rect(end, "plate", 4, 0, 0, W, 1.5)
    rect(end, "plate", 4, 0, H - 3, W, 3)
    x = 0.0
    while x < W - 3:
        rect(end, "stud", 4, x, 1.5, 1.5, H - 4.5)
        x += 16
    rect(end, "stud", 4, W - 1.5, 1.5, 1.5, H - 4.5)
    rise = (W / 2) * PITCH / 12
    tail = OVERHANG_IN
    for sign in (1, -1):
        x0 = W / 2 - sign * (W / 2 + tail)
        line(end, "rafter", 7, x0, H - tail * PITCH / 12, W / 2, H + rise)
    ties = said.get(8, {})
    beam = ties.get("ok") and re.search(r"ridge beam|structural ridge", ties.get("answer", "").lower())
    if beam:
        rect(end, "ridge", 7, W / 2 - 1.75, H + rise - 11.25, 3.5, 11.25)
        rect(end, "post", 8, W / 2 - 1.75, 1.5, 3.5, H + rise - 11.25 - 1.5)
    else:
        rect(end, "ridge", 7, W / 2 - 0.75, H + rise - 7.25, 1.5, 7.25)
        tie_y = H + rise * 0.25  # in the lower third of the rafters' rise
        line(end, "tie", 8, (W / 2) * 0.25, tie_y, W - (W / 2) * 0.25, tie_y)
    for sign in (1, -1):
        x0 = W / 2 - sign * (W / 2 + tail)
        line(end, "roof", 9, x0, H - tail * PITCH / 12 + 2, W / 2, H + rise + 2)
    end_label = f"Gable end, {shed.width:g} ft, {PITCH}/12" + (": a ridge beam on posts" if beam else "")
    return {"plan": {"w": L, "h": W, "parts": plan, "label": plan_label},
            "side": {"w": L, "h": H, "below": 12, "parts": side, "label": side_label},
            "end": {"w": W, "h": H + rise + 4, "below": 0, "parts": end, "label": end_label}}


# ------------------------------------------------------------------ the mission as an action (the screen's button)


def _describe_mission(context, params) -> str:
    """The approval sentence for `framing.mission`; ActionError for a shed out of the sim's range, no missions, or
    an open mission for this shed already there (never a card that would only say so)."""
    from core.actions import ActionError

    try:
        shed = shed_for(params.get("width"), params.get("length"), str(params.get("kind") or "shed"))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    missions = getattr(context, "missions", None)
    if missions is None:
        raise ActionError("Missions aren't on this MIA.")
    if _open_mission(missions, shed):
        raise ActionError(f"\"Build the {shed.title}\" is already in your Missions.")
    return f"Make the mission \"Build the {shed.title}\": the real build's {len(mission_steps(shed))} steps with its numbers"


def _do_mission(context, params) -> str:
    """Does `framing.mission` (the contract keeps its undo); ActionError when the mission was made meanwhile."""
    from core.actions import ActionError

    try:
        shed = shed_for(params.get("width"), params.get("length"), str(params.get("kind") or "shed"))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    if getattr(context, "missions", None) is not None and _open_mission(context.missions, shed):
        raise ActionError(f"\"Build the {shed.title}\" is already in your Missions.")
    return _add_mission(context, shed)


def _open_mission(missions, shed: Shed) -> bool:
    """Whether an open mission to build this shed is already there."""
    name = f"Build the {shed.title}"
    return any(m.name == name and getattr(m, "status", "") not in ("completed", "abandoned")
               for m in missions.all_missions())


def _register_actions() -> None:
    """Puts `framing.mission` on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["framing.mission"] = ActionType("framing.mission", "Make It a Mission",
                                                 {"width": "the width (the span), ft", "length": "its length, ft",
                                                  "kind": "shed or deck"},
                                                 _describe_mission, _do_mission)


_register_actions()
