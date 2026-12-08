"""
gui.desktop_companion
=======================

MIA's companion in the MIA OS desktop (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D2): a small Qt program,
started with his Plasma session, that owns her windows on the desktop and offers the session D-Bus service
`org.mia.Desktop` (object `/`, interface `org.mia.Desktop`), which the start menu's search (os/files/mia-krunner,
D3), the taskbar orb (D2) and the desktop icons (D4) call:

- `Ping() -> s`: "MIA" (that she's here);
- `OpenPage(page)`: one of her web pages in a window of its own, signed in (D4 gives each app its own process and
  taskbar icon; until then each page opens as a window of this one);
- `Ask(words)`: the Talk panel open with the words typed in (her front end's `?talk=`);
- `ToggleTalk()`: the Talk panel shown, or hidden when it is;
- `FullScreen()`: full-screen MIA over the desktop, or back to the desktop (D7; the same toggle as Meta+M);
- `WindowsReport(token, json)` and `TakeReport(token) -> s`: a KWin script's answer, kept until her runtime takes it
  (DEC-0305 H2, core/desktop_windows.py; `ReportBox`, base64 so gdbus passes it as plain ASCII);
- `Presence() -> s` and the signal `PresenceChanged(state, words)`: what she's doing, from her live stream's
  presence events (`/api/live`, core/orb_state.py; `LiveReader`), "off" while her runtime isn't there; the taskbar
  orb asks `Presence` each second (D2);
- `Notify(title, message, id)`: one of her notifications in the desktop's tray (D5, core/desktop_notify.py), whose
  "Open" or "Why?" opens her Notifications page (`notify_command`, `notification_id`, `action_of`: gdbus, since
  PySide6's D-Bus can't send the unsigned numbers it needs).

The Talk panel is her own Talk in a narrow, frameless window at the right edge above the taskbar (the mockup's).
Only her own pages open, as `core/desktop_search.target_of` and `page_url` decide: an address leaving her server
never opens in her windows (it goes to his browser, as in the full-screen shell). Where she is comes from her
session file (core/desktop_session.py); with her runtime not running, a call opens nothing and says why in the log.

    python -m gui.desktop_companion          # in his Plasma session (os/files/mia-companion.desktop starts it)

Qt is imported only inside `main`, so the pure parts (`safe_page`, `page_url`, `talk_geometry`, the notification
helpers, `live_url`, `LiveReader`, `presence_words`) test without a display.
"""

from __future__ import annotations

import re
import subprocess
import sys
import urllib.parse
from typing import Optional

from core import desktop_session
from core.logger import get_logger

log = get_logger(__name__)

SERVICE = "org.mia.Desktop"
IFACE = "org.mia.Desktop"
TALK_WIDTH = 440
TALK_MARGIN = 12
FULLSCREEN = "/usr/lib/mia/os/files/mia-fullscreen"
TASKBAR = 64  # room left for the floating taskbar under the Talk panel (D1's layout)


class ReportBox:
    """KWin scripts' answers waiting for her runtime to take them (H2, core/desktop_windows.py): by token, at most
    `KEEP` and each for `FOR_SECONDS`, so nothing piles up; a token is taken once. Pure (no Qt)."""

    KEEP = 32
    FOR_SECONDS = 60.0

    def __init__(self, clock=None) -> None:
        """Empty, on the monotonic clock unless another is given (tests)."""
        import time

        self._clock = clock or time.monotonic
        self._kept: dict[str, tuple[float, str]] = {}

    def put(self, token: str, text: str) -> None:
        """Keeps one answer (the oldest goes when there are too many)."""
        now = self._clock()
        self._kept = {t: v for t, v in self._kept.items() if now - v[0] < self.FOR_SECONDS}
        while len(self._kept) >= self.KEEP:
            self._kept.pop(next(iter(self._kept)))
        self._kept[str(token)[:64]] = (now, str(text)[:1_000_000])

    def take(self, token: str) -> str:
        """The answer for the token, base64-encoded, and forgets it; "" when there's none."""
        import base64

        found = self._kept.pop(str(token), None)
        if found is None or self._clock() - found[0] >= self.FOR_SECONDS:
            return ""
        return base64.b64encode(found[1].encode("utf-8")).decode("ascii")


reports = ReportBox()


def safe_page(page: str) -> Optional[str]:
    """Pure logic. The page when it is one of her own (a relative address in her web folder, like "projects.html" or
    "hub.html?area=garage"); None for anything that could leave her pages (a scheme, an absolute path, "..")."""
    page = str(page or "").strip()
    if not page or "://" in page or page.startswith(("/", "\\")) or ".." in page or page.lower().startswith(
            ("javascript:", "data:", "file:")):
        return None
    return page


