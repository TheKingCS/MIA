"""
core.desktop_notify
=====================

Her notifications in MIA OS's desktop tray too (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D5): each one she
raises (`notification.created`, core/notification_manager.py, so only what already passed her gate or is a direct
reply, alarm or warning) is also shown by Plasma's own notification service, like any app's, with her icon. Her
own list stays the record; this only shows it on the desktop.

How: her runtime (a user service, on his session bus) runs `gdbus`, never a D-Bus library in her venv:
- to her desktop companion first (`org.mia.Desktop.Notify(title, message, id)`, gui/desktop_companion.py), which
  posts it with "Open" and "Why?" actions that open her Notifications page;
- when the companion isn't running, straight to `org.freedesktop.Notifications.Notify`, without actions.

`install(context)` subscribes when her runtime serves his desktop (MIA_DESKTOP_SESSION_FILE set); elsewhere (the
Windows desktop, the Pi) nothing changes. `commands(...)` is pure and tested. Each notification is sent on a short
thread of its own (a 5-second limit per call), so a slow desktop never holds her up; a failure is logged, never
raised.
"""

from __future__ import annotations

import subprocess
import threading

from core.logger import get_logger

log = get_logger(__name__)

TIMEOUT = 5
MAX_TEXT = 400  # Plasma shows a few lines; her page has the whole message
# Her app's entry, and her "message" tone from the desktop's sound theme (core/kde_sounds.py, D8).
HINTS = "{'desktop-entry': <'org.mia.notifications'>, 'sound-name': <'message-new-instant'>}"


def _clip(text: str, limit: int = MAX_TEXT) -> str:
    """One notification's text, cut to `limit` characters with an ellipsis."""
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def commands(title: str, message: str, notification_id: str) -> tuple[list[str], list[str]]:
    """Pure logic. The two gdbus calls: her companion's Notify (with the id, for its "Why?"), and the desktop's own
    Notify as the fallback (her name and icon, her "message" tone (HINTS), no actions, the desktop's usual
    timeout). Each argument is its own argv item: nothing in a title or message is ever read by a shell."""
    title, message = _clip(title, 120), _clip(message)
    to_companion = ["gdbus", "call", "--session", "--timeout", str(TIMEOUT), "--dest", "org.mia.Desktop",
                    "--object-path", "/", "--method", "org.mia.Desktop.Notify", title, message,
                    str(notification_id or "")]
    to_desktop = ["gdbus", "call", "--session", "--timeout", str(TIMEOUT), "--dest", "org.freedesktop.Notifications",
                  "--object-path", "/org/freedesktop/Notifications", "--method",
                  "org.freedesktop.Notifications.Notify", "MIA", "0", "mia-mia", title, message, "[]",
                  HINTS, "-1"]
    return to_companion, to_desktop


def send(title: str, message: str, notification_id: str = "") -> bool:
    """Shows one notification on his desktop: through her companion, else straight to the desktop. False when
    neither took it (logged)."""
    to_companion, to_desktop = commands(title, message, notification_id)
    for argv in (to_companion, to_desktop):
        try:
            done = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT + 1, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.TimeoutExpired):
            continue
        if done.returncode == 0:
            return True
    log.warning("A notification couldn't be shown on the desktop: %s", _clip(title, 60))
    return False


def install(context) -> bool:
    """Shows each new notification of hers on his desktop from now on, when her runtime serves his desktop session;
    True when it subscribed."""
    from core import desktop_session

    if desktop_session.path_from_env() is None:
        return False

    def shown(notification=None, **_) -> None:
        """One new notification, shown on the desktop too."""
        if notification is not None:  # off her thread: a slow desktop never holds her up (the one scoped thread here)
            threading.Thread(target=send, args=(notification.title, notification.message,
                                                notification.notification_id), daemon=True).start()
    context.events.subscribe("notification.created", shown)
    return True
