"""
core.job_steps
================

A job of several steps, shown as a checklist in Talk (DEC-0305 H5, docs/mia_os/MIA_OS_HANDS_PLAN.md §5b: "a running
job shown as a checklist in Talk"). When one reply of hers runs two or more changes (core/assistant_turn.py, each its
own undo), each is one step: while it runs her orb says "Step 2 of 3: move file" (`running_words`, through
core/orb_state.doing, so every orb and Talk's thinking line show the progress live), and her reply carries the list,
each step with how it ended (`step`):

- `done`: it ran;
- `waiting`: it put a card up for his yes (her pending cards grew while it ran: the Trash, a folder move, a press
  of Save);
- `failed`: it broke, or wasn't run (the tool registry's own words for those, `FAILED_STARTS`).

The words of each step are her own confirmation's first sentence, so the checklist says what she said, never a
second account of it. Pure logic apart from `pending_count`, which asks the person's ActionCenter.
"""

from __future__ import annotations

import re
from typing import Optional

DONE, WAITING, FAILED = "done", "waiting", "failed"
MIN_STEPS = 2  # one change is just her reply; a checklist starts at two
# How core/assistant_actions.execute and core/assistant_turn say a step broke or wasn't run.
FAILED_STARTS = ("Something on my side broke", "I got that mixed up on my end")
_UNDO_HINT = re.compile(r"\s*Say \"undo that\"[^.]*\.?\s*$", re.I)


def running_words(number: int, total: int, name: str) -> str:
    """Pure logic. What her orb says while one step runs: "Step 2 of 3: move file" (the tool's name in words)."""
    return f"Step {number} of {total}: {str(name or '').replace('_', ' ').strip()}"[:60]


def first_sentence(said: str, limit: int = 140) -> str:
    """Pure logic. Her confirmation's first sentence, without the "Say "undo that"" hint, for the checklist."""
    text = _UNDO_HINT.sub("", " ".join(str(said or "").split()))
    found = re.match(r"(.+?[.!?])(?:\s|$)", text)
    text = found.group(1) if found else text
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def status_of(said: str, cards_before: int, cards_after: int) -> str:
    """Pure logic. How a step ended: failed by the registry's words, waiting when a card went up, else done."""
    if str(said or "").strip().startswith(FAILED_STARTS):
        return FAILED
    return WAITING if cards_after > cards_before else DONE


def step(name: str, said: str, cards_before: int, cards_after: int) -> dict:
    """Pure logic. One checklist line: {"tool", "words", "status"}."""
    return {"tool": str(name or ""), "words": first_sentence(said), "status": status_of(said, cards_before, cards_after)}


def checklist(steps: list) -> list:
    """Pure logic. The steps to show: all of them when there are at least MIN_STEPS, else none (one change is just
    her reply)."""
    return list(steps) if len(steps) >= MIN_STEPS else []


def pending_count(context) -> int:
    """How many cards wait for this person's yes now (0 when there's no ActionCenter or it can't say)."""
    actions = getattr(context, "actions", None)
    if actions is None:
        return 0
    try:
        from core.person_settings import person_id

        return len(actions.pending(person_id(context)))
    except Exception:  # noqa: BLE001 - a checklist never breaks the job it shows
        return 0


def summary(steps: list) -> Optional[str]:
    """Pure logic. The checklist in a line for a screen reader or a log: "3 steps: 2 done, 1 waiting for your yes";
    None when there's no checklist."""
    shown = checklist(steps)
    if not shown:
        return None
    counts = {s: sum(1 for x in shown if x.get("status") == s) for s in (DONE, WAITING, FAILED)}
    parts = [f"{counts[DONE]} done"] if counts[DONE] else []
    if counts[WAITING]:
        parts.append(f"{counts[WAITING]} waiting for your yes")
    if counts[FAILED]:
        parts.append(f"{counts[FAILED]} didn't work")
    return f"{len(shown)} steps: " + ", ".join(parts)
