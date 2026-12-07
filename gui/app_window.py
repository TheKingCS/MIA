"""
gui.app_window
================

One of her apps as a real window on the MIA OS desktop (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D4): its
web page, signed in, in a window of its own process, whose Wayland app id is `org.mia.<id>`, the name of its desktop
entry (core/desktop_entries.py), so the taskbar shows it with its own icon, pins it and groups it like any app (D0:
one app id per process, so one process per app window). Closing it closes only it.

    python -m gui.app_window garage "hub.html?area=garage"     # os/files/mia-open, from the start menu

Only her own pages open (gui/desktop_companion.page_url decides); an address leaving her server goes to his browser.
With her runtime not running, the window says so and looks again every few seconds.
"""

from __future__ import annotations

import html
import re
import sys
from typing import Optional

from core import desktop_session

RETRY_SECONDS = 3


def app_id(raw: str) -> str:
    """Pure logic. The window's app id from an entry id: `org.mia.` and letters, digits and underscores only."""
    return "org.mia." + (re.sub(r"[^A-Za-z0-9_]", "_", str(raw or "")) or "mia")


def waiting_page(name: str) -> str:
    """Pure logic. What the window shows while her runtime isn't running yet."""
    return ("<html><body style='background:#0b1116;color:#b9c6d2;font:15px sans-serif;display:flex;height:96vh;"
            "align-items:center;justify-content:center'><p>" + html.escape(name) +
            " opens when MIA is running. Looking again in a few seconds.</p></body></html>")


def main(argv: Optional[list] = None) -> int:
    """Opens the page in its own window; exits when the window closes. Usage: app_window <id> <page>."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) < 2:
        print("usage: python -m gui.app_window <id> <page>", flush=True)
        return 2
    entry, page = args[0], args[1]
    path = desktop_session.path_from_env()

    from PySide6.QtCore import QTimer, QUrl
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWebEngineCore import QWebEnginePage
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWidgets import QApplication

    from gui.desktop_companion import page_url, safe_page

    if safe_page(page) is None:
        print(f"not one of her pages: {page!r}", flush=True)
        return 2
    app = QApplication(sys.argv[:1])
    app.setDesktopFileName(app_id(entry))  # the Wayland app id: the taskbar matches it to org.mia.<id>.desktop

    def session() -> Optional[dict]:
        """Her session file now, or None."""
        return desktop_session.read(path) if path else None

    class Page(QWebEnginePage):
        """Her pages stay here; any other site opens in his browser."""

        def acceptNavigationRequest(self, url, kind, main_frame):  # noqa: N802 - Qt's name
            """Lets her own server's pages load; anything else goes to his browser."""
            base = str((session() or {}).get("url") or "")
            if main_frame and base and not url.toString().startswith(base) and url.scheme() in ("http", "https"):
                QDesktopServices.openUrl(url)
                return False
            return super().acceptNavigationRequest(url, kind, main_frame)

    view = QWebEngineView()
    view.setPage(Page(view))
    view.setWindowTitle("MIA")
    view.titleChanged.connect(lambda title: view.setWindowTitle(title or "MIA"))
    view.resize(1200, 800)

    def load() -> None:
        """Her page when she's running, else the waiting note and another look shortly."""
        url = page_url(session(), page)
        if url is None:
            view.setHtml(waiting_page(entry.replace("_", " ").title()))
            QTimer.singleShot(RETRY_SECONDS * 1000, load)
        else:
            view.setUrl(QUrl(url))

    load()
    view.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
