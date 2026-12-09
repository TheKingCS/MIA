"""
tests.test_windows_desktop
============================

MIA as a Windows app (core/windows_desktop.py, gui/windows_tray.py, the web view's page_address): whether the tray
runs, the "Ask MIA" hotkey as RegisterHotKey reads it, the sign-in start's command and its Run entry (through a
stand-in registry), and the pure parts of the tray (which notifications pop, and what they say).
"""

import ctypes
import sys
from types import SimpleNamespace

import pytest

from core import windows_desktop as wd


class Config(dict):
    """A config with dotted keys, like ConfigManager's get."""

    def get(self, key, default=None):
        """The value at the dotted key, or the default."""
        return super().get(key, default)


class Registry:
    """A stand-in for his Run key: one value, or none."""

    def __init__(self, value=None, refuse=False):
        """Starts with the given value; `refuse` makes every write fail as Windows would."""
        self.value, self.refuse = value, refuse

    def read(self):
        """The value, or None."""
        return self.value

    def write(self, command):
        """Sets the value (or refuses)."""
        if self.refuse:
            raise PermissionError("Access is denied")
        self.value = command

    def delete(self):
        """Removes the value."""
        self.value = None


def test_the_tray_runs_only_on_windows_outside_kiosk_mode():
    assert wd.wanted(Config(), "win32")
    assert not wd.wanted(Config(), "linux")
    assert not wd.wanted(Config({"windows.tray": False}), "win32")
    assert not wd.wanted(Config({"system.kiosk_mode": True}), "win32")


def test_hotkeys_read_as_register_hotkey_wants_them():
    norepeat = wd.MOD_NOREPEAT
    assert wd.parse_hotkey("Ctrl+Alt+Space") == (0x2 | 0x1 | norepeat, 0x20)
    assert wd.parse_hotkey("win + shift + m") == (0x8 | 0x4 | norepeat, ord("M"))
    assert wd.parse_hotkey("Ctrl+Alt+F9") == (0x2 | 0x1 | norepeat, 0x78)
    assert wd.parse_hotkey("Ctrl+Alt+7") == (0x2 | 0x1 | norepeat, ord("7"))


def test_hotkeys_without_a_modifier_or_with_two_keys_are_refused():
    for text in ("Space", "M", "Ctrl+Alt", "Ctrl+A+B", "Ctrl+Alt+F30", "Ctrl+Alt+Ä", "", None):
        assert wd.parse_hotkey(text) is None, text


def test_the_sign_in_start_runs_her_in_the_background_with_paths_quoted():
    command = wd.sign_in_command(r"C:\My Apps\MIA\.venv\Scripts\pythonw.exe", r"C:\My Apps\MIA\main.py")
    assert command == r'"C:\My Apps\MIA\.venv\Scripts\pythonw.exe" "C:\My Apps\MIA\main.py" --background'
    assert wd.background(["main.py", "--background"]) and not wd.background(["main.py"])


def test_starting_at_sign_in_turns_on_off_and_ignores_a_moved_copy():
    registry = Registry()
    assert not wd.starts_at_sign_in(registry, command="this")
    assert wd.set_start_at_sign_in(True, registry, command="this") and registry.value == "this"
    assert wd.starts_at_sign_in(registry, command="this")
    assert not wd.starts_at_sign_in(Registry("an old copy"), command="this")
    assert wd.set_start_at_sign_in(False, registry, command="this") and registry.value is None


def test_a_refused_registry_write_says_it_did_not_work():
    assert not wd.set_start_at_sign_in(True, Registry(refuse=True), command="this")


def test_windows_notifications_pop_only_when_her_window_is_not_in_use():
    from gui.windows_tray import should_pop

    assert should_pop(False, False, None, "zac")  # in the tray
    assert should_pop(True, False, None, "zac")  # behind another program
    assert not should_pop(True, True, None, "zac")  # her window has it already
    assert not should_pop(False, False, "someone-else", "zac")  # a phone user's
    assert should_pop(False, False, "zac", "zac")


def test_a_windows_notification_says_her_title_and_a_short_message():
    from gui.windows_tray import notice_of

    assert notice_of(SimpleNamespace(title="Reminder", message="Feed\n the hens")) == ("Reminder", "Feed the hens")
    title, message = notice_of(SimpleNamespace(title="", message="x" * 300))
    assert title == "MIA" and len(message) == 200 and message.endswith("…")


def test_her_other_pages_keep_home_settings_and_sign_in():
    from modules.web_home.module import page_address

    home = "http://127.0.0.1:8765/web/?desktop=1&scale=1.2#token=t"
    assert page_address(home, "notifications.html") == (
        "http://127.0.0.1:8765/web/notifications.html?desktop=1&scale=1.2#token=t")
    assert page_address(home, "index.html?talk=hi") == (
        "http://127.0.0.1:8765/web/index.html?talk=hi&desktop=1&scale=1.2#token=t")


@pytest.mark.skipif(sys.platform != "win32", reason="the tray and RegisterHotKey are Windows' (the Windows CI runs it)")
def test_the_real_tray_registers_its_hotkey_and_a_press_opens_ask(monkeypatch):
    from PySide6.QtWidgets import QApplication

    from core.event_bus import EventBus
    from gui import windows_tray

    qt = QApplication.instance() or QApplication([])
    monkeypatch.setattr(wd, "starts_at_sign_in", lambda *args, **kwargs: False)
    pressed = []
    monkeypatch.setattr(windows_tray.WindowsTray, "ask", lambda self: pressed.append("ask"))
    context = SimpleNamespace(config=Config({"windows.ask_hotkey": "Ctrl+Alt+Shift+F12"}), events=EventBus(),
                              profiles=None)
    app = SimpleNamespace(qt_app=qt, context=context, main_window=None, show_held_screen=lambda: None)
    tray = windows_tray.WindowsTray(app)
    try:
        assert tray.hotkey is not None and tray.hotkey.registered
        thread = ctypes.windll.kernel32.GetCurrentThreadId()
        assert ctypes.windll.user32.PostThreadMessageW(thread, windows_tray.WM_HOTKEY, windows_tray.HOTKEY_ID, 0)
        for _ in range(50):
            qt.processEvents()
            if pressed:
                break
        assert pressed == ["ask"]
        # one of her notifications, with no window open: shown in the tray without an error
        context.events.publish("notification.created", notification=SimpleNamespace(title="Test", message="Hello"))
        qt.processEvents()
    finally:
        tray._end()
        qt.setQuitOnLastWindowClosed(True)
    assert not tray.hotkey.registered
