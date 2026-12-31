"""
core.fact_clash
=================

A fact he asks MIA to remember that says something else about the same thing than one she keeps ("My truck is red",
then "My truck is blue"): she asks "Should this replace what you told me before?" instead of keeping both as true
(Zac's pick, 2026-12-31, "Yes, all three", for D-016: both had been kept as current, and both were handed to the
model for "what color is my truck?").

`clashing(text, memories)` (pure): the kept memory this fact contradicts, or None. Two facts clash only when they say
the same kind of thing about the same subject with the same verb ("my truck is ...", "my tank holds ..."): a colour
and another colour, a number and another number of the same unit ("60 gallons", "80 gallons"; "5W-30", "10W-30"),
or a name ("is called Rex", "is called Max"). Anything else can both be true ("My truck is a Ford" and "My truck is
red"), so it's kept as before.

Pure logic.
"""

from __future__ import annotations

import re
from typing import Optional

_FACT = re.compile(r"^\s*(?:my|our|the)\s+(?P<subject>[a-z0-9][\w' -]*?)\s+(?P<verb>is named|is called|are named|"
                   r"are called|is|are|holds|hold|has|have|weighs|weigh|takes|take|runs on|run on|uses|use|costs|cost)"
                   r"\s+(?P<value>.+?)\s*[.!]?\s*$", re.I)
_COLOURS = frozenset("red orange yellow green blue purple violet pink brown black white gray grey silver gold tan beige "
                     "maroon navy teal cream bronze copper".split())
_SHADES = frozenset("dark light bright pale deep metallic".split())
_NUMBER = re.compile(r"(\d+(?:[.,]\d+)?)\s*([a-z%]+)?", re.I)


def _parts(text: str) -> Optional[tuple[str, str, str]]:
    """Pure logic. (subject, verb, value) of a simple fact ("my truck", "is", "red"), lowercased, or None."""
    found = _FACT.match(str(text or ""))
    if not found:
        return None
    subject = " ".join(found.group("subject").lower().split())
    subject = subject[:-1] if subject.endswith("s") and not subject.endswith("ss") else subject
    verb = found.group("verb").lower().replace("are", "is").replace("hold", "holds").replace("holdss", "holds")
    return subject, " ".join(verb.split()), " ".join(found.group("value").lower().split())


def _kind(verb: str, value: str) -> Optional[tuple]:
    """Pure logic. What kind of thing a value says, comparable with another of the same kind: ("colour", words),
    ("number", unit, figure) or ("name", name); None for anything else."""
    if verb.endswith(("named", "called")):
        return ("name", value)
    words = re.findall(r"[a-z]+", value)
    if words and all(w in _COLOURS or w in _SHADES or w == "and" for w in words) and any(w in _COLOURS for w in words):
        return ("colour", tuple(words))
    number = _NUMBER.search(value)
    if number:
        return ("number", (number.group(2) or "").lower(), number.group(1).replace(",", ""))
    return None


def clashing(text: str, memories: list):
    """Pure logic. The kept memory (one with `text`) that this new fact contradicts, or None (see the module's
    opening). A memory no longer current (`holds_until` set) is never one."""
    new = _parts(text)
    if new is None:
        return None
    new_kind = _kind(new[1], new[2])
    if new_kind is None:
        return None
    for memory in memories or []:
        if getattr(memory, "holds_until", ""):
            continue
        old = _parts(getattr(memory, "text", ""))
        if old is None or old[0] != new[0] or old[1] != new[1] or old[2] == new[2]:
            continue
        old_kind = _kind(old[1], old[2])
        if old_kind is None or old_kind[0] != new_kind[0]:
            continue
        if new_kind[0] == "number" and old_kind[1] != new_kind[1]:
            continue  # "60 gallons" and "2 hoses" aren't the same kind of number
        if old_kind != new_kind:
            return memory
    return None


def question(old: str, new: str) -> str:
    """The question asked before a fact that contradicts a kept one replaces it."""
    return f"You told me before: \u201c{old}\u201d Should \u201c{new}\u201d replace what you told me before?"
