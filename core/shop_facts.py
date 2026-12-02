"""
core.shop_facts
=================

The workshop's and the job site's reference facts, in code (a shop sweep, 2026-12-02: each went to the model):

- **Pilot holes** (`pilot_hole`): for wood screws by gauge (#6 to #12) and lag screws by diameter (1/4 to 1/2 in), in
  softwood and hardwood, from the usual charts (`SCREW_PILOTS`, `LAG_PILOTS`).
- **A joist's span** (`span_for`): the floor joist spans core/build_calcs uses (`JOIST_SPANS`, kept below the weakest
  common species in the IRC's table), with the code-and-span-table note.
- **Rules of thumb** (`shop_rule`, `RULES`): stud spacing, framing nails, deck screws (and treated lumber's
  fasteners), a screw's length, a drain's slope, a sheet's weight, sandpaper grits.

Usual trade figures, said as such; local code has the last word. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# wood screws: gauge -> (softwood, hardwood) pilot bit
SCREW_PILOTS = {6: ("5/64", "3/32"), 8: ("3/32", "7/64"), 10: ("7/64", "1/8"), 12: ("1/8", "9/64"), 14: ("9/64", "5/32")}
# lag screws: diameter -> (softwood, hardwood) pilot bit for the threaded part (the shank's hole is the lag's own size)
LAG_PILOTS = {"1/4": ("5/32", "3/16"), "5/16": ("3/16", "7/32"), "3/8": ("1/4", "9/32"), "1/2": ("5/16", "3/8")}


def pilot_hole(context, words: str = "") -> str:
    """For "what size pilot hole for a #8 screw?" or "what drill bit for a 1/4 inch lag screw?": the bit in softwood
    and hardwood (`SCREW_PILOTS`, `LAG_PILOTS`); the chart when the size isn't one of them."""
    said = str(words or "").lower()
    lag = re.search(r"\b(1/4|5/16|3/8|1/2)\s*(?:\"|in(?:ch)?)?\s*(?:x\s*\d[\d/ ]*\s*(?:\"|in(?:ch)?)?\s*)?lags?\b", said)
    if lag or "lag" in said:
        size = lag.group(1) if lag else None
        if size in LAG_PILOTS:
            soft, hard = LAG_PILOTS[size]
            return (f"A {size} in lag screw: a {soft} in pilot in softwood, {hard} in hardwood, as deep as the threads "
                    f"go; through the piece being fastened, a {size} in clearance hole for the shank. A washer under the "
                    "head, and drive it with a wrench or impact on low so it doesn't strip.")
        return ("Lag screw pilots (softwood / hardwood): 1/4 in: 5/32 / 3/16; 5/16: 3/16 / 7/32; 3/8: 1/4 / 9/32; "
                "1/2: 5/16 / 3/8. The piece being fastened gets a clearance hole the lag's own size.")
    gauge = re.search(r"#\s*(\d{1,2})\b|\bno\.?\s*(\d{1,2})\b|\b(\d{1,2})\s*(?:gauge|ga)\b", said)
    number = int(next(g for g in gauge.groups() if g)) if gauge else None
    if number in SCREW_PILOTS:
        soft, hard = SCREW_PILOTS[number]
        return (f"A #{number} wood screw: a {soft} in pilot in softwood, {hard} in hardwood (and a countersink for a "
                "flat head). Near an end or in brittle wood, go up a size; self-drilling construction screws need none "
                "in softwood.")
    return ("Wood screw pilots (softwood / hardwood): #6: 5/64 / 3/32; #8: 3/32 / 7/64; #10: 7/64 / 1/8; #12: 1/8 / "
            "9/64. Hold the bit against the screw: it should hide the shank, not the threads.")


def span_for(context, words: str = "") -> str:
    """For "how far can a 2x8 span?": the floor joist span core/build_calcs uses for the size (16 in on center, 40 psf
    live load, below the weakest common species), with its code note; every size when none is named."""
    from core.build_calcs import CODE_NOTE, JOIST_SPANS

    said = str(words or "").lower().replace(" ", "")
    size = next((name for name, _span in JOIST_SPANS if name in said), None)
    spans = dict(JOIST_SPANS)
    feet = lambda value: f"{int(value)} ft" + (f" {round((value % 1) * 12)} in" if value % 1 else "")  # noqa: E731
    if size:
        lead = f"A {size} floor joist at 16 in on center spans about {feet(spans[size])} (40 psf live load)."
    else:
        lead = ("Floor joists at 16 in on center (40 psf live load): " + ", ".join(f"{name} about {feet(span)}"
                                                                             for name, span in JOIST_SPANS) + ".")
    return (f"{lead} That's kept below the weakest common species; Douglas fir and better grades span more, 24 in "
            f"spacing less, and a deck, a rafter or a header is its own table. {CODE_NOTE}")


