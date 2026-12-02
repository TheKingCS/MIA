"""
core.firewood
===============

Firewood for the winter (Jarvis brainstorm, round 4: homestead). "Do I have enough firewood?" says the cords in his
inventory against what a winter takes him: his own figure (`prepared.firewood_cords`, set by voice with
set_preparedness), never a guess; without it, the usual range said as only that and his number asked for.

How: `cords_on_hand(items)` (pure) reads inventory records named as firewood (or a kind of wood with a cord measure;
never bungee or extension cords), in "cords" (full cords, 128 cubic feet) or "face cords"/"ricks" (the piece length
over 48 inches of a cord: a third for 16-inch pieces), with fractions and words ("1 1/2 cords", "half cord"); a record
whose amount it can't read is named, never guessed. `say(context)` compares and says what's short.
"I burn about 4 cords a winter" is kept in code (`reply`, from core/quick_commands.py), and so is a bare number
answering her own question for it ("about 4", "maybe 5 cords" after "How many cords does a winter take you?":
`answer_to_ask`, brainstorm round 19; the model had taken "about 4 cords" for wood stored, and kept nothing).

`say_species` answers "how many BTUs in a cord of oak?", "how much does a cord weigh?" and "what's the best firewood?"
from `SPECIES` (the usual extension tables: heat and seasoned weight a cord; a sweep, 2026-12-01), and "how long does
firewood take to season?" (`season_time`: dense woods in `SLOW_TO_SEASON` take a year or two).
"""

from __future__ import annotations

import re
from typing import Optional

FACE_CORD = 1 / 3  # a face cord (rick) of 16-inch pieces is about a third of a full cord (4 x 8 ft x the length)
# Only wood: "bungee cords", "an extension cord" and "a cord of rope" are never firewood
_WOOD = re.compile(r"\b(?:fire ?wood|split wood|wood ?pile|cord ?wood|seasoned wood)\b", re.I)
# A kind of wood counts only with a cord measure ("oak, 2 cords"): never "an oak dining table" or "a log splitter"
_KIND = re.compile(r"\b(?:hardwood|softwood|logs|oak|maple|hickory|ash|birch|cherry|locust|pine)\b", re.I)
_FACE = re.compile(r"\b(?:face cords?|ricks?)\b", re.I)
_CORD = re.compile(r"\b(?:bush )?cords?\b", re.I)
_LENGTH = re.compile(r"(\d{1,2})\s*(?:\"|in\b|inch(?:es)?)", re.I)
# An amount of cords said in the name: "2 cords", "1.5 cords", ".5 cord", "1/2 cord", "1 1/2 cords", "half cord",
# "a cord and a half"
_AMOUNT = re.compile(r"(?:(\d+)\s+)?(\d+)/(\d+)\s*(?=(?:face |bush )?cords?\b|ricks?\b)"
                     r"|(\d*\.\d+|\d+)\s*(?=(?:face |bush )?cords?\b|ricks?\b)", re.I)
_WORD_AMOUNTS = (("a cord and a half", 1.5), ("cord and a half", 1.5), ("one and a half", 1.5), ("half a cord", 0.5),
                 ("half cord", 0.5), ("quarter cord", 0.25))


def _amount(name: str) -> Optional[float]:
    """Pure logic. The cords (or face cords) said in a record's name, or None when it says no amount."""
    low = name.lower()
    for words, value in _WORD_AMOUNTS:
        if words in low:
            return value
    m = _AMOUNT.search(low)
    if not m:
        return None
    if m.group(3):
        return float(m.group(1) or 0) + float(m.group(2)) / float(m.group(3))
    return float(m.group(4))


def _face_share(name: str) -> float:
    """Pure logic. What one face cord is of a full cord: its piece length over 48 inches, 16 inches unless said."""
    length = _LENGTH.search(name)
    inches = int(length.group(1)) if length else 16
    return inches / 48 if 6 <= inches <= 48 else FACE_CORD


def cords_on_hand(items: list) -> tuple[float, list]:
    """Pure logic. (full cords of firewood in his records, the firewood records whose amount couldn't be read). Only
    records named as firewood count, or a kind of wood with a cord measure ("oak, 2 cords"). The amount is the one in
    the name ("Firewood 1 1/2 cords", "half cord") times how many when the quantity is above one; with none in the
    name, a record named in cords ("Firewood (cords)") counts its quantity. A face cord is its piece length over 48
    inches of a full cord (16 inches, a third, unless said). A record that says no amount, one with an amount in its
    name but a count of 0, or "cord wood" by the piece, is named, never guessed."""
    total, unread = 0.0, []
    for item in items:
        name = str(getattr(item, "name", "") or "")
        face = bool(_FACE.search(name))
        if not (_WOOD.search(name) or (_KIND.search(name) and (face or _CORD.search(name)))):
            continue
        if not face and not _CORD.search(name):
            unread.append(name)  # firewood with no cord measure
            continue
        try:
            qty = float(getattr(item, "quantity", 0) or 0)
        except (TypeError, ValueError):
            qty = 0.0
        said = _amount(name)
        if said is not None and qty > 0:
            cords = said * (qty if qty > 1 else 1)
        elif said is None and qty > 0 and not re.search(r"\bcord ?wood\b", name, re.I):
            cords = qty
        else:
            unread.append(name)
            continue
        total += cords * (_face_share(name) if face else 1.0)
    return round(total, 2), unread


