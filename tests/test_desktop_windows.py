"""
tests.test_desktop_windows
============================

Her hands on the desktop's windows (DEC-0305 H2, core/desktop_windows.py, core/assistant_window_actions.py and the
companion's ReportBox): the KWin scripts hold only values Python chose (a title can't break out), which window "the
spreadsheet" or "the second one" means, unsaved work spotted from a title, gdbus's answers read back, and the tools
against a stand-in KWin: arranging keeps the layout for "put them back", and closing unsaved work only puts up a card.
"""

from __future__ import annotations

import base64
import json
from types import SimpleNamespace

import pytest

from core import desktop_windows as dw
from gui.desktop_companion import ReportBox

WINDOWS = [
    {"id": "{a1}", "title": "Budget 2026.ods — LibreOffice Calc", "app": "libreoffice-calc", "active": True,
     "minimized": False, "closeable": True, "x": 0, "y": 0, "width": 800, "height": 600},
    {"id": "{b2}", "title": "Mozilla Firefox", "app": "firefox", "active": False, "minimized": False,
     "closeable": True, "x": 100, "y": 50, "width": 1200, "height": 900},
    {"id": "{c3}", "title": "*notes.txt — Kate", "app": "org.kde.kate", "active": False, "minimized": True,
     "closeable": True, "x": 10, "y": 10, "width": 600, "height": 400},
]


def test_a_script_holds_a_window_title_only_as_a_quoted_value():
    nasty = '"); workspace.windowList().forEach(function(w){w.closeWindow()}); ("'
    script = dw.act_script("tok", nasty, "focus")
    assert f'var token = "tok", wanted = {json.dumps(nasty)}, action = "focus"' in script
    assert script.replace(json.dumps(nasty), "").count("closeWindow()") == 1  # only the script's own close branch
    with pytest.raises(dw.WindowProblem):
        dw.act_script("tok", "{a1}", "format_disk")
    rect = dw.act_script("tok", "{a1}", "place", {"x": "5", "y": 6, "width": 7, "height": 8, "evil": "x"})
    assert '{"x": 5, "y": 6, "width": 7, "height": 8}' in rect and "evil" not in rect


def test_the_list_script_reports_to_her_companion():
    script = dw.list_script("abc")
    assert '"org.mia.Desktop"' in script and '"WindowsReport"' in script and 'mia.report("abc", out)' in script
    assert "w.normalWindow" in script and "skipTaskbar" in script


@pytest.mark.parametrize("words,expected", [
    ("firefox", "{b2}"), ("the browser", "{b2}"), ("the spreadsheet", "{a1}"), ("budget", "{a1}"),
    ("the second one", "{b2}"), ("the last one", "{c3}"), ("this window", "{a1}"), ("kate", "{c3}"),
    ("the text editor", "{c3}"),
])
def test_which_window_he_means(words, expected):
    assert dw.match(WINDOWS, words)["id"] == expected


def test_nothing_is_guessed_when_no_window_fits():
    assert dw.match(WINDOWS, "photoshop") is None
    assert dw.match([], "firefox") is None


@pytest.mark.parametrize("title,expected", [
    ("*notes.txt — Kate", True), ("Untitled 1 ● — Writer", True), ("report.odt [modified] - LibreOffice", True),
    ("Mozilla Firefox", False), ("Budget 2026.ods — LibreOffice Calc", False), ("Document (unsaved)", True),
])
def test_unsaved_work_is_read_from_the_title(title, expected):
    assert dw.unsaved(title) is expected


def test_the_open_windows_are_described_numbered_as_he_would_point_at_them():
    said = dw.describe(WINDOWS)
    assert said.startswith("Open: 1. Budget 2026.ods") and "(in front)" in said and "3. *notes.txt" in said
    assert "(minimised)" in said
    assert dw.describe([]) == "There are no windows open."


def test_gdbus_answers_are_read_back():
    assert dw.script_id("(3,)") == 3 and dw.script_id("(int32 12,)") == 12 and dw.script_id("") is None
    text = json.dumps([{"title": "Café ‘quoted’ \"both\""}])
    encoded = base64.b64encode(text.encode()).decode()
    assert dw.reply_of(f"('{encoded}',)") == text
    assert dw.reply_of("('',)") is None and dw.reply_of("nonsense") is None


def test_the_companion_keeps_a_report_once_for_a_while_and_never_too_many():
    now = [0.0]
    box = ReportBox(clock=lambda: now[0])
    box.put("t1", '[{"id": "x"}]')
    assert base64.b64decode(box.take("t1")).decode() == '[{"id": "x"}]'
    assert box.take("t1") == ""
    box.put("t2", "late")
    now[0] = 61.0
    assert box.take("t2") == ""
    for n in range(40):
        box.put(f"k{n}", "x")
    assert len(box._kept) <= ReportBox.KEEP and box.take("k39") != ""


