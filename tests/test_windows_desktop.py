"""
tests.test_windows_desktop
============================

MIA as a Windows app (core/windows_desktop.py, gui/windows_tray.py, the web view's page_address): whether the tray
runs, the "Ask MIA" hotkey as RegisterHotKey reads it, the sign-in start's command and its Run entry (through a
stand-in registry), the pure parts of the tray (which notifications pop, and what they say), a second launch's
request, and the Start menu shortcuts' script. On Windows (the Windows CI) the real tray registers its hotkey, takes a
press and a second launch's request and opens its Today card, and PowerShell makes the real shortcuts. The Today
window's words and place (gui/windows_today.py) are tested everywhere.
"""

import ctypes
import sys
from pathlib import Path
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


def test_a_launch_asks_the_running_copy_for_ask_a_page_or_its_window():
    assert wd.launch_request(["main.py"]) == "open"
    assert wd.launch_request(["main.py", "--ask"]) == "ask"
    assert wd.launch_request(["main.py", "--page", "hub.html?area=garage"]) == "page hub.html?area=garage"
    assert wd.launch_request(["main.py", "--page", "https://example.com"]) == "open"
    assert wd.launch_request(["main.py", "--page"]) == "open"
    assert wd.read_request("page hub.html?area=garage\n") == ("page", "hub.html?area=garage")
    assert wd.read_request("ask") == ("ask", "")
    for line in ("page ../secrets", "page javascript:alert(1)", "page C:\\Windows", "format c:", ""):
        assert wd.read_request(line) == ("open", ""), line


def test_each_data_folder_has_its_own_channel(tmp_path):
    assert wd.channel_name(tmp_path / "a") != wd.channel_name(tmp_path / "b")
    assert wd.channel_name(tmp_path / "a") == wd.channel_name(tmp_path / "a")
    assert wd.channel_name(tmp_path / "a").startswith("mia-")


def test_her_areas_become_start_menu_shortcuts_with_every_value_quoted():
    links = wd.start_menu_links()
    assert links[0][0] == "Dashboard.lnk" and any(page == "hub.html?area=garage" for *_, page in links)
    assert all(not any(c in name for c in '<>:"/\\|?*') for name, *_ in links)
    script = wd.link_script([("It's.lnk", "It's", "Bob's $(whoami) line", "hub.html?area=x")], r"C:\Start\MIA",
                            r"C:\MIA\.venv\Scripts\pythonw.exe", r"C:\My MIA\main.py", r"C:\MIA\mia.ico")
    assert "(Join-Path $folder 'It''s.lnk')" in script
    assert "$link.Description = 'Bob''s $(whoami) line'" in script  # single quotes: PowerShell runs nothing in it
    assert """$link.Arguments = '"C:\\My MIA\\main.py" --page "hub.html?area=x"'""" in script
    assert "$link.WorkingDirectory = 'C:\\My MIA'" in script


def test_the_start_menu_is_rewritten_only_when_her_areas_changed(tmp_path):
    calls = []

    def run(argv, **kwargs):
        """A stand-in PowerShell that records the script and succeeds."""
        calls.append(kwargs["input"])
        return SimpleNamespace(returncode=0, stderr="")

    assert wd.write_start_menu(tmp_path, run=run) and len(calls) == 1
    for name, *_ in wd.start_menu_links():
        (tmp_path / name).write_text("")
    assert not wd.write_start_menu(tmp_path, run=run) and len(calls) == 1
    (tmp_path / "Old area.lnk").write_text("")
    assert wd.write_start_menu(tmp_path, run=run) and len(calls) == 2


@pytest.mark.skipif(sys.platform != "win32", reason="the tray and RegisterHotKey are Windows' (the Windows CI runs it)")
def test_the_real_tray_takes_a_hotkey_press_a_launch_from_another_process_and_opens_today(monkeypatch):
    from PySide6.QtWidgets import QApplication

    from core.event_bus import EventBus
    from gui import windows_tray

    qt = QApplication.instance() or QApplication([])
    monkeypatch.setattr(wd, "starts_at_sign_in", lambda *args, **kwargs: False)
    pressed = []
    monkeypatch.setattr(windows_tray.WindowsTray, "ask", lambda self: pressed.append("ask"))
    monkeypatch.setattr(windows_tray.WindowsTray, "handle", lambda self, line: pressed.append(line.strip()))
    monkeypatch.setattr(wd, "write_start_menu", lambda *args, **kwargs: False)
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
        # a second launch for the Garage (its own process, as a real one is) hands its request to this copy
        import subprocess
        import time

        launch = subprocess.Popen([sys.executable, "-c",
                                   "import sys; from PySide6.QtCore import QCoreApplication; app = QCoreApplication([]); "
                                   "from gui.windows_tray import hand_to_running; "
                                   "sys.exit(0 if hand_to_running(['main.py', '--page', 'hub.html?area=garage']) else 3)"],
                                  cwd=str(Path(__file__).resolve().parent.parent))
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline and (launch.poll() is None or len(pressed) < 2):
            qt.processEvents()
            time.sleep(0.02)
        assert launch.wait(5) == 0
        assert pressed == ["ask", "page hub.html?area=garage"]
        # one of her notifications, with no window open: shown in the tray without an error
        context.events.publish("notification.created", notification=SimpleNamespace(title="Test", message="Hello"))
        qt.processEvents()
        # the tray's Today card opens (this stand-in context has no Home, so it says just "MIA")
        tray.show_today()
        qt.processEvents()
        assert tray.today.isVisible()
    finally:
        tray._end()
        qt.setQuitOnLastWindowClosed(True)
    assert not tray.hotkey.registered


@pytest.mark.skipif(sys.platform != "win32", reason="the shortcuts are made by Windows' PowerShell")
def test_the_real_start_menu_shortcuts_are_made_in_a_folder(tmp_path):
    folder = tmp_path / "MIA"
    assert wd.write_start_menu(folder)
    assert {p.name for p in folder.glob("*.lnk")} == {name for name, *_ in wd.start_menu_links()}


def test_the_today_window_says_the_card_and_leaves_out_what_it_has_not_got():
    from gui.windows_today import lines

    card = {"greeting": "Good morning", "date": "Wed, Dec 9", "weather": "", "needs": 2,
            "due": ["Feed the hens", "Pay the power bill"], "next": "Dentist at 3", "status": ""}
    assert lines(card) == [("title", "Good morning"), ("quiet", "Wed, Dec 9"), ("line", "2 things need you"),
                           ("item", "• Feed the hens"), ("item", "• Pay the power bill"),
                           ("quiet", "Next: Dentist at 3")]
    assert lines({}) == [("title", "MIA"), ("line", "Nothing needs you right now.")]
    assert ("line", "1 thing needs you") in lines({"needs": 1})


def test_the_today_window_sits_above_the_taskbar_in_the_corner():
    from gui.windows_today import MARGIN, place

    assert place(0, 0, 1920, 1040, 200) == (1920 - 360 - MARGIN, 1040 - 200 - MARGIN, 360, 200)
    assert place(0, 40, 1920, 1040, 200)[1] == 40 + 1040 - 200 - MARGIN  # a taskbar at the top
    x, y, width, height = place(0, 0, 300, 200, 900)
    assert width <= 300 - 2 * MARGIN and height <= 200 - 2 * MARGIN and x >= 0 and y >= 0
