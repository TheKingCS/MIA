"""
core.agent_activity
=====================

The Dashboard's Agent Activity (DEC-0153, Zac 2026-11-11: "All of these"):
what MIA did on her own and what the agents that build her are doing, in
one card, each line opening where it came from.

What it gathers (each source read on its own; one that fails is left out):
- `running`: what she's running in steps now (a browser task, a taught skill, a workflow) and any that stopped or
  failed in the last day, each saying where it is or why it ended (core/runs.py, UI-1);
- `mine`: her latest changes you can undo (core/web_changes), the ones she
  made, not yours;
- `held`: what she held back today rather than interrupt you
  (core/communication_gate through core/web_comms);
- `made`: the screens she built for you and you published
  (core/creations);
- `team`: the device owner only (core/work_dashboard.allowed): the
  Council's latest messages (core/council) and the development work's
  latest steps (core/work_activity), with who did each.

How: `activity(context, profile_id, now)` returns those lists, each at
most a few lines, newest first; nothing is copied, every line links to its
own page (Recent Changes, Communications, Made by MIA, the Council, the
Development board). The Dashboard shows them folded to one line of hers
(`line`, Zac 2026-12-01), the lists one press away.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

LINES = 4  # per source


def _safe(name: str, gather) -> list:
    """One source's lines, [] if it fails (logged)."""
    try:
        return list(gather())
    except Exception:  # noqa: BLE001 - one source failing never empties the card
        log.exception("Agent activity: %s failed", name)
        return []


def _mine(context, now: datetime) -> list[dict]:
    """Her latest undoable changes: [{what, when, page}]."""
    from core.web_changes import changes_page

    rows = changes_page(context, now)["undoable"]
    return [{"what": r["what"], "when": r["when"], "page": "changes.html"} for r in rows if r.get("by") == "MIA"][:LINES]


def _held(context) -> list[dict]:
    """What she held back today: [{what, why, page}]."""
    from core.web_comms import _messages

    found = _messages(context)
    return [{"what": h["title"] or h["message"], "why": "waiting for a better moment" if h["waiting"] else "let go",
             "page": "communications.html"} for h in found.get("held", [])][:LINES]


def _made(context) -> list[dict]:
    """The screens she made and you published: [{what, page}], newest first."""
    store = getattr(context, "creations", None)
    if store is None:
        return []
    return [{"what": c["title"], "page": f"made.html?id={c['id']}"} for c in reversed(store.published())][:LINES]


# Where each kind of run opens (UI-1, core/runs.py).
RUN_PAGES = {"browser_routines": "browser.html", "taught_skills": "taught-skills.html", "workflows": "made.html",
             "plans": "changes.html"}


def _running(context, now: datetime) -> list[dict]:
    """What she's running in steps now, and runs that stopped or failed in the last day (UI-1, core/runs.py):
    [{what, status, page}], open ones first."""
    from datetime import timedelta

    from core.runs import book, describe

    runs = book(context)
    if runs is None:
        return []
    since = (now - timedelta(days=1)).isoformat(timespec="seconds")
    ended = [r for r in runs.recent(LINES * 2) if r.status in ("stopped", "failed") and r.updated >= since]
    out = []
    for r in runs.open_runs() + ended:
        page = RUN_PAGES.get(r.source, "changes.html")
        if r.source == "workflows" and r.ref.startswith("creation:"):
            page = f"made.html?id={r.ref.split(':', 1)[1]}"
        out.append({"what": describe(r), "status": r.status, "page": page})
    return out[:LINES]


def _team(context, profile_id: str, now: datetime) -> list[dict]:
    """The build team's latest, for the owner only: the Council's messages and the work's steps, merged newest first,
    as [{who, what, when, page}]."""
    from core import work_activity
    from core.web_changes import when_words
    from core.work_dashboard import allowed

    if not allowed(context, profile_id):
        return []
    out = []
    for e in work_activity.events()[-LINES:]:
        out.append({"who": e.get("who", ""), "what": " ".join(x for x in (e.get("task", ""), e.get("detail", "")) if x)
                    or e.get("action", ""), "at": e.get("at", ""), "page": "dev.html"})
    try:
        from core import council

        for m in council._store().tail(LINES):  # read only: council.recent() would bring in the repo's copy first
            out.append({"who": m.get("who", ""), "what": str(m.get("text", ""))[:160], "at": m.get("at", ""),
                        "page": "council.html"})
    except Exception:  # noqa: BLE001 - the Council's store unreadable: the work's steps still show
        log.exception("Agent activity: the Council failed")
    for r in out:  # the work log is in UTC: this computer's own time, so "2:05 PM" means here
        try:
            moment = datetime.fromisoformat(r["at"])
            r["at"] = (moment.astimezone().replace(tzinfo=None) if moment.tzinfo else moment).isoformat()
        except ValueError:
            r["at"] = ""
    out.sort(key=lambda r: r["at"], reverse=True)
    return [{**r, "when": when_words(r["at"], now) if r["at"] else ""} for r in out[:LINES]]


def activity(context, profile_id: Optional[str], now: Optional[datetime] = None) -> dict:
    """The card: {running, mine, held, made, team, any: whether there's anything to show, line: the card in one line
    of hers (`line`, DEC-0298)}."""
    now = now or datetime.now()
    out = {"running": _safe("running", lambda: _running(context, now)),
           "mine": _safe("her changes", lambda: _mine(context, now)),
           "held": _safe("held back", lambda: _held(context)),
           "made": _safe("made", lambda: _made(context)),
           "team": _safe("the team", lambda: _team(context, profile_id or "", now))}
    out["any"] = any(out[k] for k in ("running", "mine", "held", "made", "team"))
    out["line"] = line(out)
    return out


def line(card: dict) -> str:
    """Pure logic. The card in one line of hers, from its counts (Zac, 2026-12-01: the Dashboard leads with his day,
    the full list one press away): "I did 3 things on my own and held 1 back; the team made 4 changes." "" when
    there's nothing."""
    def many(n: int, one: str, more: str) -> str:
        """"1 thing", "3 things"."""
        return f"{n} {one if n == 1 else more}"

    parts = []
    running, mine, held = len(card.get("running") or []), len(card.get("mine") or []), len(card.get("held") or [])
    made, team = len(card.get("made") or []), len(card.get("team") or [])
    if running:
        parts.append(f"I'm working on {many(running, 'thing', 'things')}")
    if mine or held:
        did = f"I did {many(mine, 'thing', 'things')} on my own" if mine else ""
        back = f"held {many(held, 'message', 'messages')} back" if held else ""
        parts.append(" and ".join(p for p in (did, back) if p) if did else f"I {back}")
    if made:
        parts.append(f"I made you {many(made, 'screen', 'screens')}")
    if team:
        parts.append(f"the team made {many(team, 'change', 'changes')}")
    if not parts:
        return ""
    said = "; ".join(parts)
    return said[0].upper() + said[1:] + "."