class _FakeKWin:
    """Stands in for gdbus: loading and running scripts, and the companion's reports, from a list of windows."""

    def __init__(self, windows):
        """The windows KWin has open."""
        self.windows = [dict(w) for w in windows]
        self.done = []
        self._pending = {}
        self._script = None

    def __call__(self, args):
        """One gdbus call."""
        method = args[args.index("--method") + 1]
        if method.endswith("unloadScript"):
            return "(true,)"
        if method.endswith("loadScript"):
            self._script = open(args[-2], encoding="utf-8").read()
            return "(1,)"
        if method.endswith("Script.run"):
            token = json.loads(self._script.split("token = ")[1].split(",")[0]) if "var token" in self._script \
                else self._script.split('mia.report(')[-1].split(",")[0].strip('"')
            if "var out" in self._script:
                self._pending[token] = json.dumps(self.windows)
            else:
                wanted = json.loads(self._script.split("wanted = ")[1].split(", action")[0])
                action = json.loads(self._script.split("action = ")[1].split(", rect")[0])
                self.done.append((wanted, action))
                self._pending[token] = json.dumps({"ok": any(w["id"] == wanted for w in self.windows)})
            return "()"
        if method.endswith("TakeReport"):
            text = self._pending.pop(args[-1], "")
            return f"('{base64.b64encode(text.encode()).decode()}',)"
        return "(true,)"


@pytest.fixture
def kwin(monkeypatch, tmp_path):
    """MIA OS's desktop, with a stand-in KWin behind gdbus (KWin's way even on the Windows CI)."""
    fake = _FakeKWin(WINDOWS)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setattr(dw, "available", lambda which=None: True)
    monkeypatch.setattr(dw, "_gdbus", fake)
    monkeypatch.setattr(dw, "BACKEND", "kwin")  # KWin's way even on the Windows CI
    dw._layouts.clear()
    return fake


@pytest.fixture
def context():
    """A context with a person and a stand-in action center that keeps cards."""
    cards = []

    def propose(context, kind, params):
        """Keeps the card; returns its sentence."""
        from core.actions import ACTION_TYPES

        cards.append((kind, params))
        return SimpleNamespace(summary=ACTION_TYPES[kind].describe(context, params))

    return SimpleNamespace(profile_id="zac", actions=SimpleNamespace(propose=propose, cards=cards))


def test_listing_and_arranging_through_kwin_keeps_the_layout_for_put_them_back(kwin, context):
    from core.assistant_window_actions import _arrange, _list, _put_back, _side_by_side

    assert "2. Mozilla Firefox" in _list(context, {})
    assert "Maximised Mozilla Firefox" in _arrange(context, {"window": "firefox", "how": "maximise"})
    assert kwin.done[-1] == ("{b2}", "maximize")
    said = _side_by_side(context, {"left": "firefox", "right": "the spreadsheet"})
    assert "on the left" in said and kwin.done[-2:] == [("{b2}", "left"), ("{a1}", "right")]
    assert "Put 3 windows back" in _put_back(context, {})
    assert ("{c3}", "minimize") in kwin.done and ("{b2}", "place") in kwin.done
    assert "haven't moved any windows" in _put_back(context, {})


def test_closing_a_window_with_unsaved_work_only_puts_up_a_card(kwin, context):
    from core.assistant_window_actions import _close

    said = _close(context, {"window": "kate"})
    assert "unsaved work" in said and "waiting for your yes" in said
    assert context.actions.cards == [("desktop.close_window", {"id": "{c3}", "title": "*notes.txt — Kate"})]
    assert not any(action == "close" for _, action in kwin.done)
    assert _close(context, {"window": "firefox"}) == "Closed Mozilla Firefox."
    assert kwin.done[-1] == ("{b2}", "close")


def test_an_unknown_window_lists_what_is_open_instead_of_guessing(kwin, context):
    from core.assistant_window_actions import _arrange

    said = _arrange(context, {"window": "photoshop", "how": "maximize"})
    assert "not sure which window" in said and "1. Budget 2026.ods" in said and not kwin.done


def test_off_mia_os_the_window_tools_say_so(monkeypatch, context):
    from core.assistant_window_actions import NOT_HERE, _arrange, _list

    monkeypatch.setattr(dw, "available", lambda which=None: False)
    assert _list(context, {}) == NOT_HERE and _arrange(context, {"window": "x", "how": "focus"}) == NOT_HERE


def test_the_window_tools_register_and_have_tiers_in_settings():
    from pathlib import Path

    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_window_actions import register_window_actions

    registry = AssistantActionRegistry()
    register_window_actions(registry)
    assert {"list_open_windows", "arrange_window", "windows_side_by_side", "close_window",
            "put_windows_back"} <= set(registry._actions)
    assert "windows_side_by_side" in {a.name for a in registry.matching_actions(
        "put firefox and the spreadsheet side by side")}
    tiers = json.loads((Path(__file__).resolve().parent.parent / "apps" / "settings" / "manifest.json")
                       .read_text(encoding="utf-8"))["capabilities"]["tiers"]
    assert tiers["desktop.close_window"] == "act_with_approval" and tiers["list_open_windows"] == "observe"
