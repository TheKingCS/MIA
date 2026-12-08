"""
tests.test_chat_project_tools
===============================

Chats and their projects by voice (core/assistant_chat_project_actions.py): "this chat" is the turn's own
conversation; it's put in a project by name (made when there's none, refused when several match), taken out with
"none", renamed; a project is made, listed with its chats counted, and given instructions; a chat that isn't kept
can't be filed; and "undo that" puts a move back, as every change through the registry.
"""

from __future__ import annotations

import pytest

from core.app_context import AppContext
from core.assistant_actions import AssistantActionRegistry
from core.assistant_chat_project_actions import register_chat_project_actions
from core.config_manager import ConfigManager
from core.conversation_manager import THIS_CHAT, Conversation, ConversationManager
from core.event_bus import EventBus


@pytest.fixture
def ctx(tmp_path):
    """Her conversation store in a temporary folder, the tools registered, and one kept chat as this turn's."""
    context = AppContext(config=ConfigManager(), events=EventBus())
    context.conversations = ConversationManager(context, data_dir=tmp_path)
    context.assistant_actions = AssistantActionRegistry()
    register_chat_project_actions(context.assistant_actions)
    chat = context.conversations.create_conversation()
    context.conversations.add_message(chat.conversation_id, "user", "Plan the garden beds.")
    token = THIS_CHAT.set(chat)
    context.chat = chat
    yield context
    THIS_CHAT.reset(token)


def run(ctx, tool, **arguments):
    """Runs one tool through the registry, as a turn does."""
    return ctx.assistant_actions.execute(ctx, tool, arguments)


def test_this_chat_goes_into_a_project_by_name_made_when_there_is_none(ctx):
    """A new name makes the project; a part of an existing name finds it; "none" takes it out."""
    assert run(ctx, "move_chat_to_project", project="Garden") == "Made the chat project “Garden” and put this chat in it."
    garden = ctx.conversations.find_project("Garden")
    assert ctx.chat.project_id == garden.project_id
    run(ctx, "move_chat_to_project", project="none")
    assert ctx.chat.project_id is None
    assert run(ctx, "move_chat_to_project", project="gard") == "Put this chat in “Garden”."
    assert len(ctx.conversations.projects()) == 1


def test_a_name_several_projects_share_is_asked_about_not_guessed(ctx):
    """Two projects with "garden" in them: say the whole name."""
    ctx.conversations.create_project("Garden 2026")
    ctx.conversations.create_project("Garden 2027")
    assert "say its whole name" in run(ctx, "move_chat_to_project", project="Garden")
    assert ctx.chat.project_id is None and len(ctx.conversations.projects()) == 2


def test_a_project_is_made_listed_and_given_instructions(ctx):
    """Made with this chat in it; listed with its count and instructions; instructions set from inside it."""
    said = run(ctx, "make_chat_project", name="Homestead", put_this_chat_in=True)
    assert said.startswith("Made the chat project “Homestead” and put this chat in it")
    assert run(ctx, "list_chat_projects") == "1 chat project: Homestead (1 chat)."
    assert "I'll follow: Short answers, in feet." in run(ctx, "set_chat_project_instructions",
                                                          instructions="Short answers, in feet.")
    assert run(ctx, "list_chat_projects") == "1 chat project: Homestead (1 chat, with instructions)."
    assert "already a project" in run(ctx, "make_chat_project", name="homestead")


def test_this_chat_is_renamed_and_a_chat_not_kept_is_never_filed(ctx):
    """Rename changes this chat's title; a conversation not in the store can't be moved or renamed."""
    assert run(ctx, "rename_chat", title="Garden beds 2027") == "Renamed this chat “Garden beds 2027”."
    assert ctx.chat.title == "Garden beds 2027"
    THIS_CHAT.set(Conversation(conversation_id="phone-x"))
    assert "isn't kept" in run(ctx, "move_chat_to_project", project="Garden")
    assert "isn't kept" in run(ctx, "rename_chat", title="x")


def test_undo_puts_a_move_back(ctx, tmp_path, monkeypatch):
    """The move is recorded like any change of hers, and undoing it takes the chat out of the project again."""
    from core import change_history
    from core.undo_log import UndoLog, undo_last

    monkeypatch.setattr(change_history, "DATA_DIR", tmp_path / "history")  # the lasting history, kept aside
    ctx.undo = UndoLog()
    project = ctx.conversations.create_project("Garden")
    run(ctx, "move_chat_to_project", project="Garden")
    assert ctx.conversations.get_conversation(ctx.chat.conversation_id).project_id == project.project_id
    change = undo_last(ctx, None)
    assert change is not None
    assert ctx.conversations.get_conversation(ctx.chat.conversation_id).project_id is None
