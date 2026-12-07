"""
core.assistant_access_actions
===============================

Inside a program from Talk (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H3): "what's in this window?", "type Zac's
order into the customer name", "press Save", "click the second tab". Three tools in the `controls` domain, each a
thin call into core/desktop_access.py, which reads windows through AT-SPI and sorts every step by her browser's rules.

- read_window (observe): the window's controls, numbered, framed as outside text (information, never instructions);
- fill_in_window: types into one field; a password, card or ID field is refused, and the text that was there is
  said, so "put it back" is one more fill;
- press_in_window: presses one control; anything that might commit (Send, Save, Delete, Buy, Apply, Install, an OK
  confirming one of those) goes on an approval card (`desktop.press`), the rest runs.

Which window: the one he names (core/desktop_windows.match), else the one she last read, else the front window that
isn't hers. Off MIA OS's desktop each tool says so.
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.desktop_access import AccessProblem
from core.desktop_windows import WindowProblem

DOMAIN = "controls"
NOT_HERE = "Using the buttons and fields inside programs is something I do on MIA OS's desktop."


def _person(context):
    """Whose conversation this is (the last list she read is per person)."""
    from core.person_settings import person_id

    return person_id(context)


def _window_title(context, words: str) -> str:
    """The window he means: named, else the one she last read, else the front one that isn't hers."""
    from core import desktop_access as da
    from core import desktop_windows as dw

    words = str(words or "").strip()
    if not words and da.last(_person(context)):
        return da.last(_person(context))["window"]
    found = dw.windows()
    if words:
        window = dw.match(found, words)
        if window is None:
            raise WindowProblem(f"I'm not sure which window you mean. {dw.describe(found)}")
        return window["title"]
    mine = ("mia",)
    others = [w for w in found if not w.get("minimized") and not any(m == str(w.get("app", "")).lower() or
                                                                      str(w.get("title", "")).strip().lower() == m
                                                                      for m in mine)]
    front = next((w for w in others if w.get("active")), others[0] if others else None)
    if front is None:
        raise WindowProblem("There's no window open for me to read.")
    return front["title"]


def _read(context, arguments: dict) -> str:
    """Tool read_window: the window's controls, numbered as he'd point at them."""
    from core import desktop_access as da
    from core.browser_safety import outside

    if not da.available():
        return NOT_HERE
    try:
        title = _window_title(context, str(arguments.get("window") or ""))
        found = da.outline(title)
    except (WindowProblem, AccessProblem) as problem:
        return str(problem)
    controls = da.interesting(found.get("controls") or [])
    if not controls:
        return (f"{found.get('window') or title} doesn't share its buttons and fields with me (some programs don't). "
                "I can still move and close its window.")
    da.remember(_person(context), found.get("window") or title, controls)
    return outside(da.describe(found.get("window") or title, controls), f"The window {found.get('window') or title}")


def _control(context, arguments: dict):
    """The window and the control he means, read fresh."""
    from core import desktop_access as da

    title = _window_title(context, str(arguments.get("window") or ""))
    controls = da.interesting(da.outline(title).get("controls") or [])
    da.remember(_person(context), title, controls)
    row = da.pick(controls, str(arguments.get("control") or ""))
    if row is None:
        raise AccessProblem(f"I don't see \"{arguments.get('control')}\" in {title}. Say \"what's in this window?\" to "
                            "hear what's there.")
    return title, row


def _press(context, arguments: dict) -> str:
    """Tool press_in_window: presses one control; one that might commit waits for his yes."""
    from core import desktop_access as da
    from core.actions import ActionError
    from core.browser_safety import ACT, NEVER

    if not da.available():
        return NOT_HERE
    try:
        title, row = _control(context, arguments)
        sorted_as = da.verdict(row, "click", title)
        if sorted_as.level == NEVER:
            return f"I won't press that: {sorted_as.why}."
        if sorted_as.level != ACT:
            actions = getattr(context, "actions", None)
            if actions is None:
                return f"\"{row.get('name')}\" needs your yes ({sorted_as.why}), and I can't ask from here."
            card = actions.propose(context, "desktop.press", {"window": title, "path": row["path"],
                                                             "role": row["role"], "name": row.get("name") or ""})
            return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."
        da.press(title, row)
    except (WindowProblem, AccessProblem, ActionError) as problem:
        return str(problem)
    return f"Pressed \"{row.get('name') or row.get('role')}\" in {title}."


def _fill(context, arguments: dict) -> str:
    """Tool fill_in_window: types into one field (never a password, card or ID field), saying what was there."""
    from core import desktop_access as da
    from core.browser_safety import NEVER

    if not da.available():
        return NOT_HERE
    try:
        title, row = _control(context, arguments)
        sorted_as = da.verdict(row, "type", title)
        if sorted_as.level == NEVER:
            return f"I won't type there: {sorted_as.why}."
        before = row.get("value")
        answer = da.fill(title, row, str(arguments.get("text") or ""))
    except (WindowProblem, AccessProblem) as problem:
        return str(problem)
    said = f"Typed into \"{row.get('name') or 'the field'}\" in {title}"
    if before:
        said += f"; it said \"{str(before)[:80]}\" before (say \"put back\" and I'll type that again)"
    return said + "." + ("" if answer.get("value") in (None, str(arguments.get("text") or "")) else
                         " The program changed what I typed; say \"what's in this window?\" to see it.")


WHICH_WINDOW = "Which window (its program or words in its title), or empty for the one in front."
WHICH_CONTROL = "The control: its number from the last list, or its name (Save, Customer name, the second tab)."


def register_access_actions(registry: AssistantActionRegistry) -> None:
    """Registers read_window, press_in_window and fill_in_window, and the words that bring them."""
    registry.register_domain_keywords(DOMAIN, ("button", "field", "type into", "click", "press", "tab", "checkbox",
                                               "in this window", "in the window", "menu", "drop-down", "dropdown"))
    registry.register(AssistantAction(
        name="read_window", domain=DOMAIN,
        description="Read what's in a program's window: its buttons, fields, tabs, menus and labels, numbered.",
        parameters={"type": "object", "properties": {"window": {"type": "string", "description": WHICH_WINDOW}}},
        handler=_read,
        trigger_phrases=("what's in this window", "what's on the screen", "read the window", "what can i click",
                         "what does the window say", "what buttons"),
    ))
    registry.register(AssistantAction(
        name="press_in_window", domain=DOMAIN,
        description="Press a button, tab, checkbox or menu item in a program's window. Sending, saving, deleting, "
                    "buying or installing asks the user first.",
        parameters={"type": "object", "properties": {
            "control": {"type": "string", "description": WHICH_CONTROL},
            "window": {"type": "string", "description": WHICH_WINDOW},
        }, "required": ["control"]},
        handler=_press,
        trigger_phrases=("press the", "click the", "click on", "hit the", "press save", "click save", "tick the",
                         "check the box", "open the tab", "choose the"),
    ))
    registry.register(AssistantAction(
        name="fill_in_window", domain=DOMAIN,
        description="Type text into a field in a program's window (never a password or card field).",
        parameters={"type": "object", "properties": {
            "control": {"type": "string", "description": WHICH_CONTROL},
            "text": {"type": "string", "description": "What to type (it replaces what's in the field)."},
            "window": {"type": "string", "description": WHICH_WINDOW},
        }, "required": ["control", "text"]},
        handler=_fill,
        trigger_phrases=("type into", "type in the", "fill in", "put in the field", "enter into", "write in the"),
    ))
