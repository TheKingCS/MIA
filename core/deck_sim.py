"""
core.deck_sim
===============

The framing sim's deck (the house plan's step 3, more structures; Zac, 2026-11-28: "simulation for building
structures and projects ... sizing and materials and assembly"). A deck against the house, `width` ft out from it
(the joists' span) and `length` ft along it, its surface `DECK_HEIGHT_IN` above the ground, judged step by step in
code the way core/frame_sim.py judges a shed: the footings below the frost line, the posts, the joists for the span,
5/4 decking on the diagonal, what holds the ledger to the house, what keeps water out behind it, how the joists meet
the ledger, the guard, its balusters, and the stair's risers. The machinery (reading his words, where he is, hint,
skip, the screen, the mission) is core/frame_sim.py's; this holds the deck's steps, its drawing and its mission.

**Unsafe is never right**: a negated hanger, flashing or guard ("hangers aren't needed", "no flashing, just caulk",
"no, 36"), a ledger into brick veneer or siding, deck screws or glue on a ledger, all judged wrong with why. Each step
has the words an answer to it uses, so "need more nails" or "I'm at work" goes on to the rest of her.

Written from: the International Residential Code 2021, Section R507 (decks: footings R507.3, posts R507.4, joist spans
Table R507.6, decking Table R507.7, ledger R507.9, the lateral-load connection R507.9.2), R703.4 (flashing), R312
(guards: 36 in where the surface is more than 30 in above grade, and no opening a 4 in sphere passes) and R311.7
(stairs: risers 7 3/4 in at most, within 3/8 in of each other, treads 10 in at least, a handrail on four risers or
more); and the American Wood Council's DCA 6. The spans (`SPANS`) are a rule of thumb kept at or under the code's
southern pine No. 2 table at 40 psf, said as such: a real deck is checked against the tables and the local code, and
usually needs a permit.
"""

from __future__ import annotations

import math
import re

from core import frame_sim as fs

DECK_HEIGHT_IN = 48  # the deck's surface above the ground
FROST_IN = 36  # the frost line the footing question gives (his own is his building department's number)
# deck joist spans in ft by spacing (in on center), kept at or under IRC Table R507.6's southern pine No. 2
SPANS = {12: {"2x6": 10.0, "2x8": 13.0, "2x10": 16.0, "2x12": 18.0},
         16: {"2x6": 9.0, "2x8": 11.5, "2x10": 14.0, "2x12": 16.5},
         24: {"2x6": 7.5, "2x8": 9.5, "2x10": 11.0, "2x12": 13.0}}
SPACING = tuple(SPANS)
MAX_RISER_IN = 7.75
BEAM_SETBACK_IN = 12  # the beam this far in from the outer edge (a short cantilever)
_WORD_NUMBERS = (("forty eight", "48"), ("forty-eight", "48"), ("forty two", "42"), ("forty-two", "42"),
                 ("thirty six", "36"), ("thirty-six", "36"), ("twenty four", "24"), ("twenty-four", "24"),
                 ("eighteen", "18"), ("sixteen", "16"), ("fifteen", "15"), ("twelve", "12"), ("eleven", "11"),
                 ("ten", "10"), ("nine", "9"), ("eight", "8"), ("seven", "7"), ("six", "6"), ("five", "5"),
                 ("four", "4"), ("three", "3"), ("two", "2"), ("one", "1"), ("zero", "0"), ("half", "1/2"))


def deck_span(size: str, spacing: float) -> float:
    """Pure logic. The span a deck joist carries at a spacing (the rule of thumb under the code's table), in feet; 0
    for a size or spacing it doesn't hold."""
    return SPANS.get(spacing, {}).get(size, 0.0)


def least_joist(width_ft: float, spacing: float = 16) -> str:
    """Pure logic. The smallest deck joist that carries a span at a spacing, or "" past the table."""
    return next((size for size in ("2x6", "2x8", "2x10", "2x12") if deck_span(size, spacing) >= width_ft), "")


def risers_for(rise_in: float) -> tuple[int, float]:
    """Pure logic. The fewest risers for a rise, none over 7 3/4 in, and each one's height."""
    count = math.ceil(rise_in / MAX_RISER_IN - 1e-9)
    return count, rise_in / count


