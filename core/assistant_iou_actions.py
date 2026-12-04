"""
core.assistant_iou_actions
============================

Money owed to him by voice (DEC-0301): `add_iou` ("Mike owes me $50 for the saw"), `iou_paid` ("Mike paid me back
$20"), each through its action (core/iou_actions.py: the same check, sentence and "undo that" as the screen), and
`list_ious` ("who owes me money?", "how much does Mike owe me?") read in code (core/iou_book.say). On the Budget app.
"""

from __future__ import annotations


def _run(context, kind: str, params: dict) -> str:
    """Runs an action kind as the screen would (its describe checks it first); a refusal is said back."""
    from core.actions import run_as_tool

    return run_as_tool(context, kind, {k: v for k, v in params.items() if v not in (None, "")})


def _add(context, arguments: dict) -> str:
    """Tool add_iou."""
    return _run(context, "iou.add", {k: arguments.get(k) for k in ("who", "amount", "what")})


def _paid(context, arguments: dict) -> str:
    """Tool iou_paid: who paid, how much (blank: all) and what it was for, when they owe for more than one thing."""
    return _run(context, "iou.paid", {k: arguments.get(k) for k in ("who", "what", "amount")})


def _list(context, arguments: dict) -> str:
    """Tool list_ious: everyone's open IOUs, or one person's."""
    from core import iou_book

    book = getattr(context, "ious", None)
    if book is None:
        return "IOUs aren't on this MIA."
    return iou_book.say(book, str(arguments.get("who") or ""))


def register_iou_actions(registry) -> None:
    """Registers add_iou and iou_paid (each its action; iou_paid takes what it was for, to tell two debts apart) and
    list_ious (read only)."""
    from core.assistant_actions import AssistantAction

    s = {"type": "string"}
    registry.register(AssistantAction(
        name="add_iou", domain="budget",
        description="Note that someone owes him money: who, how much, what for. Not a customer's order.",
        parameters={"type": "object", "properties": {
            "who": {**s, "description": "who owes it"}, "amount": {"type": "number", "description": "how much"},
            "what": {**s, "description": "what it's for, only if he said"}}, "required": ["who", "amount"]},
        handler=_add, trigger_phrases=("i lent", "lent him", "lent her", "borrowed from me", "fronted him"),
    ))
    registry.register(AssistantAction(
        name="iou_paid", domain="budget",
        description="Someone paid back money they owed him, some or all of it.",
        parameters={"type": "object", "properties": {
            "who": {**s, "description": "who paid"}, "amount": {"type": "number", "description": "how much, if not all"},
            "what": {**s, "description": "what that money was for, when they owe for more than one thing"}},
            "required": ["who"]},
        handler=_paid, trigger_phrases=("paid me back", "paid back"),
    ))
    registry.register(AssistantAction(
        name="list_ious", domain="budget",
        description="Who owes him money (personal IOUs, not customer orders), or what one person owes.",
        parameters={"type": "object", "properties": {"who": {**s, "description": "one person, only if he named one"}},
                    "required": []},
        handler=_list, trigger_phrases=("my ious", "personal loans", "lent out"),
    ))
