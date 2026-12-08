"""
core.assistant_chat_project_actions
=====================================

Chats and their projects by voice (Zac, 2026-12-08: "model the chats ... after ChatGPT but also include ... folders
like projects"; DEC-0125: every feature by voice and on a screen). The chat page does the same with buttons
(web/assistant.html, the actions in core/web_conversations.py); these are its tools:

- **list_chat_projects**: his chat projects, how many chats each holds, and whether it has instructions;
- **make_chat_project** (name, instructions): a new project, this chat put in it when he says so;
- **move_chat_to_project** (project): this chat into a project (made when there's none of that name, as he asked
  for it by name), or out of any ("none");
- **set_chat_project_instructions** (project, instructions): what the model is told in every chat of that project;
- **rename_chat** (title): this chat's name in the list;
- **list_chat_project_files** (project, file): a project's files, or one file's text read out;
- **add_file_to_chat_project** (path, project): a file on his computer read into a project (core/project_files.py:
  only its text is kept; the path goes through core/computer_files.locate, so hidden, secret and MIA's own files are
  refused there);
- **remove_file_from_chat_project** (file, project): a file taken out of a project.

"This chat" is the conversation the turn answers (core/conversation_manager.this_chat). Each change goes through
the store's own methods, so "undo that" puts it back (core/assistant_actions.execute records it). Kept apart from
her Projects app (builds and jobs): its words are "chat project" and "this chat", never "my projects".
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction

DOMAIN = "system"


def _store(context):
    """The person's conversation store, or None."""
    return getattr(context, "conversations", None)


def _here(context):
    """This turn's conversation, if it's in the person's store (a chat not kept can't be filed)."""
    from core.conversation_manager import this_chat

    chat, store = this_chat(), _store(context)
    if chat is None or store is None or store.get_conversation(chat.conversation_id) is not chat:
        return None
    return chat


def _list(context, arguments: dict) -> str:
    """Tool list_chat_projects: each project with how many chats it holds and whether it has instructions."""
    store = _store(context)
    if store is None:
        return "Chats aren't kept on this MIA."
    projects = store.projects()
    if not projects:
        return "No chat projects yet. Say \"make a chat project called ...\" or use New Project on the chat page."
    counts: dict = {}
    for c in store.all_conversations():
        if c.project_id:
            counts[c.project_id] = counts.get(c.project_id, 0) + 1
    said = "; ".join(f"{p.name} ({counts.get(p.project_id, 0)} chat{'s' if counts.get(p.project_id, 0) != 1 else ''}"
                     + (", with instructions" if p.instructions else "") + ")" for p in projects)
    return f"{len(projects)} chat project{'s' if len(projects) != 1 else ''}: {said}."


def _make(context, arguments: dict) -> str:
    """Tool make_chat_project: a new project, with instructions when given; this chat put in it when asked."""
    store = _store(context)
    if store is None:
        return "Chats aren't kept on this MIA."
    try:
        project = store.create_project(arguments.get("name"), arguments.get("instructions") or "")
    except ValueError as problem:
        return str(problem)
    said = f"Made the chat project “{project.name}”"
    chat = _here(context) if arguments.get("put_this_chat_in") else None
    if chat is not None:
        store.move_conversation(chat.conversation_id, project.project_id)
        said += " and put this chat in it"
    return said + ". New chats in it start from its page on the chat screen."


def _move(context, arguments: dict) -> str:
    """Tool move_chat_to_project: this chat into the project named (made when there's none of that name), or out of
    any project for "none"."""
    store, chat = _store(context), _here(context)
    if chat is None:
        return "This chat isn't kept (a private or off-the-record one), so it can't go in a project."
    wanted = " ".join(str(arguments.get("project") or "").split())
    if wanted.lower() in ("", "none", "no project", "nothing"):
        if not chat.project_id:
            return "This chat isn't in a project."
        store.move_conversation(chat.conversation_id, None)
        return "Took this chat out of its project."
    project = store.find_project(wanted)
    made = project is None
    if made:
        if any(wanted.lower() in p.name.lower() for p in store.projects()):
            return f"More than one chat project matches “{wanted}”: say its whole name."
        try:
            project = store.create_project(wanted)
        except ValueError as problem:
            return str(problem)
    store.move_conversation(chat.conversation_id, project.project_id)
    return (f"Made the chat project “{project.name}” and put this chat in it." if made
            else f"Put this chat in “{project.name}”.")


