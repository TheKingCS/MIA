"""
core.win_controls
===================

MIA's hands inside a program in the Windows app (DEC-0309 W3): the Windows twin of os/files/mia-atspi, which
core/desktop_access.py uses when she runs on Windows. She reads a window's controls (buttons, fields, menus, tabs,
labels) through Windows' UI Automation, the interface screen readers like Narrator use, and presses or fills one; the
answers have mia-atspi's shape and its role names ("push button", "text", "password text"...), so everything above
(the numbered list, picking "the Save button", the card for anything that might send, save, delete or buy, never
touching a password field) is shared.

- `outline(title)`: {"ok", "window", "app", "controls": [{"path", "role", "name", "states", "actions", "value"}]}:
  the window with that title (exactly, else the one whose title holds it), its controls in order, at most `LIMIT`,
  each `path` its place under the window (child indexes joined by dots);
- `press(title, path, role, name)` and `fill(title, path, role, name, text)`: only while the control at that path
  still has the role and name she read (a window that changed is never acted on blindly); a password field is never
  filled or read.

**How:** UI Automation through comtypes (Windows only, in requirements.txt with a Windows marker), its control view
walked from the window. `Element` wraps one UI Automation element; the walk and the checks (`walk`, `find`, `role_of`)
take anything with Element's methods, so they're tested with stand-ins anywhere.
"""

from __future__ import annotations

from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

LIMIT = 300
DEPTH = 30

# UI Automation's control types -> AT-SPI's role names (what core/desktop_access.py reads); structural ones are
# walked through but not listed.
ROLES = {50000: "push button", 50002: "check box", 50003: "combo box", 50004: "text", 50005: "link",
         50007: "list item", 50009: "menu", 50011: "menu item", 50013: "radio button", 50015: "slider",
         50016: "spin button", 50019: "page tab", 50020: "label", 50024: "tree item", 50029: "table cell",
         50031: "push button", 50035: "heading", 50030: "text"}  # 50031 split button, 50035 header item, 50030 document
STRUCTURAL = {50026, 50033, 50025, 50021, 50017, 50037, 50014, 50038, 50010, 50027, 50006, 50032, 50008, 50018,
              50023, 50028, 50034, 50036, 50012, 50022, 50001, 50039, 50040}
INVOKE, SELECTION_ITEM, EXPAND_COLLAPSE, VALUE, TOGGLE = 10000, 10010, 10005, 10002, 10015


class Problem(RuntimeError):
    """Why she couldn't read or use a control, said back to him (core/desktop_access turns it into AccessProblem)."""


# ------------------------------------------------------------------ pure parts


def role_of(control_type: int, password: bool = False) -> Optional[str]:
    """Pure logic. A control's role in AT-SPI's words; "password text" for a password field; None for a structural
    one (a pane, a group, a toolbar) that's walked through but not listed."""
    if control_type == 50004 and password:
        return "password text"
    return ROLES.get(control_type)


def walk(window, limit: int = LIMIT) -> list[dict]:
    """Pure logic over `window`'s methods. Its controls in order: path, role, name, states, actions and (not for a
    password field) value; offscreen ones and their insides skipped; at most `limit`."""
    rows: list[dict] = []

    def visit(node, path: list[int], depth: int) -> None:
        """One element and what's under it."""
        if len(rows) >= limit or depth > DEPTH:
            return
        for index, child in enumerate(node.children()):
            if len(rows) >= limit:
                return
            info = child.info()
            if info.get("offscreen"):
                continue
            here = path + [index]
            role = role_of(info.get("type", 0), info.get("password", False))
            if role is not None:
                row = {"path": ".".join(map(str, here)), "role": role, "name": str(info.get("name") or "")[:120],
                       "states": info.get("states", []), "actions": info.get("actions", [])}
                if role != "password text" and info.get("value") not in (None, ""):
                    row["value"] = str(info["value"])[:200]
                rows.append(row)
            visit(child, here, depth + 1)

    visit(window, [], 0)
    return rows


def find(window, path: str):
    """Pure logic over `window`'s methods. The element at that path (child indexes joined by dots), or None."""
    node = window
    try:
        indexes = [int(part) for part in str(path).split(".") if part != ""]
    except ValueError:
        return None
    for index in indexes:
        children = node.children()
        if not 0 <= index < len(children):
            return None
        node = children[index]
    return node if indexes else None


def checked(node, role: str, name: str) -> dict:
    """Pure logic over `node`'s methods. Its info, if it still has the role and name she read; else Problem."""
    if node is None:
        raise Problem("That control isn't there any more: read the window again.")
    info = node.info()
    if role_of(info.get("type", 0), info.get("password", False)) != role or str(info.get("name") or "")[:120] != name:
        raise Problem("That window has changed since I read it: read it again first.")
    return info


def pick_window(tops: list, title: str):
    """Pure logic over each window's `info()`. The top-level window titled exactly so, else the first whose title
    holds it (case aside), or None."""
    wanted = str(title or "").strip()
    named = [(top, str(top.info().get("name") or "")) for top in tops]
    for top, name in named:
        if name == wanted:
            return top
    return next((top for top, name in named if wanted and wanted.lower() in name.lower()), None)


# ------------------------------------------------------------------ doing it


def _automation():
    """Windows' UI Automation object (comtypes), or Problem when it can't be had."""
    try:
        import comtypes.client

        comtypes.client.GetModule("UIAutomationCore.dll")
        from comtypes.gen.UIAutomationClient import CUIAutomation, IUIAutomation

        return comtypes.client.CreateObject(CUIAutomation._reg_clsid_, interface=IUIAutomation)
    except Exception as problem:  # noqa: BLE001 (no comtypes, or no UI Automation: said, not raised as is)
        raise Problem("I can't reach programs' controls on this computer (UI Automation isn't available).") from problem


