"""
core.deck_sim
===============

The framing sim's deck (the house plan's step 3, more structures; Zac, 2026-11-28: "simulation for building
structures and projects ... sizing and materials and assembly"). A deck against the house, `width` ft out from it
(the joists' span) and `length` ft along it, its surface `DECK_HEIGHT_IN` above the ground, judged step by step in
code the way core/frame_sim.py judges a shed: the footings below the frost line, the posts, the joists for the span,
decking on the diagonal, what holds the ledger to the house, what keeps water out behind it, how the joists meet the
ledger, the guard, its balusters, and the stair's risers. The machinery (reading his words, where he is, hint, skip, the screen, the
mission) is core/frame_sim.py's; this holds the deck's steps, its drawing and its mission.

Written from: the International Residential Code 2021, Section R507 (decks: footings R507.3, posts R507.4, joists
R507.6, ledger R507.9, flashing R703.4), R312 (guards: 36 in where the surface is more than 30 in above grade, and no
opening a 4 in sphere passes) and R311.7.5 (stairs: risers 7 3/4 in at most, treads 10 in at least); and the American
Wood Council's DCA 6 (prescriptive deck construction). The spans are a rule of thumb kept under the code's southern
pine No. 2 table, said as such: a real deck is checked against the tables and the local code, and often needs a
permit.
"""

from __future__ import annotations

import math
import re

from core import frame_sim as fs

DECK_HEIGHT_IN = 48  # the deck's surface above the ground
FROST_IN = 36  # the frost line the footing question gives (his own is his building department's number)
DECK_SPANS = (("2x6", 9.0), ("2x8", 12.0), ("2x10", 15.0), ("2x12", 17.0))  # ft at 16 in on center, rule of thumb
SPACING = {12: 1.1, 16: 1.0, 24: 0.8}
MAX_RISER_IN = 7.75
BEAM_SETBACK_IN = 12  # the beam this far in from the outer edge (a short cantilever)


def deck_span(size: str, spacing: float) -> float:
    """Pure logic. The span a deck joist carries at a spacing (the rule of thumb), in feet; 0 for none."""
    return round(dict(DECK_SPANS).get(size, 0.0) * SPACING.get(spacing, 0.0), 1)


def least_joist(width_ft: float) -> str:
    """Pure logic. The smallest deck joist that carries a span at 16 in on center, or "" past the table."""
    return next((size for size, _ in DECK_SPANS if deck_span(size, 16) >= width_ft), "")


def risers_for(rise_in: float) -> tuple[int, float]:
    """Pure logic. The fewest risers for a rise, none over 7 3/4 in, and each one's height."""
    count = math.ceil(rise_in / MAX_RISER_IN - 1e-9)
    return count, rise_in / count


def _no(text: str) -> bool:
    """Whether the words say no."""
    return bool(re.search(r"\b(?:no|nope|not|doesn't|does not|won't|wouldn't|isn't|nah)\b", text))


def _judge_footings(words, deck, asked):
    """The footings' depth: the bottom at or below the frost line given (and never past 5 ft: deeper is waste)."""
    said = fs.read_length(words, FROST_IN)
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
    text = (words or "").lower().replace("six by six", "6x6").replace("four by four", "4x4")
    found = re.search(r"\b([468])\s*x\s*([468])\b", text)
    if not found:
        return None
    size = f"{found.group(1)}x{found.group(2)}"
    if size in ("6x6", "8x8"):
        return True, (f"Right: {size} posts, on post bases that hold them off the concrete; the beam sits notched "
                      "into them and bolted.")
    return False, (f"Not here: a {size} is too small for a post a beam is notched into. The code lets a 4x4 carry only "
                   "a short, lightly loaded deck; 6x6 posts are the standard (DCA 6).")


