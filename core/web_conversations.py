"""
core.web_conversations
========================

Past conversations on the web (the chat page, web/assistant.html; parity with the Qt Assistant's History): the
person's conversations with MIA, newest first, each with its title, when it was last added to and how many messages;
one opened to read; picking one back up so Talk continues it; and taking one out (the action `conversation.delete`,
undoable because the store writes through atomic_write_text).

As ChatGPT's list (Zac, 2026-12-08): each chat under its date heading (`when_group`: Today, Yesterday, Previous 7
Days...), found by search (`matches`), renamed (`conversation.rename`) and kept in **projects**, folders of chats
with instructions for the model in each (`conversation.move`, `chat_project.create`, `chat_project.update`,
`chat_project.delete`, which keeps its chats; core/conversation_manager.py). Every one undoable. A project's files
(their text, core/project_files.py) are listed with it and taken out with `chat_project.remove_file`; they're put
in through POST /api/talk/projects/{id}/files (server/app.py), since a file's bytes don't travel in an action.

Only what was kept is shown: off-the-record and private messages are never written (core/conversation_manager.py),
so they never appear here. Everything comes from the person's own conversations store (their view).
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType

SHOWN = 200  # past conversations listed; older ones are still kept (and found by search)


def _manager(context):
    """The person's conversation store, or None."""
    return getattr(context, "conversations", None)


def when_group(stamp: str, today=None) -> str:
    """Pure logic. The heading a chat sits under in the list, by when it was last added to, as ChatGPT groups them:
    Today, Yesterday, Previous 7 Days, Previous 30 Days, then the month ("October 2026"); "Earlier" when the time
    doesn't read."""
    from datetime import date

    today = today or date.today()
    try:
        day = datetime.fromisoformat(str(stamp or "")[:19]).date()
    except ValueError:
        return "Earlier"
    days = (today - day).days
    if days <= 0:
        return "Today"
    if days == 1:
        return "Yesterday"
    if days <= 7:
        return "Previous 7 Days"
    if days <= 30:
        return "Previous 30 Days"
    return day.strftime("%B %Y")


def matches(conversation, shown: list, query: str) -> bool:
    """Pure logic. Whether a chat matches a search: every word of it in the title or what was said (any case)."""
    words = str(query or "").lower().split()
    if not words:
        return True
    text = (str(getattr(conversation, "title", "")) + " " + " ".join(str(m.content) for m in shown)).lower()
    return all(w in text for w in words)


def _project_of(conversation) -> str:
    """The project a conversation is in ("" for none, or for a stand-in without one)."""
    return getattr(conversation, "project_id", None) or ""


def history(context, current_id: str = "", query: str = "", project_id: str = "") -> dict:
    """The person's past conversations with something kept in them, newest first: id, title, when, the date heading
    it sits under (`when_group`), how many kept messages, its project, and which one Talk is in now; only those
    matching `query` (`matches`) and, with `project_id`, only that project's. Beside them, every project with how
    many chats it holds and its files (Projects, 2026-12-08).
    A conversation without a project (or a stand-in without the field) is in none (`_project_of`).
    """
    from core.project_files import row
    from core.conversation_export import kept  # here, not above: core.actions imports that module and this one

    manager = _manager(context)
    if manager is None:
        return {"available": False, "conversations": [], "projects": []}
    rows = [(c, kept(c)) for c in manager.all_conversations()]
    rows = [(c, shown) for c, shown in rows if shown]
    projects = manager.projects() if hasattr(manager, "projects") else []
    names = {p.project_id: p.name for p in projects}
    counts: dict = {}
    for c, _shown in rows:
        if _project_of(c) in names:
            counts[_project_of(c)] = counts.get(_project_of(c), 0) + 1
    if project_id:
        rows = [(c, shown) for c, shown in rows if _project_of(c) == project_id]
    rows = [(c, shown) for c, shown in rows if matches(c, shown, query)]
    return {"available": True, "total": len(rows), "query": str(query or ""), "project_id": str(project_id or ""),
            "projects": [{"id": p.project_id, "name": p.name, "instructions": p.instructions,
                          "count": counts.get(p.project_id, 0),
                          "files": [row(f) for f in (manager.project_files(p.project_id) if hasattr(manager, "project_files")
                                                     else [])]} for p in projects],
            "conversations": [{
                "id": c.conversation_id, "title": c.title, "when": (c.updated_at or c.created_at or "")[:16],
                "group": when_group(c.updated_at or c.created_at or ""), "count": len(shown),
                "current": c.conversation_id == current_id,
                "project_id": _project_of(c) if _project_of(c) in names else "",
                "project": names.get(_project_of(c) or "", ""),
                "first": next((m.content[:90] for m in shown if m.role == "user"), "")} for c, shown in rows[:SHOWN]]}