def _digits(text: str) -> str:
    """Numbers said in words as digits ("three feet" 3 feet, "thirty six" 36, "a half" 1/2)."""
    out = (text or "").lower()
    for said, digit in _WORD_NUMBERS:
        out = re.sub(rf"\b{said}\b", digit, out)
    return out


def _no(text: str) -> bool:
    """Whether the words say no (or that something isn't needed)."""
    return bool(re.search(r"\b(?:no|nope|not|doesn't|does not|don't|dont|won't|wouldn't|isn't|aren't|nah|never|"
                          r"without|skip|needn't)\b", text))


def _lengths(text: str) -> list:
    """Every length said, in inches, in order: feet ("3 feet", "4 ft") and inches ("36 inches", "36")."""
    out = []
    for found in re.finditer(r"(\d+(?:\.\d+)?)\s*(feet|foot|ft|')?", text):
        value = float(found.group(1))
        out.append(value * 12 if found.group(2) else value)
    return out


def _judge_footings(words, deck, asked):
    """The footings' depth: the bottom at or below the frost line given (said as a depth, or as "below the frost
    line", with or without how far), never past 5 ft (deeper is waste)."""
    text = _digits(words)
    below = re.search(r"\b(?:below|under|past|beneath)\b(?: the)? frost", text)
    said = fs.read_length(text, FROST_IN)
    if below and re.search(r"\b(?:above|not)\b", text):
        below = None
    if below:
        depth = FROST_IN + (said or 0)
        return True, (f"Right: below the {FROST_IN} in frost line" + (f", {fs.say_inches(depth)} down" if said else "")
                      + ", so frost can't heave them, and never less than 12 in below undisturbed ground anywhere. Your "
                      "own frost line comes from your building department.")
    if said is None:
        return None
    if FROST_IN <= said <= 60:
        return True, (f"Right: {fs.say_inches(said)}, at or below the {FROST_IN} in frost line, so frost can't heave "
                      "them; and never less than 12 in below undisturbed ground anywhere. Your own frost line comes "
                      "from your building department.")
    if said > 60:
        return True, (f"That works, but {fs.say_inches(said)} is deeper than it needs: the bottom just has to be below "
                      f"the {FROST_IN} in frost line.")
    return False, (f"Too shallow: {fs.say_inches(said)} is above the {FROST_IN} in frost line, and frozen ground lifts "
                   "a footing that sits in it. The bottom of each footing goes below the frost line.")


def _judge_posts(words, deck, asked):
    """The posts under a notched beam: 6x6 (a 4x4 only carries a short, light deck, and never a notched beam)."""
    text = _digits(words).replace(" by ", "x")
    found = re.search(r"\b([468])\s*x\s*([468])(?:'?s)?\b", text)
    if not found:
        return None
    size = f"{found.group(1)}x{found.group(2)}"
    if size in ("6x6", "8x8"):
        return True, (f"Right: {size} posts, on post bases that hold them off the concrete; the beam sits notched "
                      "into them and bolted.")
    return False, (f"Not here: a {size} is too small for a post a beam is notched into. The code lets a 4x4 carry only "
                   "a short, lightly loaded deck; 6x6 posts are the standard (DCA 6).")


def _judge_joists(words, deck, asked):
    """The deck joists: a size and spacing whose span (the rule of thumb under the code's table) covers the width."""
    size = fs._size(words)
    if size is None:
        return None
    spacing, said = fs._spacing(_digits(words).replace(size, " "))
    spacing = spacing if said else 16.0
    least = least_joist(deck.width) or "a second beam"
    if spacing not in SPACING:
        return False, (f"{spacing:g} in isn't a deck joist spacing: 12, 16 or 24 in on center. {least} at 16 in "
                       f"would carry this {deck.width:g} ft span.")
    carries = deck_span(size, spacing)
    if carries >= deck.width:
        return True, (f"That works: {size} at {spacing:g} in carries about {carries:g} ft by the code's table for "
                      f"southern pine, and the span is {deck.width:g} ft. Pressure-treated, rated for ground contact "
                      "where they're near it.")
    return False, (f"That deck would bounce and sag: {size} at {spacing:g} in carries about {carries:g} ft by the code's "
                   f"table for southern pine, and the span is {deck.width:g} ft. {least} at 16 in on center would "
                   "carry it.")


