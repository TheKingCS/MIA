"""
tests.test_win_controls
=========================

Her hands inside a program in the Windows app (core/win_controls.py, DEC-0309 W3): UI Automation's controls read in
mia-atspi's shape and role names, structural ones walked through, a password field's text never read or typed,
nothing done to a control that changed since she read it; and, on Windows itself (the Windows CI), a real Qt window
read, its button pressed and its field filled through UI Automation.
"""

import sys

import pytest

from core import win_controls as wc


class Node:
    """A stand-in UI Automation element."""

    def __init__(self, type_=50033, name="", children=(), offscreen=False, password=False, value=None,
                 actions=("Press",)):
        """What it is and what's under it."""
        self.type, self.name, self.kids = type_, name, list(children)
        self.offscreen, self.password, self.value, self.acts = offscreen, password, value, list(actions)
        self.pressed, self.filled = 0, None

    def children(self):
        """What's under it."""
        return self.kids

    def info(self):
        """What it is, as Element.info gives it."""
        return {"type": self.type, "name": self.name, "offscreen": self.offscreen, "password": self.password,
                "states": ["enabled"], "actions": self.acts, "value": self.value}

    def press(self):
        """Counts a press."""
        self.pressed += 1

    def fill(self, text):
        """Keeps what was typed."""
        self.filled = text
        return text


def window():
    """A window: a toolbar (structural) holding Save, a pane holding a name field and a password field, and an
    offscreen button."""
    save = Node(50000, "Save")
    name = Node(50004, "Customer name", value="Zac", actions=())
    secret = Node(50004, "Password", password=True, value="hunter2", actions=())
    return Node(50032, "Invoice - Ledger", [Node(50021, "", [save]), Node(50033, "", [name, secret]),
                                            Node(50000, "Hidden", offscreen=True)])


def test_controls_are_read_in_mia_atspis_shape_without_structure_or_passwords():
    rows = wc.walk(window())
    assert [(r["path"], r["role"], r["name"]) for r in rows] == [
        ("0.0", "push button", "Save"), ("1.0", "text", "Customer name"), ("1.1", "password text", "Password")]
    assert rows[1]["value"] == "Zac" and "value" not in rows[2]


def test_roles_follow_ui_automations_control_types():
    assert wc.role_of(50000) == "push button" and wc.role_of(50004) == "text"
    assert wc.role_of(50004, password=True) == "password text" and wc.role_of(50019) == "page tab"
    assert wc.role_of(50033) is None  # a pane: walked through, not listed


def test_a_control_is_acted_on_only_while_it_is_what_she_read():
    win = window()
    save = wc.find(win, "0.0")
    assert wc.checked(save, "push button", "Save")["name"] == "Save"
    with pytest.raises(wc.Problem, match="changed"):
        wc.checked(save, "push button", "Delete")
    with pytest.raises(wc.Problem, match="isn't there"):
        wc.checked(wc.find(win, "5.2"), "push button", "Save")
    assert wc.find(win, "x.1") is None and wc.find(win, "") is None


def test_a_window_is_found_by_its_title_exactly_or_in_part():
    tops = [Node(50032, "Invoice - Ledger"), Node(50032, "Ledger")]
    assert wc.pick_window(tops, "Ledger") is tops[1]
    assert wc.pick_window(tops, "invoice") is tops[0]
    assert wc.pick_window(tops, "Photoshop") is None


def test_on_windows_the_controls_tools_go_to_ui_automation(monkeypatch):
    from core import desktop_access as da
    from core import desktop_windows as dw

    monkeypatch.setattr(dw, "BACKEND", "windows")
    monkeypatch.setattr(wc, "outline", lambda title: {"ok": True, "window": title, "app": "x", "controls": []})

    def refuse(*args):
        """UI Automation saying no."""
        raise wc.Problem("That window has changed since I read it: read it again first.")

    monkeypatch.setattr(wc, "press", refuse)
    assert da.outline("Ledger")["window"] == "Ledger"
    with pytest.raises(da.AccessProblem, match="changed"):
        da.press("Ledger", {"path": "0", "role": "push button", "name": "Save"})


def _in_another_process(qt, code: str) -> dict:
    """Runs `code` (which prints one JSON line) in a separate Python while this one keeps its window answering, as
    MIA's own window would be when she reads another program; its answer."""
    import json
    import subprocess
    import time
    from pathlib import Path

    done = subprocess.Popen([sys.executable, "-c", "import json; from core import win_controls as wc; " + code],
                            cwd=str(Path(__file__).resolve().parent.parent), stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    deadline = time.monotonic() + 60
    while done.poll() is None and time.monotonic() < deadline:
        qt.processEvents()
        time.sleep(0.02)
    out, err = done.communicate(timeout=10)
    assert done.returncode == 0, err[-2000:]
    return json.loads(out.strip().splitlines()[-1])


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' UI Automation (the Windows CI runs it)")
def test_a_real_windows_button_is_pressed_and_field_filled_through_ui_automation():
    import json

    from PySide6.QtWidgets import QApplication, QLineEdit, QPushButton, QVBoxLayout, QWidget

    qt = QApplication.instance() or QApplication([])
    widget = QWidget()
    widget.setWindowTitle("MIA controls test 4712")
    layout = QVBoxLayout(widget)
    field = QLineEdit()
    field.setAccessibleName("Customer name")
    button = QPushButton("Say hello")
    pressed = []
    button.clicked.connect(lambda: pressed.append(True))
    layout.addWidget(field)
    layout.addWidget(button)
    widget.show()
    for _ in range(30):
        qt.processEvents()
    title = "MIA controls test 4712"
    try:
        read = _in_another_process(qt, f"print(json.dumps(wc.outline({title!r})))")
        controls = {c["name"]: c for c in read["controls"]}
        hello, name = controls["Say hello"], controls["Customer name"]
        assert hello["role"] == "push button" and name["role"] == "text"
        args = json.dumps([title, hello["path"], hello["role"], hello["name"]])
        assert _in_another_process(qt, f"print(json.dumps(wc.press(*json.loads({args!r}))))")["ok"]
        for _ in range(30):
            qt.processEvents()
        assert pressed
        args = json.dumps([title, name["path"], name["role"], name["name"], "Ada"])
        assert _in_another_process(qt, f"print(json.dumps(wc.fill(*json.loads({args!r}))))")["ok"]
        for _ in range(30):
            qt.processEvents()
        assert field.text() == "Ada"
    finally:
        widget.close()