def _setting(context, key: str) -> Optional[float]:
    """His number setting, or None."""
    try:
        from core import person_settings

        value = person_settings.get(context, key, None)
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError, AttributeError):
        return None


_BURN = re.compile(r"^\s*(?:i|we)\s+(?:usually\s+|probably\s+)?(?:burn|go through|use)\s+(?:about\s+|around\s+|"
                   r"roughly\s+)?(\d+(?:\.\d+)?)\s+(face\s+)?cords?\b", re.I)


def reply(context, text: str) -> Optional[str]:
    """"I burn about 4 cords a winter" kept, in code (core/quick_commands.py): the model only echoed it (live check
    through the whole turn, 2026-11-24). Then the firewood check against it. None for other words."""
    found = _BURN.search(text or "")
    if not found or "winter" not in (text or "").lower() and "year" not in (text or "").lower():
        return None
    from core.assistant_today_actions import _action_set_preparedness

    cords = float(found.group(1)) * (1 / 3 if found.group(2) else 1)  # a face cord is about a third of a cord
    kept = _action_set_preparedness(context, {"firewood_cords": round(cords, 2)})
    return kept + " " + say(context)


ASK = "How many cords does a winter take you?"
_BARE = re.compile(r"^\s*(?:oh,?\s+)?(?:about|around|roughly|maybe|probably|like|usually|close to|i'?d say)?\s*"
                   r"(\d+(?:\.\d+)?)\s*(face\s+)?(?:cords?)?(?:\s+(?:a|per|each)\s+(?:winter|year))?\s*[.!]?\s*$", re.I)


def answer_to_ask(context, last_reply: str, text: str) -> Optional[str]:
    """A bare number answering her own question (`ASK`, in her last reply) kept as his winter's figure, then the
    firewood check against it; None when her last reply didn't ask, or the words aren't a number of cords (a quarter to
    30)."""
    if ASK not in (last_reply or ""):
        return None
    found = _BARE.match(text or "")
    if not found:
        return None
    cords = float(found.group(1)) * (1 / 3 if found.group(2) else 1)
    if not 0.25 <= cords <= 30:
        return None
    from core.assistant_today_actions import _action_set_preparedness

    kept = _action_set_preparedness(context, {"firewood_cords": round(cords, 2)})
    return kept + " " + say(context)


def say(context) -> str:
    """For "do I have enough firewood?": cords on hand against his winter's figure, what's short; without his figure,
    the usual range said as only that and his number asked for (`ASK`, which `answer_to_ask` hears answered)."""
    inventory = getattr(context, "inventory", None)
    have, unread = cords_on_hand(inventory.all_items() if inventory is not None else [])
    need = _setting(context, "prepared.firewood_cords")
    parts = [f"Firewood: about {have:g} cord{'s' if have != 1 else ''} in your inventory." if have else
             "Firewood: none in your inventory with a cord measure (log it like \"firewood, cords\", 3)."]
    if need:
        if have >= need:
            parts.append(f"That covers your {need:g} cords a winter.")
        else:
            parts.append(f"You burn about {need:g} cords a winter, so you're {round(need - have, 2):g} short.")
    else:
        parts.append(ASK + " A wood stove as the main heat often burns 3 to 6, a "
                     "few as backup heat; tell me yours (\"I burn 4 cords a winter\") and I'll keep count.")
    if unread:
        parts.append("I couldn't read how much is in " + ", ".join(unread[:3]) + " (give it in cords or face cords).")
    return " ".join(parts)


# species: (the words that name it, million BTU a cord seasoned, lb a seasoned cord); the usual extension tables
SPECIES = {
    "osage orange": (r"osage(?: orange)?|hedge(?: ?apple)?", 32.9, 4730),
    "hickory": (r"(?:shagbark )?hickory", 27.7, 4330),
    "black locust": (r"(?:black )?locust", 27.9, 3890),
    "white oak": (r"white oak", 29.1, 4200),
    "red oak": (r"red oak|oak", 24.6, 3530),
    "beech": (r"beech", 27.5, 3760),
    "sugar maple": (r"sugar maple|hard maple|rock maple|maple", 25.5, 3760),
    "ash": (r"(?:white )?ash", 23.6, 3690),
    "black walnut": (r"(?:black )?walnut", 22.2, 3190),
    "birch": (r"(?:yellow |paper |white )?birch", 20.8, 3190),
    "cherry": (r"(?:black )?cherry", 20.4, 2930),
    "elm": (r"(?:american )?elm", 20.0, 2870),
    "red maple": (r"red maple|soft maple", 18.6, 2700),
    "douglas fir": (r"douglas fir|doug fir", 21.7, 2970),
    "white pine": (r"(?:white )?pine", 15.9, 2240),
    "cottonwood": (r"cottonwood", 15.8, 2270),
    "aspen": (r"aspen|poplar", 14.7, 2160),
}


