"""
core.cut_yield
================

How many pieces a board gives (a sweep, 2026-12-01: "how many cutting boards can I make from an 8 foot board?" went
to the model; it's the first sum of any batch he makes to sell). From his words: the board's length ("an 8 foot
board", "a 1x10x8", "96 inches") and its width (a nominal size read as its real width, `ACTUAL_IN`: a 1x10 is 9.25
inches), the piece's length and width ("12 by 8 inch", "18 inch pieces"). In code:

- along the board: an inch trimmed off for checked or rough ends (`TRIM_IN`), then as many pieces as fit with a saw
  kerf between each (core/build_calcs.KERF_IN);
- across it: as many rips as its real width holds, kerf between them, when he gives the piece's width;
- the pieces, the board feet they come from, and the offcut left.

Without a piece's length it asks for it, with a common cutting board's size as the example. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.build_calcs import KERF_IN

TRIM_IN = 1.0  # off the ends of a board before measuring: checks and rough ends
ACTUAL_IN = {2: 1.5, 3: 2.5, 4: 3.5, 5: 4.5, 6: 5.5, 8: 7.25, 10: 9.25, 12: 11.25}  # a nominal width's real width
_NOMINAL = re.compile(r"\b([12])\s*x\s*(\d{1,2})(?:\s*x\s*(\d{1,2}))?\b", re.I)  # "1x10", "1x10x8"
_BOARD_FT = re.compile(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:-\s*)?(?:foot|feet|ft|')\s+(?:long\s+)?(?:board|plank|piece of|"
                       r"length|1x|2x)", re.I)
_BOARD_IN = re.compile(r"\b(\d{2,3})\s*(?:inch|in|\")\s+(?:long\s+)?(?:board|plank)", re.I)
_PIECE = re.compile(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:inch(?:es)?|in|\")?\s*(?:by|x)\s*(\d{1,2}(?:\.\d+)?)\s*(?:inch(?:es)?|"
                    r"in|\")", re.I)
_PIECE_LEN = re.compile(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:-\s*)?(?:inch|in|\")\s*(?:long\s+)?(?:pieces?|cuts?|boards?|"
                        r"cutting boards?|blanks?|lengths?|parts?)\b", re.I)


def sizes(words: str) -> dict:
    """Pure logic. {board_in, board_width_in, piece_in, piece_width_in} from his words, each None when not said; a
    nominal board ("1x10x8") gives its real width and, with a third number, its length in feet; in its place the word
    "board" is left, so "an 8 foot 2x4" still reads its length."""
    said = str(words or "")
    out = {"board_in": None, "board_width_in": None, "piece_in": None, "piece_width_in": None}
    nominal = _NOMINAL.search(said)
    if nominal:
        out["board_width_in"] = ACTUAL_IN.get(int(nominal.group(2)))
        if nominal.group(3):
            out["board_in"] = float(nominal.group(3)) * 12
        said = said[:nominal.start()] + " board " + said[nominal.end():]  # "an 8 foot 2x4": its length still read
    feet = _BOARD_FT.search(said)
    if feet and out["board_in"] is None:
        out["board_in"] = float(feet.group(1)) * 12
    inches = _BOARD_IN.search(said)
    if inches and out["board_in"] is None:
        out["board_in"] = float(inches.group(1))
    piece = _PIECE.search(said)
    if piece:
        a, b = float(piece.group(1)), float(piece.group(2))
        out["piece_in"], out["piece_width_in"] = max(a, b), min(a, b)
    else:
        length = _PIECE_LEN.search(said)
        if length:
            out["piece_in"] = float(length.group(1))
    return out


def fit(span: float, piece: float, trim: float = 0.0) -> tuple[int, float]:
    """Pure logic. (how many pieces fit along `span` inches after `trim`, with a kerf between each; the inches left)."""
    usable = span - trim
    if piece <= 0 or usable < piece:
        return 0, max(usable, 0.0)
    many = math.floor((usable + KERF_IN) / (piece + KERF_IN))
    return many, round(usable - many * piece - (many - 1) * KERF_IN, 2)


def say(context, words: str = "") -> str:
    """The answer (see the module's opening)."""
    got = sizes(words)
    if not got["board_in"]:
        return ("How long is the board? Like \"how many 12 by 8 inch cutting boards from a 1x10x8?\" or \"how many 18 "
                "inch pieces from an 8 foot board?\"")
    if not got["piece_in"]:
        return ("What size are the pieces? A common cutting board is 12 by 8 inches: say \"how many 12 by 8 inch "
                "cutting boards from a 1x10x8?\" and I'll work it out with the saw kerf.")
    along, left = fit(got["board_in"], got["piece_in"], TRIM_IN)
    feet = f"{got['board_in'] / 12:g}"
    article = "an" if feet.startswith("8") or feet in ("11", "18") else "a"
    out = (f"From {article} {feet} foot board, {TRIM_IN:g} inch trimmed off the ends: {along} piece"
           f"{'s' if along != 1 else ''} {got['piece_in']:g} inches long, with a {KERF_IN:g} inch kerf between each")
    if got["piece_width_in"] and got["board_width_in"]:
        across, _side = fit(got["board_width_in"], got["piece_width_in"])
        if across == 0:
            return (out + f", but a {got['board_width_in']:g} inch wide board can't give {got['piece_width_in']:g} inch "
                    "wide pieces: glue up two boards edge to edge, or pick a wider one.")
        total = along * across
        out += (f", {across} across its {got['board_width_in']:g} inch real width: {total} piece"
                f"{'s' if total != 1 else ''} {got['piece_in']:g} by {got['piece_width_in']:g}")
    elif got["piece_width_in"]:
        out += f" (say the board's size, like a 1x10, and I'll count how many fit across)"
    return out + f"; about {left:g} inches left over. Cut one first and measure before cutting the rest."


def register_cut_yield_actions(registry) -> None:
    """Registers cut_yield (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="cut_yield", domain="toolbox",
        description="How many pieces of a size a board gives, with the saw kerf and end trim, across its real width "
                    "too.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("pieces from a board", "pieces out of a board", "cutting boards from a", "how many can i cut")))
