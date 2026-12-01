"""
core.measuring
================

A check passed by his measurements (docs/future/INTERACTIVE_LABS_PLAN.md step 4: carpentry's evidence is a
measurement): he says what each mark or part was meant to be and what he measured ("24 at 23 15/16, 36 at
36 1/16"), and code judges each against the check's own tolerance, never the model.

- **Lengths as he says them** (`length`, pure logic): inches with a fraction ("23 15/16", "23-15/16", "15/16",
  "23.9375"), feet and inches ("2' 3 1/2\\"", "2 ft 3 1/2 in"), or millimetres ("610 mm"), as inches.
- **His measurements** (`pairs`, pure logic): each "meant at got" pair ("24 at 23 15/16", "36 -> 36 1/16", "48: 48"),
  or one target with several cuts ("all 24: 23 15/16, 24, 24 1/16").
- **The tolerance** (`tolerance`, pure logic): from the check's own unit ("marks within 1/16 in" is 1/16 in).
- **The judgement** (`judge`): how many are within it, which aren't and by how much; passed when at least the
  check's mark are within. The attempt is kept on his path either way (core/paths.verify, how "measured").
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Optional

MEASURED = "measured"
_NUM = r"\d+(?:\.\d+)?"
_FRAC = r"\d+/\d+"


def length(text: str) -> Optional[float]:
    """Pure logic. A length as he says it, in inches; None when it isn't one."""
    said = " ".join(str(text or "").lower().replace("”", '"').replace("’", "'").split())
    said = said.replace("inches", "in").replace("inch", "in").replace("feet", "ft").replace("foot", "ft")
    mm = re.fullmatch(rf"({_NUM})\s*(?:mm|millimet(?:er|re)s?)", said)
    if mm:
        return float(mm.group(1)) / 25.4
    feet = 0.0
    found = re.match(rf"({_NUM})\s*(?:'|ft)\s*", said)
    if found:
        feet, said = float(found.group(1)), said[found.end():]
    said = re.sub(r"\s*(?:\"|in)\s*$", "", said).strip()
    if not said:
        return feet * 12 if found else None
    whole = re.fullmatch(rf"({_NUM})(?:[\s-]+({_FRAC}))?", said)
    frac = re.fullmatch(rf"({_FRAC})", said)
    if whole:
        inches = float(whole.group(1)) + (float(Fraction(whole.group(2))) if whole.group(2) else 0.0)
    elif frac:
        inches = float(Fraction(frac.group(1)))
    else:
        return None
    return feet * 12 + inches


_PAIR = re.compile(r"^(.+?)\s*(?:\bat\b|\bgot\b|\bwas\b|\bcame (?:out )?(?:to|at)\b|->|=>|:)\s*(.+)$")


def pairs(text: str) -> list[tuple[float, float]]:
    """Pure logic. His measurements as (meant, got) in inches; [] when none can be read. One target with several
    cuts ("all 24: 23 15/16, 24") gives that target to each."""
    said = " ".join(str(text or "").lower().split())
    shared = re.match(r"^(?:all|each|every one)\s+(?:at\s+|to\s+)?(.+?)\s*(?::|,|-)\s*(.+)$", said)
    if shared:
        target = length(shared.group(1))
        gots = [length(p) for p in re.split(r"\s*[,;]\s*|\s+and\s+", shared.group(2)) if p.strip()]
        return [(target, g) for g in gots if g is not None] if target is not None else []
    out = []
    for part in re.split(r"\s*[,;]\s*|\s+and\s+", said):
        found = _PAIR.match(part.strip())
        if found:
            meant, got = length(found.group(1)), length(found.group(2))
            if meant is not None and got is not None:
                out.append((meant, got))
    return out


def tolerance(unit: str) -> Optional[float]:
    """Pure logic. A check's tolerance in inches from its unit ("marks within 1/16 in"), or None without one."""
    found = re.search(rf"within\s+({_FRAC}|{_NUM})\s*(?:in|\"|inch)", str(unit or "").lower())
    return float(Fraction(found.group(1))) if found else None


def _said(inches: float) -> str:
    """Pure logic. A small difference as the nearest 32nd of an inch ("1/16 in")."""
    f = Fraction(round(abs(inches) * 32), 32)
    return f"{f.numerator}/{f.denominator} in" if f.numerator else "dead on"


def judge(check, text: str) -> dict:
    """Pure logic. {within, total, off [(meant, got, by)], passed, tolerance}: his measurements against the check's
    tolerance and mark. ValueError when none can be read or the check has no tolerance."""
    tol = tolerance(check.unit)
    if tol is None:
        raise ValueError("That check has no tolerance to measure against.")
    got = pairs(text)
    if not got:
        raise ValueError("Tell me each one as what it should be and what you measured, like \"24 at 23 15/16, 36 at "
                         "36 1/16\".")
    within = [(m, g) for m, g in got if abs(g - m) <= tol + 1e-9]
    off = [(m, g, _said(g - m)) for m, g in got if abs(g - m) > tol + 1e-9]
    return {"within": len(within), "total": len(got), "off": off, "tolerance": tol,
            "passed": len(within) >= check.passes_at}


def verify(context, program, check, payload) -> dict:
    """The "measured" verifier (core/paths.verify): judges his measurements (`payload["text"]`) and keeps the attempt
    on his path, its value the number within tolerance."""
    text = payload.get("text") if isinstance(payload, dict) else str(payload or "")
    got = judge(check, text)
    done = context.paths.attempt(program, check.id, got["passed"], value=float(got["within"]), how=MEASURED,
                                 detail=f"{got['within']} of {got['total']} within {_said(got['tolerance'])}")
    said = f"{got['within']} of {got['total']} within {_said(got['tolerance'])}."
    if got["off"]:
        said += " Off: " + "; ".join(f"{_inches(m)} came out {_inches(g)} ({by})" for m, g, by in got["off"][:4]) + "."
    said += (" That passes." if got["passed"] else
             f" It passes at {check.passes_at:g} within: mark from the same end of the tape, and cut on the waste side "
             "of the line.")
    return {"check": check.id, "passed": got["passed"], "said": said, "stage_done": done["stage_done"], **got}


def _inches(value: float) -> str:
    """Pure logic. A length said back to the nearest 16th ("23 15/16 in")."""
    sixteenths = round(value * 16)
    whole, part = divmod(sixteenths, 16)
    f = Fraction(part, 16)
    return f"{whole}{' ' + str(f.numerator) + '/' + str(f.denominator) if part else ''} in"