def species_named(words: str) -> Optional[str]:
    """Pure logic. The wood his words name, the longest words winning ("red maple" over maple, "white oak" over
    oak), or None."""
    best, longest = None, 0
    for name, (pattern, _btu, _lb) in SPECIES.items():
        found = re.search(rf"\b(?:{pattern})\b", str(words or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


SLOW_TO_SEASON = ("red oak", "white oak", "osage orange", "hickory", "black locust")  # dense: a year or two


def season_time(name: Optional[str] = None) -> str:
    """Pure logic. How long firewood (the species named, or any) takes to season, how to speed it, and how to know:
    dense woods a year or two, light ones (pine, fir, aspen, cottonwood) about 6 months, the rest 6 to 12."""
    if name in SLOW_TO_SEASON:
        head = f"{name.capitalize()} is dense and slow: 1 to 2 years split and stacked."
    elif name in ("douglas fir", "white pine", "cottonwood", "aspen"):  # light woods dry soonest
        head = f"{name.capitalize()}: about 6 months split and stacked, being light."
    elif name:
        head = f"{name.capitalize()}: about 6 to 12 months split and stacked."
    else:
        head = "Most hardwood: 6 to 12 months split and stacked; oak and other dense woods 1 to 2 years; softwood 6 months."
    return (head + " It only dries once split: stack it off the ground in single rows, bark up, in sun and wind, "
            "covered on top and open on the sides; cut and split in late winter or spring to burn the next winter. "
            "It's ready under 20% moisture: a $25 moisture meter on a fresh split face tells you, or the ends crack, "
            "it's lighter, and two pieces knocked together ring rather than thud. Wet wood burns cool and lines the "
            "chimney with creosote, the usual cause of a chimney fire.")


def say_species(context, words: str = "") -> str:
    """For "how many BTUs in a cord of oak?", "how much does a cord of wood weigh?" or "what's the best firewood?": the
    wood his words name (its heat a cord against red oak's, its seasoned weight), else the best few by heat and what a
    seasoned cord of hardwood weighs (the weight first when that is asked, a face cord a third of it); "how long does
    firewood take to season?" its months (`season_time`, "cure" said for it too), only for "how long" (a seasoned cord's weight is the
    weight)."""
    name = species_named(words)
    # never "seasoned oak"; "cure" said for it too (a sweep, 2026-12-02)
    if re.search(r"\bhow long\b[^?]*\b(?:season\w*|dry(?: out)?|cure)\b", str(words or ""), re.I):
        return season_time(name)
    if name is None and re.search(r"\bweigh\w*\b|\bweight\b", str(words or ""), re.I):
        # the weight asked, the weight first (a sweep, 2026-12-02: it had led with the hottest woods)
        face = " A face cord (one 16 in row) is about a third of that." if re.search(r"\bface\b", str(words or ""),
                                                                                       re.I) else ""
        return ("A full cord (4 by 4 by 8 ft) of seasoned hardwood weighs about 3,000 to 4,500 lb: oak and hickory "
                "near the top, ash and maple about 3,500, softwoods like pine 2,000 to 2,500. Green, about half again "
                f"(5,000 lb or more for oak).{face} A half-ton pickup usually carries a third to half a cord of it; "
                "name the wood (\"a cord of red oak\") for its own figure.")
    if name is None:
        best = sorted(SPECIES.items(), key=lambda kv: -kv[1][1])[:6]
        listed = "; ".join(f"{n} {btu:g} million BTU a cord" for n, (_p, btu, _lb) in best)
        return (f"The hottest firewood, seasoned: {listed}. Oak, maple, ash and beech are the everyday best: hot, easy "
                "to split (ash splits and burns soonest), and common. Pine and poplar burn fast and cooler: good for "
                "kindling and shoulder seasons. A seasoned cord of hardwood weighs about 3,000 to 4,500 lb (green, half "
                "again). Burn it under 20% moisture: split and stacked off the ground, covered on top, 6 to 12 months "
                "(oak 1 to 2 years).")
    _pattern, btu, lb = SPECIES[name]
    oak = SPECIES["red oak"][1]
    vs = "" if name == "red oak" else (f", {abs(btu - oak) / oak * 100:.0f}% {'more' if btu > oak else 'less'} than "
                                         "red oak" if abs(btu - oak) >= 0.5 else ", about the same as red oak")
    return (f"A seasoned cord of {name}: about {btu:g} million BTU{vs}, and about {lb:,} lb (green, about "
            "half again). Season it 6 to 12 months split and stacked (oak 1 to 2 years) to burn under 20% moisture. "
            "Usual extension figures.")
