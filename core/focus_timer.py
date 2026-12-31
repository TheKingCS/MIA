"""
core.focus_timer
==================

Focus (DEC-0318, from Zac's video): a stretch of time on one thing, counted down in a ring, and the time kept. The
timer lives here, not on the page, so it carries on when he changes screen, closes the page or picks up his phone.

- `FocusBook` (a personal store, `focus_sessions.json`): the one running (`running`), and each finished one:
  {id, day, what, minutes}. How long it has run is worked out from the clock each time, less any pauses.
- Actions: `focus.start` (minutes, what), `focus.pause`, `focus.resume`, `focus.finish` (keeps the time spent) and
  `focus.drop` (stops without keeping it).
- `focus_page(context, now)`: the screen, and Home's card. A timer whose time ran out while no page was open is kept
  then, as the length he set, on the day it ended.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType
from core.atomic_write import atomic_write_text
from core.data_root import DATA_DIR
from core.logger import get_logger

log = get_logger(__name__)

FILE_NAME = "focus_sessions.json"
LENGTHS = (15, 25, 45, 60)
USUAL = 25
LONGEST = 240
KEPT = 2000  # finished sessions kept


@dataclass
class FocusSession:
    """A finished stretch: the day it ended, what it was on, its whole minutes, and where the fact came from (the timer,
    DEC-0173) with when."""
    id: str
    day: str
    what: str
    minutes: int
    at: str = ""
    origin: str = "timer"


class FocusBook:
    """One person's focus timer and the sessions they've finished."""

    # The epistemic contract (DEC-0173, G3): a session's minutes are the clock's, started and stopped by him.
    EPISTEMIC = {"record": FocusSession, "source": "origin", "at": "at", "how": "observed"}

    def __init__(self, context=None, data_dir: Optional[Path] = None) -> None:
        """Points at the person's file (data/ by default) and loads it."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
        self._file = self.data_dir / FILE_NAME
        self._load()

    def _load(self) -> None:
        """Reads the file (sealed or plain); one that won't read starts empty."""
        from core.at_rest import open_text

        self.running: Optional[dict] = None  # {what, minutes, started, paused_at, paused_seconds}
        self.sessions: list[dict] = []
        if not self._file.exists():
            return
        try:
            data = json.loads(open_text(self._file))
            self.running = data.get("running") or None
            self.sessions = [s for s in data.get("sessions") or [] if isinstance(s, dict)]
        except (OSError, ValueError, AttributeError):
            log.exception("Focus: couldn't read %s; starting empty", self._file)

    def _save(self) -> None:
        """Writes the file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._file, json.dumps({"version": 1, "running": self.running,
                                                  "sessions": self.sessions[-KEPT:]}, indent=2))

    # ------------------------------------------------------------ the clock
    def elapsed(self, now: datetime) -> int:
        """Seconds spent on the running one, pauses left out, never more than its length; 0 with none."""
        r = self.running
        if not r:
            return 0
        until = datetime.fromisoformat(r["paused_at"]) if r.get("paused_at") else now
        spent = (until - datetime.fromisoformat(r["started"])).total_seconds() - float(r.get("paused_seconds") or 0)
        return int(max(0, min(spent, r["minutes"] * 60)))

    def ran_out(self, now: datetime) -> bool:
        """Whether the running one's time is up."""
        return bool(self.running) and self.elapsed(now) >= self.running["minutes"] * 60

    # ------------------------------------------------------------ changes
    def start(self, minutes: int, what: str, now: datetime) -> None:
        """Starts one."""
        self.running = {"what": what, "minutes": minutes, "started": now.isoformat(timespec="seconds"),
                        "paused_at": None, "paused_seconds": 0}
        self._save()

    def pause(self, now: datetime) -> None:
        """Holds the running one."""
        self.running["paused_at"] = now.isoformat(timespec="seconds")
        self._save()

    def resume(self, now: datetime) -> None:
        """Lets a held one go on, the pause left out of its time."""
        held = (now - datetime.fromisoformat(self.running["paused_at"])).total_seconds()
        self.running.update(paused_at=None, paused_seconds=float(self.running.get("paused_seconds") or 0) + max(0, held))
        self._save()

    def finish(self, now: datetime) -> Optional[dict]:
        """Ends the running one and keeps its whole minutes; None (and nothing kept) for under a minute."""
        minutes, r = self.elapsed(now) // 60, self.running
        ended = now
        if self.ran_out(now):  # it may have run out hours ago: it's kept on the day it did
            ended = datetime.fromisoformat(r["started"]) + timedelta(seconds=r["minutes"] * 60 + float(r.get("paused_seconds") or 0))
        kept = asdict(FocusSession(uuid.uuid4().hex[:10], ended.date().isoformat(), r["what"], minutes,
                                   ended.isoformat(timespec="seconds"))) if minutes else None
        if kept:
            self.sessions.append(kept)
        self.running = None
        self._save()
        return kept

    def drop(self) -> None:
        """Ends the running one, keeping nothing."""
        self.running = None
        self._save()

    def settle(self, now: datetime) -> Optional[dict]:
        """Keeps a timer whose time ran out; None while one is still going, or with none."""
        return self.finish(now) if self.ran_out(now) else None


