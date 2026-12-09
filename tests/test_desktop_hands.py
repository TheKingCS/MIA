"""
tests.test_desktop_hands
==========================

Her hands on the mouse and keyboard (core/desktop_hands.py, DEC-0305 H4, on Windows): the vision model's answer read
as a point and scaled to the screen, keys read and sorted, a click or keys that might commit put on a card (and on
his yes, looked for again), never a password field typed into; and, on Windows itself (the Windows CI), a real
window clicked and typed into.
"""

import io
import sys
from types import SimpleNamespace

import pytest

from core import desktop_hands as dh


class Hands:
    """Stand-in input: a 3840 x 2160 screen, recording each click, text and key."""

    def __init__(self, password=False):
        """Nothing done yet; `password` says the focused field is one."""
        self.done, self.password = [], password

    def screen(self):
        """One 4K monitor."""
        return (0, 0, 3840, 2160)

    def click(self, x, y, double=False, right=False):
        """Records a click."""
        self.done.append(("click", x, y, double, right))

    def type(self, text):
        """Records typing."""
        self.done.append(("type", text))

    def keys(self, codes):
        """Records keys."""
        self.done.append(("keys", codes))

    def focused_is_password(self):
        """Whether the focused field is a password."""
        return self.password


def picture(width=1600, height=900):
    """A blank screenshot the size the model gets."""
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (width, height)).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def context():
    """A context with no settings and a stand-in action center that keeps cards."""
    cards = []

    def propose(ctx, kind, params):
        """Keeps the card; returns its sentence."""
        from core.actions import ACTION_TYPES

        cards.append((kind, params))
        return SimpleNamespace(summary=ACTION_TYPES[kind].describe(ctx, params))

    return SimpleNamespace(config=None, profile_id="zac", actions=SimpleNamespace(propose=propose, cards=cards))


def test_the_models_answer_is_read_as_a_point_or_nothing():
    assert dh.point_in('Here: {"found": true, "x": 800, "y": 450, "what": "Play"}', 1600, 900) == (800, 450, "Play")
    assert dh.point_in('{"bbox_2d": [100, 100, 200, 140], "what": "OK"}', 1600, 900) == (150, 120, "OK")
    for answer in ('{"found": false}', "I can't see it", '{"x": 5000, "y": 10}', '{"x": "left"}', ""):
        assert dh.point_in(answer, 1600, 900) is None, answer


def test_a_point_is_scaled_from_the_picture_to_the_screen_with_monitors_to_the_left():
    assert dh.to_screen((800, 450), (1600, 900), (0, 0, 3840, 2160)) == (1920, 1080)
    assert dh.to_screen((0, 0), (1600, 450), (-1920, 0, 3840, 1080)) == (-1920, 0)


def test_keys_are_read_and_the_ones_that_commit_are_known():
    assert dh.keys_of("ctrl+s") == [0x11, 0x53] and dh.keys_of("Alt + F4") == [0x12, 0x73]
    assert dh.keys_of("shift+tab") == [0x10, 0x09] and dh.keys_of("hyperdrive") is None
    assert dh.keys_commit(dh.keys_of("enter")) and dh.keys_commit(dh.keys_of("ctrl+s"))
    assert dh.keys_commit(dh.keys_of("alt+f4")) and dh.keys_commit(dh.keys_of("delete"))
    assert not dh.keys_commit(dh.keys_of("tab")) and not dh.keys_commit(dh.keys_of("ctrl+c"))


def test_a_plain_click_is_found_scaled_and_done(context):
    hands = Hands()
    said = dh.click(context, "OK", hands=hands, take=picture,
                    ask=lambda model, prompt, image: '{"found": true, "x": 800, "y": 450, "what": "OK"}')
    assert said == "Clicked OK." and hands.done == [("click", 1920, 1080, False, False)]
    assert not context.actions.cards


def test_a_click_on_something_not_plainly_harmless_is_a_card_too(context):
    assert "waiting for your yes" in dh.click(context, "the gear icon", hands=Hands(), take=picture)


