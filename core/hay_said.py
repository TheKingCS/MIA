"""
core.hay_said
===============

"How much hay do I have?" and "how long will my hay last?" (sweep 165, 2026-12-07: both went to the model) from his
household inventory, the only place hay is kept: every item whose name says hay (or straw, asked for) added up with
where it sits. How long it lasts takes how fast it's fed, which no record holds, so it's asked for: "how many bales a
day?", and once said in the question ("how long will 40 bales last at 2 a day?") worked out here, never guessed.

How: `said(context, text)` reads the question, sums `context.inventory` items by name, and returns the sentence, or
None for any other question. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:much|many) (?:bales (?:of )?)?(?P<what>hay|straw)(?: bales)? (?:do|have) "
                 r"(?:i|we) (?:got|have)?(?: left| on hand| in the barn| stored)?|how many bales (?:of (?P<what2>hay|straw) )?"
                 r"(?:do|have) (?:i|we) (?:got |have )?(?:left|on hand|in the barn|stored)?|how long (?:will|is|does|would) "
                 r"(?:my |our |the )?(?P<what3>hay|straw)(?: supply)? (?:last|go|hold out)(?: us| me)?(?: at (?P<rate>\d+"
                 r"(?:\.\d+)?) (?:bales? )?a day)?)\s*[?.!]*\s*$", re.I)


def _plural(n: float, word: str) -> str:
    """'1 bale', '3 bales'."""
    return f"{n:g} {word}" + ("" if n == 1 else "s")


def said(context, text: str) -> Optional[str]:
    """What he has of hay (or straw) from his inventory, and how long it lasts when he's said a day's use; None for
    anything else."""
    asked = ASK.match(str(text or ""))
    if not asked:
        return None
    what = (asked.group("what") or asked.group("what2") or asked.group("what3") or "hay").lower()
    lasting = asked.group("what3") is not None
    inventory = getattr(context, "inventory", None)
    if inventory is None:
        return None
    items = [i for i in inventory.all_items() if re.search(rf"\b{what}\b", i.name, re.I)]
    total = sum(int(i.quantity or 0) for i in items)
    if not items:
        return (f"No {what} in your inventory, so I can't say. Tell me what you put up (\"add 60 bales of {what} to "
                f"the inventory, in the barn\") and I'll keep count.")
    where = "; ".join(f"{i.name}: {i.quantity}" + (f" ({i.location})" if i.location else "") for i in items[:6])
    have = f"You have {_plural(total, 'bale')} of {what}"  # hay is counted by the bale
    have = f"{have} ({where})" if len(items) > 1 or items[0].location else have
    if not lasting:
        return have + "."
    rate = float(asked.group("rate")) if asked.group("rate") else 0.0
    if rate <= 0:
        return (f"{have}. How many bales a day do you feed? Say \"how long will my {what} last at 2 a day\" and I'll "
                "work it out.")
    days = total / rate
    weeks = f", about {days / 7:.0f} weeks" if days >= 14 else ""
    return f"{have}. At {rate:g} a day that's {days:.0f} days{weeks}."
