"""
core.assistant_window_actions
===============================

The desktop's windows from Talk (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H2): "what's open?", "bring up
Firefox", "minimise the spreadsheet", "put Firefox on the left and the budget on the right", "maximise it", "close
the second one", "put them back". Six tools in the `windows` domain, each a thin call into core/desktop_windows.py,
which talks to KWin (on Windows, Windows' own window functions, core/win_windows.py) and decides which window he
means from that list.

What runs and what asks (his "act, ask on risky"): looking runs; bringing forward, minimising, maximising and
arranging run, and "put them back" restores the layout from before her last change; closing runs, except a window
whose title says it has unsaved work, which goes on an approval card (`desktop.close_window`).

Elsewhere (not MIA OS's desktop, not Windows) each tool says where it works (`desktop_windows.available`).
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.desktop_windows import WindowProblem

DOMAIN = "windows"
NOT_HERE = ("Moving windows is something I do on MIA OS's desktop and on Windows; here I can open files and programs "
            "for you.")


def _person(context):
    """Whose conversation this is (the layout kept for "put them back" is per person)."""
    from core.person_settings import person_id

    return person_id(context)


def _which(found: list, words: str) -> dict:
    """The window he means, or WindowProblem saying which are open."""
    from core.desktop_windows import describe, match

    window = match(found, words)
    if window is None:
        raise WindowProblem(f"I'm not sure which window you mean. {describe(found)}")
    return window


def _list(context, arguments: dict) -> str:
    """Tool list_open_windows: the windows open, numbered, with which is in front."""
    from core import desktop_windows as dw

    if not dw.available():
        return NOT_HERE
    try:
        return dw.describe(dw.windows())
    except WindowProblem as problem:
        return str(problem)


ARRANGE = {"focus": "Brought {} to the front.", "minimize": "Minimised {}.", "maximize": "Maximised {}.",
           "restore": "Put {} back to its normal size.", "left": "Put {} on the left half.",
           "right": "Put {} on the right half."}


def _arrange(context, arguments: dict) -> str:
    """Tool arrange_window: one window brought forward, minimised, maximised, restored, or put on a half."""
    from core import desktop_windows as dw

    if not dw.available():
        return NOT_HERE
    how = str(arguments.get("how") or "focus").strip().lower()
    how = {"front": "focus", "show": "focus", "switch": "focus", "minimise": "minimize", "hide": "minimize",
           "maximise": "maximize", "full": "maximize", "normal": "restore", "unmaximize": "restore"}.get(how, how)
    if how not in ARRANGE:
        return "I can bring a window to the front, minimise, maximise, restore it, or put it on the left or right."
    try:
        found = dw.windows()
        window = _which(found, str(arguments.get("window") or ""))
        dw.keep_layout(_person(context), found)
        dw.act(window, how)
    except WindowProblem as problem:
        return str(problem)
    said = ARRANGE[how].format(window.get("title") or window.get("app") or "it")
    return said + ("" if how == "focus" else " Say \"put them back\" to undo it.")


def _side_by_side(context, arguments: dict) -> str:
    """Tool windows_side_by_side: one window on the left half and another on the right."""
    from core import desktop_windows as dw

    if not dw.available():
        return NOT_HERE
    try:
        found = dw.windows()
        left = _which(found, str(arguments.get("left") or ""))
        right = _which([w for w in found if w["id"] != left["id"]], str(arguments.get("right") or ""))
        dw.keep_layout(_person(context), found)
        dw.act(left, "left")
        dw.act(right, "right")
    except WindowProblem as problem:
        return str(problem)
    return (f"{left.get('title') or left.get('app')} is on the left and {right.get('title') or right.get('app')} on "
            "the right. Say \"put them back\" to undo it.")


def _close(context, arguments: dict) -> str:
    """Tool close_window: closes a window; one whose title says it has unsaved work waits for his yes."""
    from core import desktop_windows as dw
    from core.actions import ActionError

    if not dw.available():
        return NOT_HERE
    try:
        window = _which(dw.windows(), str(arguments.get("window") or ""))
        title = window.get("title") or window.get("app") or "that window"
        if dw.unsaved(title):
            actions = getattr(context, "actions", None)
            if actions is None:
                return f"{title} has unsaved work, so I'd ask you first, and I can't from here."
            card = actions.propose(context, "desktop.close_window", {"id": window["id"], "title": title})
            return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."
        if not window.get("closeable", True):
            return f"{title} can't be closed from outside."
        dw.act(window, "close")
    except (WindowProblem, ActionError) as problem:
        return str(problem)
    return f"Closed {title}."


def _put_back(context, arguments: dict) -> str:
    """Tool put_windows_back: every window back where it was before her last change."""
    from core import desktop_windows as dw

    if not dw.available():
        return NOT_HERE
    try:
        moved = dw.restore(_person(context))
    except WindowProblem as problem:
        return str(problem)
    return f"Put {moved} window{'s' if moved != 1 else ''} back where {'they were' if moved != 1 else 'it was'}."


def _look(context, arguments: dict) -> str:
    """Tool look_at_screen: one screenshot, read by her local vision model (core/desktop_look.py); on MIA OS and on
    Windows, never needing the permission to move the mouse."""
    from core.desktop_look import look_at_screen

    which = str(arguments.get("which") or "screen").strip().lower()
    return look_at_screen(context, str(arguments.get("question") or ""), window=which.startswith("window"))


WHICH = "Which window: its program or words in its title (firefox, the spreadsheet, budget), or 'the second one'."


def _hands(do) -> str:
    """Runs one mouse-or-keyboard step (core/desktop_hands.py), or says where it works; a problem said plainly."""
    from core import desktop_hands as dh

    if not dh.available():
        return dh.NOT_HERE
    try:
        return do(dh)
    except dh.HandsProblem as problem:
        return str(problem)


def _click(context, arguments: dict) -> str:
    """Tool click_on_screen: finds what he named on the screen (her vision model) and clicks it; a card first when it
    might send, save, delete or buy."""
    how = str(arguments.get("how") or "click").lower()
    return _hands(lambda dh: dh.click(context, str(arguments.get("target") or ""), double=how.startswith("double"),
                                      right=how.startswith("right")))


def _type(context, arguments: dict) -> str:
    """Tool type_on_screen: types into whatever has the keyboard; never a password field."""
    return _hands(lambda dh: dh.type_text(context, str(arguments.get("text") or "")))


def _keys(context, arguments: dict) -> str:
    """Tool press_keys: a key combination; a card first for one that might send, save, delete or close."""
    return _hands(lambda dh: dh.press_keys(context, str(arguments.get("keys") or "")))


def register_window_actions(registry: AssistantActionRegistry) -> None:
    """Registers list_open_windows, arrange_window, windows_side_by_side, close_window, look_at_screen,
    put_windows_back and the mouse and keyboard (click_on_screen, type_on_screen, press_keys), and the words that
    bring them."""
    registry.register_domain_keywords(DOMAIN, ("window", "windows", "minimise", "minimize", "maximise", "maximize",
                                               "my screen", "the screen", "error message", "pop-up", "popup",
                                               "side by side", "left half", "right half", "on the left",
                                               "on the right", "what's open", "bring up", "switch to",
                                               "click on", "double-click", "right-click", "type in", "press ctrl",
                                               "press enter", "press tab", "keyboard shortcut"))
    registry.register(AssistantAction(
        name="list_open_windows", domain=DOMAIN,
        description="List the windows open on the desktop, numbered, and which is in front.",
        parameters={"type": "object", "properties": {}},
        handler=_list,
        trigger_phrases=("what's open", "what windows", "which windows", "open windows", "what do i have open"),
    ))
    registry.register(AssistantAction(
        name="arrange_window", domain=DOMAIN,
        description="Bring a window to the front, minimise, maximise, restore it, or put it on the left or right half.",
        parameters={"type": "object", "properties": {
            "window": {"type": "string", "description": WHICH},
            "how": {"type": "string", "enum": ["focus", "minimize", "maximize", "restore", "left", "right"]},
        }, "required": ["window", "how"]},
        handler=_arrange,
        trigger_phrases=("bring up", "switch to", "minimise", "minimize", "maximise", "maximize", "on the left",
                         "on the right", "make it bigger", "go to the window"),
    ))
    registry.register(AssistantAction(
        name="windows_side_by_side", domain=DOMAIN,
        description="Put two windows side by side: one on the left half of the screen, the other on the right.",
        parameters={"type": "object", "properties": {
            "left": {"type": "string", "description": WHICH},
            "right": {"type": "string", "description": WHICH},
        }, "required": ["left", "right"]},
        handler=_side_by_side,
        trigger_phrases=("side by side", "next to each other", "on the left and", "split the screen"),
    ))
    registry.register(AssistantAction(
        name="close_window", domain=DOMAIN,
        description="Close a window on the desktop. One with unsaved work asks the user first.",
        parameters={"type": "object", "properties": {"window": {"type": "string", "description": WHICH}},
                    "required": ["window"]},
        handler=_close,
        trigger_phrases=("close the window", "close firefox", "close that window", "close it", "close the"),
    ))
    registry.register(AssistantAction(
        name="look_at_screen", domain=DOMAIN,
        description="Look at the user's screen (or the window in front) and say what's on it, reading its words: "
                    "an error, a message, a form. Only looks.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "What he wants to know about what's showing."},
            "which": {"type": "string", "enum": ["screen", "window"],
                      "description": "The whole screen, or just the window in front."},
        }},
        handler=_look,
        trigger_phrases=("on my screen", "on the screen", "what's on my screen", "look at my screen", "read the error",
                         "read me the error", "what does this error", "what does the screen say", "see my screen"),
    ))
    registry.register(AssistantAction(
        name="put_windows_back", domain=DOMAIN,
        description="Put the windows back where they were before MIA last moved them.",
        parameters={"type": "object", "properties": {}},
        handler=_put_back,
        trigger_phrases=("put them back", "put the windows back", "put it back where", "undo the windows"),
    ))
    registry.register(AssistantAction(
        name="click_on_screen", domain=DOMAIN,
        description="Click something on the screen he names by its words or look (for a program whose buttons "
                    "read_window can't see): she finds it with her eyes and clicks. Prefer press_in_window when the "
                    "window's controls can be read. Anything that might send, save, delete or buy asks first.",
        parameters={"type": "object", "properties": {
            "target": {"type": "string", "description": "What to click, as it shows: \"the Play button\", "
                                                        "\"Settings\", \"the red X\"."},
            "how": {"type": "string", "enum": ["click", "double-click", "right-click"]},
        }, "required": ["target"]},
        handler=_click,
        trigger_phrases=("click on", "click the", "double-click", "right-click", "tap on the screen"),
    ))
    registry.register(AssistantAction(
        name="type_on_screen", domain=DOMAIN,
        description="Type text into whatever has the keyboard now (the field or window in front). Never a password.",
        parameters={"type": "object", "properties": {"text": {"type": "string", "description": "What to type."}},
                    "required": ["text"]},
        handler=_type,
        trigger_phrases=("type in", "type this", "type out", "write in the box", "enter the text"),
    ))
    registry.register(AssistantAction(
        name="press_keys", domain=DOMAIN,
        description="Press a key or key combination in the window in front: \"ctrl+s\", \"enter\", \"tab\", "
                    "\"alt+tab\". Ones that might send, save, delete or close ask first.",
        parameters={"type": "object", "properties": {"keys": {"type": "string", "description": "Like ctrl+s."}},
                    "required": ["keys"]},
        handler=_keys,
        trigger_phrases=("press ctrl", "press enter", "press tab", "press escape", "hit enter", "keyboard shortcut",
                         "press the key"),
    ))
