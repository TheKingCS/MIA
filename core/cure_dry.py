"""
core.cure_dry
===============

Cure and dry timers (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Making"): a piece or a batch (a build,
core/job_manager.py) is "ready on" a date, like a recipe's shelf days the other way round.

**Curing** (`cure.start`): an oil or wax finish cures for the days he says (the can's label says how long; MIA never
guesses a finish's cure time), so the piece is ready on started + days.

**Drying** (`dry.start`, `dry.weigh`): green wood, staves and bow blanks dry for months, checked by weight. He logs a
weight now and then; the piece is dry when it lost less than `threshold_pct` of its weight over the last
`window_days` (a common woodworker's rule: dry when the weight stops falling; the window and the threshold are his to
set per piece, typically a week and one percent). Until there are two weighings that far apart, it's still drying.

**Done** (`cure.done`): off the list, ready or not.

**How.** The household's `cure_dry.json` (core/maker_store.py, undoable). Pure logic (`ready_on`, `dry_check`,
`status`) is apart from the store. `offer(context, now)` is the daily check: a piece that became ready or dry (AMBIENT, topic
`cure_dry_ready`; the gate drops a repeat of the same pieces), and a drying piece not weighed in `WEIGH_EVERY_DAYS` (topic `dry_weigh`, once
a week). `say(context, words)` answers "what's curing?", "is the bow blank dry?".
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, number, store_for

log = get_logger(__name__)

CURE, DRY = "cure", "dry"
WINDOW_DAYS = 7  # typical: compare with the weight a week ago
THRESHOLD_PCT = 1.0  # typical: under one percent lost in that week is dry
WEIGH_EVERY_DAYS = 10  # a drying piece not weighed this long gets a gentle reminder


class CureDryBook(MakerStore):
    """The household's cure and dry timers (`cure_dry.json`): `pieces`, each {id, kind (cure|dry), name, job_id,
    started, days (cure), weights [{date, weight}] (dry), window_days, threshold_pct, done_at}."""

    FILE = "cure_dry.json"
    ATTR = "cure_dry"
    LISTS = ("pieces",)


def book(context) -> CureDryBook:
    """The household's CureDryBook, kept on the context."""
    return store_for(context, CureDryBook)


# ---------------------------------------------------------------- pure logic


def ready_on(started: str, days: float) -> Optional[date]:
    """Pure logic. The day a cure is done: started + days (None when the start isn't a date)."""
    first = day(started)
    return first + timedelta(days=round(float(days or 0))) if first else None


def dry_check(weights: list, window_days: float = WINDOW_DAYS, threshold_pct: float = THRESHOLD_PCT) -> dict:
    """Pure logic. {dry, loss_pct, since, last}: the loss from the latest weighing at least `window_days` before the
    last one, as a percent of that weight; dry when it's under `threshold_pct`. Not dry (loss_pct None) without two
    weighings that far apart."""
    rows = sorted(((day(w.get("date")), float(w.get("weight") or 0)) for w in weights if day(w.get("date"))),
                  key=lambda r: r[0])
    if len(rows) < 2:
        return {"dry": False, "loss_pct": None, "since": None, "last": rows[-1] if rows else None}
    last_day, last_weight = rows[-1]
    earlier = [r for r in rows[:-1] if (last_day - r[0]).days >= window_days]
    if not earlier or earlier[-1][1] <= 0:
        return {"dry": False, "loss_pct": None, "since": None, "last": rows[-1]}
    then_day, then_weight = earlier[-1]
    loss = round((then_weight - last_weight) / then_weight * 100, 2)
    return {"dry": loss < threshold_pct, "loss_pct": loss, "since": then_day, "last": rows[-1]}


def status(piece: dict, today: date) -> str:
    """Pure logic. done, curing, ready (a cure past its day), drying or dry."""
    if piece.get("done_at"):
        return "done"
    if piece.get("kind") == CURE:
        when = ready_on(piece.get("started"), piece.get("days"))
        return "ready" if when and when <= today else "curing"
    found = dry_check(piece.get("weights") or [], float(piece.get("window_days") or WINDOW_DAYS),
                      float(piece.get("threshold_pct") or THRESHOLD_PCT))
    return "dry" if found["dry"] else "drying"


def line(piece: dict, today: date) -> str:
    """Pure logic. One piece in a sentence: what it is and when it's ready, or how its drying goes."""
    name = piece.get("name") or "a piece"
    state = status(piece, today)
    if piece.get("kind") == CURE:
        when = ready_on(piece.get("started"), piece.get("days"))
        if state == "ready":
            return f"{name}: cured, ready since {when.isoformat()}"
        return f"{name}: curing, ready on {when.isoformat()} ({(when - today).days} days)" if when else f"{name}: curing"
    weights = piece.get("weights") or []
    found = dry_check(weights, float(piece.get("window_days") or WINDOW_DAYS),
                      float(piece.get("threshold_pct") or THRESHOLD_PCT))
    if not weights:
        return f"{name}: drying, no weight logged yet"
    last_day, last_weight = found["last"]
    if found["loss_pct"] is None:
        return (f"{name}: drying, {last_weight:g} on {last_day.isoformat()}; weigh again at least "
                f"{float(piece.get('window_days') or WINDOW_DAYS):g} days after the first to tell")
    word = "dry" if found["dry"] else "drying"
    return (f"{name}: {word}, lost {found['loss_pct']:g}% since {found['since'].isoformat()} "
            f"(dry under {float(piece.get('threshold_pct') or THRESHOLD_PCT):g}%)")