def _judge_joists(words, deck, asked):
    """The deck joists: a size and spacing whose span by the rule of thumb covers the deck's width."""
    size = fs._size(words)
    if size is None:
        return None
    spacing, said = fs._spacing(words)
    spacing = spacing if said else 16.0
    least = least_joist(deck.width) or "a second beam"
    if spacing not in SPACING:
        return False, (f"{spacing:g} in isn't a deck joist spacing: 12, 16 or 24 in on center. {least} at 16 in "
                       f"would carry this {deck.width:g} ft span.")
    carries = deck_span(size, spacing)
    if carries >= deck.width:
        return True, (f"That works: {size} at {spacing:g} in carries about {carries:g} ft outdoors, and the span is "
                      f"{deck.width:g} ft. Pressure-treated, rated for ground contact where they're near it.")
    return False, (f"That deck would bounce and sag: {size} at {spacing:g} in carries about {carries:g} ft by the rule "
                   f"of thumb, and the span is {deck.width:g} ft. {least} at 16 in on center would carry it.")


def _judge_decking(words, deck, asked):
    """Decking on a 45 degree diagonal over joists at 16 in: it doesn't work; the joists go to 12 in."""
    text = (words or "").lower()
    if not re.search(r"\b(?:yes|yeah|yep|no|nope|not|works?|fine|ok|okay|12|twelve|closer|16|sixteen)\b", text):
        return None
    if _no(text) or re.search(r"\b12\b|twelve|closer", text):
        return True, ("Right: on a diagonal each board spans farther than the joist spacing (about 22 1/2 in at 16 "
                      "in), so a diagonal deck needs joists at 12 in on center, or the boards bounce and crack.")
    return False, ("It doesn't: laid at 45 degrees, a board spans about 22 1/2 in between joists at 16 in, past what "
                   "decking takes. A diagonal deck has joists at 12 in on center.")


def _judge_ledger(words, deck, asked):
    """What holds the ledger to the house: 1/2 in lag screws or through-bolts (or rated ledger screws), staggered,
    into the house's rim joist; never nails."""
    text = (words or "").lower()
    if not re.search(r"\b(?:lags?|bolts?|through-?bolts?|screws?|nails?|ledgerlok|fastenmaster|glue|brackets?)\b", text):
        return None
    good = re.search(r"\blags?\b|\bbolts?\b|through-?bolts?|ledgerlok|fastenmaster|structural screws?|ledger screws?",
                     text)
    nailed = re.search(r"\bnails?\b", text) and not re.search(r"\b(?:not|never|no)\s+(?:with\s+)?nails?\b", text)
    if good and not nailed:
        return True, ("Right: 1/2 in lag screws or through-bolts (or screws rated for ledgers), staggered top and "
                      "bottom, into the house's rim joist, never the siding or brick. A ledger let go is how decks "
                      "collapse.")
    return False, ("Never nails: a ledger pulls away from nails. It's 1/2 in lag screws or through-bolts (or screws "
                   "rated for ledgers), staggered, into the house's rim joist, through the flashing.")


def _judge_flashing(words, deck, asked):
    """What keeps water out behind the ledger: flashing (a membrane behind it, a Z-flashing or drip cap over it);
    caulk alone isn't it."""
    text = (words or "").lower()
    if not re.search(r"flash\w*|membrane|tape|caulk\w*|seal\w*|z-?flash\w*|drip cap|spacers?|gap", text):
        return None
    if re.search(r"flash\w*|membrane|tape|drip cap", text):
        return True, ("Right: a self-adhered membrane on the house behind the ledger and metal flashing (a Z-flashing "
                      "or drip cap) over its top, tucked up under the house wrap, so water runs out over it, not in "
                      "behind it. Rot behind a ledger is the deck's most common failure.")
    return False, ("Caulk fails in a few years. It's flashing: a membrane behind the ledger, and metal flashing over "
                   "its top tucked under the house wrap.")


