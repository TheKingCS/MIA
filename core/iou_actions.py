"""
core.iou_actions
==================

Money owed to him on the action contract (DEC-0301, core/iou_book.py): proposed in plain words, approved, run,
undoable (the store writes through atomic_write_text).

- `iou.add`: someone owes him an amount ("Mike owes me $50 for the saw").
- `iou.paid`: they paid some or all of it back (an IOU by its id, else the one open IOU of the person named).
- `iou.delete`: an IOU taken off (a mistake, or forgiven).
"""

from __future__ import annotations

from core.actions import ACTION_TYPES, ActionError, ActionType, _need


def _book(context):
    """The person's IOUs, or ActionError."""
    return _need(context, "ious")


def _amount(value, required: bool = True):
    """An amount from a form or a tool ("$50", "20.5"); None when optional and blank; ActionError otherwise."""
    if value in (None, ""):
        if required:
            raise ActionError("How much?")
        return None
    try:
        number = float(str(value).replace("$", "").replace(",", "").strip())
    except ValueError:
        raise ActionError("How much?") from None
    if number != number or number <= 0 or number >= 1_000_000:
        raise ActionError("How much?")
    return round(number, 2)


def _which(rows: list, what: str, amount) -> list:
    """Pure logic. Of one person's open IOUs, those `what` names (every word of it in the IOU's own "what", "the" and
    "for" aside; one kept with no "what" stays in), else, with no `what`, the one whose amount left is exactly the `amount` paid; else all of them."""
    words = {w for w in what.lower().replace("'", " ").split() if w not in ("the", "a", "an", "for", "my", "his", "her")}
    if words:  # an IOU kept with no "what" may be the one he means, so it stays in
        return [i for i in rows if not i.what or words <= set(i.what.lower().replace("'", " ").split())]
    try:
        paid = round(float(amount), 2) if amount not in (None, "") else None
    except (TypeError, ValueError):
        paid = None
    exact = [i for i in rows if paid is not None and abs(i.left - paid) < 0.005]
    return exact if len(exact) == 1 else rows


def _one(context, params):
    """The IOU the parameters name: by `iou_id`, else the one open IOU of `who`, narrowed by `what` it was for ("Mike
    paid me back for the saw") or by an amount that is exactly what one of them has left; ActionError for none, or for
    two still alike, saying how to name one."""
    book = _book(context)
    if params.get("iou_id"):
        iou = book.get(str(params["iou_id"]))
        if iou is None:
            raise ActionError("I don't have that IOU.")
        return iou
    who = " ".join(str(params.get("who") or "").split())
    if not who:
        raise ActionError("Who paid you back?")
    rows = book.owed_by(who)
    if not rows:
        raise ActionError(f"{who.title()} doesn't owe you anything I know of.")
    if len(rows) > 1 or params.get("what"):  # what it was for is checked even against one: never the wrong debt
        named = _which(rows, " ".join(str(params.get("what") or "").split()), params.get("amount"))
        if not named and params.get("what"):
            raise ActionError(f"{who.title()} doesn't owe you for {params['what']} that I know of.")
        rows = named
    if len(rows) > 1:
        from core.region import money

        first = next((i.what for i in rows if i.what), "")
        raise ActionError(f"{who.title()} owes you for {len(rows)} things: " + "; ".join(
            f"{money(i.left)}" + (f" for {i.what}" if i.what else "") for i in rows) + ". Which one? Say what it was "
            + (f"for, like \"{who} paid me back for {first}\"." if first else "for."))
    return rows[0]


def _add_describe(context, params) -> str:
    """The approval sentence for `iou.add`."""
    from core.region import money

    who = " ".join(str(params.get("who") or "").split())
    if not who:
        raise ActionError("Who owes you?")
    what = " ".join(str(params.get("what") or "").split())
    return f"Note that {who} owes you {money(_amount(params.get('amount')))}" + (f" for {what}" if what else "")


def _add_execute(context, params) -> str:
    """Does `iou.add`."""
    from core.region import money

    try:
        iou = _book(context).add(params.get("who"), _amount(params.get("amount")), str(params.get("what") or ""),
                                 str(params.get("owed_on") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    owed = sum(i.left for i in _book(context).owed_by(iou.who))
    more = f" {iou.who} owes you {money(owed)} in all now." if owed > iou.amount + 0.005 else ""
    return f"Noted: {iou.who} owes you {money(iou.amount)}" + (f" for {iou.what}" if iou.what else "") + "." + more


def _paid_describe(context, params) -> str:
    """The approval sentence for `iou.paid`."""
    from core.region import money

    iou = _one(context, params)
    paying = _amount(params.get("amount"), required=False)
    return (f"Mark {iou.who}'s {money(iou.amount)}" + (f" for {iou.what}" if iou.what else "")
            + (f" paid back {money(paying)}" if paying else " paid back in full"))


def _paid_execute(context, params) -> str:
    """Does `iou.paid`, and says what's left."""
    from core.region import money

    iou = _one(context, params)
    try:
        iou = _book(context).pay(iou.iou_id, _amount(params.get("amount"), required=False))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    if iou.left <= 0:
        return f"{iou.who} has paid it all back" + (f" ({iou.what})" if iou.what else "") + "."
    return f"Noted. {iou.who} still owes you {money(iou.left)}" + (f" for {iou.what}" if iou.what else "") + "."


def _delete_describe(context, params) -> str:
    """The approval sentence for `iou.delete`."""
    from core.region import money

    iou = _one(context, params)
    return f"Take off {iou.who}'s {money(iou.left)}" + (f" for {iou.what}" if iou.what else "")


def _delete_execute(context, params) -> str:
    """Does `iou.delete`."""
    iou = _one(context, params)
    _book(context).remove(iou.iou_id)
    return f"Taken off: {iou.who}'s IOU" + (f" for {iou.what}" if iou.what else "") + "."


def _register() -> None:
    """Adds the IOU kinds to ACTION_TYPES (iou.paid takes `what`, to name one of two debts). Runs once, when this
    module is imported."""
    for k in (
        ActionType("iou.add", "Money Owed", {"who": "who owes it", "amount": "how much", "what": "what for (optional)",
                                             "owed_on": "since when (optional)"}, _add_describe, _add_execute),
        ActionType("iou.paid", "Paid Back", {"iou_id": "the IOU", "who": "or who paid", "what": "what it was for, when "
                                             "they owe for more than one thing", "amount": "how much (blank: all)"},
                   _paid_describe, _paid_execute),
        ActionType("iou.delete", "Remove an IOU", {"iou_id": "the IOU", "who": "or whose"},
                   _delete_describe, _delete_execute),
    ):
        ACTION_TYPES[k.kind] = k


_register()