_STILL_YES = re.compile(r"\bnot too (?:far|wide|much|long)\b|\bno problem\b|\bthat's fine\b|\bit's fine\b|\bworks fine\b"
                        r"|\b(?:it|that) works\b|\byes\b|\byeah\b|\byep\b|\bsure\b")


def _judge_decking(words, deck, asked):
    """5/4 decking on a 45 degree diagonal over joists at 16 in: it doesn't work; those joists go to 12 in (2x decking
    may run diagonal at 16, Table R507.7)."""
    text = _digits(words)
    if not re.search(r"\b(?:yes|yeah|yep|sure|no|nope|not|doesn't|does not|won't|isn't|fine|works?|12|closer|16|"
                     r"problem)\b", text):
        return None
    if not _STILL_YES.search(text) and (_no(text) or re.search(r"\b12\b|closer", text)):
        return True, ("Right: on a diagonal each board spans farther than the joist spacing (about 22 1/2 in at 16 "
                      "in), past what 5/4 decking takes, so a diagonal deck of it needs joists at 12 in on center. "
                      "(2x decking may run diagonal at 16; composite goes by its maker's table.)")
    return False, ("It doesn't: laid at 45 degrees, a 5/4 board spans about 22 1/2 in between joists at 16 in, past "
                   "what it takes. A diagonal deck of 5/4 boards has joists at 12 in on center.")


_VENEER = re.compile(r"\b(?:brick|veneer|siding|stone|stucco|vinyl)\b")


def _judge_ledger(words, deck, asked):
    """What holds the ledger to the house: 1/2 in lag screws or through-bolts (or screws rated for ledgers),
    staggered, into the house's rim joist; never nails, deck screws or glue, never into veneer or siding."""
    text = (words or "").lower()
    if not re.search(r"\b(?:lags?|bolts?|through-?bolts?|screws?|nails?|ledgerlok|fastenmaster|glue|brackets?|"
                     r"carriage)\b", text):
        return None
    into_veneer = _VENEER.search(text) and not re.search(r"\b(?:not|never|no)\b[^.]*" + _VENEER.pattern, text)
    good = re.search(r"\blags?\b|\bbolts?\b|through-?bolts?|ledgerlok|fastenmaster|structural screws?|ledger screws?",
                     text)
    weak = re.search(r"\bnails?\b|deck screws?|\bglue\b|drywall screws?", text) and not re.search(
        r"\b(?:not|never|no)\s+(?:with\s+)?(?:nails?|deck screws?|glue)\b", text)
    if into_veneer:
        return False, ("Never into brick veneer, stone or siding: they can't hold a deck. The ledger goes against the "
                       "house's rim joist itself (the veneer or siding cut back, or the deck built freestanding), with "
                       "1/2 in lags or through-bolts, staggered.")
    if good and not weak:
        return True, ("Right: 1/2 in lag screws or through-bolts (or screws rated for ledgers), staggered top and "
                      "bottom, into the house's rim joist, never the siding or brick. A ledger let go is how decks "
                      "collapse.")
    if re.search(r"deck screws?|\bglue\b|drywall screws?", text):
        return False, ("Not deck screws or glue: they snap or let go under a deck's load. It's 1/2 in lag screws or "
                       "through-bolts (or screws rated for ledgers), staggered, into the house's rim joist.")
    return False, ("Never nails: a ledger pulls away from nails. It's 1/2 in lag screws or through-bolts (or screws "
                   "rated for ledgers), staggered, into the house's rim joist, through the flashing.")


def _judge_flashing(words, deck, asked):
    """What keeps water out behind the ledger: flashing (a membrane behind it, a Z-flashing or drip cap over it);
    caulk alone, duct tape or no flashing isn't it."""
    text = (words or "").lower()
    if not re.search(r"flash\w*|membrane|tape|caulk\w*|seal\w*|drip cap|spacers?|gap|butyl", text):
        return None
    flashing = re.search(r"flash\w*|membrane|drip cap|butyl|flashing tape|self-adhered", text)
    if flashing and not _no(text) and "duct" not in text:
        return True, ("Right: a self-adhered membrane on the house behind the ledger and metal flashing (a Z-flashing "
                      "or drip cap) over its top, tucked up under the house wrap, so water runs out over it, not in "
                      "behind it. Rot behind a ledger is the deck's most common failure.")
    return False, ("It needs flashing, not caulk or tape: caulk fails in a few years. A membrane behind the ledger, and "
                   "metal flashing over its top tucked under the house wrap.")


