"""Past conversations on the web: listed newest first with what's in them, one read, one picked back up, one
deleted through its action.
Chats in date groups and searched; renamed; projects made, edited and deleted, chats moved in and out, and a project's instructions in its chats' system message.
"""

import pytest

import core.web_conversations as wc
from core.actions import ACTION_TYPES, ActionError
from core.app_context import AppContext
from core.config_manager import ConfigManager
from core.conversation_manager import ConversationManager
from core.event_bus import EventBus


@pytest.fixture
def ctx(tmp_path):
    """A context with a conversation store in a temporary folder: one empty, two with messages."""
    context = AppContext(config=ConfigManager(), events=EventBus())
    context.conversations = ConversationManager(context, data_dir=tmp_path)
    context.conversations.create_conversation()  # empty: never listed
    for title, said in (("Truck", "What does the truck need?"), ("Seeds", "When do I start tomatoes?")):
        c = context.conversations.create_conversation()
        context.conversations.set_title(c.conversation_id, title)
        context.conversations.add_message(c.conversation_id, "user", said)
        context.conversations.add_message(c.conversation_id, "assistant", "Here's what I found.")
    return context


def test_the_list_skips_empty_ones_and_shows_the_first_question(ctx):
    page = wc.history(ctx, current_id="")
    assert page["total"] == 2 and {c["title"] for c in page["conversations"]} == {"Truck", "Seeds"}
    seeds = next(c for c in page["conversations"] if c["title"] == "Seeds")
    assert seeds["count"] == 2 and seeds["first"] == "When do I start tomatoes?"
    second = wc.one(ctx, seeds["id"])["messages"][1]
    assert (second["role"], second["content"]) == ("assistant", "Here's what I found.") and second["at"] > "2026"
    assert wc.one(ctx, "nope") is None


def test_picking_one_up_leaves_its_place_in_the_list_and_delete_runs_through_its_action(ctx):
    truck = next(c for c in ctx.conversations.all_conversations() if c.title == "Truck")
    truck.updated_at = "2020-01-01T00:00:00"
    assert wc.pick_up(ctx, truck.conversation_id) is truck
    assert truck.updated_at == "2020-01-01T00:00:00"  # opened, not moved up: only something said does that
    with pytest.raises(ValueError):
        wc.pick_up(ctx, "nope")
    ACTION_TYPES["conversation.delete"].describe(ctx, {"conversation_id": truck.conversation_id})
    ACTION_TYPES["conversation.delete"].execute(ctx, {"conversation_id": truck.conversation_id})
    assert wc.history(ctx)["total"] == 1
    with pytest.raises(ActionError):
        ACTION_TYPES["conversation.delete"].describe(ctx, {"conversation_id": truck.conversation_id})


def test_a_message_said_in_private_is_never_listed_or_shown_even_while_it_is_still_in_memory(ctx):
    from core.conversation_manager import ConversationMessage

    seeds = next(c for c in ctx.conversations.all_conversations() if c.title == "Seeds")
    seeds.messages.insert(0, ConversationMessage(role="user", content="Just between us.", privacy="private"))
    row = next(c for c in wc.history(ctx)["conversations"] if c["title"] == "Seeds")
    assert row["count"] == 2 and row["first"] == "When do I start tomatoes?"
    assert all(m["content"] != "Just between us." for m in wc.one(ctx, seeds.conversation_id)["messages"])


def test_chats_sit_under_chatgpt_s_date_headings():
    """Today, Yesterday, the previous 7 and 30 days, then the month; a time that doesn't read is Earlier."""
    from datetime import date

    today = date(2026, 12, 8)
    assert wc.when_group("2026-12-08T09:00:00", today) == "Today"
    assert wc.when_group("2026-12-07T23:59:00", today) == "Yesterday"
    assert wc.when_group("2026-12-02T10:00:00", today) == "Previous 7 Days"
    assert wc.when_group("2026-11-10T10:00:00", today) == "Previous 30 Days"
    assert wc.when_group("2026-10-01T10:00:00", today) == "October 2026"
    assert wc.when_group("", today) == "Earlier"


def test_search_finds_chats_by_every_word_in_the_title_or_what_was_said(ctx):
    """Each word must be there, any case; nothing matches nothing; an empty search lists them all."""
    assert [c["title"] for c in wc.history(ctx, query="tomatoes")["conversations"]] == ["Seeds"]
    assert [c["title"] for c in wc.history(ctx, query="TRUCK need")["conversations"]] == ["Truck"]
    assert wc.history(ctx, query="tomatoes truck")["conversations"] == []
    assert wc.history(ctx, query="  ")["total"] == 2