def _judge_hangers(words, deck, asked):
    """How joists meet the ledger: joist hangers (galvanized or stainless, with their own nails); never toenails."""
    text = (words or "").lower()
    if not re.search(r"hangers?|toe-?nail\w*|nails?|screws?|brackets?|ledger strip|sit on|rest on", text):
        return None
    if re.search(r"hangers?", text) and not re.search(r"\bno hangers?|without hangers?", text):
        return True, ("Right: joist hangers on the ledger, rated for outdoors (hot-dip galvanized or stainless, to "
                      "stand up to treated lumber), every hole filled with the hanger maker's nails.")
    return False, ("Joist hangers: a toenailed joist pulls out. Each joist hangs from the ledger in a hanger rated for "
                   "outdoors, every hole filled with its own nails.")


def _judge_guard(words, deck, asked):
    """The guard: needed past 30 in above the ground, at least 36 in tall."""
    text = (words or "").lower()
    said = re.search(r"\b(\d{2})\b", text)
    if not said and not re.search(r"\b(?:yes|no|nope|yeah|needs?|guard|rail\w*)\b", text):
        return None
    if _no(text) and not said:
        return False, (f"It does: a deck surface more than 30 in above the ground needs a guard, and this one is "
                       f"{DECK_HEIGHT_IN} in. It's 36 in tall at the least.")
    height = int(said.group(1)) if said else 0
    if height >= 36:
        return True, (f"Right: a guard, {height} in tall (36 in at the least), because the deck is more than 30 in up; "
                      "its posts bolted to the frame, not just screwed to the rim.")
    if said:
        return False, (f"{height} in is too low: a guard is 36 in tall at the least (some places ask 42), needed because "
                       "the deck is more than 30 in up.")
    return False, "Yes, it needs one; how tall? A guard is 36 in tall at the least."


def _judge_balusters(words, deck, asked):
    """Balusters: no gap a 4 in sphere passes, so the gaps are under 4 in."""
    said = fs.read_length(words, 4)
    if said is None:
        return None
    if said < 4 or (said == 4 and re.search(r"less|under|below|smaller", (words or "").lower())):
        return True, ("Right: no gap a 4 in ball can pass, so a child's head can't; balusters about 3 1/2 in apart at "
                      "the most.")
    return False, (f"Too wide: {fs.say_inches(said)} lets a 4 in ball through. The gaps stay under 4 in, so a child's "
                   "head can't pass.")


def _judge_risers(words, deck, asked):
    """The stair's risers for the deck's rise: the fewest at no more than 7 3/4 in each; more is fine, fewer isn't."""
    found = re.search(r"\b(\d{1,2})\b", (words or "").lower().replace("seven", "7").replace("eight", "8")
                      .replace("six", "6").replace("nine", "9"))
    if not found:
        return None
    count, each = risers_for(DECK_HEIGHT_IN)
    said = int(found.group(1))
    if said == count:
        return True, (f"Right: {count} risers of {fs.say_inches(each)}, each under 7 3/4 in, all the same height "
                      "(within 3/8 in of each other), with treads at least 10 in deep.")
    if said > count:
        return True, (f"That works: {said} risers of {fs.say_inches(DECK_HEIGHT_IN / said)}; {count} is the fewest "
                      "the code allows.")
    return False, (f"Too few: {said} risers would each be {fs.say_inches(DECK_HEIGHT_IN / said)}, past the 7 3/4 in "
                   f"most. {DECK_HEIGHT_IN} in over 7 3/4 is {DECK_HEIGHT_IN / MAX_RISER_IN:.2f}, so {count} risers "
                   f"of {fs.say_inches(each)}.")


_YES_NO = r"yes|yeah|yep|no|nope|not|doesn't|does|work|works|it|that|won't|wouldn't|isn't|nah|closer|joists?|on|" \
          r"center|centre|need|needs|they|spacing|spaced|at|in|inch|inches|too|far|wide|apart|be"