# ---------------------------------------------------------------- changes


def _name(context, name: str, job_id: str) -> str:
    """The piece's name: as said, else its build's; ValueError when neither."""
    name = str(name or "").strip()
    if name:
        return name
    jobs = getattr(context, "jobs", None)
    job = jobs.get_job(job_id) if jobs is not None and job_id else None
    if job is None:
        raise ValueError("Which piece? Give it a name or pick its build.")
    return job.name


def start_cure(context, name: str = "", days=None, job_id: str = "", started: str = "") -> dict:
    """A piece or build curing for `days` (from the finish's label) from `started` (today when blank)."""
    count = number(days, "The days to cure")
    if not count:
        raise ValueError("How many days does the finish cure? The can's label says.")
    first = day(started) or date.today()
    return book(context).add("pieces", {"kind": CURE, "name": _name(context, name, job_id), "job_id": job_id or "",
                                        "started": first.isoformat(), "days": count, "done_at": ""})


def start_dry(context, name: str = "", weight=None, job_id: str = "", started: str = "", window_days=None,
              threshold_pct=None) -> dict:
    """Green wood, a stave or a bow blank drying, with its first weight when given."""
    first = day(started) or date.today()
    w = number(weight, "The weight")
    return book(context).add("pieces", {
        "kind": DRY, "name": _name(context, name, job_id), "job_id": job_id or "", "started": first.isoformat(),
        "weights": [{"date": first.isoformat(), "weight": w}] if w else [],
        "window_days": number(window_days, "The days to compare over", WINDOW_DAYS),
        "threshold_pct": number(threshold_pct, "The percent", THRESHOLD_PCT), "done_at": ""})


def piece_named(context, piece_id: str = "", name: str = "", kind: str = "") -> dict:
    """An open piece by id, else by its name's words; ValueError when none or several match."""
    pieces = [p for p in book(context).items("pieces") if not p.get("done_at") and (not kind or p["kind"] == kind)]
    if piece_id:
        found = next((p for p in pieces if p["id"] == piece_id), None)
        if found is None:
            raise ValueError("That piece isn't on the list anymore.")
        return found
    said = " ".join(str(name or "").lower().split())
    hits = [p for p in pieces if said and said in p["name"].lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise ValueError(f"Nothing called {name} is curing or drying." if said else "Which piece?")
    raise ValueError("Which one? " + ", ".join(p["name"] for p in hits[:6]) + ".")


def weigh(context, piece_id: str = "", weight=None, on: str = "", name: str = "") -> dict:
    """A weighing logged on a drying piece (today when no day is given)."""
    piece = piece_named(context, piece_id, name, DRY)
    w = number(weight, "The weight")
    if not w:
        raise ValueError("What does it weigh?")
    when = (day(on) or date.today()).isoformat()
    weights = [x for x in piece.get("weights") or [] if x.get("date") != when] + [{"date": when, "weight": w}]
    return book(context).update("pieces", piece["id"], weights=sorted(weights, key=lambda x: x["date"]))


def done(context, piece_id: str = "", name: str = "") -> dict:
    """A piece taken off the list (ready, sold, or given up on)."""
    piece = piece_named(context, piece_id, name)
    return book(context).update("pieces", piece["id"], done_at=date.today().isoformat())


# ---------------------------------------------------------------- reading


def open_pieces(context) -> list:
    """The pieces still curing or drying (not marked done)."""
    return [p for p in book(context).items("pieces") if not p.get("done_at")]


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """What's curing and drying and when each is ready; or the one piece his words name."""
    today = today or date.today()
    pieces = open_pieces(context)
    if not pieces:
        return ("Nothing is curing or drying. Say \"the walnut bowl cures for 30 days\" or \"start drying an osage "
                "stave, 2400 grams\" and I'll keep its ready date.")
    said = " ".join(str(words or "").lower().split())
    named = [p for p in pieces if p["name"].lower() in said]
    chosen = named or pieces
    return "; ".join(line(p, today) for p in chosen[:10]) + "."


def offer(context, now: datetime) -> list:
    """The daily check: the pieces that became ready or dry (the same set is a repeat), and a drying piece not weighed lately (weekly)."""
    from core.communication_gate import AMBIENT, Candidate

    today = now.date()
    out = []
    try:
        pieces = open_pieces(context)
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Cure and dry: the timers couldn't be read")
        return []
    ready = [p for p in pieces if status(p, today) in ("ready", "dry")]
    if ready:
        out.append(Candidate(topic="cure_dry_ready", title="Ready to sell",
                             message="; ".join(line(p, today) for p in ready[:6]) + ".", urgency=AMBIENT,
                             fingerprint="ready-" + ",".join(sorted(p["id"] for p in ready))))
    stale = []
    for p in pieces:
        if p["kind"] != DRY or status(p, today) == "dry":
            continue
        last = max((day(w.get("date")) for w in p.get("weights") or [] if day(w.get("date"))), default=day(p["started"]))
        if last and (today - last).days >= WEIGH_EVERY_DAYS:
            stale.append(p)
    if stale:
        week = today.isocalendar()
        out.append(Candidate(topic="dry_weigh", title="Time to weigh",
                             message="Not weighed in a while: " + ", ".join(p["name"] for p in stale[:6])
                                     + ". A weight now tells me when it's dry.", urgency=AMBIENT,
                             fingerprint=f"weigh-{week[0]}-{week[1]}"))
    return out
