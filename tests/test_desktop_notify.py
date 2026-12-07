"""Tests for D5, her notifications in the desktop's tray: core/desktop_notify.py builds the calls and
gui/desktop_companion.py's helpers read the desktop's replies. Pure logic, no session bus needed."""

from core import desktop_notify
from gui import desktop_companion


def test_commands_go_to_the_companion_first_then_the_desktop():
    """The first call is her companion's Notify; the fallback is the desktop's own notification service."""
    first, fallback = desktop_notify.commands("Water the beds", "The soil is dry", "n1")
    assert "org.mia.Desktop.Notify" in first
    assert first[-3:] == ["Water the beds", "The soil is dry", "n1"]
    assert "org.freedesktop.Notifications.Notify" in fallback
    assert "Water the beds" in fallback and "The soil is dry" in fallback


def test_shell_characters_stay_one_argument_each():
    """A title with quotes and semicolons is passed as one argument, never split or read by a shell."""
    title = "Hi'; rm -rf / #"
    first, fallback = desktop_notify.commands(title, "x", "n2")
    assert title in first and title in fallback


def test_long_messages_are_clipped():
    """A long message is cut so the tray shows a bubble, not a page."""
    first, _ = desktop_notify.commands("t" * 500, "m" * 5000, "n3")
    assert len(first[-3]) <= 120 and len(first[-2]) <= 400


def test_notify_command_carries_open_and_why_actions():
    """The tray bubble has her name, icon, and the Open and Why? actions."""
    argv = desktop_companion.notify_command("Title", "Body")
    assert argv[argv.index("org.freedesktop.Notifications.Notify") + 1:][:5] == ["MIA", "0", "mia-mia", "Title",
                                                                                "Body"]
    assert "'why', 'Why?'" in argv[-3]


def test_ids_and_actions_are_read_from_gdbus_output():
    """The desktop's id comes from gdbus's reply and an ActionInvoked line gives (id, action)."""
    assert desktop_companion.notification_id("(uint32 42,)") == 42
    assert desktop_companion.notification_id("") is None
    line = "/org/freedesktop/Notifications: org.freedesktop.Notifications.ActionInvoked (uint32 42, 'why')"
    assert desktop_companion.action_of(line) == (42, "why")
    assert desktop_companion.action_of("org.freedesktop.Notifications.NotificationClosed (uint32 42, uint32 2)") is None