STEPS: tuple = (
    fs.Step("footings", "Footings", ("", ""),
            lambda d, a: (f"Your frost line is {FROST_IN} in deep. How deep do the footings go, to their bottoms?"),
            "below the frost line, so frost can't lift them", _judge_footings,
            fs._LENGTH_WORDS + r"|deep|down|below|bottom|bottoms|frost|grade|ground|footings?"),
    fs.Step("posts", "Posts", ("lumber", "Lumber: nominal sizes and the crown"),
            lambda d, a: ("The beam sits notched into the posts. What size are the posts?"),
            "the size a beam can be notched into and still bear on", _judge_posts,
            r"[468]x[468]|six|by|four|eight|posts?|pressure-treated|treated|pt|cedar"),
    fs.Step("joists", "Deck joists", ("lumber", "Lumber: nominal sizes and the crown"),
            lambda d, a: (f"The joists span {d.width:g} ft from the house to the beam. What size and spacing? Say it "
                          "like \"2x8 at 16\"."),
            "outdoors, at 16 in: 2x6 about 9 ft, 2x8 12, 2x10 15, 2x12 17", _judge_joists, fs._SIZE_WORDS),
    fs.Step("decking", "Decking", ("", ""),
            lambda d, a: ("You want the decking on a 45 degree diagonal across joists at 16 in. Does that work?"),
            "how far does a board span between joists on the diagonal?", _judge_decking, _YES_NO),
    fs.Step("ledger", "The ledger", ("", ""),
            lambda d, a: ("The deck hangs off the house on a ledger board. What fastens the ledger to the house?"),
            "something that can't pull out; never nails", _judge_ledger),
    fs.Step("flashing", "Keep the water out", ("", ""),
            lambda d, a: ("What keeps water out from behind the ledger?"),
            "think of a roof's drip edge", _judge_flashing),
    fs.Step("hangers", "Joists to the ledger", ("", ""),
            lambda d, a: ("How do the joists attach to the ledger?"),
            "a metal piece made for it", _judge_hangers),
    fs.Step("guard", "The guard", ("", ""),
            lambda d, a: (f"The deck is {DECK_HEIGHT_IN} in above the ground. Does it need a guard, and how tall at "
                          "the least?"),
            "past 30 in up, it needs one; think of a counter's height", _judge_guard),
    fs.Step("balusters", "Balusters", ("", ""),
            lambda d, a: ("The guard's balusters: how far apart can they be, at the most?"),
            "think of a small child's head", _judge_balusters,
            fs._LENGTH_WORDS + r"|less|under|below|than|smaller|apart|gaps?|between|no|more|at|most|max|maximum|sphere|ball"),
    fs.Step("risers", "The stairs", ("", ""),
            lambda d, a: (f"The stairs go down {DECK_HEIGHT_IN} in to the ground. How many risers, none taller than "
                          "7 3/4 in?"),
            f"divide {DECK_HEIGHT_IN} by 7 3/4 and round up", _judge_risers,
            r"risers?|steps?|stairs?|of|each|about|seven|eight|six|nine|in|inch|inches"),
)


def mission_steps(deck) -> list:
    """The real build's steps, in a builder's order, each with this deck's own numbers."""
    count, each = risers_for(DECK_HEIGHT_IN)
    least = least_joist(deck.width) or "joists sized from the span table (a second beam past 17 ft)"
    return [
        "Flash the house wall and bolt the ledger to its rim joist: 1/2 in lags or through-bolts, staggered",
        f"Lay out from the ledger and square it: both diagonals "
        f"{fs.say_inches(math.hypot(deck.width, deck.length) * 12)}",
        "Dig and pour the footings below your frost line (your building department's number), at least 12 in down",
        "Set 6x6 posts on post bases, and notch and bolt the beam into them",
        f"Hang {least} joists at 16 in on center from the ledger in hangers, over the beam",
        "Lay the decking: square across at 16 in, or the joists at 12 in for a diagonal",
        "Bolt the guard posts to the frame: a guard 36 in tall at the least, balusters with gaps under 4 in",
        f"Build the stairs: {count} risers of {fs.say_inches(each)}, treads at least 10 in",
    ]