def _instructions(context, arguments: dict) -> str:
    """Tool set_chat_project_instructions: the project's instructions, said to the model in each of its chats."""
    store = _store(context)
    if store is None:
        return "Chats aren't kept on this MIA."
    named = str(arguments.get("project") or "").strip()
    chat = _here(context)
    project = store.find_project(named) if named else (store.get_project(chat.project_id)
                                                       if chat is not None and chat.project_id else None)
    if project is None:
        return "Which chat project? Name it, or say it in a chat that's in one."
    store.update_project(project.project_id, instructions=str(arguments.get("instructions") or ""))
    if not project.instructions:
        return f"Cleared the instructions for “{project.name}”."
    return f"Saved. In every chat in “{project.name}” I'll follow: {project.instructions}"


def _rename(context, arguments: dict) -> str:
    """Tool rename_chat: this chat's name in the list."""
    store, chat = _store(context), _here(context)
    title = " ".join(str(arguments.get("title") or "").split())[:80]
    if chat is None:
        return "This chat isn't kept (a private or off-the-record one), so it has no name to change."
    if not title:
        return "What should I call this chat?"
    store.set_title(chat.conversation_id, title)
    return f"Renamed this chat “{title}”."


def _project_for(context, named: str):
    """The project named, else this chat's; (store, project) with project None when neither says one."""
    store = _store(context)
    if store is None:
        return None, None
    named = str(named or "").strip()
    chat = _here(context)
    project = store.find_project(named) if named else (store.get_project(chat.project_id)
                                                       if chat is not None and chat.project_id else None)
    return store, project


def _file_in(store, project, named: str):
    """The project's file called `named` (any case, else the only one whose name contains it), or None."""
    files = store.project_files(project.project_id)
    wanted = str(named or "").strip().lower()
    exact = [f for f in files if f.name.lower() == wanted]
    near = exact or [f for f in files if wanted and wanted in f.name.lower()]
    return near[0] if len(near) == 1 else None


def _list_files(context, arguments: dict) -> str:
    """Tool list_chat_project_files: a project's files, or one file's text (marked as his file, never orders)."""
    from core.project_files import file_text

    store, project = _project_for(context, arguments.get("project"))
    if store is None:
        return "Chats aren't kept on this MIA."
    if project is None:
        return "Which chat project? Name it, or ask in a chat that's in one."
    files = store.project_files(project.project_id)
    if not files:
        return f"“{project.name}” has no files yet. Add them on its page in the chat list, or say \"add <file> to " \
               f"{project.name}\"."
    named = str(arguments.get("file") or "").strip()
    if named:
        item = _file_in(store, project, named)
        if item is None:
            return f"No single file in “{project.name}” matches “{named}”: " + ", ".join(f.name for f in files) + "."
        return file_text(item)
    return f"{len(files)} file{'s' if len(files) != 1 else ''} in “{project.name}”: " + ", ".join(
        f.name for f in files) + "."


def _add_file(context, arguments: dict) -> str:
    """Tool add_file_to_chat_project: a file on his computer read into a project (its text kept)."""
    from core import computer_files as cf
    from core.assistant_computer_files_actions import _person
    from core.project_files import read_path

    store, project = _project_for(context, arguments.get("project"))
    if store is None:
        return "Chats aren't kept on this MIA."
    if project is None:
        return "Which chat project should it go in? Name it, or ask in a chat that's in one."
    try:
        path = cf.locate(str(arguments.get("path") or ""), _person(context))
        if not path.is_file():
            return f"{path.name} is a folder: name a file in it."
        item = store.add_project_file(project.project_id, path.name, read_path(path), path.stat().st_size)
    except (cf.FileProblem, ValueError, OSError) as problem:
        return str(problem)
    return f"Read {item.name} into “{project.name}”. I'll use what's in it in that project's chats."


def _remove_file(context, arguments: dict) -> str:
    """Tool remove_file_from_chat_project: a file taken out of a project (undoable)."""
    store, project = _project_for(context, arguments.get("project"))
    if store is None:
        return "Chats aren't kept on this MIA."
    if project is None:
        return "Which chat project is it in?"
    item = _file_in(store, project, arguments.get("file"))
    if item is None:
        return f"No single file in “{project.name}” matches that; its files: " + (
            ", ".join(f.name for f in store.project_files(project.project_id)) or "none") + "."
    store.remove_project_file(item.file_id)
    return f"Took {item.name} out of “{project.name}”."


