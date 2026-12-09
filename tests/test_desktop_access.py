"""
tests.test_desktop_access
===========================

Her hands inside a program (DEC-0305 H3: core/desktop_access.py, core/assistant_access_actions.py and the helper
os/files/mia-atspi): a window's controls listed as he'd point at them, the control he means found by number or name,
every press and fill sorted by her browser's rules (Save, Send and an OK confirming a delete ask; a tab runs; a
password field is never touched), and the helper reading a stand-in accessibility tree and refusing a control that
changed since she read it.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import desktop_access as da
from core.browser_safety import ACT, COMMIT, NEVER

CONTROLS = [
    {"path": "0.0", "role": "label", "name": "Order 1047", "states": ["showing"], "actions": []},
    {"path": "0.1", "role": "text", "name": "Customer name", "states": ["showing", "editable", "enabled"],
     "actions": ["SetFocus"], "value": "Sam"},
    {"path": "0.2", "role": "password text", "name": "Password", "states": ["showing", "editable", "enabled"],
     "actions": []},
    {"path": "0.3", "role": "push button", "name": "Save", "states": ["showing", "enabled"], "actions": ["Press"]},
    {"path": "0.4", "role": "push button", "name": "Send", "states": ["showing", "enabled"], "actions": ["Press"]},
    {"path": "0.5", "role": "page tab", "name": "Shipping", "states": ["showing", "enabled"], "actions": ["Switch"]},
    {"path": "0.6", "role": "filler", "name": "", "states": ["showing"], "actions": []},
]


def test_a_window_is_listed_numbered_without_a_passwords_text():
    shown = da.interesting(CONTROLS)
    assert [c["name"] for c in shown] == ["Order 1047", "Customer name", "Password", "Save", "Send", "Shipping"]
    said = da.describe("Order form", shown)
    assert '2. text field "Customer name": "Sam"' in said and '4. button "Save"' in said
    assert '3. password field "Password"' in said and 'Password":' not in said


@pytest.mark.parametrize("words,path", [
    ("4", "0.3"), ("number 5", "0.4"), ("the save button", "0.3"), ("customer name", "0.1"),
    ("the shipping tab", "0.5"), ("send", "0.4"),
])
def test_the_control_he_means_by_number_or_name(words, path):
    assert da.pick(da.interesting(CONTROLS), words)["path"] == path


def test_qt6s_button_role_is_a_button_too():
    rows = [{"path": "0", "role": "text", "name": "Save as", "states": ["editable", "enabled"], "actions": ["SetFocus"]},
            {"path": "1", "role": "button", "name": "Save", "states": ["enabled"], "actions": ["Press"]}]
    assert da.pick(rows, "the save button")["path"] == "1"
    assert da.verdict(rows[1], "click").level == COMMIT
    assert da.describe("Order form", rows).endswith('2. button "Save"')


def test_nothing_is_guessed_when_no_control_fits():
    assert da.pick(da.interesting(CONTROLS), "the print button") is None
    assert da.pick([], "save") is None


def test_every_step_is_sorted_by_the_browsers_rules():
    rows = {c["name"]: c for c in CONTROLS}
    assert da.verdict(rows["Save"], "click").level == COMMIT
    assert da.verdict(rows["Send"], "click").level == COMMIT
    assert da.verdict(rows["Shipping"], "click").level == ACT
    assert da.verdict(rows["Password"], "type").level == NEVER
    assert da.verdict(rows["Customer name"], "type").level == ACT
    ok = {"path": "0", "role": "push button", "name": "OK", "actions": ["Press"]}
    assert da.verdict(ok, "click", "Delete 3 files?").level == COMMIT
    assert da.verdict(ok, "click", "About Kate").level == ACT


@pytest.fixture
def desktop(monkeypatch):
    """MIA OS's desktop with one program open and a stand-in helper (its way even on the Windows CI); records what was
    pressed and typed."""
    from core import desktop_windows as dw

    done = []

    def run(args, timeout=20):
        """The helper's answers."""
        done.append(args)
        if args[0] == "outline":
            return {"ok": True, "window": "Order form", "app": "python3", "controls": CONTROLS}
        return {"ok": True, "value": args[-1] if args[0] == "fill" else None}

    monkeypatch.setattr(da, "available", lambda: True)
    monkeypatch.setattr(da, "enable", lambda call=None: None)
    monkeypatch.setattr(da, "run", run)
    monkeypatch.setattr(dw, "BACKEND", "kwin")  # mia-atspi's way even on the Windows CI
    monkeypatch.setattr(dw, "windows", lambda call=None: [
        {"id": "{m}", "title": "MIA", "app": "mia", "active": True},
        {"id": "{o}", "title": "Order form", "app": "python3", "active": False}])
    da._last.clear()
    return done