def _judge_hangers(words, deck, asked):
    """How joists meet the ledger: joist hangers (galvanized or stainless, with their own nails); never toenails, and
    never "hangers aren't needed"."""
    text = (words or "").lower()
    if not re.search(r"hangers?|toe-?nail\w*|nails?|screws?|brackets?|ledger strip|sit on|rest on|simpson", text):
        return None
    if re.search(r"hangers?|simpson", text) and not _no(text) and not re.search(r"toe-?nail", text):
        return True, ("Right: joist hangers on the ledger, rated for outdoors (hot-dip galvanized or stainless, to "
                      "stand up to treated lumber), every hole filled with the hanger maker's nails.")
    return False, ("Joist hangers: a toenailed joist pulls out. Each joist hangs from the ledger in a hanger rated for "
                   "outdoors, every hole filled with its own nails.")


def _judge_guard(words, deck, asked):
    """The guard: needed past 30 in above the ground, at least 36 in tall; a no is wrong. The height is the last
    length said ("more than 30 in up, so 36 in" is 36; "3 feet" is 36)."""
    text = _digits(words)
    lengths = [n for n in _lengths(text) if n != DECK_HEIGHT_IN]
    if not lengths and not re.search(r"\b(?:yes|no|nope|yeah|yep|needs?|guard|rail\w*)\b", text):
        return None
    if re.search(r"\b(?:no|nope|not|doesn't|don't|isn't|needn't)\b", text) and not re.search(
            r"\bno (?:less|lower|shorter) than\b|\bnot (?:less|lower|shorter) than\b", text):
        return False, (f"It does: a deck surface more than 30 in above the ground needs a guard, and this one is "
                       f"{DECK_HEIGHT_IN} in. It's 36 in tall at the least.")
    if not lengths:
        return False, "Yes, it needs one, 36 in tall at the least: say how tall next time."
    height = lengths[-1]
    if height >= 36:
        return True, (f"Right: a guard, {fs.say_inches(height)} tall (36 in at the least), because the deck is more "
                      "than 30 in up; its posts bolted to the frame, not just screwed to the rim.")
    return False, (f"{fs.say_inches(height)} is too low: a guard is 36 in tall at the least (some places ask 42), needed "
                   "because the deck is more than 30 in up.")


def _judge_balusters(words, deck, asked):
    """Balusters: no gap a 4 in sphere passes, so under 4 in ("4 in" is taken with that said)."""
    said = fs.read_length(_digits(words), 4)
    if said is None:
        return None
    if said < 1:
        return True, "A solid guard works too. With balusters, the gaps stay under 4 in, so a 4 in ball can't pass."
    if said < 4:
        return True, ("Right: no gap a 4 in ball can pass, so a child's head can't; balusters about 3 1/2 in apart at "
                      "the most.")
    if said == 4:
        return True, ("Right, with one catch: a 4 in ball mustn't pass, so the gaps are just under 4 in; most builders "
                      "space them 3 1/2 in.")
    return False, (f"Too wide: {fs.say_inches(said)} lets a 4 in ball through. The gaps stay under 4 in, so a child's "
                   "head can't pass.")


def _judge_risers(words, deck, asked):
    """The stair's risers for the deck's rise: the fewest at no more than 7 3/4 in each (the last whole number said
    that isn't the rise: "48 divided by 7.75 is 6.19, so 7"); more is fine, fewer isn't, none isn't a stair."""
    text = _digits(words)
    whole = [int(n) for n in re.findall(r"(?<![\d.])(\d{1,2})(?![\d.]|/)", text) if int(n) != DECK_HEIGHT_IN]
    if not whole:
        return None
    count, each = risers_for(DECK_HEIGHT_IN)
    said = whole[-1]
    if said < 1:
        return False, f"A stair needs risers: {count} of {fs.say_inches(each)}, each under 7 3/4 in."
    if said == count:
        return True, (f"Right: {count} risers of {fs.say_inches(each)}, each under 7 3/4 in, all the same height "
                      "(within 3/8 in of each other), with treads at least 10 in deep, and a handrail (four risers or "
                      "more need one).")
    if said > count:
        return True, (f"That works: {said} risers of {fs.say_inches(DECK_HEIGHT_IN / said)}; {count} is the fewest "
                      "the code allows.")
    return False, (f"Too few: {said} risers would each be {fs.say_inches(DECK_HEIGHT_IN / said)}, past the 7 3/4 in "
                   f"most. {DECK_HEIGHT_IN} in over 7 3/4 is {DECK_HEIGHT_IN / MAX_RISER_IN:.2f}, so {count} risers "
                   f"of {fs.say_inches(each)}.")