def register_chat_project_actions(registry) -> None:
    """Registers list_chat_projects, make_chat_project, move_chat_to_project, set_chat_project_instructions,
    rename_chat, and the project files' list_chat_project_files, add_file_to_chat_project and
    remove_file_from_chat_project."""
    registry.register(AssistantAction(
        name="list_chat_projects", domain=DOMAIN,
        description="The person's chat projects (folders their chats with MIA are kept in), with how many chats each "
                    "holds. Not their build or work projects.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_list,
        trigger_phrases=("chat projects", "my chat folders", "chat folders", "which chat project", "what chat projects",
                         "list my chat projects"),
        subjects=("chat", "chats", "folder", "folders"),
    ))
    registry.register(AssistantAction(
        name="make_chat_project", domain=DOMAIN,
        description="Make a chat project: a folder for chats with MIA, with optional instructions she follows in "
                    "every chat in it. Not a build or work project.",
        parameters={"type": "object", "properties": {
            "name": {"type": "string", "description": "The project's name."},
            "instructions": {"type": "string", "description": "Optional: what MIA should do in its chats."},
            "put_this_chat_in": {"type": "boolean", "description": "True when they asked for this chat to go in it."}},
            "required": ["name"]},
        handler=_make,
        trigger_phrases=("make a chat project", "new chat project", "create a chat project", "start a chat project",
                         "make a chat folder", "new chat folder", "create a chat folder"),
        subjects=("chat", "chats", "folder"),
    ))
    registry.register(AssistantAction(
        name="move_chat_to_project", domain=DOMAIN,
        description="Put this chat into one of the person's chat projects by name (made if there's none by that name), "
                    "or take it out of its project with project \"none\".",
        parameters={"type": "object", "properties": {
            "project": {"type": "string", "description": "The chat project's name, or \"none\"."}},
            "required": ["project"]},
        handler=_move,
        trigger_phrases=("put this chat in", "move this chat to", "move this chat into", "add this chat to",
                         "put this conversation in", "move this conversation to", "file this chat under",
                         "file this chat in", "take this chat out of", "remove this chat from the project"),
        subjects=("chat", "conversation"),
    ))
    registry.register(AssistantAction(
        name="set_chat_project_instructions", domain=DOMAIN,
        description="Set what MIA is told in every chat of a chat project (its instructions); empty clears them.",
        parameters={"type": "object", "properties": {
            "project": {"type": "string", "description": "The chat project's name; empty for this chat's project."},
            "instructions": {"type": "string", "description": "The instructions, in the person's words."}},
            "required": ["instructions"]},
        handler=_instructions,
        trigger_phrases=("instructions for this project", "project instructions", "in this project always",
                         "for chats in this project", "instructions for the chat project"),
        subjects=("project", "instructions"),
    ))
    registry.register(AssistantAction(
        name="rename_chat", domain=DOMAIN,
        description="Rename this chat (its name in the chat list).",
        parameters={"type": "object", "properties": {
            "title": {"type": "string", "description": "The new name."}},
            "required": ["title"]},
        handler=_rename,
        trigger_phrases=("rename this chat", "call this chat", "name this chat", "rename this conversation",
                         "call this conversation", "title this chat"),
        subjects=("chat", "conversation"),
    ))
    registry.register(AssistantAction(
        name="list_chat_project_files", domain=DOMAIN,
        description="The files in one of the person's chat projects, or one file's text when a file is named.",
        parameters={"type": "object", "properties": {
            "project": {"type": "string", "description": "The chat project's name; empty for this chat's project."},
            "file": {"type": "string", "description": "Optional: a file's name, to read what's in it."}},
            "required": []},
        handler=_list_files,
        trigger_phrases=("files in this project", "files in the project", "project files", "what files are in",
                         "which files are in", "read the file in this project"),
        subjects=("file", "files", "project"),
    ))
    registry.register(AssistantAction(
        name="add_file_to_chat_project", domain=DOMAIN,
        description="Read a file from the person's computer (a PDF, text, Markdown, CSV, web page or email) into one "
                    "of their chat projects, so MIA uses what's in it in that project's chats.",
        parameters={"type": "object", "properties": {
            "path": {"type": "string", "description": "The file, in the person's words (its name or where it is)."},
            "project": {"type": "string", "description": "The chat project's name; empty for this chat's project."}},
            "required": ["path"]},
        handler=_add_file,
        trigger_phrases=("add this file to the project", "add the file to the project", "put the file in the project",
                         "add it to the project files", "to this project's files", "into the chat project",
                         "add to the chat project"),
        subjects=("file", "project"),
    ))
    registry.register(AssistantAction(
        name="remove_file_from_chat_project", domain=DOMAIN,
        description="Take a file out of one of the person's chat projects (MIA stops using it there).",
        parameters={"type": "object", "properties": {
            "file": {"type": "string", "description": "The file's name."},
            "project": {"type": "string", "description": "The chat project's name; empty for this chat's project."}},
            "required": ["file"]},
        handler=_remove_file,
        trigger_phrases=("remove the file from the project", "take the file out of the project",
                         "remove it from the project files", "delete the file from the project"),
        subjects=("file", "project"),
    ))
