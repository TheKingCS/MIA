"""
core.engagement_actions
=========================

The action kinds for what customers are saying (core/engagement.py), on the action contract in core/actions.py:
proposed in plain words, approved, run, undoable (the household's engagement.json is written through
atomic_write_text).

- `engagement.handled` (item_id, how): a message marked answered, or as needing no reply ("not_needed").
- `engagement.draft_reply` (item_id): a DRAFT reply, never sent or posted: an email draft he sends himself, or for a
  comment or a review the words for him to paste under it.
- `engagement.mute_source` (source, author): a source (facebook, instagram, etsy, email), or one author on it, left
  out of the lists and messages.

Registered when this module is imported (core/actions.py imports each action module).
"""

from __future__ import annotations

from core.actions import ACTION_TYPES, ActionError, ActionType


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        """`do` with the params, its ValueError said as an ActionError."""
        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _item(context, params) -> dict:
    """The message the params name; ValueError when it isn't there."""
    from core.engagement import store_for

    item = store_for(context).get(str(params.get("item_id") or ""))
    if item is None:
        raise ValueError("That message isn't in the list anymore.")
    return item


def _describe_handled(context, params) -> str:
    """The approval sentence for engagement.handled."""
    from core.engagement import NOT_NEEDED, _who

    item = _item(context, params)
    how = "as needing no reply" if str(params.get("how") or "") in (NOT_NEEDED, "not needed", "skip") else \
        "as answered"
    return f"Mark {_who(item)} {how}"


def _describe_draft(context, params) -> str:
    """The approval sentence for engagement.draft_reply: what kind of draft, and that nothing is sent."""
    from core.engagement import EMAIL, _who

    item = _item(context, params)
    if item["source"] == EMAIL:
        if not item.get("address"):
            raise ValueError("That email has no address to answer.")
        return f"Draft a reply to {_who(item)}. You press Send"
    return f"Write a reply to {_who(item)} for you to paste yourself. MIA doesn't post it"


def _describe_mute(context, params) -> str:
    """The approval sentence for engagement.mute_source."""
    from core.engagement import SOURCE_NAMES, SOURCES

    source = str(params.get("source") or "")
    if source not in SOURCES:
        raise ValueError("MIA reads Facebook, Instagram, Etsy reviews and email.")
    author = str(params.get("author") or "").strip()
    return f"Stop showing {author + ' on ' if author else ''}{SOURCE_NAMES[source]} in what customers are saying"


def _register() -> None:
    """Adds the engagement action kinds to ACTION_TYPES. Runs once, when this module is imported."""
    from core import engagement

    for kind in (
        ActionType("engagement.handled", "Done", {"item_id": "the message",
                                                  "how": "answered (blank) or not_needed"},
                   _wrap(_describe_handled),
                   _wrap(lambda c, p: engagement.handled(c, str(p.get("item_id") or ""),
                                                         str(p.get("how") or engagement.ANSWERED)))),
        ActionType("engagement.draft_reply", "Draft A Reply", {"item_id": "the message"}, _wrap(_describe_draft),
                   _wrap(lambda c, p: engagement.draft_reply(c, str(p.get("item_id") or "")))),
        ActionType("engagement.mute_source", "Mute", {"source": "facebook, instagram, etsy or email",
                                                      "author": "one person there (blank: all of it)"},
                   _wrap(_describe_mute),
                   _wrap(lambda c, p: engagement.mute_source(c, str(p.get("source") or ""),
                                                             str(p.get("author") or "")))),
    ):
        ACTION_TYPES[kind.kind] = kind


_register()
