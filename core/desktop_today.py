"""
core.desktop_today
====================

The "Today" card on MIA OS's desktop and her status line on the taskbar (DEC-0304,
docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D8): her greeting, the date, the weather, what needs him now (a count and
the first few), what's next, and the greenhouse in one line, read from what Home and the greenhouse link already
put together (core/web_surfaces.dashboard, core/greenhouse_link.status_line), so nothing is worked out anew and
nothing is guessed: a part that isn't there is left out.

How: `card(home, greenhouse_line)` is pure and tested; `today(context)` reads both for the signed-in person and is
served as `GET /api/desktop/today` (server/app.py). The desktop widget (`org.mia.today`, made by core/kde_theme.py)
runs os/files/mia-today every few minutes, which asks for this with the session's sign-in, and draws the lines; a
click opens her Home through her desktop companion.
"""

from __future__ import annotations

from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DUE_SHOWN = 3
LINE = 90  # characters in one line of the card


def _short(text, limit: int = LINE) -> str:
    """One line of the card, cut with an ellipsis."""
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def card(home: dict, greenhouse_line: Optional[str] = None) -> dict:
    """Pure logic. The card from Home's data: {greeting, date, weather, needs (how many), due (first few titles),
    next, status (the greenhouse in one line, or "")}; empty parts as "" or []."""
    home = home or {}
    focus = [d for d in (home.get("focus") or []) if d.get("title")]
    upcoming = [d for d in (home.get("upcoming") or []) if d.get("title")]
    weather = home.get("weather") or {}
    status = str(greenhouse_line or "")
    if status.startswith("I haven't heard"):
        status = ""
    return {
        "greeting": _short(home.get("greeting", ""), 60),
        "date": _short(home.get("date", ""), 60),
        "weather": _short(weather.get("text", "")) if weather.get("text") else "",
        "needs": len(focus),
        "due": [_short(d["title"], 60) for d in focus[:DUE_SHOWN]],
        "next": _short(upcoming[0]["title"], 60) if upcoming else "",
        "status": _short(status, 140),
    }


def today(context) -> dict:
    """The card for the person whose view this is; just the empty card when Home can't be read (logged)."""
    from core.web_surfaces import dashboard

    try:
        home = dashboard(context)
    except Exception:  # noqa: BLE001 - a desktop card that can't be read shows nothing, never breaks the desktop
        log.exception("The desktop's Today card couldn't be put together")
        home = {}
    link = getattr(context, "greenhouse_link", None)
    state = getattr(link, "state", None) if link is not None else None
    line = None
    if state:
        from core.greenhouse_link import status_line

        line = status_line(state)
    return card(home, line)