def page_url(session: Optional[dict], page: str, talk: Optional[str] = None) -> Optional[str]:
    """Pure logic. The address that opens her page signed in (her token in the fragment, which her front end keeps
    for that window only and clears from the address), with `?talk=<words>` to open Talk with them; None without a
    session or for a page that isn't hers."""
    page = safe_page(page)
    base = str((session or {}).get("url") or "").rstrip("/")
    if page is None or not base.startswith("http://127.0.0.1"):
        return None
    if talk is not None:
        page += ("&" if "?" in page else "?") + "talk=" + urllib.parse.quote(talk)
    token = (session or {}).get("token")
    return f"{base}/web/{page}" + (f"#token={token}" if token else "")


def talk_geometry(screen_x: int, screen_y: int, screen_w: int, screen_h: int) -> tuple:
    """Pure logic. The Talk panel's (x, y, width, height): at the right edge with a margin, full height above the
    taskbar, never wider than the screen."""
    width = min(TALK_WIDTH, max(200, screen_w - 2 * TALK_MARGIN))
    height = max(200, screen_h - TASKBAR - 2 * TALK_MARGIN)
    return (screen_x + screen_w - width - TALK_MARGIN, screen_y + TALK_MARGIN, width, height)


NOTIFY_ACTIONS = "['default', 'Open', 'why', 'Why?']"
NOTIFY_HINTS = "{'desktop-entry': <'org.mia.notifications'>, 'sound-name': <'message-new-instant'>}"


def notify_command(title: str, message: str) -> list:
    """Pure logic. The gdbus call that shows one of her notifications in the desktop's tray with "Open" (a click on
    it) and "Why?", her name and icon, and her "message" tone (core/kde_sounds.py); each part its own argument,
    never read by a shell."""
    return ["gdbus", "call", "--session", "--timeout", "5", "--dest", "org.freedesktop.Notifications",
            "--object-path", "/org/freedesktop/Notifications", "--method", "org.freedesktop.Notifications.Notify",
            "MIA", "0", "mia-mia", str(title or "")[:120], str(message or "")[:400], NOTIFY_ACTIONS,
            NOTIFY_HINTS, "-1"]


def notification_id(reply: str) -> Optional[int]:
    """Pure logic. The desktop's id for a notification from gdbus's reply ("(uint32 42,)"), or None."""
    found = re.search(r"uint32 (\d+)", str(reply or ""))
    return int(found.group(1)) if found else None


def action_of(line: str) -> Optional[tuple]:
    """Pure logic. (desktop id, action) from one `gdbus monitor` line of the desktop's ActionInvoked signal, or None
    for any other line."""
    found = re.search(r"org\.freedesktop\.Notifications\.ActionInvoked \(uint32 (\d+), '([a-z]+)'\)", str(line or ""))
    return (int(found.group(1)), found.group(2)) if found else None


OFF = "off"  # her orb's state when her runtime isn't there (no session file, or her server doesn't answer)
RETRY_SECONDS = 5


def live_url(session: Optional[dict]) -> Optional[str]:
    """Pure logic. Her live stream's address (`/api/live`, which says what she's doing as `presence` events), signed
    in with her token; None without a session or for a server that isn't on this computer."""
    base = str((session or {}).get("url") or "").rstrip("/")
    token = str((session or {}).get("token") or "")
    if not base.startswith("http://127.0.0.1") or not token:
        return None
    return f"{base}/api/live?token={urllib.parse.quote(token)}"


def presence_words(state: str, detail: str = "") -> str:
    """Pure logic. What the orb's tooltip says: the state's own words (core/orb_state.LOOK, the same as every page's
    orb) and what she's doing when a lookup says ("Thinking · Reading your library"); "MIA isn't running" when off."""
    from core import orb_state

    if state == OFF:
        return "MIA isn't running"
    label = orb_state.LOOK.get(state, orb_state.LOOK["idle"])[0]
    detail = " ".join(str(detail or "").split())[:60]
    return f"{label} · {detail}" if detail else label


class LiveReader:
    """Her live stream read as it arrives (D2, `PresenceChanged`): bytes in, in any pieces, and each `presence`
    event's (state, detail) out. Other events (`state`, pings) are skipped. Pure (no Qt)."""

    def __init__(self) -> None:
        """Nothing read yet."""
        self._buffer = b""
        self._event = ""
        self._data = ""

    def feed(self, chunk: bytes) -> list:
        """The presence events completed by this piece of the stream: [(state, detail)], oldest first."""
        import json

        self._buffer += bytes(chunk or b"")
        out = []
        while b"\n" in self._buffer:
            raw, self._buffer = self._buffer.split(b"\n", 1)
            line = raw.decode("utf-8", errors="replace").rstrip("\r")
            if line.startswith("event:"):
                self._event = line[6:].strip()
            elif line.startswith("data:"):
                self._data += line[5:].strip()
            elif not line:  # an event ends at a blank line
                if self._event == "presence" and self._data:
                    try:
                        said = json.loads(self._data)
                        state = str(said.get("state") or "idle")[:20]
                        out.append((state, " ".join(str(said.get("detail") or "").split())[:60]))
                    except (ValueError, AttributeError):
                        pass
                self._event, self._data = "", ""
        if len(self._buffer) > 65536:  # a line that never ends isn't hers
            self._buffer = b""
        return out