def test_a_chat_is_renamed_through_its_action_and_an_empty_name_is_refused(ctx):
    """conversation.rename changes the title; no name is an ActionError."""
    truck = next(c for c in ctx.conversations.all_conversations() if c.title == "Truck")
    rename = ACTION_TYPES["conversation.rename"]
    assert "“Truck” to “Oil change”" in rename.describe(ctx, {"conversation_id": truck.conversation_id,
                                                              "title": " Oil   change "})
    rename.execute(ctx, {"conversation_id": truck.conversation_id, "title": "Oil change"})
    assert truck.title == "Oil change"
    with pytest.raises(ActionError):
        rename.describe(ctx, {"conversation_id": truck.conversation_id, "title": "  "})


def test_projects_hold_chats_list_with_counts_filter_the_list_and_keep_their_chats_when_deleted(ctx):
    """A project is made with a chat in it, counted, listed alone, renamed with instructions; moving out and
    deleting the project keep every chat."""
    truck = next(c for c in ctx.conversations.all_conversations() if c.title == "Truck")
    seeds = next(c for c in ctx.conversations.all_conversations() if c.title == "Seeds")
    ACTION_TYPES["chat_project.create"].execute(ctx, {"name": "Homestead", "instructions": "Short answers.",
                                                 "conversation_id": truck.conversation_id})
    [project] = ctx.conversations.projects()
    page = wc.history(ctx)
    assert page["projects"] == [{"id": project.project_id, "name": "Homestead", "instructions": "Short answers.",
                                 "count": 1, "files": []}]
    row = next(c for c in page["conversations"] if c["title"] == "Truck")
    assert (row["project_id"], row["project"]) == (project.project_id, "Homestead")
    assert [c["title"] for c in wc.history(ctx, project_id=project.project_id)["conversations"]] == ["Truck"]
    assert wc.one(ctx, truck.conversation_id)["project"] == "Homestead"
    with pytest.raises(ActionError):  # a name already used
        ACTION_TYPES["chat_project.create"].describe(ctx, {"name": "homestead"}) and \
            ACTION_TYPES["chat_project.create"].execute(ctx, {"name": "homestead"})
    move = ACTION_TYPES["conversation.move"]
    assert "into the project “Homestead”" in move.describe(ctx, {"conversation_id": seeds.conversation_id,
                                                                "project_id": project.project_id})
    move.execute(ctx, {"conversation_id": seeds.conversation_id, "project_id": project.project_id})
    assert wc.history(ctx)["projects"][0]["count"] == 2
    move.execute(ctx, {"conversation_id": seeds.conversation_id, "project_id": "none"})
    assert seeds.project_id is None
    ACTION_TYPES["chat_project.update"].execute(ctx, {"project_id": project.project_id, "name": "Farm",
                                                 "instructions": "Metric units."})
    assert (project.name, project.instructions) == ("Farm", "Metric units.")
    said = ACTION_TYPES["chat_project.delete"].execute(ctx, {"project_id": project.project_id})
    assert "back in your list" in said and ctx.conversations.projects() == [] and truck.project_id is None
    assert wc.history(ctx)["total"] == 2


def test_projects_are_kept_on_disk_and_read_back_with_each_chat_s_project(ctx, tmp_path):
    """A new store on the same folder finds the project and which chat is in it."""
    from core.conversation_manager import ConversationManager

    truck = next(c for c in ctx.conversations.all_conversations() if c.title == "Truck")
    project = ctx.conversations.create_project("Garage", "Torque specs in ft-lb.")
    ctx.conversations.move_conversation(truck.conversation_id, project.project_id)
    again = ConversationManager(ctx, data_dir=tmp_path)
    assert again.get_project(project.project_id).instructions == "Torque specs in ft-lb."
    assert again.get_conversation(truck.conversation_id).project_id == project.project_id
    assert again.find_project("gar").project_id == project.project_id and again.find_project("x") is None


def test_a_new_chat_in_a_project_starts_inside_it(ctx):
    """start_new_active_conversation puts the new chat in the project, and ignores one that's gone."""
    project = ctx.conversations.create_project("Garden")
    assert ctx.conversations.start_new_active_conversation(project.project_id).project_id == project.project_id
    assert ctx.conversations.start_new_active_conversation("gone").project_id is None


def test_the_model_gets_the_project_s_instructions_in_its_chats_only(ctx):
    """In a project chat the system note names the project and carries its instructions; elsewhere nothing."""
    from core.assistant_chat import project_note

    truck = next(c for c in ctx.conversations.all_conversations() if c.title == "Truck")
    assert project_note(ctx, truck) == ""
    project = ctx.conversations.create_project("Garage", "Answer in ft-lb.")
    ctx.conversations.move_conversation(truck.conversation_id, project.project_id)
    note = project_note(ctx, truck)
    assert "project “Garage”" in note and "Answer in ft-lb." in note
    ctx.conversations.update_project(project.project_id, instructions="")
    assert project_note(ctx, truck).strip() == "This chat is in their project “Garage”."