class Element:
    """One UI Automation element, with what `walk`, `find` and `checked` need, and the actions."""

    def __init__(self, uia, element) -> None:
        """Keeps the automation object (for its control-view walker) and the element."""
        self.uia, self.element = uia, element
        self._children = None

    def children(self) -> list["Element"]:
        """Its children in the control view (what screen readers show), read once; the walker answers a NULL
        pointer (falsy, not None) after the last one."""
        if self._children is None:
            walker = self.uia.ControlViewWalker
            found, child = [], walker.GetFirstChildElement(self.element)
            while child and len(found) < LIMIT:  # a NULL COM pointer (no more siblings) is falsy, not None
                found.append(Element(self.uia, child))
                child = walker.GetNextSiblingElement(child)
            self._children = found
        return self._children

    def _pattern(self, pattern_id: int, interface_name: str):
        """One of its control patterns (Invoke, Value...), or None."""
        from comtypes.gen import UIAutomationClient as client

        try:
            raw = self.element.GetCurrentPattern(pattern_id)
            return raw.QueryInterface(getattr(client, interface_name)) if raw else None
        except Exception:  # noqa: BLE001 (a pattern it hasn't got)
            return None

    def info(self) -> dict:
        """What it is: type, name, offscreen, password, states, actions and value."""
        e = self.element
        states, actions = [], []
        if e.CurrentIsEnabled:
            states.append("enabled")
        if e.CurrentIsKeyboardFocusable:
            states.append("focusable")
        if e.CurrentHasKeyboardFocus:
            states.append("focused")
        if self._pattern(INVOKE, "IUIAutomationInvokePattern") is not None:
            actions.append("Press")
        toggle = self._pattern(TOGGLE, "IUIAutomationTogglePattern")
        if toggle is not None:
            actions.append("Toggle")
            if toggle.CurrentToggleState == 1:
                states.append("checked")
        selection = self._pattern(SELECTION_ITEM, "IUIAutomationSelectionItemPattern")
        if selection is not None:
            actions.append("Select")
            if selection.CurrentIsSelected:
                states.append("selected")
        if self._pattern(EXPAND_COLLAPSE, "IUIAutomationExpandCollapsePattern") is not None:
            actions.append("Expand")
        value, password = None, bool(e.CurrentIsPassword)
        value_pattern = self._pattern(VALUE, "IUIAutomationValuePattern")
        if value_pattern is not None:
            if not value_pattern.CurrentIsReadOnly:
                states.append("editable")
            if not password:
                value = value_pattern.CurrentValue
        return {"type": int(e.CurrentControlType), "name": e.CurrentName or "", "offscreen": bool(e.CurrentIsOffscreen),
                "password": password, "states": states, "actions": actions, "value": value}

    def press(self) -> None:
        """Presses it: Invoke, else toggles, selects or expands it (what a click would do)."""
        for pattern_id, name, method in ((INVOKE, "IUIAutomationInvokePattern", "Invoke"),
                                         (TOGGLE, "IUIAutomationTogglePattern", "Toggle"),
                                         (SELECTION_ITEM, "IUIAutomationSelectionItemPattern", "Select"),
                                         (EXPAND_COLLAPSE, "IUIAutomationExpandCollapsePattern", "Expand")):
            pattern = self._pattern(pattern_id, name)
            if pattern is not None:
                getattr(pattern, method)()
                return
        raise Problem("That control can't be pressed.")

    def fill(self, text: str) -> str:
        """Replaces its text with `text`; what it holds after."""
        pattern = self._pattern(VALUE, "IUIAutomationValuePattern")
        if pattern is None or pattern.CurrentIsReadOnly:
            raise Problem("That isn't a field I can type into.")
        pattern.SetValue(str(text))
        return pattern.CurrentValue


def _window(title: str, uia=None) -> tuple:
    """(automation, the window's Element) for that title, or Problem."""
    uia = uia or _automation()
    found = pick_window(Element(uia, uia.GetRootElement()).children(), title)
    if found is None:
        raise Problem(f"I don't see a window called {title}.")
    return uia, found


def _app(element: "Element") -> str:
    """The program behind a window (its process's name), or ""."""
    try:
        from core.win_windows import Win32

        hwnd = int(element.element.CurrentNativeWindowHandle or 0)
        if not hwnd:
            return ""
        from pathlib import PureWindowsPath

        return PureWindowsPath(Win32()._exe(hwnd)).stem
    except Exception:  # noqa: BLE001 (the program's name is a nicety)
        return ""


def outline(title: str) -> dict:
    """A window's controls, in mia-atspi's shape."""
    _uia, window = _window(title)
    return {"ok": True, "window": window.info().get("name") or title, "app": _app(window), "controls": walk(window)}


def press(title: str, path: str, role: str, name: str) -> dict:
    """Presses one control, while it still has the role and name she read."""
    _uia, window = _window(title)
    node = find(window, path)
    checked(node, role, name)
    node.press()
    return {"ok": True}


def fill(title: str, path: str, role: str, name: str, text: str) -> dict:
    """Types text into one field (all of it replaced), while it still has the role and name she read; never a
    password field."""
    if role == "password text":
        raise Problem("I never type into a password field.")
    _uia, window = _window(title)
    node = find(window, path)
    info = checked(node, role, name)
    if info.get("password"):
        raise Problem("I never type into a password field.")
    return {"ok": True, "value": node.fill(text)}
