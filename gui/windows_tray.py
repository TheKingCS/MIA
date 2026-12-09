"""
gui.windows_tray
==================

MIA in the Windows tray (docs/mia_os/MIA_WINDOWS_APP_PLAN.md, stage W1; core/windows_desktop.py is the half without
a window). When MIA runs as his Windows app, she stays in the tray like any app that keeps running:

- **her icon in the tray**: a click shows or hides her window; its menu has Open MIA, Ask MIA, Notifications,
  "Start when I sign in" (his own account's Run entry, core/windows_desktop.set_start_at_sign_in) and Quit MIA;
- **Windows notifications**: each notification she raises (`notification.created`: already through her gate, or a
  direct reply, alarm or warning) shows as a Windows notification while her window isn't the one he's using; a click
  on it opens her Notifications page;
- **"Ask MIA" from anywhere**: a global hotkey (`windows.ask_hotkey`, Ctrl+Alt+Space by default; RegisterHotKey,
  caught by a native event filter, `HotkeyFilter`) brings her window to the front with Talk open;
- **closing her window keeps her running** (`windows.close_to_tray`, on by default): the window hides to the tray, and
  she keeps her schedule (alarms, reminders, daily checks); Quit MIA in the tray's menu ends her;
- **starting at sign-in**: Windows starts her with `--background`, so she boots into the tray and her window first
  shows when he opens it (core/application.py holds the screen back until then);
- **one MIA, found again** (W2): the running copy listens on a local channel (QLocalServer, a named pipe:
  core/windows_desktop.channel_name), and a second launch (the MIA shortcut, a Start menu area, `--ask`) hands its
  request there (`hand_to_running`) and quits, so her window comes forward on that page instead of a "MIA is
  already running" box;
- **her areas in the Start menu** (W2): core/windows_desktop.write_start_menu, on a thread after she starts;
- **Today** (W2): her Today card above the tray (gui/windows_today.py), from the menu, and at a sign-in start when
  something needs him.

`WindowsTray(app)` is made by core/application.py when core/windows_desktop.wanted() says so. The parts without Qt
(`should_pop`, `notice_of`) are pure and tested; Qt and ctypes are imported only when the tray is made.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

HANDOFF_MS = 1500
SIGN_IN_TODAY_MS = 20_000  # after a sign-in start, once she's up: the Today card if something needs him
HOTKEY_ID = 0x4D49  # "MI": this app's own id for its one hotkey
WM_HOTKEY = 0x0312
NOTICE_MS = 8000
ICON = Path(__file__).resolve().parent.parent / "assets" / "mia_icon.ico"


def should_pop(window_shown: bool, window_active: bool, for_profile: Optional[str], signed_in: Optional[str]) -> bool:
    """Pure logic. Whether a notification also shows as a Windows notification: not when it's someone else's (a phone
    user's), and not while her window is shown and the one he's using (her own toast shows there)."""
    if for_profile and signed_in and for_profile != signed_in:
        return False
    return not (window_shown and window_active)


def notice_of(notification) -> tuple[str, str]:
    """Pure logic. A notification's (title, message) for Windows: her title (or "MIA") and its message, cut to what a
    Windows notification shows."""
    title = " ".join(str(getattr(notification, "title", "") or "MIA").split())[:64] or "MIA"
    message = " ".join(str(getattr(notification, "message", "") or "").split())
    return title, (message if len(message) <= 200 else message[:199] + "…")


def hotkey_filter(on_press):
    """A native event filter that calls `on_press` when this app's hotkey (HOTKEY_ID) is pressed, with `register`
    and `unregister` for RegisterHotKey; made here so QtCore is imported only on Windows."""
    import ctypes
    from ctypes import wintypes

    from PySide6.QtCore import QAbstractNativeEventFilter

    class HotkeyFilter(QAbstractNativeEventFilter):
        """Windows' WM_HOTKEY for this app's one hotkey, caught before Qt sees it."""

        def __init__(self) -> None:
            """Nothing registered yet."""
            super().__init__()
            self.registered = False

        def register(self, modifiers: int, key: int) -> bool:
            """Asks Windows for the hotkey (on this thread, Qt's); False when another program has it."""
            self.registered = bool(ctypes.windll.user32.RegisterHotKey(None, HOTKEY_ID, modifiers, key))
            return self.registered

        def unregister(self) -> None:
            """Gives the hotkey back to Windows."""
            if self.registered:
                ctypes.windll.user32.UnregisterHotKey(None, HOTKEY_ID)
                self.registered = False

        def nativeEventFilter(self, event_type, message):  # noqa: N802 (Qt's name)
            """WM_HOTKEY with this app's id calls on_press and is taken; every other message goes on to Qt."""
            kind = event_type.data() if hasattr(event_type, "data") else bytes(event_type)
            if kind == b"windows_generic_MSG":
                msg = wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                    on_press()
                    return True, 0
            return False, 0

    return HotkeyFilter()


def hand_to_running(argv: list, name: Optional[str] = None) -> bool:
    """A second launch's request (core/windows_desktop.launch_request) handed to the copy already running, over its
    local channel; True when it took it (this launch then just quits), False off Windows or when nothing answers."""
    import sys

    if sys.platform != "win32":
        return False
    from core import windows_desktop

    try:
        from PySide6.QtNetwork import QLocalSocket
    except ImportError:
        return False
    socket = QLocalSocket()
    socket.connectToServer(name or windows_desktop.channel_name())
    if not socket.waitForConnected(HANDOFF_MS):
        return False
    socket.write((windows_desktop.launch_request(argv) + "\n").encode("utf-8"))
    sent = socket.waitForBytesWritten(HANDOFF_MS)
    socket.disconnectFromServer()
    return bool(sent)


class WindowsTray:
    """Her tray icon, Windows notifications, the "Ask MIA" hotkey and close-to-tray, for one MIAApplication."""

    def __init__(self, app) -> None:
        """Puts her icon in the tray with its menu, listens for her notifications, registers the hotkey, listens for a
        second launch, puts her areas in the Start menu (on a thread) and, at a sign-in start, plans the Today card;
        the app then keeps running with no window open (Quit MIA ends it)."""
        from PySide6.QtGui import QAction, QIcon
        from PySide6.QtWidgets import QMenu, QSystemTrayIcon

        from core import windows_desktop

        self.app = app
        self.context = app.context
        self.quitting = False
        self._told_still_here = False
        self._window = None
        self._close_filter = None
        app.qt_app.setQuitOnLastWindowClosed(False)

        icon = QIcon(str(ICON)) if ICON.exists() else app.qt_app.windowIcon()
        self.icon = QSystemTrayIcon(icon)
        self.icon.setToolTip("MIA")
        menu = QMenu()
        hotkey_text = str(self.context.config.get("windows.ask_hotkey", windows_desktop.DEFAULT_HOTKEY) or "")
        for label, handler in (("Today", self.show_today), ("Open MIA", self.open_window),
                               (f"Ask MIA\t{hotkey_text}" if hotkey_text else "Ask MIA", self.ask),
                               ("Notifications", self.open_notifications)):
            action = QAction(label, menu)
            action.triggered.connect(handler)
            menu.addAction(action)
        menu.addSeparator()
        self.sign_in_action = QAction("Start when I sign in", menu)
        self.sign_in_action.setCheckable(True)
        self.sign_in_action.setChecked(windows_desktop.starts_at_sign_in())
        self.sign_in_action.toggled.connect(self._set_start_at_sign_in)
        menu.addAction(self.sign_in_action)
        menu.addSeparator()
        quit_action = QAction("Quit MIA", menu)
        quit_action.triggered.connect(self.quit)
        menu.addAction(quit_action)
        self._menu = menu  # kept: the tray icon doesn't own its menu
        self.icon.setContextMenu(menu)
        self.icon.activated.connect(self._activated)
        self.icon.messageClicked.connect(self.open_notifications)
        self.icon.show()

        self.context.events.subscribe("notification.created", self._on_notification_created)
        self.hotkey = None
        self._register_hotkey(hotkey_text)
        self.server = None
        self._listen(windows_desktop.channel_name())
        import sys

        self._first_request = windows_desktop.launch_request(sys.argv)  # this launch's own --page or --ask
        self.today = None
        if windows_desktop.background(sys.argv):  # the sign-in start: the Today card, when something needs him
            from PySide6.QtCore import QTimer

            QTimer.singleShot(SIGN_IN_TODAY_MS, self._today_at_sign_in)
        threading.Thread(target=windows_desktop.write_start_menu, name="mia-start-menu", daemon=True).start()
        app.qt_app.aboutToQuit.connect(self._end)

    # -- the hotkey ---------------------------------------------------------------------------------------------

    def _register_hotkey(self, text: str) -> None:
        """Registers the "Ask MIA" hotkey; when it can't be read or another program has it, says so in the tray once
        and carries on without it."""
        from core import windows_desktop

        if not text:
            return
        parsed = windows_desktop.parse_hotkey(text)
        if parsed is None:
            log.warning("The Ask MIA hotkey %r isn't one MIA can use (it needs Ctrl, Alt, Shift or Win and one key).", text)
            return
        try:
            self.hotkey = hotkey_filter(self.ask)
            self.app.qt_app.installNativeEventFilter(self.hotkey)
            if not self.hotkey.register(*parsed):
                log.warning("Another program already uses %s, so Ask MIA has no hotkey.", text)
                self.icon.showMessage("MIA", f"Another program already uses {text}, so Ask MIA has no hotkey. "
                                      "You can choose another in her settings (windows.ask_hotkey).",
                                      self.icon.MessageIcon.Information, NOTICE_MS)
        except Exception:  # noqa: BLE001 (a hotkey is a convenience: never stop her starting)
            log.exception("Couldn't set up the Ask MIA hotkey.")

    # -- a second launch ----------------------------------------------------------------------------------------

    def _listen(self, name: str) -> None:
        """Listens on the local channel for a second launch's request (only his own account can connect: Windows
        gives a named pipe to its owner)."""
        try:
            from PySide6.QtNetwork import QLocalServer

            QLocalServer.removeServer(name)
            self.server = QLocalServer()
            self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
            if not self.server.listen(name):
                log.warning("A second launch can't reach MIA: %s", self.server.errorString())
                return
            self.server.newConnection.connect(self._take_requests)
        except Exception:  # noqa: BLE001 (a convenience: never stop her starting)
            log.exception("Couldn't listen for a second launch of MIA.")

    def _take_requests(self) -> None:
        """Reads each waiting launch's one line and does what it asks."""
        while self.server is not None and self.server.hasPendingConnections():
            socket = self.server.nextPendingConnection()
            if socket is None:
                break
            if socket.waitForReadyRead(HANDOFF_MS):
                self.handle(bytes(socket.readLine(200).data()).decode("utf-8", "replace"))
            socket.disconnectFromServer()
            socket.deleteLater()

    def handle(self, line: str) -> None:
        """One request (core/windows_desktop.read_request): Ask, a page of hers, or her window brought forward."""
        from core import windows_desktop

        kind, page = windows_desktop.read_request(line)
        if kind == "ask":
            self.ask()
        elif kind == "page":
            module = self._web_home()
            if module is not None:
                module.open_page(page)
        else:
            self.open_window()

    # -- her window ---------------------------------------------------------------------------------------------

    def attach(self, window) -> None:
        """Watches her main window (made again on Switch User): closing it hides it to the tray instead. The first
        time, a page or Ask this launch was started for (`--page`, `--ask`) opens once the window is up."""
        from PySide6.QtCore import QEvent, QObject

        tray = self

        class CloseToTray(QObject):
            """Turns a close of her window into hiding it, unless she's quitting or close-to-tray is off."""

            def eventFilter(self, watched, event):  # noqa: N802 (Qt's name)
                """A Close event hides the window instead (the first time, the tray says she's still running)."""
                if (event.type() == QEvent.Type.Close and not tray.quitting
                        and tray.context.config.get("windows.close_to_tray", True)):
                    event.ignore()
                    watched.hide()
                    tray._say_still_here()
                    return True
                return False

        self._window = window
        self._close_filter = CloseToTray(window)
        window.installEventFilter(self._close_filter)
        first, self._first_request = self._first_request, "open"
        if first != "open":  # this launch came from a Start menu area or --ask: once her window is up
            from PySide6.QtCore import QTimer

            QTimer.singleShot(1500, lambda: self.handle(first))

    def detach(self) -> None:
        """Stops watching her main window, so its next close really closes it (Switch User makes a new one)."""
        if self._window is not None and getattr(self, "_close_filter", None) is not None:
            self._window.removeEventFilter(self._close_filter)
        self._window = None
        self._close_filter = None

    def _say_still_here(self) -> None:
        """The first time her window hides to the tray: a notification saying she's still running and where."""
        if not self._told_still_here:
            self._told_still_here = True
            self.icon.showMessage("MIA is still here", "She keeps your reminders and alarms running in the tray. "
                                  "Quit MIA from the tray icon's menu to close her.",
                                  self.icon.MessageIcon.Information, NOTICE_MS)

    def _shown_window(self):
        """The screen to bring forward: a screen held back at a sign-in start (core/application.py) first, then her
        main window, else whatever she's showing (the lock screen, the profile selector, setup)."""
        held = self.app.show_held_screen()
        if held is not None:
            return held
        for name in ("main_window", "lock_screen", "profile_select", "setup_wizard"):
            widget = getattr(self.app, name, None)
            if widget is not None and (name == "main_window" or widget.isVisible()):
                return widget
        return None

    def open_window(self) -> Optional[object]:
        """Shows her window in front (restored if it was minimised), and returns it."""
        from PySide6.QtCore import Qt

        window = self._shown_window()
        if window is None:
            return None
        if not window.isVisible():
            window.show()
        if window.windowState() & Qt.WindowState.WindowMinimized:
            window.setWindowState(window.windowState() & ~Qt.WindowState.WindowMinimized)
        window.raise_()
        window.activateWindow()
        return window

    def _web_home(self):
        """Her web front end in the main window (web mode turned on if it wasn't), or None (no main window yet, or
        no web front end)."""
        window = self.app.main_window
        if window is None or self.open_window() is not window:
            return None
        module = window.module_manager.get("web_home")
        if module is None:
            return None
        if not getattr(window, "_web_mode", False):
            window.set_web_mode(True)
        return module

    def ask(self) -> None:
        """"Ask MIA": her window in front with Talk open (a moment later when her page had to load first)."""
        from PySide6.QtCore import QTimer

        was_loaded = getattr(self.app.main_window, "_web_mode", False)
        module = self._web_home()
        if module is not None:
            QTimer.singleShot(0 if was_loaded else 1500, module.open_talk)

    def open_notifications(self) -> None:
        """Her Notifications page in her window."""
        module = self._web_home()
        if module is not None:
            module.open_page("notifications.html")

    def _today_window(self):
        """The Today window (gui/windows_today.py), made the first time it's wanted."""
        if self.today is None:
            from gui.windows_today import make_window

            self.today = make_window(self.context, self.open_home)
        return self.today

    def show_today(self) -> None:
        """The tray menu's "Today": her Today card above the tray."""
        self._today_window().show_card()

    def _today_at_sign_in(self) -> None:
        """At a sign-in start, the Today card for a while, only when something needs him."""
        from core import desktop_today

        try:
            needs = int(desktop_today.today(self.context).get("needs") or 0)
        except Exception:  # noqa: BLE001 (nothing shown is better than a failed start)
            log.exception("Couldn't read the Today card at sign-in.")
            return
        if needs > 0:
            from gui.windows_today import SIGN_IN_SHOWN_MS

            self._today_window().show_card(for_ms=SIGN_IN_SHOWN_MS)

    def open_home(self) -> None:
        """Her window on Home (the Today card's click)."""
        module = self._web_home()
        if module is not None:
            module.open_page("index.html")

    def _activated(self, reason) -> None:
        """A click on her tray icon shows her window, or hides it when it's the one he's using; the menu opens
        on a right-click by itself."""
        from PySide6.QtWidgets import QSystemTrayIcon

        if reason not in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            return
        window = self.app.main_window
        if (reason == QSystemTrayIcon.ActivationReason.Trigger and window is not None and window.isVisible()
                and window.isActiveWindow()):
            window.hide()
        else:
            self.open_window()

    # -- notifications ------------------------------------------------------------------------------------------

    def _on_notification_created(self, notification, profile_id=None, **_kwargs) -> None:
        """Shows one of her notifications as a Windows notification, unless should_pop() says her window has it."""
        window = self.app.main_window
        profiles = self.context.profiles
        active = profiles.get_active_profile() if profiles is not None else None
        if not should_pop(bool(window is not None and window.isVisible()),
                          bool(window is not None and window.isActiveWindow()),
                          profile_id, getattr(active, "profile_id", None)):
            return
        title, message = notice_of(notification)
        self.icon.showMessage(title, message, self.icon.MessageIcon.Information, NOTICE_MS)

    # -- the rest -----------------------------------------------------------------------------------------------

    def _set_start_at_sign_in(self, on: bool) -> None:
        """The menu's "Start when I sign in": turns it on or off, and puts the tick back when Windows refused."""
        from core import windows_desktop

        if not windows_desktop.set_start_at_sign_in(on):
            self.sign_in_action.blockSignals(True)
            self.sign_in_action.setChecked(not on)
            self.sign_in_action.blockSignals(False)

    def quit(self) -> None:
        """Quit MIA: her windows really close this time, and the app ends."""
        self.quitting = True
        self.app.qt_app.quit()

    def _end(self) -> None:
        """As she quits: the hotkey back to Windows, the second-launch channel and the Today card closed, her icon
        out of the tray, no more notifications here."""
        self.quitting = True
        self.context.events.unsubscribe("notification.created", self._on_notification_created)
        if self.server is not None:
            self.server.close()
        if self.hotkey is not None:
            self.hotkey.unregister()
        if self.today is not None:
            self.today.close()
        self.icon.hide()