def one(context, conversation_id: str) -> Optional[dict]:
    """One conversation to read: its title and its kept messages (the person's and MIA's, each with when it was
    said), or None.
    With the project it's in (`project_id`, `project`: its name), if any.
    Its project is read the same way (`_project_of`).
    """
    from core.conversation_export import kept

    manager = _manager(context)
    c = manager.get_conversation(conversation_id) if manager is not None else None
    if c is None:
        return None
    project = manager.get_project(_project_of(c)) if _project_of(c) and hasattr(manager, "get_project") else None
    return {"id": c.conversation_id, "title": c.title, "when": (c.updated_at or "")[:16],
            "project_id": project.project_id if project else "", "project": project.name if project else "",
            "messages": [{"role": m.role, "content": m.content, "at": m.timestamp} for m in kept(c)]}


def pick_up(context, conversation_id: str):
    """A past conversation for Talk to continue, unchanged: opening one doesn't move it up the list (only something
    said in it does, as ChatGPT's list orders them); ValueError when it isn't the person's. The server keeps it as
    the chat opened on purpose, so it's continued however long it's been quiet (server/app.py)."""
    manager = _manager(context)
    c = manager.get_conversation(conversation_id) if manager is not None else None
    if c is None:
        raise ValueError("That conversation isn't here.")
    return c


def _need(context, params):
    """The conversation the params name; ActionError when it isn't there."""
    manager = _manager(context)
    found = manager.get_conversation(str(params.get("conversation_id") or "")) if manager is not None else None
    if found is None:
        raise ActionError("That conversation isn't here.")
    return found


def _describe_delete(context, params) -> str:
    """The approval sentence for `conversation.delete`."""
    c = _need(context, params)
    return f"Delete the conversation “{c.title}” ({len(c.messages)} messages)"


def _delete(context, params) -> str:
    """Does `conversation.delete`; Undo brings it back."""
    c = _need(context, params)
    _manager(context).delete_conversation(c.conversation_id)
    return f"Deleted “{c.title}”. Undo brings it back."


def _title(params) -> str:
    """The new title the params give, tidied; ActionError when empty."""
    title = " ".join(str(params.get("title") or "").split())[:80]
    if not title:
        raise ActionError("Give the chat a name.")
    return title


def _describe_rename(context, params) -> str:
    """The approval sentence for `conversation.rename`."""
    return f"Rename “{_need(context, params).title}” to “{_title(params)}”"


def _rename(context, params) -> str:
    """Does `conversation.rename`; Undo brings the old name back."""
    c = _need(context, params)
    title = _title(params)
    _manager(context).set_title(c.conversation_id, title)
    return f"Renamed it “{title}”."


def _project_named(context, params, key: str = "project_id"):
    """The project the params name (None for "" or "none": out of any project); ActionError when it isn't there."""
    wanted = str(params.get(key) or "")
    if wanted in ("", "none"):
        return None
    project = _manager(context).get_project(wanted)
    if project is None:
        raise ActionError("That project isn't here.")
    return project


def _describe_move(context, params) -> str:
    """The approval sentence for `conversation.move`."""
    c, project = _need(context, params), _project_named(context, params)
    return f"Move “{c.title}” " + (f"into the project “{project.name}”" if project else "out of its project")


def _move(context, params) -> str:
    """Does `conversation.move` (into a project, or out of any); Undo puts it back."""
    c, project = _need(context, params), _project_named(context, params)
    _manager(context).move_conversation(c.conversation_id, project.project_id if project else None)
    return f"Moved “{c.title}” " + (f"into “{project.name}”." if project else "out of its project.")