# ---------------------------------------------------------------- the actions


def _book(context) -> FocusBook:
    """The person's focus book, or ActionError."""
    found = getattr(context, "focus", None)
    if found is None:
        raise ActionError("Focus isn't available on this MIA.")
    return found


def _length(params) -> int:
    """The minutes asked for (USUAL when not said); ActionError for something that isn't a sensible length."""
    raw = params.get("minutes")
    if raw in (None, ""):
        return USUAL
    try:
        minutes = int(float(raw))
    except (TypeError, ValueError):
        raise ActionError("How many minutes?") from None
    if not 1 <= minutes <= LONGEST:
        raise ActionError(f"A focus is 1 to {LONGEST} minutes.")
    return minutes


def _going(context, paused: Optional[bool] = None) -> FocusBook:
    """The book with a timer going (held when paused is True, not held when False); ActionError otherwise."""
    book = _book(context)
    if not book.running:
        raise ActionError("There's no focus going.")
    if paused is not None and bool(book.running.get("paused_at")) != paused:
        raise ActionError("It isn't paused." if paused else "It's already paused.")
    return book


def _what(book: FocusBook) -> str:
    """" on Write", or nothing when he didn't say what."""
    return f" on {book.running['what']}" if book.running and book.running["what"] else ""


def _describe_start(context, params) -> str:
    """The sentence for `focus.start` (Propose); ActionError with one already going."""
    book, minutes, what = _book(context), _length(params), str(params.get("what") or "").strip()[:80]
    if book.running and not book.ran_out(datetime.now()):
        raise ActionError(f"You're already focusing{_what(book)}. Finish it first.")
    return f"Focus for {minutes} minutes" + (f" on {what}" if what else "")


def _start(context, params) -> str:
    """Does `focus.start`, keeping one that had already run out."""
    said, book = _describe_start(context, params), _book(context)
    book.settle(datetime.now())
    book.start(_length(params), str(params.get("what") or "").strip()[:80], datetime.now())
    return said + ": started."


def _pause(context, params) -> str:
    """Does `focus.pause`."""
    _going(context, paused=False).pause(datetime.now())
    return "Paused."


def _resume(context, params) -> str:
    """Does `focus.resume`."""
    _going(context, paused=True).resume(datetime.now())
    return "Going again."


def _finish(context, params) -> str:
    """Does `focus.finish`, and says how long it was."""
    book = _going(context)
    on = _what(book)
    kept = book.finish(datetime.now())
    return f"{_said(kept['minutes'])}{on}, kept." if kept else "That was under a minute, so nothing was kept."


def _drop(context, params) -> str:
    """Does `focus.drop`."""
    _going(context).drop()
    return "Stopped. Nothing was kept."


def _said(minutes: int) -> str:
    """Pure logic. "25 minutes", "1 hour", "1 hour 15 minutes"."""
    hours, rest = divmod(int(minutes), 60)
    parts = ([f"{hours} hour" + ("s" if hours != 1 else "")] if hours else []) + \
            ([f"{rest} minute" + ("s" if rest != 1 else "")] if rest or not hours else [])
    return " ".join(parts)


def _simple(words: str, paused: Optional[bool] = None):
    """A describe for the kinds whose sentence is fixed: the same check, then the words."""
    def describe(context, params) -> str:
        """Checks there's a timer in the right state, then says what will happen."""
        _going(context, paused)
        return words
    return describe