_COMMON = r"the|a|an|it|its|it's|and|or|with|of|to|on|in|at|be|is|are|they|them|should|would|i|i'd|use|go|just|so|" \
          r"about|least|most|more|than|both|each|every|one|ones|that|this|yes|yeah|no|not|never|only|"           r"zero|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|sixteen|eighteen|twenty|thirty|"           r"forty|half|quarter|quarters|eighths?|sixteenths?"
STEPS: tuple = (
    fs.Step("footings", "Footings", ("", ""),
            lambda d, a: (f"Your frost line is {FROST_IN} in deep. How deep do the footings go, to their bottoms?"),
            "below the frost line, so frost can't lift them", _judge_footings,
            fs._LENGTH_WORDS + r"|deep|down|below|under|past|beneath|bottom|bottoms|frost|line|grade|ground|footings?|"
                               r"undisturbed|soil|" + _COMMON),
    fs.Step("posts", "Posts", ("lumber", "Lumber: nominal sizes and the crown"),
            lambda d, a: ("The beam sits notched into the posts. What size are the posts?"),
            "the size a beam can be notched into and still bear on", _judge_posts,
            r"x|xs|s|by|six|four|eight|posts?|pressure|treated|pressure-treated|pt|cedar|ground|contact|" + _COMMON),
    fs.Step("joists", "Deck joists", ("lumber", "Lumber: nominal sizes and the crown"),
            lambda d, a: (f"The joists span {d.width:g} ft from the house to the beam. What size and spacing? Say it "
                          "like \"2x8 at 16\"."),
            "outdoors, at 16 in: 2x6 about 9 ft, 2x8 11 1/2, 2x10 14, 2x12 16 1/2", _judge_joists,
            fs._SIZE_WORDS + r"|pressure|treated|pressure-treated|" + _COMMON),
    fs.Step("decking", "Decking", ("", ""),
            lambda d, a: ("You want 5/4 decking on a 45 degree diagonal across joists at 16 in. Does that work?"),
            "how far does a board span between joists on the diagonal?", _judge_decking,
            r"doesn't|does|won't|wouldn't|isn't|nope|nah|works?|fine|problem|too|far|wide|close|closer|joists?|center|"
            r"centre|need|needs|spacing|spaced|inch|inches|in|apart|sure|okay|ok|diagonal|boards?|span|spans|"
            r"12|16|" + _COMMON),
    fs.Step("ledger", "The ledger", ("", ""),
            lambda d, a: ("The deck hangs off the house on a ledger board. What fastens the ledger to the house?"),
            "something that can't pull out; never nails", _judge_ledger,
            r"inch|in|lags?|lag|bolts?|through-?bolts?|screws?|structural|ledger|ledgerlok|fastenmaster|nails?|d|"
            r"glue|staggered|into|rim|joist|house|band|top|bottom|rated|carriage|galvanized|hot-dip|stainless|deck|"
            r"bolted|lagged|brick|veneer|siding|stone|stucco|vinyl|drywall|washers?|through|1/2|" + _COMMON),
    fs.Step("flashing", "Keep the water out", ("", ""),
            lambda d, a: ("What keeps water out from behind the ledger?"),
            "think of a roof's drip edge", _judge_flashing,
            r"flash\w*|membrane|tape|butyl|self-adhered|adhesive|z|drip|cap|metal|aluminum|vinyl|behind|over|under|top|"
            r"ledger|wrap|house|caulk\w*|seal\w*|spacers?|gap|water|keep|keeps|out|duct|peel|stick|ice|shield|above|"
            r"tucked|copper|" + _COMMON),
    fs.Step("hangers", "Joists to the ledger", ("", ""),
            lambda d, a: ("How do the joists attach to the ledger?"),
            "a metal piece made for it", _judge_hangers,
            r"joists?|hangers?|simpson|metal|galvanized|hot-dip|stainless|nails?|screws?|toe-?nail\w*|don't|dont|"
            r"aren't|needed|ledger|strip|sit|rest|brackets?|structural|rated|face-mount|face|mount|"
            r"filled|holes?|" + _COMMON),
    fs.Step("guard", "The guard", ("", ""),
            lambda d, a: (f"The deck is {DECK_HEIGHT_IN} in above the ground. Does it need a guard, and how tall at "
                          "the least?"),
            "past 30 in up, it needs one; think of a counter's height", _judge_guard,
            fs._LENGTH_WORDS + r"|yep|nope|needs?|guard|guardrail|rail\w*|tall|high|up|since|because|minimum|min|"
                               r"over|under|doesn't|don't|isn't|needn't|less|lower|shorter|off|above|" + _COMMON),
    fs.Step("balusters", "Balusters", ("", ""),
            lambda d, a: ("The guard's balusters: how far apart can they be, at the most?"),
            "think of a small child's head", _judge_balusters,
            fs._LENGTH_WORDS + r"|less|under|below|smaller|apart|gaps?|between|max|maximum|sphere|ball|just|" + _COMMON),
    fs.Step("risers", "The stairs", ("", ""),
            lambda d, a: (f"The stairs go down {DECK_HEIGHT_IN} in to the ground. How many risers, none taller than "
                          "7 3/4 in?"),
            f"divide {DECK_HEIGHT_IN} by 7 3/4 and round up", _judge_risers,
            r"risers?|steps?|stairs?|divided|over|by|times|round|rounded|up|equals|gives|inch|inches|in|"
            r"point|" + _COMMON),
)