# (what his words ask, the answer), checked in order
RULES = (
    (r"\b(?:how far apart|spacing|on cent(?:er|re))\b[^?]*\bstuds?\b|\bstuds?\b[^?]*\b(?:apart|spacing|on cent(?:er|re))\b",
     "Studs go 16 in on center, the usual for walls (sheet goods and drywall break on them every 4 ft); 24 in on center "
     "is allowed for 2x6 walls and many non-bearing ones. Doubled at corners, kings and jacks at openings."),
    (r"\b(?:size|kind|what|which)\b[^?]*\bnails?\b[^?]*\bfram\w*|\bfram\w*\b[^?]*\bnails?\b",
     "Framing: 16d nails (3 1/2 in: commons, or sinkers for a nail gun) through a stud into another and face-nailing "
     "plates; 10d (3 in) for toenailing studs and nailing two 2x together face to face; 8d (2 1/2 in) for sheathing, "
     "every 6 in on the edges and 12 in in the field. Galvanized outdoors and in treated lumber."),
    (r"\b(?:screws?|fasteners?|nails?)\b[^?]*\b(?:decks?|treated|pressure[- ]treated|ground contact)\b|"
     r"\b(?:decks?|treated lumber)\b[^?]*\b(?:screws?|fasteners?)\b",
     "Deck screws: exterior-rated, coated or stainless, 2 1/2 in for 5/4 deck boards and 3 in for 2x boards, two per "
     "joist. Treated lumber eats plain steel: its hangers, nails and screws hot-dip galvanized (G185) or stainless, and "
     "stainless near salt water or for cedar and redwood."),
    (r"\bhow long\b[^?]*\bscrews?\b|\bscrews?\b[^?]*\bhow long\b|\blength of (?:a |the )?screws?\b",
     "A screw long enough to go through the piece being fastened and at least 1 in (or two-thirds of its length) into "
     "the one behind: 3/4 in plywood to framing takes 1 5/8 to 2 in; a 2x to a 2x, 3 in; never so long it pokes "
     "through."),
    (r"\b(?:slope|fall|pitch|grade)\b[^?]*\b(?:drains?|sewer|waste|drain ?pipes?|plumbing)\b|\b(?:drains?|sewer|waste|"
     r"drain ?pipes?)\b[^?]*\b(?:slope|fall|pitch|grade)\b",
     "A drain pipe falls 1/4 in per foot for pipes 3 in and smaller, at least 1/8 in per foot for 4 in and larger (the "
     "plumbing code's minimums); much steeper isn't better, the water outruns the solids."),
    (r"\b(?:weigh|weight)\b[^?]*\b(?:plywood|osb|drywall|sheetrock)\b|\b(?:plywood|osb|drywall|sheetrock)\b[^?]*\b(?:weigh|"
     r"weight)\b",
     "A 4x8 sheet weighs about: 3/4 in plywood 60 to 70 lb, 1/2 in plywood 40 to 50, 7/16 in OSB about 50, 3/4 in OSB "
     "about 75, 1/2 in drywall about 55, 5/8 in drywall about 70. Two people for anything over about 50 lb up a ladder."),
    (r"\b(?:grit|sandpaper|sanding)\b",
     "Sandpaper: 60 to 80 grit to shape or take off old finish, 100 to 120 to smooth, 150 to 180 before a stain or "
     "finish, 220 to 320 lightly between finish coats. Don't skip more than one step, and sand with the grain."),
)


def shop_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_shop_fact_actions(registry) -> None:
    """Registers pilot_hole, span_for and shop_rule (the Toolbox's): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("pilot_hole", pilot_hole, "The pilot hole for a wood screw by gauge or a lag screw by diameter.",
         ("pilot hole", "drill bit for a")),
        ("span_for", span_for, "How far a floor joist spans by its size, with the code note.", ("how far can a",)),
        ("shop_rule", lambda c, w: shop_rule(w) or "Which one? I know stud spacing, framing nails, deck screws, a "
                                                   "screw's length, a drain's slope, a sheet's weight and sandpaper "
                                                   "grits.",
         "A shop rule of thumb: studs, nails, deck screws, screw length, drain slope, sheet weight, sandpaper.",
         ("how far apart should studs", "what size nails", "what grit")),
    ):
        registry.register(AssistantAction(name=name, domain="toolbox", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