def test_a_click_that_might_commit_is_a_card_first_and_looked_for_again_on_yes(context, monkeypatch):
    hands = Hands()
    said = dh.click(context, "Send", hands=hands, take=picture, ask=lambda *a: '{"x": 1, "y": 1}')
    assert "waiting for your yes" in said and not hands.done
    assert context.actions.cards == [("desktop.click", {"target": "Send", "double": False, "right": False})]
    monkeypatch.setattr(dh, "WinInput", lambda: hands)
    monkeypatch.setattr(dh, "find", lambda ctx, target, **kw: (10, 20, "Send"))
    assert dh._do_click(context, context.actions.cards[0][1]) == "Clicked Send."
    assert hands.done == [("click", 10, 20, False, False)]


def test_nothing_is_clicked_when_her_eyes_are_not_sure(context):
    hands = Hands()
    with pytest.raises(dh.HandsProblem, match="can't find"):
        dh.click(context, "OK", hands=hands, take=picture, ask=lambda *a: '{"found": false}')
    assert not hands.done


def test_typing_never_goes_into_a_password_field(context):
    hands = Hands(password=True)
    assert "never type passwords" in dh.type_text(context, "hunter2", hands=hands) and not hands.done
    hands = Hands()
    assert dh.type_text(context, "Ada", hands=hands) == "Typed 3 characters." and hands.done == [("type", "Ada")]
    assert "in parts" in dh.type_text(context, "x" * (dh.MAX_TYPED + 1), hands=hands)


def test_keys_that_might_commit_ask_and_the_rest_run(context):
    hands = Hands()
    assert "waiting for your yes" in dh.press_keys(context, "ctrl+s", hands=hands) and not hands.done
    assert context.actions.cards == [("desktop.keys", {"keys": "ctrl+s"})]
    assert dh.press_keys(context, "tab", hands=hands) == "Pressed tab." and hands.done == [("keys", [0x09])]
    assert "don't know the key" in dh.press_keys(context, "warp", hands=hands)


def test_off_windows_the_tools_say_where_they_work(monkeypatch, context):
    from core.assistant_window_actions import _click, _keys, _type

    monkeypatch.setattr(dh, "available", lambda platform=None: False)
    assert _click(context, {"target": "Play"}) == dh.NOT_HERE
    assert _type(context, {"text": "x"}) == _keys(context, {"keys": "tab"}) == dh.NOT_HERE


def test_utf16_units_cover_letters_beyond_the_keyboard():
    assert dh._utf16_units("é") == [0xE9] and dh._utf16_units("😀") == [0xD83D, 0xDE00]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own input (the Windows CI runs it)")
def test_a_real_window_is_clicked_and_typed_into():
    import time

    from PySide6.QtWidgets import QApplication, QLineEdit, QPushButton, QVBoxLayout, QWidget

    qt = QApplication.instance() or QApplication([])
    widget = QWidget()
    widget.setWindowTitle("MIA hands test 4713")
    layout = QVBoxLayout(widget)
    field = QLineEdit()
    button = QPushButton("Big button")
    button.setMinimumHeight(80)
    clicks = []
    button.clicked.connect(lambda: clicks.append(True))
    layout.addWidget(field)
    layout.addWidget(button)
    widget.resize(500, 300)
    widget.show()
    widget.activateWindow()
    widget.raise_()
    for _ in range(30):
        qt.processEvents()
    hands = dh.WinInput()
    try:
        middle = button.mapToGlobal(button.rect().center())
        ratio = button.devicePixelRatioF()
        hands.click(int(middle.x() * ratio), int(middle.y() * ratio))
        deadline = time.monotonic() + 5
        while not clicks and time.monotonic() < deadline:
            qt.processEvents()
        assert clicks
        field.setFocus()
        widget.activateWindow()
        for _ in range(10):
            qt.processEvents()
        hands.type("héllo")
        deadline = time.monotonic() + 5
        while field.text() != "héllo" and time.monotonic() < deadline:
            qt.processEvents()
        assert field.text() == "héllo"
    finally:
        widget.close()