for _a in (
    ActionType("focus.start", "Start", {"minutes": f"1 to {LONGEST}, {USUAL} by default", "what": "optional: what it's on"},
               _describe_start, _start),
    ActionType("focus.pause", "Pause", {}, _simple("Pause the focus", False), _pause),
    ActionType("focus.resume", "Go On", {}, _simple("Go on with the focus", True), _resume),
    ActionType("focus.finish", "Finish And Save", {}, _simple("Finish the focus and keep its time"), _finish),
    ActionType("focus.drop", "Stop Without Saving", {}, _simple("Stop the focus without keeping its time"), _drop),
):
    ACTION_TYPES[_a.kind] = _a


# ---------------------------------------------------------------- the screen


def focus_page(context, now: Optional[datetime] = None) -> dict:
    """The Focus screen and Home's card: the running timer (seconds gone and its length), today's and the week's
    minutes, what today's went on, the last seven days, the lengths to start from, and what he has on today to pick."""
    now = now or datetime.now()
    book, today = getattr(context, "focus", None), now.date()
    if book is None:
        return {"available": False}
    ended = book.settle(now)
    r = book.running
    by_day: dict[str, int] = {}
    on: dict[str, int] = {}
    for s in book.sessions:
        by_day[s["day"]] = by_day.get(s["day"], 0) + int(s["minutes"])
        if s["day"] == today.isoformat():
            on[s["what"] or "Focus"] = on.get(s["what"] or "Focus", 0) + int(s["minutes"])
    week = [today - timedelta(days=n) for n in range(6, -1, -1)]
    from core.day_line import _todays

    try:
        picks = [t["title"] for t in _todays(context, today) if not t["done"]][:5]
    except Exception:
        log.exception("Focus: today's list failed")
        picks = []
    return {
        "available": True, "ended": ended, "lengths": list(LENGTHS), "usual": USUAL, "picks": picks,
        "running": {"what": r["what"], "minutes": r["minutes"], "elapsed": book.elapsed(now),
                    "paused": bool(r.get("paused_at"))} if r else None,
        "today": by_day.get(today.isoformat(), 0),
        "today_on": [{"what": k, "minutes": v} for k, v in sorted(on.items(), key=lambda kv: -kv[1])],
        "week": [{"label": "Today" if d == today else f"{d:%a}", "date": d.isoformat(), "minutes": by_day.get(d.isoformat(), 0)}
                 for d in week],
        "week_minutes": sum(by_day.get(d.isoformat(), 0) for d in week),
    }


# ---------------------------------------------------------------- by voice


def _tool(context, arguments: dict) -> str:
    """Tool focus_timer: starts, pauses, goes on, finishes or stops it, or says how it stands."""
    from core.actions import run_as_tool

    do = str(arguments.get("do") or "status").strip().lower()
    if do in ("start", "pause", "resume", "finish", "drop"):
        return run_as_tool(context, f"focus.{do}", {k: arguments[k] for k in ("minutes", "what") if arguments.get(k)})
    page = focus_page(context)
    if not page["available"]:
        return "Focus isn't available on this MIA."
    r, total = page["running"], f"{_said(page['today'])} of focus today." if page["today"] else "No focus time kept today yet."
    if not r:
        return total
    left = -(-(r["minutes"] * 60 - r["elapsed"]) // 60)
    return f"{_said(left)} left{' on ' + r['what'] if r['what'] else ''}{', paused' if r['paused'] else ''}. {total}"


def register_focus_timer_actions(registry) -> None:
    """Registers focus_timer (DEC-0125: everything the Focus screen does, by voice)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="focus_timer", domain="calendar",
        description="His focus timer: start one (\"focus for 25 minutes on writing\"), pause, resume, finish (keeps the "
                    "time), drop (doesn't), or status (how long is left, and today's total).",
        parameters={"type": "object", "properties": {
            "do": {"type": "string", "enum": ["start", "pause", "resume", "finish", "drop", "status"]},
            "minutes": {"type": "number", "description": "how long, only if he said"},
            "what": {"type": "string", "description": "what it's on, only if he said"}}, "required": ["do"]},
        handler=_tool, trigger_phrases=("focus for", "start a focus", "focus timer", "focus session", "focus time")))