def _describe_project_create(context, params) -> str:
    """The approval sentence for `chat_project.create`."""
    from core.conversation_manager import project_name

    try:
        return f"Make a project called “{project_name(params.get('name'))}”"
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _project_create(context, params) -> str:
    """Does `chat_project.create` (with its instructions when given; a chat named is moved into it)."""
    manager = _manager(context)
    if manager is None:
        raise ActionError("Chats aren't kept here.")
    try:
        project = manager.create_project(params.get("name"), params.get("instructions") or "")
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    if params.get("conversation_id"):
        manager.move_conversation(_need(context, params).conversation_id, project.project_id)
    return f"Made the project “{project.name}”."


def _describe_project_update(context, params) -> str:
    """The approval sentence for `chat_project.update`."""
    project = _project_named(context, params)
    if project is None:
        raise ActionError("Which project?")
    changes = []
    if params.get("name"):
        changes.append(f"rename it “{' '.join(str(params['name']).split())[:60]}”")
    if "instructions" in params:
        changes.append("change its instructions" if str(params.get("instructions") or "").strip() else
                       "clear its instructions")
    return f"Project “{project.name}”: " + (" and ".join(changes) or "no change")


def _project_update(context, params) -> str:
    """Does `chat_project.update`: its name, its instructions, or both; Undo puts them back."""
    project = _project_named(context, params)
    if project is None:
        raise ActionError("Which project?")
    try:
        updated = _manager(context).update_project(project.project_id, name=params.get("name") or None,
                                                   instructions=params.get("instructions") if "instructions" in params
                                                   else None)
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    return f"Updated the project “{updated.name}”."


def _describe_project_delete(context, params) -> str:
    """The approval sentence for `chat_project.delete`: its chats are kept."""
    project = _project_named(context, params)
    if project is None:
        raise ActionError("Which project?")
    return f"Delete the project “{project.name}” (its chats are kept, back in your chat list)"


def _project_delete(context, params) -> str:
    """Does `chat_project.delete`; its chats go back to the main list; Undo brings it back."""
    project = _project_named(context, params)
    if project is None:
        raise ActionError("Which project?")
    moved = _manager(context).delete_project(project.project_id)
    return f"Deleted the project “{project.name}”" + (f"; its {moved} chats are back in your list." if moved > 1 else
                                                      "; its chat is back in your list." if moved else ".")


def _file_named(context, params):
    """The project file `params` names (file_id), or ActionError."""
    manager = _manager(context)
    item = manager.get_project_file(str((params or {}).get("file_id") or "")) if manager is not None else None
    if item is None:
        raise ActionError("Which file? It isn't in a project.")
    return item


def _describe_remove_file(context, params) -> str:
    """The approval sentence for `chat_project.remove_file`."""
    item = _file_named(context, params)
    project = _manager(context).get_project(item.project_id)
    return f"Take “{item.name}” out of " + (f"the project “{project.name}”" if project else "its project")


def _remove_file(context, params) -> str:
    """Does `chat_project.remove_file`: the file's text is no longer kept or given to her; Undo puts it back."""
    item = _manager(context).remove_project_file(_file_named(context, params).file_id)
    return f"Took “{item.name}” out of the project."


CONVERSATION_ACTIONS = {a.kind: a for a in (
    ActionType("conversation.delete", "Delete", {"conversation_id": "the conversation"}, _describe_delete, _delete,
               child_ok=True),
    ActionType("conversation.rename", "Rename", {"conversation_id": "the conversation", "title": "its new name"},
               _describe_rename, _rename, child_ok=True),
    ActionType("conversation.move", "Move", {"conversation_id": "the conversation",
                                             "project_id": "the project, or \"none\" for out of any"},
               _describe_move, _move, child_ok=True),
    ActionType("chat_project.create", "Make Project", {"name": "the project's name", "instructions": "optional",
                                                  "conversation_id": "optional: a chat to put in it"},
               _describe_project_create, _project_create),
    ActionType("chat_project.update", "Save Project", {"project_id": "the project", "name": "optional new name",
                                                  "instructions": "optional new instructions"},
               _describe_project_update, _project_update),
    ActionType("chat_project.delete", "Delete Project", {"project_id": "the project"}, _describe_project_delete,
               _project_delete),
    ActionType("chat_project.remove_file", "Remove File", {"file_id": "the file"}, _describe_remove_file,
               _remove_file),
)}
ACTION_TYPES.update(CONVERSATION_ACTIONS)