def drawing(deck, upto: int, steps: list) -> dict:
    """The deck as it stands after `upto` steps, to scale in inches: the plan (x along the house, y out from it; the
    ledger at y 0) and the side (x out from the house, y up from the ground, the footings below it). Parts as
    core/frame_sim.drawing's."""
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
    size, spacing = fs._size(joists.get("answer", "")), fs._spacing(joists.get("answer", ""))[0] or 16.0
    if not (joists.get("ok") and size and spacing in SPACING):
        size, spacing = least_joist(deck.width) or "2x12", 16.0
    x = 0.0
    xs = []
    while x < L - 3:
        xs.append(x)
        x += spacing
    xs.append(L - 1.5)
    for x in xs:
        rect(plan, "joist", 3, x, 1.5, 1.5, W - 1.5)
    rect(plan, "beam", 3, 0, beam_y - 1.5, L, 3)
    rect(plan, "rim", 3, 0, W - 1.5, L, 1.5)
    step = 12.0
    d = -W
    while d < L:  # decking on the diagonal, 45 degrees, as he was asked about
        x1, y1, x2, y2 = d, W, d + W, 0
        if x1 < 0:
            x1, y1 = 0, W + d
        if x2 > L:
            x2, y2 = L, W - (L - d)
        line(plan, "deckboard", 4, x1, y1, x2, y2)
        d += step
    rect(plan, "ledger", 5, 0, 0, L, 1.5)
    line(plan, "flashing", 6, 0, -1, L, -1)
    for x in xs[1:-1]:
        rect(plan, "hanger", 7, x - 0.5, 1.5, 2.5, 2)
    for x in (0, L):
        line(plan, "guard", 8, x, 0, x, W)
    stair_w = 36
    line(plan, "guard", 8, 0, W, (L - stair_w) / 2, W)
    line(plan, "guard", 8, (L + stair_w) / 2, W, L, W)
    count, each = risers_for(H)
    for i in range(count - 1):  # treads out from the edge, 10 in each
        rect(plan, "tread", 10, (L - stair_w) / 2, W + i * 10, stair_w, 10)
    # the side: the house wall, ledger, joist, beam on the post, the footing below the ground, guard, stairs
    depth = {"2x6": 5.5, "2x8": 7.25, "2x10": 9.25, "2x12": 11.25}[size]
    line(side, "ground", 1, -24, 0, W + count * 10 + 24, 0)
    line(side, "house", 1, 0, -FROST_IN - 12, 0, H + 96)
    rect(side, "footing", 1, beam_y - 8, -FROST_IN - 8, 16, FROST_IN + 8)
    rect(side, "post", 2, beam_y - 2.75, 0, 5.5, H - depth - 1 - 9.25)
    rect(side, "joist", 3, 1.5, H - 1 - depth, W - 1.5, depth)
    rect(side, "beam", 3, beam_y - 1.5, H - 1 - depth - 9.25, 3, 9.25)
    rect(side, "deckboard", 4, 0, H - 1, W, 1)
    rect(side, "ledger", 5, 0, H - 1 - depth, 1.5, depth)
    line(side, "flashing", 6, -0.5, H + 2, 2.5, H + 0.5)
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
    return {"plan": {"w": L, "h": W + (count - 1) * 10, "parts": plan,
                     "label": f"Plan, {deck.length:g} ft along the house, {deck.width:g} ft out"
                              + (f": {size} joists at {spacing:g} in" if upto >= 3 else "")},
            "side": {"w": W + count * 10, "h": H + 96, "below": FROST_IN + 12, "parts": side,
                     "label": f"Side, {DECK_HEIGHT_IN} in up, footings below a {FROST_IN} in frost line"}}
