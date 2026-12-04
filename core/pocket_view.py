"""
core.pocket_view
==================

What MIA Pocket, the 3DS, is sent (DEC-0299, devices/pocket/docs/api-contract.md): small answers for a small screen
and a 64 MB console, assembled from what MIA already says elsewhere, never a second copy of anything.

- `status(view)`: the home screen: his name, today in his own words (get_today, the same answer the phone gets),
  the newest unread notifications (title and message, cut short), and MIA's state for her companion (core/orb_state).
- `messages(conversation, after)`: his conversation with MIA (the phone's and the PC's own), the newest
  MESSAGES_SHOWN or those after a message id, each cut for the screen (`short`). A private turn is never saved, so
  never sent.
- `short(text)`: an answer cut at a sentence to SHORT_CHARS, with "(more on your phone)" when it was cut.
- `missions(view)`, `homestead(view)`: the Missions and Homestead tabs (Phase 3), cut from the Missions screen's own
  cards and the greenhouse node's latest state; read only.
"""

from __future__ import annotations

import re

SHORT_CHARS = 600
MESSAGES_SHOWN = 20
NOTIFICATIONS_SHOWN = 3


def short(text: str, limit: int = SHORT_CHARS) -> str:
    """Pure logic. The text as is when it fits, else cut at the last sentence end before the limit (else a word),
    with "(more on your phone)"."""
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    cut = cut[:end + 1] if end > limit // 3 else cut[:cut.rfind(" ")]
    return cut.rstrip() + " (more on your phone)"


def status(view) -> dict:
    """The home screen (see the module's opening). Never raises: a part that can't be read is left out."""
    out = {"name": "", "today": "", "notifications": [], "orb": "idle"}
    profiles = getattr(view, "profiles", None)
    try:
        profile = profiles.get_profile(getattr(view, "profile_id", "")) if profiles is not None else None
        out["name"] = getattr(profile, "name", "") or ""
    except Exception:  # noqa: BLE001  a name is a courtesy
        pass
    actions = getattr(view, "assistant_actions", None)
    try:
        if actions is not None and "get_today" in getattr(actions, "_actions", {}):
            out["today"] = short(actions.execute(view, "get_today", {}), 300)
    except Exception:  # noqa: BLE001  the rest still shows
        pass
    notes = getattr(view, "notifications", None)
    try:
        unread = notes.list_unread() if notes is not None else []
        out["notifications"] = [{"id": n.notification_id, "title": short(n.title, 60), "body": short(n.message, 140)}
                                for n in sorted(unread, key=lambda n: n.created_at, reverse=True)[:NOTIFICATIONS_SHOWN]]
    except Exception:  # noqa: BLE001
        pass
    try:
        from core import orb_state

        out["orb"] = "thinking" if orb_state.detail() else "idle"  # what she's doing said, else at rest
    except Exception:  # noqa: BLE001
        pass
    return out


def messages(conversation, after: str = "") -> list[dict]:
    """His conversation's messages for the 3DS: {id, role (user or mia), text, at}, the newest MESSAGES_SHOWN, or
    those after the message whose id is `after` (an id is its place in the conversation). A message kept private or
    personal is never sent, as the phone's history leaves it out."""
    rows = [{"id": f"m{i}", "role": "mia" if m.role == "assistant" else "user", "text": short(m.content),
             "at": m.timestamp} for i, m in enumerate(getattr(conversation, "messages", []) or [])
            if m.role in ("user", "assistant") and not getattr(m, "privacy", "")]  # private and personal stay off it
    if after:
        found = next((i for i, r in enumerate(rows) if r["id"] == after), None)
        if found is not None:
            return rows[found + 1:]
    return rows[-MESSAGES_SHOWN:]


MISSIONS_SHOWN = 8


def missions(view) -> dict:
    """The Missions tab (Phase 3): the same cards the Missions screen builds (core/web_progress.missions_page, so the
    3DS never counts anything itself), cut to what a quest journal shows: {active: [{id, name, done, total, percent,
    ready, daily, from_mia, objectives: [{text, progress, target, done}]}], completed: [names], counts}. Never raises:
    a page that can't be read is an empty journal with `available` false."""
    try:
        from core.web_progress import missions_page

        page = missions_page(view)
    except Exception:  # noqa: BLE001 - the 3DS shows "not available", never an error page
        return {"available": False, "active": [], "completed": [], "counts": {}}
    if not page.get("available"):
        return {"available": False, "active": [], "completed": [], "counts": {}}

    def card(c: dict) -> dict:
        return {"id": c["id"], "name": short(c["name"], 60), "done": c["done"], "total": c["total"],
                "percent": c["percent"], "ready": c["ready"], "daily": c["daily"] or c["weekly"],
                "from_mia": c["from_mia"],
                "objectives": [{"text": short(o["description"], 80), "progress": o["progress"], "target": o["target"],
                                "done": o["done"]} for o in c["objectives"][:4]]}

    active = [card(c) for c in (page.get("daily", []) + page.get("active", []))][:MISSIONS_SHOWN]
    return {"available": True, "active": active,
            "completed": [short(c["name"], 60) for c in page.get("completed", [])[:5]],
            "counts": page.get("counts", {})}


def homestead(view) -> dict:
    """The Homestead tab (Phase 3), read only: the greenhouse node's latest state as MIA last fetched it
    (core/greenhouse_link): {available, as_of, line (status_line, her own words), readings: [{cell, type, unit, value,
    stale}], alerts: [{severity, message}]}. The node's export doesn't say whether its sensors are real or its
    simulator's, so `as_of` and each reading's `stale` are what the 3DS can show; nothing here is guessed."""
    link = getattr(view, "greenhouse_link", None)
    state = getattr(link, "state", None) if link is not None else None
    if not state:
        return {"available": False, "as_of": "", "line": "I haven't heard from the greenhouse yet.", "readings": [],
                "alerts": []}
    from core.greenhouse_link import monitors, status_line

    readings = [{"cell": short(m["cell"], 30), "type": m["type"].replace("_", " "), "unit": m["unit"],
                 "value": m["value"], "stale": m["stale"]} for m in monitors(state) if m["value"] is not None][:12]
    alerts = [{"severity": str(a.get("severity", "")), "message": short(str(a.get("message", "")), 120)}
              for a in state.get("alerts") or [] if not a.get("resolved")][:5]
    return {"available": True, "as_of": str(getattr(link, "fetched_at", "") or ""), "line": short(status_line(state), 300),
            "readings": readings, "alerts": alerts}
