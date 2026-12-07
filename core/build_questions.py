"""
core.build_questions
======================

A build's questions answered from his own records (sweep 165, 2026-12-07: each went to the model): "what materials
do I need for the shed?" that project's open needs (core/assistant_requirement_actions.needs_sentence), "do I have
enough lumber for the coop?" its lumber lines against what he has of each, "what tools do I need to borrow for the
shed?" the tools on its list he doesn't have, and "how far along is the shed?" when no project has that name, saying
so rather than letting the model guess at a build it has no record of.

How: `said(context, text)` reads the question with one regex per kind, finds the project by name
(core/project_time.project_named, every word of its name, "build" and "project" left off), and reads its
requirement lines (core/requirements). Quantities are only ever what's on the list; a fresh list for a structure is
the material_list calculator's (core/build_calcs), offered by name, never worked out here. Returns None for anything
else, so the turn goes on as before. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

_THE = r"(?:the |my |our |that |this )?"
_NAME = r"(?P<name>[\w' -]{2,40}?)"
_END = r"(?: (?:build|project|job))?\s*[?.!]*\s*$"
MATERIALS = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:materials|supplies|lumber|stuff|parts) (?:do|will) (?:i|we) "
                       r"(?:still )?need|what (?:do|will) (?:i|we) (?:still )?need to (?:build|finish|make)|what(?:'s| is) "
                       r"(?:still )?(?:needed|left to buy)) (?:for )?" + _THE + _NAME + _END, re.I)
ENOUGH = re.compile(r"^\s*(?:hey mia,? )?(?:do|have) (?:i|we) (?:got |have )?enough (?P<what>lumber|wood|boards|2x4s|"
                    r"2x6s|plywood|screws|nails|roofing|siding|concrete|materials) (?:for|to (?:build|finish)) "
                    + _THE + _NAME + _END, re.I)
TOOLS = re.compile(r"^\s*(?:hey mia,? )?what tools (?:do|will) (?:i|we) (?:need to (?:borrow|rent|buy|get)|have to "
                   r"(?:borrow|rent)|still need|need) (?:for|to (?:build|finish)) " + _THE + _NAME + _END, re.I)
FAR_ALONG = re.compile(r"^\s*(?:hey mia,? )?(?:how far along (?:is|am i (?:on|with)) |how(?:'s| is) )" + _THE
                       + r"(?P<name>[\w' -]{2,40}?)(?: (?:build|project|job))?(?: (?:coming(?: along)?|going|"
                       r"progressing))?\s*[?.!]*\s*$", re.I)

# a build he'd name (never "how's the weather going?"): only these say "no project by that name"
BUILD_WORDS = ("shed", "coop", "chicken run", "barn", "fence", "greenhouse", "deck", "porch", "garage", "cabin",
               "pen", "stall", "workshop", "raised bed", "pond", "addition", "remodel", "basement", "patio", "pergola", "gazebo", "treehouse", "hoop house", "root cellar", "smokehouse",
               "outhouse", "carport", "lean-to", "silo", "corral", "hutch", "kennel", "dog house", "doghouse")
LUMBER = re.compile(r"\b(?:2x\d+|4x4s?|4x6s?|6x6s?|lumber|boards?|studs?|plywood|osb|joists?|rafters?|posts?|"
                    r"beams?|siding|t1-11|decking|planks?|timbers?)\b", re.I)
FASTENERS = re.compile(r"\b(?:screws?|nails?|bolts?|lags?|staples?)\b", re.I)
TOOL_WORDS = re.compile(r"\b(?:saw|drill|driver|nailer|nail gun|level|ladder|scaffold|mixer|auger|sander|jack|"
                        r"compressor|tamper|post hole digger|post driver|square|router|planer|jointer|clamps?|"
                        r"grinder|stapler|chalk line|transit|laser|excavator|skid steer|tractor|trailer|"
                        r"wheelbarrow|crimper|bender|torch|welder)\b", re.I)


def _named(context, words: str):
    """His project his words name, or None (core/project_time.project_named: every word of its name, else his words
    all in its name with at most one of its left out, so "the coop" is his Chicken Coop)."""
    from core import project_time

    words = re.sub(r"\s+(?:build|project|job)$", "", " ".join(str(words or "").split()), flags=re.I)
    return project_time.project_named(context, words, whole=True) or project_time.project_named(context, words)


def _is_build(words: str) -> bool:
    """Whether the words name a kind of build (a shed, a coop...), never just any thing."""
    low = " ".join(str(words or "").lower().split())
    return any(re.search(rf"\b{re.escape(w)}\b", low) for w in BUILD_WORDS)


def _open_lines(context, project) -> list:
    """The project's requirement lines still open (needed, partial or found)."""
    book = getattr(context, "requirements", None)
    if book is None:
        return []
    return [r for r in book.for_project(project.project_id) if r.status in ("needed", "partial", "found")]