@pytest.fixture
def context():
    """A person and a stand-in action center that keeps cards."""
    cards = []

    def propose(context, kind, params):
        """Keeps the card; returns its sentence."""
        from core.actions import ACTION_TYPES

        cards.append((kind, params))
        return SimpleNamespace(summary=ACTION_TYPES[kind].describe(context, params))

    return SimpleNamespace(profile_id="zac", actions=SimpleNamespace(propose=propose, cards=cards))


def test_reading_the_front_window_that_is_not_hers_frames_it_as_outside_text(desktop, context):
    from core.assistant_access_actions import _read
    from core.browser_safety import OUTSIDE_MARK

    said = _read(context, {})
    assert OUTSIDE_MARK in said and '4. button "Save"' in said
    assert desktop[0] == ["outline", "Order form"]
    assert da.last("zac")["window"] == "Order form"


def test_a_harmless_press_runs_and_a_commit_only_puts_up_a_card(desktop, context):
    from core.assistant_access_actions import _press

    assert _press(context, {"control": "the shipping tab"}) == 'Pressed "Shipping" in Order form.'
    assert ["press", "Order form", "0.5", "page tab", "Shipping"] in desktop
    said = _press(context, {"control": "send"})
    assert "waiting for your yes" in said and not any(a[:1] == ["press"] and "Send" in a for a in desktop)
    kind, params = context.actions.cards[0]
    assert kind == "desktop.press" and params == {"window": "Order form", "path": "0.4", "role": "push button",
                                                  "name": "Send"}


def test_filling_says_what_was_there_and_never_touches_a_password(desktop, context):
    from core.assistant_access_actions import _fill

    said = _fill(context, {"control": "customer name", "text": "Zac"})
    assert "it said \"Sam\" before" in said
    assert ["fill", "Order form", "0.1", "text", "Customer name", "Zac"] in desktop
    assert _fill(context, {"control": "password", "text": "hunter2"}).startswith("I won't type there")
    assert not any("hunter2" in a for a in desktop)


def test_off_mia_os_the_control_tools_say_so(monkeypatch, context):
    from core.assistant_access_actions import NOT_HERE, _press, _read

    monkeypatch.setattr(da, "available", lambda: False)
    assert _read(context, {}) == NOT_HERE and _press(context, {"control": "save"}) == NOT_HERE


# ------------------------------------------------------------------ the helper, against a stand-in tree


