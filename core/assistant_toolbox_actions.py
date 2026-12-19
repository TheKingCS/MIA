"""
core.assistant_toolbox_actions
================================

The Toolbox by voice, for what the web Toolbox added (DEC-0125: full use
both ways). "How many board feet in ten 2x6s, 8 feet long", "how much
concrete for a 10 by 12 pad, 4 inches thick", "turn off my wake up alarm".
Each tool uses the same core math (core/toolbox_calcs.py) or the same action
kind (core/toolbox_actions.py) as the screen, so the answers match.
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction


def _num(arguments: dict, name: str, default=None):
    """A number from the tool call, the default when it's missing; None when it isn't a number."""
    raw = arguments.get(name, default)
    try:
        return None if raw is None or raw == "" else float(raw)
    except (TypeError, ValueError):
        return None


def _board_feet(context, arguments: dict) -> str:
    """Tool calculate_board_feet: board feet for some boards of a size, from its arguments or his words ("a 2x6x8",
    "5 2x4x10s": core/shop_sums.board_feet_said); several sizes in his words ("a 2x6x8 and 3 2x4x10s") each and their
    total (`boards_said`), each said plainly (core/toolbox_calcs._bf)."""
    from core.shop_sums import board_feet_said, boards_said
    from core.toolbox_calcs import _bf, board_feet

    t, w, length = _num(arguments, "thickness_in"), _num(arguments, "width_in"), _num(arguments, "length_ft")
    several = boards_said(str(arguments.get("question") or "")) if None in (t, w, length) else []
    if len(several) > 1:  # every board said, never only the first (the review)
        each = [(b, b[0] * b[1] * b[2] / 12 * b[3]) for b in several]
        listed = "; ".join(f"{b[3]:g} {b[0]:g}x{b[1]:g}x{b[2]:g}: {_bf(bf)} board feet" for b, bf in each)
        return f"{listed}. {_bf(sum(bf for _b, bf in each))} board feet in all."
    said = board_feet_said(str(arguments.get("question") or "")) if None in (t, w, length) else None
    if said:
        t, w, length = said[:3]
        arguments = {**arguments, "count": arguments.get("count") or said[3]}
    if None in (t, w, length):
        return "I need the board's thickness and width in inches and its length in feet, like 2 by 6, 8 feet."
    try:
        return board_feet(t, w, length, _num(arguments, "count", 1) or 1)["text"].capitalize() + "."
    except ValueError as problem:
        return str(problem)


def _concrete(context, arguments: dict) -> str:
    """Tool calculate_concrete: concrete for a slab or pad, in yards and bags."""
    from core.toolbox_calcs import concrete_volume

    length, width, thick = _num(arguments, "length_ft"), _num(arguments, "width_ft"), _num(arguments, "thickness_in", 4)
    if None in (length, width, thick):
        return "I need the length and width in feet, and how thick in inches."
    try:
        r = concrete_volume(length, width, thick)
    except ValueError as problem:
        return str(problem)
    return f"{r['text'][0].upper()}{r['text'][1:]}. {r['note']}"


def _switch_alarm(context, arguments: dict) -> str:
    """Tool switch_alarm: turns the alarm with that label on or off (the same action as the Toolbox's switch); a word
    that isn't on or off asks."""
    from core.actions import ACTION_TYPES, ActionError

    store = getattr(context, "alarms", None)
    if store is None:
        return "Alarms aren't on this MIA."
    label = str(arguments.get("label") or "").strip().lower()
    found = next((a for a in store.all_alarms() if a.label.lower() == label), None) or next(
        (a for a in store.all_alarms() if label and label in a.label.lower()), None)
    if found is None:
        return f"I don't have an alarm called '{arguments.get('label', '')}'."
    said = str(arguments.get("on") if arguments.get("on") is not None else "").strip().lower()
    if said not in ("yes", "true", "1", "on", "no", "false", "0", "off"):
        return f"On or off, for '{found.label}'?"  # never off on a word it can't read (the Fable audit)
    on = said in ("yes", "true", "1", "on")
    params = {"alarm_id": found.alarm_id, "on": "yes" if on else "no"}
    try:
        ACTION_TYPES["alarm.switch"].describe(context, params)
        return ACTION_TYPES["alarm.switch"].execute(context, params)
    except ActionError as problem:
        return str(problem)


def _set_alarm_time(context, arguments: dict) -> str:
    """Tool set_alarm_time: moves the alarm with that label (exact, else the one whose label holds the words) to a new
    clock time, through the Toolbox's `alarm.retime` action (sweep 228); two that match are asked about."""
    from core.actions import ACTION_TYPES, ActionError

    store = getattr(context, "alarms", None)
    if store is None:
        return "Alarms aren't on this MIA."
    label = str(arguments.get("label") or "").strip().lower()
    alarms = store.all_alarms()
    found = [a for a in alarms if a.label.lower() == label] or [a for a in alarms if label and label in a.label.lower()]
    if not found and not label and len(alarms) == 1:
        found = alarms
    if not found:
        return f"I don't have an alarm called '{arguments.get('label', '')}'."
    if len(found) > 1:
        return "Which one? " + "; ".join(f"{a.label} at {a.time}" for a in found) + "."
    params = {"alarm_id": found[0].alarm_id, "time": str(arguments.get("time") or "")}
    try:
        ACTION_TYPES["alarm.retime"].describe(context, params)
        return ACTION_TYPES["alarm.retime"].execute(context, params)
    except ActionError as problem:
        return str(problem)


def register_toolbox_actions(registry) -> None:
    """Registers the Toolbox's voice tools: calculate_board_feet, calculate_concrete, switch_alarm and
    set_alarm_time."""
    n = {"type": "number"}
    registry.register(AssistantAction(
        name="calculate_board_feet", domain="toolbox",
        description="Board feet of lumber: nominal thickness and width in inches, length in feet, and how many.",
        parameters={"type": "object", "properties": {
            "thickness_in": {**n, "description": "Nominal thickness in inches (2 for a 2x6)."},
            "width_in": {**n, "description": "Nominal width in inches (6 for a 2x6)."},
            "length_ft": {**n, "description": "Length in feet."},
            "count": {**n, "description": "How many boards; 1 if not said."}},
            "required": ["thickness_in", "width_in", "length_ft"]},
        handler=_board_feet,
        trigger_phrases=("board feet", "board foot", "bd ft"),
        subjects=("lumber",),
    ))
    registry.register(AssistantAction(
        name="calculate_concrete", domain="toolbox",
        description="Concrete for a slab or pad: cubic yards with 10% extra, and bags of premix.",
        parameters={"type": "object", "properties": {
            "length_ft": {**n, "description": "Length in feet."}, "width_ft": {**n, "description": "Width in feet."},
            "thickness_in": {**n, "description": "Thickness in inches; 4 if not said."}},
            "required": ["length_ft", "width_ft"]},
        handler=_concrete,
        trigger_phrases=("yards of concrete", "cubic yards", "bags of concrete", "concrete volume"),
        subjects=("concrete",),
    ))
    registry.register(AssistantAction(
        name="switch_alarm", domain="alarms",
        description="Turn an alarm on or off without deleting it.",
        parameters={"type": "object", "properties": {
            "label": {"type": "string", "description": "The alarm's name as they said it."},
            "on": {"type": "string", "description": "'yes' to turn it on, 'no' to turn it off."}},
            "required": ["label", "on"]},
        handler=_switch_alarm,
        trigger_phrases=("turn off my alarm", "turn on my alarm", "turn off the alarm", "turn on the alarm",
                         "disable the alarm", "enable the alarm", "switch off the alarm"),
        subjects=("alarm",),
    ))
    registry.register(AssistantAction(
        name="set_alarm_time", domain="alarms",
        description="Change the time an alarm rings, keeping its name and days.",
        parameters={"type": "object", "properties": {
            "label": {"type": "string", "description": "The alarm's name as they said it."},
            "time": {"type": "string", "description": "The new time, like 6:30 or 5:45 am."}},
            "required": ["label", "time"]},
        handler=_set_alarm_time,
        trigger_phrases=("change my alarm to", "move my alarm to", "change the alarm to", "set my alarm to"),
        subjects=("alarm",),
    ))