def main(argv: Optional[list] = None) -> int:
    """Claims org.mia.Desktop on his session bus (Ping, OpenPage, Ask, ToggleTalk, FullScreen, Notify, WindowsReport,
    TakeReport, Presence and the PresenceChanged signal, kept from her live stream), and serves until his session ends (or `--once
    SECONDS` passes, for a test). Exits 1 when another companion already holds the name."""
    args = list(sys.argv[1:] if argv is None else argv)
    once = float(args[args.index("--once") + 1]) if "--once" in args else 0.0
    path = desktop_session.path_from_env()

    from PySide6.QtCore import ClassInfo, QObject, Qt, QTimer, QUrl, Signal, Slot
    from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
    from PySide6.QtDBus import QDBusConnection
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWebEngineCore import QWebEnginePage
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv[:1])
    app.setDesktopFileName("mia")
    app.setQuitOnLastWindowClosed(False)  # her windows come and go; the companion stays for his session
    windows: list = []
    talk: dict = {"view": None}
    presence: dict = {"state": OFF, "detail": ""}  # what she's doing now (her live stream), for the orb

    def session() -> Optional[dict]:
        """Her session file now, or None (her runtime isn't running)."""
        return desktop_session.read(path) if path else None

    class Page(QWebEnginePage):
        """Her page: an address leaving her server opens in his browser instead (a window of hers has no way back)."""

        def acceptNavigationRequest(self, url, kind, main_frame):  # noqa: N802 - Qt's name
            """Lets her own server's pages load here; anything else goes to his browser."""
            base = str((session() or {}).get("url") or "")
            if main_frame and base and not url.toString().startswith(base) and url.scheme() in ("http", "https"):
                QDesktopServices.openUrl(url)
                return False
            return super().acceptNavigationRequest(url, kind, main_frame)

    def window(url: str, title: str):
        """A window of hers showing `url`."""
        view = QWebEngineView()
        view.setPage(Page(view))
        view.setWindowTitle(title)
        view.setUrl(QUrl(url))
        windows.append(view)
        view.destroyed.connect(lambda *_: windows.remove(view) if view in windows else None)
        view.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        return view

    def show_talk(words: Optional[str]) -> bool:
        """The Talk panel at the right edge, opened fresh with the words when there are some."""
        url = page_url(session(), "index.html", talk=words if words is not None else "")
        if url is None:
            log.warning("Talk can't open: her runtime isn't running (no session file)")
            return False
        view = talk["view"]
        if view is None or words is not None:
            if view is not None:
                view.close()
            view = window(url, "Talk to MIA")
            view.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
            view.destroyed.connect(lambda *_: talk.update(view=None))
            talk["view"] = view
        screen = app.primaryScreen().availableGeometry()
        view.setGeometry(*talk_geometry(screen.x(), screen.y(), screen.width(), screen.height()))
        view.show()
        view.raise_()
        view.activateWindow()
        return True

    @ClassInfo({"D-Bus Interface": IFACE})
    class Service(QObject):
        """org.mia.Desktop: what the search runner, the orb and the desktop icons ask of her windows, and the signal
        that says what she's doing (`PresenceChanged`)."""

        PresenceChanged = Signal(str, str)  # (state, its words), whenever her live stream says she changed

        @Slot(result=str)
        def Presence(self) -> str:  # noqa: N802 - the D-Bus method's name
            """What she's doing now, as "state|words" ("thinking|Thinking · Reading your library"; "off|MIA isn't
            running"): the taskbar orb asks each second (D2), as Plasma's command data source can't hear a signal."""
            return f"{presence['state']}|{presence_words(presence['state'], presence['detail'])}"

        @Slot(result=str)
        def Ping(self) -> str:  # noqa: N802 - the D-Bus method's name
            """That she's here."""
            return "MIA"

        @Slot(str)
        def OpenPage(self, page: str) -> None:  # noqa: N802 - the D-Bus method's name
            """One of her pages in a window of its own, signed in; nothing for a page that isn't hers."""
            url = page_url(session(), page)
            if url is None:
                log.warning("Not opening %r: not one of her pages, or her runtime isn't running", page)
                return
            view = window(url, "MIA")
            view.resize(1200, 800)
            view.show()

        @Slot(str)
        def Ask(self, words: str) -> None:  # noqa: N802 - the D-Bus method's name
            """Talk open with the words typed in (he presses Enter: nothing is sent for him)."""
            show_talk(str(words))

        @Slot(str, str, str)
        def Notify(self, title: str, message: str, mia_id: str) -> None:  # noqa: N802 - the D-Bus method's name
            """One of her notifications in the desktop's tray (D5, from core/desktop_notify.py): "Open" or "Why?"
            opens her Notifications page."""
            try:
                done = subprocess.run(notify_command(title, message), capture_output=True, text=True, timeout=6,
                                      check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except (OSError, subprocess.TimeoutExpired):
                log.warning("The desktop's notification service didn't answer")
                return
            shown = notification_id(done.stdout)
            if shown is not None:
                posted[shown] = str(mia_id)

        @Slot()
        def FullScreen(self) -> None:  # noqa: N802 - the D-Bus method's name
            """Full-screen MIA over the desktop, or back to the desktop when it's showing (D7, os/files/mia-fullscreen,
            the same toggle as Meta+M)."""
            try:
                subprocess.Popen([FULLSCREEN], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except OSError:
                log.warning("Full-screen MIA isn't installed here (%s)", FULLSCREEN)

        @Slot(str, str)
        def WindowsReport(self, token: str, text: str) -> None:  # noqa: N802 - the D-Bus method's name
            """A KWin script's answer for her runtime (H2, core/desktop_windows.py): kept until it's taken."""
            reports.put(token, text)

        @Slot(str, result=str)
        def TakeReport(self, token: str) -> str:  # noqa: N802 - the D-Bus method's name
            """The answer kept for that token, base64-encoded (plain ASCII through gdbus), once; "" when none yet."""
            return reports.take(token)

        @Slot()
        def ToggleTalk(self) -> None:  # noqa: N802 - the D-Bus method's name
            """The Talk panel shown, or hidden when it is."""
            view = talk["view"]
            if view is not None and view.isVisible():
                view.hide()
            else:
                show_talk(None)

    bus = QDBusConnection.sessionBus()
    if not bus.registerService(SERVICE):
        print(f"{SERVICE} is already taken: another companion is running", flush=True)
        return 1
    service = Service()
    bus.registerObject("/", service, QDBusConnection.RegisterOption.ExportAllSlots
                       | QDBusConnection.RegisterOption.ExportAllSignals)

    # What she's doing (D2): her live stream's presence events, kept for Presence() and sent as PresenceChanged.
    # When the stream ends (her runtime stopped or restarted) she's "off" until it's back, tried every 5 seconds.
    network = QNetworkAccessManager()
    live: dict = {"reply": None, "reader": None}

    def tell(state: str, detail: str) -> None:
        """Keeps what she's doing and signals it when it changed."""
        if (state, detail) != (presence["state"], presence["detail"]):
            presence.update(state=state, detail=detail)
            service.PresenceChanged.emit(state, presence_words(state, detail))

    def listen() -> None:
        """Opens her live stream, or tries again in a few seconds when she isn't there."""
        url = live_url(session())
        if url is None:
            tell(OFF, "")
            QTimer.singleShot(RETRY_SECONDS * 1000, listen)
            return
        reader = LiveReader()
        reply = network.get(QNetworkRequest(QUrl(url)))
        live.update(reply=reply, reader=reader)

        def arrived() -> None:
            """Each piece of the stream: the presence events it completes."""
            for state, detail in reader.feed(bytes(reply.readAll())):
                tell(state, detail)

        def ended() -> None:
            """The stream ended: she's off until it opens again."""
            tell(OFF, "")
            reply.deleteLater()
            QTimer.singleShot(RETRY_SECONDS * 1000, listen)
        reply.readyRead.connect(arrived)
        reply.finished.connect(ended)
    listen()
    # The desktop's notification actions (D5): a click on "Open" or "Why?" of one of hers opens her Notifications
    # page. gdbus monitor prints each signal as a line; only ActionInvoked for an id she posted is acted on.
    from PySide6.QtCore import QProcess

    posted: dict = {}
    monitor = QProcess()

    def heard() -> None:
        """Each line the monitor printed: an action on one of hers opens her page."""
        while monitor.canReadLine():
            found = action_of(bytes(monitor.readLine()).decode(errors="replace"))
            if found and found[0] in posted:
                service.OpenPage("notifications.html")
    monitor.readyReadStandardOutput.connect(heard)
    monitor.start("gdbus", ["monitor", "--session", "--dest", "org.freedesktop.Notifications"])
    print(f"serving {SERVICE}", flush=True)
    if once:
        QTimer.singleShot(int(once * 1000), app.quit)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