def _helper():
    """os/files/mia-atspi loaded as a module (it has no .py ending)."""
    path = Path(__file__).resolve().parent.parent / "os" / "files" / "mia-atspi"
    loader = importlib.machinery.SourceFileLoader("mia_atspi", str(path))
    spec = importlib.util.spec_from_loader("mia_atspi", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class _Node:
    """A stand-in accessible node: role, name, children, states, actions and text."""

    def __init__(self, role, name="", children=(), states=("SHOWING", "ENABLED"), actions=(), text=None):
        """Its parts."""
        self.role, self.name, self.children = role, name, list(children)
        self._states, self._actions, self.text, self.pressed = set(states), list(actions), text, 0

    def get_role_name(self):
        """Its role."""
        return self.role

    def get_name(self):
        """Its name."""
        return self.name

    def get_child_count(self):
        """How many children."""
        return len(self.children)

    def get_child_at_index(self, i):
        """One child."""
        return self.children[i]

    def get_state_set(self):
        """Its states."""
        return SimpleNamespace(contains=lambda state: state in self._states)

    def get_action_iface(self):
        """Its actions."""
        if not self._actions:
            return None
        return SimpleNamespace(get_n_actions=lambda: len(self._actions), get_action_name=lambda i: self._actions[i],
                               do_action=lambda i: setattr(self, "pressed", self.pressed + 1))

    def get_text_iface(self):
        """Its text."""
        if self.text is None:
            return None
        return SimpleNamespace(get_character_count=lambda: len(self.text), get_text=lambda a, b: self.text[a:b])

    def get_editable_text_iface(self):
        """Typing into it."""
        return SimpleNamespace(set_text_contents=lambda t: setattr(self, "text", t)) if self.text is not None else None


@pytest.fixture
def tree(monkeypatch):
    """A stand-in desktop: one app with the order form, and AT-SPI's interfaces shaped as GLib's bindings give them
    (functions given the node, raising when it lacks one)."""
    helper = _helper()
    save = _Node("push button", "Save", actions=["Press"])
    field = _Node("text", "Customer name", states=("SHOWING", "ENABLED", "EDITABLE"), text="Sam")
    secret = _Node("password text", "Password", states=("SHOWING", "EDITABLE"), text="hunter2")
    hidden = _Node("push button", "Hidden", states=("ENABLED",), actions=["Press"])
    frame = _Node("frame", "Order form — probe", [_Node("filler", "", [field, secret, save, hidden])])
    app = _Node("application", "python3", [frame])
    def no_iface(node, name):
        """The real bindings raise when a node lacks an interface."""
        found = getattr(node, name)()
        if found is None:
            raise TypeError("not implemented")
        return found

    # As GLib's bindings take them: interface functions given the node (Atspi.Text.get_text(node, start, end)).
    Atspi = SimpleNamespace(
        get_desktop=lambda n: _Node("desktop", "", [app]),
        StateType=SimpleNamespace(**{k: k for k in ("ENABLED", "FOCUSED", "CHECKED", "SELECTED", "EDITABLE",
                                                     "EXPANDED", "SHOWING", "VISIBLE", "SENSITIVE")}),
        Action=SimpleNamespace(
            get_n_actions=lambda node: no_iface(node, "get_action_iface").get_n_actions(),
            get_action_name=lambda node, i: no_iface(node, "get_action_iface").get_action_name(i),
            do_action=lambda node, i: no_iface(node, "get_action_iface").do_action(i)),
        Text=SimpleNamespace(
            get_character_count=lambda node: no_iface(node, "get_text_iface").get_character_count(),
            get_text=lambda node, a, b: no_iface(node, "get_text_iface").get_text(a, b)),
        EditableText=SimpleNamespace(
            set_text_contents=lambda node, t: no_iface(node, "get_editable_text_iface").set_text_contents(t)))
    monkeypatch.setattr(helper, "atspi", lambda: Atspi)
    return helper, save, field


def _answer(helper, capsys, *args):
    """The helper's JSON answer to one command."""
    helper.main(list(args))
    return json.loads(capsys.readouterr().out.strip())


def test_the_helper_lists_showing_controls_and_never_a_passwords_text(tree, capsys):
    helper, _, _ = tree
    answer = _answer(helper, capsys, "outline", "Order form")
    names = {c["name"]: c for c in answer["controls"]}
    assert set(names) == {"Customer name", "Password", "Save"}
    assert names["Customer name"]["value"] == "Sam" and "value" not in names["Password"]
    assert names["Save"]["path"] == "0.2" and names["Save"]["actions"] == ["Press"]


def test_the_helper_acts_only_on_the_control_it_read(tree, capsys):
    helper, save, field = tree
    assert _answer(helper, capsys, "press", "Order form — probe", "0.2", "push button", "Save")["ok"]
    assert save.pressed == 1
    changed = _answer(helper, capsys, "press", "Order form — probe", "0.2", "push button", "Send")
    assert not changed["ok"] and "changed" in changed["why"] and save.pressed == 1
    filled = _answer(helper, capsys, "fill", "Order form — probe", "0.0", "text", "Customer name", "Zac")
    assert filled == {"ok": True, "value": "Zac"} and field.text == "Zac"
    refused = _answer(helper, capsys, "fill", "Order form — probe", "0.1", "password text", "Password", "x")
    assert not refused["ok"] and "password" in refused["why"]
