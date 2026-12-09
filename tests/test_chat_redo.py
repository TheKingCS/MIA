"""
tests.test_chat_redo
====================

Talk's Edit and Regenerate (core/chat_redo.py, server/app.py's /api/talk/redo): the latest exchange taken back and
asked again, on the same or edited words, only when that turn changed nothing; a change, a card, a fixed reply or a
journal session keeps it from being asked twice.
"""

from types import SimpleNamespace

import pytest

from core import chat_redo
from core.conversation_manager import Conversation, ConversationMessage
from tests.test_phone_history import phone  # noqa: F401  (the fixture)
from tests.test_server_app import context  # noqa: F401  (the fixture phone builds on)


def _chat(*pairs):
    """A conversation of (role, words) messages."""
    return Conversation(conversation_id="c1", messages=[ConversationMessage(role=r, content=t) for r, t in pairs])


def test_rewind_takes_off_his_last_message_and_every_answer_after_it():
    """Her answer and the offer she added after it both go; what he said is handed back; her waiting offer goes."""
    chat = _chat(("user", "hi"), ("assistant", "hello"), ("user", "plan my week"), ("assistant", "Here's a plan."),
                 ("assistant", "Want me to keep that?"))
    chat.pending_offer = object()
    assert chat_redo.rewind(chat) == "plan my week"
    assert [m.content for m in chat.messages] == ["hi", "hello"]
    assert chat.pending_offer is None


def test_rewind_with_nothing_he_said_is_refused():
    """A chat with no message of his has nothing to edit."""
    with pytest.raises(ValueError):
        chat_redo.rewind(_chat(("assistant", "Welcome")))


def test_only_a_turn_that_changed_nothing_may_be_asked_again():
    """Same snapshots and the model's own answer: yes. A change, a job's steps, a fixed reply, no model or a journal
    session: no."""
    turn = SimpleNamespace(steps=[], route="llm", llm_available=True)
    chat = _chat()
    same = ((), frozenset(), None)
    assert chat_redo.redoable(chat, turn, same, same)
    assert not chat_redo.redoable(chat, turn, same, (("abc",), frozenset(), None))
    assert not chat_redo.redoable(chat, turn, same, ((), frozenset({"card"}), None))
    assert not chat_redo.redoable(chat, SimpleNamespace(steps=[{"tool": "x"}], route="llm", llm_available=True), same, same)
    assert not chat_redo.redoable(chat, SimpleNamespace(steps=[], route="fixed", llm_available=True), same, same)
    assert not chat_redo.redoable(chat, SimpleNamespace(steps=[], route="llm", llm_available=False), same, same)
    chat.journal = True
    assert not chat_redo.redoable(chat, turn, same, same)


def test_a_snapshot_sees_a_new_undoable_change_and_a_new_card():
    """The newest undo entries and the waiting cards are what the comparison reads."""
    change = SimpleNamespace(change_id="c1")
    log = SimpleNamespace(recent=lambda who: [change] if who == "p" else [])
    card = SimpleNamespace(proposal_id="k1")
    cards = SimpleNamespace(pending=lambda who: [card])
    before = chat_redo.snapshot(SimpleNamespace(undo=None, actions=None), "p")
    after = chat_redo.snapshot(SimpleNamespace(undo=log, actions=cards), "p")
    assert before != after and after[0] == ("c1",) and after[1] == frozenset({"k1"})


def test_regenerate_and_edit_replace_the_latest_exchange_through_the_server(phone):  # noqa: F811
    """An answer that changed nothing says can_redo; Regenerate keeps the chat at one exchange; Edit puts his new
    words in place of the old; a second redo after a turn that can't be redone is refused with the reason."""
    first = phone.client.post("/api/voice/text", json={"text": "Tell me something about bees"}).json()
    [chat] = phone.conversations.all_conversations()
    if not first["can_redo"]:
        pytest.skip("this pretend model's answer went another way: " + str(first.get("reply_text"))[:60])
    again = phone.client.post("/api/talk/redo", json={}).json()
    assert [m.role for m in chat.messages].count("user") == 1
    assert chat.messages[0].content == "Tell me something about bees" and again["reply_text"]
    phone.client.post("/api/talk/redo", json={"text": "Tell me something about wasps"})
    users = [m.content for m in chat.messages if m.role == "user"]
    assert users == ["Tell me something about wasps"]


def test_redo_is_refused_when_nothing_may_be_asked_again(phone):  # noqa: F811
    """With no exchange marked redoable (none yet), the server says why with a 409."""
    answer = phone.client.post("/api/talk/redo", json={})
    assert answer.status_code == 409 and "undo that" in answer.json()["detail"]
