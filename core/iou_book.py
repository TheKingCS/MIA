"""
core.iou_book
===============

Money people owe him (DEC-0301, Zac 2026-12-04: "Mike owes me $50"). Each IOU is who owes it, how much, what for, and
since when, and what's been paid back, in part or all; customer orders stay the business book's (core/receivables).

**What's kept** (`Iou`, `IouBook`, `ious.json` in the person's own folder, sealed at rest like his other money): one
record an IOU, written through `atomic_write_text` so "undo that" restores it. Paying back more than is left is
refused, never a negative balance; paying the rest closes it, and a closed IOU stays in the file as history.

**Read** (`open_ious`, `owed_by`, `say`, its days in words by `since_said`): the open ones, oldest first, by person (each word of a person's name said:
"Mike" is Mike Smith's, never Mikey's), and the total; amounts in his currency (core/region.money). Facts in code;
the model only phrases them. Changes are actions (core/iou_actions.py: iou.add, iou.paid, iou.delete).
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import json
import re
import uuid
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_FILE = "ious.json"


@dataclass
class Iou:
    """One debt owed to him: who, how much, what for, since when, and what's been paid back (and when, all of it)."""
    iou_id: str
    who: str
    amount: float
    what: str = ""
    owed_on: str = ""  # ISO date
    paid: float = 0.0
    paid_on: str = ""  # the day it was paid off, "" while open
    origin: str = "said"  # where the fact came from: he said it (DEC-0173)
    at: str = ""  # when it was noted (ISO)

    @property
    def left(self) -> float:
        """What's still owed."""
        return round(max(0.0, self.amount - self.paid), 2)


def _words(text: str) -> set:
    """Pure logic. A name's words, lower case."""
    return set(re.findall(r"[a-z0-9']+", str(text or "").lower()))


class IouBook:
    """His IOUs (see the module's opening): add, pay back, remove, and read the open ones."""

    # The epistemic contract (DEC-0173, G3): each IOU is his own word, kept with when it was noted.
    EPISTEMIC = {"record": Iou, "source": "origin", "at": "at", "how": "said"}

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the person's file (data/ by default) and loads it."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._file = self.data_dir / _FILE
        self._load()

    def _load(self) -> None:
        """Reads the IOUs; an unreadable file is logged, reported and starts empty."""
        self.ious: list[Iou] = []
        if not self._file.exists():
            return
        try:
            raw = json.loads(open_text(self._file))
            fields = Iou.__dataclass_fields__
            self.ious = [Iou(**{k: v for k, v in d.items() if k in fields}) for d in raw.get("ious", [])]
        except (ValueError, OSError, TypeError, AttributeError):
            log.exception("ious.json unreadable — starting empty.")
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again (after undo restored it)."""
        self._load()

    def _save(self) -> None:
        """Writes the IOUs atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._file, json.dumps({"ious": [asdict(i) for i in self.ious]}, indent=2))

    def get(self, iou_id: str) -> Optional[Iou]:
        """One IOU by its id, or None."""
        return next((i for i in self.ious if i.iou_id == iou_id), None)

    def add(self, who: str, amount: float, what: str = "", owed_on: str = "") -> Iou:
        """Keeps a new IOU; ValueError without a person or a positive amount."""
        who = " ".join(str(who or "").split())
        if not who:
            raise ValueError("Who owes it?")
        try:
            amount = round(float(amount), 2)
        except (TypeError, ValueError):
            raise ValueError("How much do they owe?") from None
        if not 0 < amount < 1_000_000:
            raise ValueError("How much do they owe?")
        from datetime import datetime

        iou = Iou(uuid.uuid4().hex[:10], who[:60], amount, " ".join(str(what or "").split())[:120],
                  owed_on or date.today().isoformat(), at=datetime.now().isoformat(timespec="seconds"))
        self.ious.append(iou)
        self._save()
        from core import life_events

        life_events.record(self, "iou_added", f"Noted money owed by {iou.who}", refs=[f"iou:{iou.iou_id}"])
        return iou

    def pay(self, iou_id: str, amount: Optional[float] = None, on: str = "") -> Iou:
        """Takes a payment off an IOU (all that's left when no amount is said); ValueError for an unknown one, nothing
        left, or more than is left."""
        iou = self.get(iou_id)
        if iou is None:
            raise ValueError("I don't have that IOU.")
        if iou.left <= 0:
            raise ValueError(f"{iou.who} has already paid that back.")
        paying = iou.left if amount in (None, "") else round(float(amount), 2)
        if paying <= 0:
            raise ValueError("How much did they pay back?")
        if paying > iou.left + 0.005:
            raise ValueError(f"That's more than the {paying_left(iou)} left.")
        iou.paid = round(iou.paid + paying, 2)
        if iou.left <= 0:
            iou.paid_on = on or date.today().isoformat()
        self._save()
        from core import life_events

        life_events.record(self, "iou_paid", f"{iou.who} paid back money owed", refs=[f"iou:{iou.iou_id}"])
        return iou

    def remove(self, iou_id: str) -> Iou:
        """Deletes an IOU (a mistake, or forgiven); ValueError for an unknown one."""
        iou = self.get(iou_id)
        if iou is None:
            raise ValueError("I don't have that IOU.")
        self.ious = [i for i in self.ious if i.iou_id != iou_id]
        self._save()
        return iou

    def open_ious(self) -> list[Iou]:
        """What's still owed, oldest first."""
        return sorted((i for i in self.ious if i.left > 0), key=lambda i: (i.owed_on, i.iou_id))

    def owed_by(self, who: str) -> list[Iou]:
        """The open IOUs of the person his words name (each word of the name said), oldest first."""
        said = _words(who)
        return [i for i in self.open_ious() if said and said <= _words(i.who)]


def paying_left(iou: Iou) -> str:
    """What's left on an IOU, in his currency."""
    from core.region import money

    return money(iou.left)


def since_said(day: str, today=None) -> str:
    """Pure logic. The day an IOU began, in words (sweep 271: it had been "since 2026-12-21"): "today", "yesterday",
    "Nov 1", with the year when it isn't this one; a day that isn't a date is said as given."""
    from datetime import date

    today = today or date.today()
    try:
        when = date.fromisoformat(str(day)[:10])
    except ValueError:
        return str(day)
    gap = (today - when).days
    if gap == 0:
        return "today"
    if gap == 1:
        return "yesterday"
    return f"{when:%b} {when.day}" + (f", {when.year}" if when.year != today.year else "")


def say(book: IouBook, who: str = "") -> str:
    """For "who owes me money?" (everyone) or "how much does Mike owe me?" (one person): each open IOU, oldest first,
    with what it was for and since when (in words, `since_said`, sweep 271), and the total; that nobody (or that
    person) owes him anything otherwise."""
    from core.region import money

    rows = book.owed_by(who) if who else book.open_ious()
    if not rows:
        return f"{who.strip().title()} doesn't owe you anything I know of." if who else "Nobody owes you money that I know of."
    parts = [f"{i.who} {money(i.left)}" + (f" for {i.what}" if i.what else "") + (f" (since {since_said(i.owed_on)})"
                                                                                     if i.owed_on else "") for i in rows]
    total = sum(i.left for i in rows)
    head = "Owed to you: " if not who else ""
    return head + "; ".join(parts) + (f". {money(total)} in all." if len(rows) > 1 else ".")