def _line(r) -> str:
    """One requirement line: how many and what."""
    return f"{r.quantity:g} {r.unit + ' ' if r.unit else ''}{r.item}"


def _no_project(name: str) -> str:
    """What to say when no project has the name: how to start one and where a fresh list comes from."""
    clean = re.sub(r"^(?:the|my|our|that|this)\s+", "", " ".join(name.split()), flags=re.I)
    return (f"You don't have a project called {clean} yet. Say \"start a project called {clean.title()}\" and tell me "
            f"what it needs, or ask \"material list for a 10 by 12 {clean}\" for what one takes.")


def said(context, text: str) -> Optional[str]:
    """The answer to a build question from his records, or None when the words aren't one of these questions (or
    "how's the X going?" names no build)."""
    text = str(text or "")
    for kind, pattern in (("materials", MATERIALS), ("enough", ENOUGH), ("tools", TOOLS), ("far", FAR_ALONG)):
        asked = pattern.match(text)
        if asked:
            break
    else:
        return None
    name = asked.group("name")
    if kind == "far" and not _is_build(name):
        return None
    if getattr(context, "projects", None) is None:
        return None
    project = _named(context, name)
    if project is None:
        return _no_project(name) if _is_build(name) else None
    if kind == "far":
        from core import project_status

        return project_status.say(context, project)
    lines = _open_lines(context, project)
    if kind == "materials":
        if not lines:
            return (f"Nothing's open on {project.name}'s needs list. Tell me what it needs (\"{project.name} needs 20 "
                    f"2x4s\"), or ask for a material list at its size.")
        from core.assistant_requirement_actions import needs_sentence

        return needs_sentence(context, project.name)
    if kind == "enough":
        what = asked.group("what").lower()
        pick = FASTENERS if what in ("screws", "nails") else LUMBER
        book = getattr(context, "requirements", None)
        every = [r for r in (book.for_project(project.project_id) if book is not None else [])
                 if pick.search(r.item) and r.status != "dropped"]
        if not every:
            return (f"There's no {what} on {project.name}'s needs list, so I can't say. Tell me what it takes "
                    f"(\"{project.name} needs 20 2x4s\") and I'll keep track of what you have.")
        short = [r for r in every if (r.have or 0) < (r.quantity or 0) and r.status in ("needed", "partial", "found")]
        if not short:
            have = ", ".join(_line(r) for r in every[:6])
            return f"Yes: everything on {project.name}'s list for {what} is on hand ({have})."
        parts = [f"{r.quantity - (r.have or 0):g} {r.unit + ' ' if r.unit else ''}{r.item} (have {r.have or 0:g} of "
                 f"{r.quantity:g})" for r in short[:6]]
        return f"Not yet. {project.name} is still short " + "; ".join(parts) + "."
    tools = [r for r in lines if TOOL_WORDS.search(r.item)]
    if not tools:
        return (f"No tools on {project.name}'s needs list. Tell me what it takes (\"{project.name} needs a framing "
                f"nailer\") and I'll keep it with the rest.")
    return f"{project.name}'s list still has these tools you don't have: " + ", ".join(r.item for r in tools[:8]) + "."