def mission_steps(deck) -> list:
    """The real build's steps, in a builder's order, each with this deck's own numbers and the safety steps (811
    before digging, the lateral-load connection, the stair's handrail)."""
    count, each = risers_for(DECK_HEIGHT_IN)
    least = least_joist(deck.width)
    joists = (f"Hang {least} joists at 16 in on center (12 in for diagonal 5/4 decking) from the ledger in hangers, "
              "over the beam") if least else "Size the joists from the span table: past 16 1/2 ft it needs a second beam"
    return [
        "Get the permit, and call 811 a few days before digging so buried lines are marked",
        "Flash the house wall and bolt the ledger to its rim joist: 1/2 in lags or through-bolts, staggered",
        "Add the lateral-load connection: two hold-down devices through the ledger into the house's floor framing, "
        "within 24 in of each end (IRC R507.9.2)",
        f"Lay out from the ledger and square it: both diagonals "
        f"{fs.say_inches(math.hypot(deck.width, deck.length) * 12)}",
        "Dig and pour the footings below your frost line (your building department's number), at least 12 in down",
        "Set 6x6 posts on post bases, and notch and bolt the beam into them",
        joists,
        "Lay the decking, its spacing and fasteners as its maker says",
        "Bolt the guard posts to the frame: a guard 36 in tall at the least, balusters with gaps under 4 in",
        f"Build the stairs: {count} risers of {fs.say_inches(each)}, treads at least 10 in, a graspable handrail, and "
        "guards on the open sides",
    ]


