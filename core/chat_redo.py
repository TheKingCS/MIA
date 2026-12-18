"""
core.chat_redo
==============

Edit and Regenerate in Talk, as ChatGPT's chats have them (DEC-0306's chats): the person changes the last thing he
said, or asks for her last answer again, and the exchange is replaced instead of added to.

Only the latest exchange, and only one that changed nothing: no undoable change (core/undo_log.py), no card left
waiting (core/actions.py), no email drafted, no job of several steps, never a fixed reply (the safety floor among
them) and never in a journal session (its entry is written from the messages). Asking again after a change would do
it twice; for those he says "undo that" first. `snapshot` is taken before and after a turn, `redoable` decides,
`rewind` takes the exchange back off the conversation so the turn can run again on the same or edited words.
"""

from __future__ import annotations

from typing import Optional

NOT_REDOABLE = ("That answer can't be asked again here: only her latest answer can, and only when it changed "
                "nothing. Say \"undo that\" first if it did.")


def snapshot(context, profile_id: Optional[str]) -> tuple:
    """What a turn could change, as it stands now: the newest undoable changes (this person's and the device's), the
    cards waiting for this person, and the newest email draft. Compared before and after a turn. Pure reads."""
    undo = getattr(context, "undo", None)
    changes = ()
    if undo is not None:
        changes = tuple(c.change_id for who in {profile_id, None} for c in undo.recent(who)[:3])
    actions = getattr(context, "actions", None)
    cards = frozenset(p.proposal_id for p in actions.pending(profile_id)) if actions is not None else frozenset()
    drafts = getattr(context, "email_drafts", None)
    latest = drafts.latest() if drafts is not None else None
    return changes, cards, getattr(latest, "draft_id", id(latest) if latest is not None else None)


def redoable(conversation, turn, before: tuple, after: tuple) -> bool:
    """Whether this turn's exchange may be edited or asked again: it changed nothing (the snapshots match), ran no
    job of steps, was the model's own answer (not a fixed reply, not the safety floor) with the model there, and the
    conversation isn't a journal session."""
    if before != after or getattr(turn, "steps", None):
        return False
    if getattr(turn, "route", "") == "fixed" or not getattr(turn, "llm_available", True):
        return False
    return not getattr(conversation, "journal", False)


def rewind(conversation) -> str:
    """Takes the latest exchange off the conversation: his last message and every answer after it. Returns what he
    said. Her offer or question waiting on that exchange goes with it (a passing mention's, a track offer, a plan for the
    calendar). ValueError when he hasn't said anything."""
    messages = conversation.messages
    last = max((i for i, m in enumerate(messages) if m.role == "user"), default=None)
    if last is None:
        raise ValueError("There's nothing of yours in this chat to change yet.")
    said = messages[last].content
    del messages[last:]
    conversation.pending_offer = None
    conversation.pending_track = None
    conversation.pending_plan = None
    conversation.did_handled = None
    return said