def drawing(deck, upto: int, steps: list) -> dict:
    """The deck as it stands after `upto` steps, to scale in inches: the plan (x along the house, y out from it; the
    ledger at y 0) and the side (x out from the house, y up from the ground, the footings below it). The decking is
    drawn square across the joists (the diagonal he was asked about needs 12 in joists); a joists answer that wouldn't
    carry the span is drawn as the one that would, and the label says so. Parts as core/frame_sim.drawing's."""
    L, W, H = deck.length * 12, deck.width * 12, DECK_HEIGHT_IN
    plan, side = [], []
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

    beam_y = W - BEAM_SETBACK_IN
    bays = max(1, math.ceil((L - 12) / 96))  # posts no more than 8 ft apart
    posts = [6 + i * (L - 12) / bays for i in range(bays + 1)]
    for x in posts:  # the plan
        rect(plan, "footing", 1, x - 8, beam_y - 8, 16, 16)
        rect(plan, "post", 2, x - 2.75, beam_y - 2.75, 5.5, 5.5)
    joists = said.get(3, {})
    size, spacing = fs._size(joists.get("answer", "")), None
    if size:
        spacing = fs._spacing(_digits(joists.get("answer", "")).replace(size, " "))[0] or 16.0
    his = bool(joists.get("ok") and size and spacing in SPACING and deck_span(size, spacing) >= deck.width)
    if not his:
        size, spacing = least_joist(deck.width) or "2x12", 16.0
    xs, x = [], 0.0
    while x < L - 3:
        xs.append(x)
        x += spacing
    xs.append(L - 1.5)
    for x in xs:
        rect(plan, "joist", 3, x, 1.5, 1.5, W - 1.5)
    rect(plan, "beam", 3, 0, beam_y - 1.5, L, 3)
    rect(plan, "rim", 3, 0, W - 1.5, L, 1.5)
    y = 1.5
    while y < W:  # decking square across the joists, 5 1/2 in boards with 1/4 in gaps
        rect(plan, "deckboard", 4, 0, y, L, min(5.5, W - y))
        y += 5.75
    rect(plan, "ledger", 5, 0, 0, L, 1.5)
    line(plan, "flashing", 6, 0, -1, L, -1)
    for x in xs[1:-1]:
        rect(plan, "hanger", 7, x - 0.5, 1.5, 2.5, 2)
    stair_w = 36
    for x in (0, L):
        line(plan, "guard", 8, x, 0, x, W)
    line(plan, "guard", 8, 0, W, (L - stair_w) / 2, W)
    line(plan, "guard", 8, (L + stair_w) / 2, W, L, W)
    count, each = risers_for(H)
    for i in range(count - 1):  # treads out from the edge, 10 in each
        rect(plan, "tread", 10, (L - stair_w) / 2, W + i * 10, stair_w, 10)
    depth = {"2x6": 5.5, "2x8": 7.25, "2x10": 9.25, "2x12": 11.25}[size]
    line(side, "ground", 1, -24, 0, W + count * 10 + 24, 0)
    line(side, "house", 1, 0, -FROST_IN - 12, 0, H + 96)
    rect(side, "footing", 1, beam_y - 8, -FROST_IN - 8, 16, FROST_IN + 8)
    rect(side, "post", 2, beam_y - 2.75, 0, 5.5, H - depth - 1 - 9.25)
    rect(side, "joist", 3, 1.5, H - 1 - depth, W - 1.5, depth)
    rect(side, "beam", 3, beam_y - 1.5, H - 1 - depth - 9.25, 3, 9.25)
    rect(side, "deckboard", 4, 0, H - 1, W, 1)
    rect(side, "ledger", 5, 0, H - 1 - depth, 1.5, depth)
    line(side, "flashing", 6, -0.5, H + 8, -0.5, H - 3 - depth)  # the membrane on the wall behind the ledger
    line(side, "flashing", 6, -0.5, H + 8, 4, H - 0.5)  # and the flashing over its top
    rect(side, "hanger", 7, 1.5, H - 1 - depth, 1.2, depth * 0.8)
    rect(side, "guardpost", 8, W - 5, H - 1 - depth, 3.5, 36 + depth + 1)
    line(side, "guard", 8, W - 5, H + 36, 0, H + 36)
    x = W - 5 - 5.0
    while x > 2:  # balusters, a 1 1/2 in baluster every 5 in: 3 1/2 in gaps
        rect(side, "baluster", 9, x, H, 1.5, 34)
        x -= 5.0
    for i in range(count):
        y = H - (i + 1) * each
        line(side, "stair", 10, W + i * 10, y + each, W + i * 10, y)
        line(side, "stair", 10, W + i * 10, y, W + (i + 1) * 10, y)
    label = f"Plan, {deck.length:g} ft along the house, {deck.width:g} ft out"
    if upto >= 3:
        label += f": {size} joists at {spacing:g} in" + ("" if his else ", the ones that would carry it")
    return {"plan": {"w": L, "h": W + (count - 1) * 10, "parts": plan, "label": label},
            "side": {"w": W + count * 10, "h": H + 96, "below": FROST_IN + 12, "parts": side,
                     "label": f"Side, {DECK_HEIGHT_IN} in up, footings below a {FROST_IN} in frost line"}}
