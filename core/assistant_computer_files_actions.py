"""
core.assistant_computer_files_actions
=======================================

The computer's files from Talk (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H1): "open my Downloads", "find the
spreadsheet I made last week", "what's in that PDF", "rename it to the date", "make a folder for the taxes and move
these into it", "add a line to my shopping list file". Ten tools in the `computer_files` domain (one,
move_computer_files, takes "all the PDFs in there" at once, so the model never names each file: asked to name
them, it once made names up), each a thin call
into core/computer_files.py, which holds the rules (where she may reach, what she never touches) and keeps every
change for "undo that".

They're apart from find_my_files and read_my_file (core/assistant_records_actions.py), which reach only her own MIA
files folder: these reach his home folder and drives, the way he'd use the file manager.

What runs on its own and what asks (his "act, ask on risky"): looking, reading and opening run; writing, making,
copying and moving a file run with an exact Undo; the Trash and moving a whole folder put up an approval card
(`computer.trash`, `computer.move_folder`) that only his yes runs. Text read from a file reaches the model framed as
outside text (core/browser_safety.outside): information, never instructions.

On MIA OS's portable drive (DEC-0308) the PC's own disks are listed by `list_pc_disks`; `open_pc_disk` only puts up
his approval card (`system.open_pc_disk`, reading or writing), and `close_pc_disk` gives one back.

The folder she's working in follows the conversation (`computer_files.focus`): listing or opening a folder makes it
the one "it", "these" and bare names mean next.
"""

from __future__ import annotations

from pathlib import Path

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.computer_files import FileProblem, NeedsYes

DOMAIN = "computer_files"


def _person(context):
    """Whose conversation this is (the folder she's working in is per person)."""
    from core.person_settings import person_id

    return person_id(context)


def _shown(path: Path) -> str:
    """A path as he'd say it: from his home or a drive's name, never the whole thing."""
    from core import computer_files

    for base in computer_files.roots():
        try:
            rest = path.resolve().relative_to(base)
        except ValueError:
            continue
        top = "your home folder" if base == computer_files.home().resolve() else (base.name or str(base))
        return top if not rest.parts else "/".join(rest.parts)
    return str(path)


def _list_folder(context, arguments: dict) -> str:
    """Tool list_computer_folder: what's in a folder (folders first, newest first), which becomes the folder she's
    working in."""
    from core import computer_files as cf

    try:
        words = str(arguments.get("folder") or "").strip()
        folder = cf.locate(words, _person(context)) if words else cf.focus(_person(context))
        folder = cf.check(folder)
        if not folder.is_dir():
            return f"{folder.name} is a file, not a folder."
        listing = cf.listing(folder)
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), folder)
    folders = [f"{f['name']}/" for f in listing["folders"]]
    files = [f"{f['name']} ({cf._size(f['size'])}, {cf._when(f['changed'])})" for f in listing["files"]]
    if not folders and not files:
        return f"{_shown(folder)} is empty."
    more = (listing["folder_count"] + listing["file_count"]) - (len(folders) + len(files))
    return (f"In {_shown(folder)}: " + "; ".join(folders + files) + (f"; and {more} more." if more > 0 else "."))


def _find(context, arguments: dict) -> str:
    """Tool find_computer_files: files by words in their name, kind and how recent, under a place (his home by
    default), newest first."""
    from core import computer_files as cf

    try:
        where = str(arguments.get("where") or "").strip()
        start = cf.resolve(where, _person(context)) if where else cf.home()
        start = cf.check(start)
        days = int(arguments.get("within_days") or 0)
    except (FileProblem, ValueError, TypeError) as problem:
        return str(problem)
    result = cf.find(str(arguments.get("name") or ""), start, str(arguments.get("kind") or ""), max(0, days))
    if not result["files"]:
        return f"I didn't find a file like that in {_shown(start)}." + (
            " I stopped partway; say a folder to look in." if result["stopped"] else "")
    rows = [f"{_shown(r['path'])} ({cf._when(r['changed'])})" for r in result["files"]]
    more = result["count"] - len(rows)
    cf.set_focus(_person(context), result["files"][0]["path"].parent)
    return ("Found: " + "; ".join(rows) + (f"; and {more} more" if more > 0 else "") + "."
            + (" I stopped partway through; say a folder to narrow it." if result["stopped"] else ""))


def _read(context, arguments: dict) -> str:
    """Tool read_computer_file: one file's text (text, code, PDF, web page, email), framed as outside text."""
    from core import computer_files as cf
    from core.browser_safety import outside

    try:
        path = cf.locate(str(arguments.get("path") or ""), _person(context))
        document = cf.read_text(path)
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), path.parent)
    if not document["text"]:
        return f"{path.name}: {document.get('note') or 'there is no text in it.'}"
    body = document["text"] + ("\n[...the file goes on]" if document.get("cut") else "")
    return outside(body, f"The file {_shown(path)}" + (f", titled {document['title']}" if document.get("title") else ""))


def _open(context, arguments: dict) -> str:
    """Tool open_on_computer: opens a file in its app, or a folder in the file manager."""
    from core import computer_files as cf

    try:
        path = cf.locate(str(arguments.get("path") or ""), _person(context))
        said = cf.open_path(path)
    except (FileProblem, OSError) as problem:
        return str(problem)
    cf.set_focus(_person(context), path if path.is_dir() else path.parent)
    return said


def _write(context, arguments: dict) -> str:
    """Tool write_computer_file: makes, replaces, adds to, or edits a text file; undo puts it back."""
    from core import computer_files as cf

    mode = str(arguments.get("mode") or "create").strip().lower()
    if mode not in {"create", "replace", "append", "edit"}:
        mode = "create"
    try:
        path = cf.resolve(str(arguments.get("path") or ""), _person(context))
        said = cf.write_text(path, str(arguments.get("text") or ""), mode, str(arguments.get("find") or ""),
                             str(arguments.get("replace_with") or ""))
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), path.parent)
    return said


def _make_folder(context, arguments: dict) -> str:
    """Tool make_computer_folder: a new folder, which becomes the one she's working in."""
    from core import computer_files as cf

    try:
        path = cf.resolve(str(arguments.get("path") or ""), _person(context))
        said = cf.make_folder(path)
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), path)
    return said


def _target(context, source: Path, words: str) -> Path:
    """Where a move or copy goes: a bare new name stays beside the source (a rename, keeping its ending when none is
    said), a place or folder takes it there."""
    from core import computer_files as cf

    words = str(words or "").strip().strip('"').strip("'")
    if not words:
        raise FileProblem("Where to, or what should its new name be?")
    if "/" not in words and "\\" not in words and words.lower().rstrip(":") not in cf.places():
        target = source.parent / words
        if not target.is_dir() and not Path(words).suffix and source.suffix and not source.is_dir():
            target = source.parent / (words + source.suffix)
        cf.check(target.parent)
        return target
    return cf.resolve(words, _person(context))


def _card(context, kind: str, params: dict) -> str:
    """Puts up an approval card for a change undo can't put back; a tool call is MIA's own and never his yes."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "That needs your yes, and I can't ask for it from here."
    try:
        card = actions.propose(context, kind, params)
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _move(context, arguments: dict) -> str:
    """Tool move_computer_file: moves or renames a file (undo puts it back); a folder, or a file too big to keep for
    undo, goes on an approval card."""
    from core import computer_files as cf

    try:
        source = cf.locate(str(arguments.get("source") or ""), _person(context))
        target = _target(context, source, str(arguments.get("target") or ""))
        try:
            said = cf.move_file(source, target)
        except NeedsYes as needs:
            return _card(context, needs.kind, {"source": str(source), "target": str(
                target / source.name if target.is_dir() else target)})
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), target if target.is_dir() else target.parent)
    return said + " Say \"undo that\" to put it back."


def _move_many(context, arguments: dict) -> str:
    """Tool move_computer_files: every file in a folder that fits a description (a kind, words in the name) moved or
    copied into another folder in one go, so the model never has to name each one (it once made names up)."""
    from core import computer_files as cf

    try:
        source = cf.locate(str(arguments.get("from_folder") or ""), _person(context)) if arguments.get(
            "from_folder") else cf.focus(_person(context))
        if not source.is_dir():
            return f"{source.name} is a file, not a folder."
        paths = cf.matching(source, str(arguments.get("name") or ""), str(arguments.get("kind") or ""))
        words = str(arguments.get("to_folder") or "").strip()
        if not words:
            return "Which folder should they go into?"
        target = source / words if "/" not in words and "\\" not in words and words.lower().rstrip(":") not in \
            cf.places() else cf.resolve(words, _person(context))
        cf.check(target if target.exists() else target.parent)
        said = cf.move_many(paths, target, copy=bool(arguments.get("copy")))
    except FileProblem as problem:
        return str(problem)
    cf.set_focus(_person(context), target)
    return said


def _copy(context, arguments: dict) -> str:
    """Tool copy_computer_file: copies a file (undo removes the copy)."""
    from core import computer_files as cf

    try:
        source = cf.locate(str(arguments.get("source") or ""), _person(context))
        target = _target(context, source, str(arguments.get("target") or ""))
        said = cf.copy_file(source, target)
    except FileProblem as problem:
        return str(problem)
    return said


def _trash(context, arguments: dict) -> str:
    """Tool trash_computer_file: an approval card to put a file or folder in the Trash; never done without his yes."""
    from core import computer_files as cf

    try:
        path = cf.locate(str(arguments.get("path") or ""), _person(context))
    except FileProblem as problem:
        return str(problem)
    return _card(context, "computer.trash", {"path": str(path)})


def _pc_disk_lines(disks: list) -> list[str]:
    """Pure logic. One line per PC disk, as he'd read it."""
    lines = []
    for disk in disks:
        name = disk["label"] or "no name"
        state = " (locked with BitLocker)" if disk["locked"] else " (open now)" if disk["open"] else ""
        lines.append(f"- {name}: {disk['size']} {disk['filesystem']}, {disk['device']}{state}")
    return lines


def _list_pc_disks(context, arguments: dict) -> str:
    """Tool list_pc_disks: the disks inside this PC (not her drive), for him to choose one to open."""
    import sys

    from core import computer_files as cf

    if not sys.platform.startswith("linux"):
        return "On this computer every drive is already yours, so there's nothing to open first: just name the drive."
    disks = cf.pc_disks()
    if not disks:
        return "I don't see any disks of this PC's own that I could open."
    return "This PC's own disks (none is opened unless you approve it):\n" + "\n".join(_pc_disk_lines(disks))


def _pick_pc_disk(words: str) -> dict | str:
    """The PC disk he means, by its label or device; or what to say when it's unclear."""
    from core import computer_files as cf

    disks = cf.pc_disks()
    said = str(words or "").strip().lower()
    hits = [d for d in disks if said and (said == d["device"].lower() or said == d["label"].lower()
                                          or said in d["label"].lower())]
    if len(hits) == 1:
        return hits[0]
    if not disks:
        return "I don't see any disks of this PC's own that I could open."
    return ("Which one? " if hits or not said else f"None is called {words}. ") + "; ".join(
        f"{d['label'] or 'no name'} ({d['device']})" for d in (hits or disks))


def _open_pc_disk(context, arguments: dict) -> str:
    """Tool open_pc_disk: an approval card to open one of the PC's own disks, for reading or writing."""
    disk = _pick_pc_disk(str(arguments.get("disk") or ""))
    if isinstance(disk, str):
        return disk
    if disk["locked"]:
        return f"{disk['label'] or disk['device']} is locked with BitLocker, so I can't open it here."
    mode = "write" if str(arguments.get("mode") or "").lower().startswith("w") else "read"
    return _card(context, "system.open_pc_disk", {"device": disk["device"], "mode": mode, "label": disk["label"]})


def _close_pc_disk(context, arguments: dict) -> str:
    """Tool close_pc_disk: gives one of the PC's disks back (no card: closing changes nothing of his)."""
    from core.actions import ActionError
    from core.system_helper import close_pc_disk

    disk = _pick_pc_disk(str(arguments.get("disk") or ""))
    if isinstance(disk, str):
        return disk
    try:
        return close_pc_disk(disk["device"]).capitalize() + "."
    except ActionError as problem:
        return str(problem)


def _path_param(what: str) -> dict:
    """The schema of one path parameter."""
    return {"type": "string", "description": what}


PATH_WORDS = ("A place and name (Documents/taxes.pdf, Downloads, Desktop/notes.txt), a full path, or just a name in "
              "the folder being worked in.")


def register_computer_files_actions(registry: AssistantActionRegistry) -> None:
    """Registers the computer-file tools (list, find, read, open, write, make a folder, move one, move or copy
    many, copy, Trash, and on the portable drive the PC's own disks: list, open by card, close) and
    the words that bring them: places on the computer, not her own MIA folder."""
    registry.register_domain_keywords(DOMAIN, (
        "documents", "downloads", "downloaded", "desktop", "my computer", "on the computer", "this computer", "usb",
        "home folder", "file manager", "dolphin", "rename", "folder", "folders",
        # "the file", never bare "file" ("file my taxes" isn't about the computer)
        "the file", "a file", "that file", "this file", "file on", "files on", "files in", "file in",
        "the drive", "drive d", "drive e", "on drive", "usb drive", "usb stick", "my drive", "the stick",
        # a file named by its ending ("START_HERE.txt", "the iso")
        "txt", "pdf", "csv", "docx", "xlsx", "odt", "ods", "iso", "jpg", "jpeg", "png", "mp3", "mp4", "zip", "stl",
        "gcode", "json", "spreadsheet", "spreadsheets"))
    registry.register(AssistantAction(
        name="list_computer_folder", domain=DOMAIN,
        description="List what's in a folder on the computer (home folder, Documents, Downloads, Desktop, a drive).",
        parameters={"type": "object", "properties": {"folder": _path_param(
            "The folder: Documents, Downloads, Desktop/projects, a drive's name, or empty for the current one.")}},
        handler=_list_folder,
        trigger_phrases=("what's in my documents", "what's in my downloads", "what's on my desktop", "what's in the folder",
                         "in my downloads", "in my documents", "on my desktop", "list the folder", "show me the folder"),
    ))
    registry.register(AssistantAction(
        name="find_computer_files", domain=DOMAIN,
        description="Find documents, pictures or anything else in the user's home folder or drives, by words in the "
                    "name, kind, or how recent.",
        parameters={"type": "object", "properties": {
            "name": _path_param("Words in the file's name, or empty."),
            "kind": _path_param("document, spreadsheet, presentation, picture, music, video, pdf, archive, "
                                "3d model, or empty."),
            "within_days": {"type": "integer", "description": "Only files changed in the last this many days; 0 for any."},
            "where": _path_param("A folder to look in (Documents, Downloads...), or empty for the whole home folder."),
        }},
        handler=_find,
        trigger_phrases=("find the file", "find a file", "find my spreadsheet", "find the pdf", "where did i save",
                         "where is the file", "on my computer", "find the document", "find the picture"),
    ))
    registry.register(AssistantAction(
        name="read_computer_file", domain=DOMAIN,
        description="Read a document on the computer (text, code, PDF, web page, email) to talk about it or work on it.",
        parameters={"type": "object", "properties": {"path": _path_param(PATH_WORDS)}, "required": ["path"]},
        handler=_read,
        trigger_phrases=("read the file", "what's in the file", "what does the file say", "look at the file",
                         "read that file", "summarize the file", "summarise the file"),
    ))
    registry.register(AssistantAction(
        name="open_on_computer", domain=DOMAIN,
        description="Open something on the computer in its own app (a document, picture, video) or a folder, on the "
                    "user's screen.",
        parameters={"type": "object", "properties": {"path": _path_param(PATH_WORDS)}, "required": ["path"]},
        handler=_open,
        trigger_phrases=("open my documents", "open my downloads", "open the folder", "open my desktop",
                         "open the file", "open that file", "open it in", "show it in the file manager"),
    ))
    registry.register(AssistantAction(
        name="write_computer_file", domain=DOMAIN,
        description="Make, replace, add to, or edit a plain-text document on the computer (notes, lists, CSV, code). "
                    "Undoable.",
        parameters={"type": "object", "properties": {
            "path": _path_param(PATH_WORDS),
            "mode": {"type": "string", "enum": ["create", "replace", "append", "edit"],
                     "description": "create a new file, replace all of it, append to the end, or edit (find -> "
                                    "replace_with)."},
            "text": {"type": "string", "description": "The text, for create, replace or append."},
            "find": {"type": "string", "description": "For edit: the exact text to change."},
            "replace_with": {"type": "string", "description": "For edit: what it becomes."},
        }, "required": ["path", "mode"]},
        handler=_write,
        trigger_phrases=("write a file", "make a file", "create a file", "new text file", "add a line to",
                         "add to the file", "change the file", "edit the file", "save it as a file", "in the file"),
    ))
    registry.register(AssistantAction(
        name="make_computer_folder", domain=DOMAIN,
        description="Make a new folder on the computer (in Documents, Desktop, a drive, or the current folder).",
        parameters={"type": "object", "properties": {"path": _path_param(PATH_WORDS)}, "required": ["path"]},
        handler=_make_folder,
        trigger_phrases=("make a folder", "make a new folder", "create a folder", "new folder"),
    ))
    registry.register(AssistantAction(
        name="move_computer_file", domain=DOMAIN,
        description="Move or rename a document, picture or folder on the computer. One item is undoable; a folder asks "
                    "first.",
        parameters={"type": "object", "properties": {
            "source": _path_param(PATH_WORDS),
            "target": _path_param("A new name (stays in the same folder), or where it goes (Documents/taxes)."),
        }, "required": ["source", "target"]},
        handler=_move,
        trigger_phrases=("rename the file", "rename it", "rename that", "move the file", "move it to", "move that to",
                         "move these", "rename the folder", "move the folder"),
    ))
    registry.register(AssistantAction(
        name="move_computer_files", domain=DOMAIN,
        description="Move (or copy) every item in a folder that fits a description, such as all the PDFs or the "
                    "photos named IMG, into another folder, without naming each one. Undoable as one step.",
        parameters={"type": "object", "properties": {
            "from_folder": _path_param("The folder they're in (Downloads, Desktop/MIA hands test), or empty for the "
                                       "current one."),
            "kind": _path_param("pdf, picture, document, spreadsheet, music, video, 3d model, or an ending like "
                                "csv; empty for any."),
            "name": _path_param("Words every name must hold, or empty."),
            "to_folder": _path_param("Where they go: a folder's name inside the first folder, or a place "
                                     "(Documents/taxes). Made if it isn't there."),
            "copy": {"type": "boolean", "description": "True to copy instead of move."},
        }, "required": ["to_folder"]},
        handler=_move_many,
        trigger_phrases=("move all the", "move the pdfs", "move all my", "move the photos", "move the pictures",
                         "sort the", "put all the", "copy all the", "move every"),
    ))
    registry.register(AssistantAction(
        name="copy_computer_file", domain=DOMAIN,
        description="Copy a document or picture on the computer to another folder or name (a USB stick, a backup). "
                    "Undoable.",
        parameters={"type": "object", "properties": {
            "source": _path_param(PATH_WORDS),
            "target": _path_param("Where the copy goes (a folder or a drive), or the copy's new name."),
        }, "required": ["source", "target"]},
        handler=_copy,
        trigger_phrases=("copy the file", "copy it to", "copy that to", "make a copy", "put a copy"),
    ))
    registry.register(AssistantAction(
        name="trash_computer_file", domain=DOMAIN, destructive=True,
        description="Put a document, picture or folder on the computer in the Trash. Only proposes it; the user "
                    "approves.",
        parameters={"type": "object", "properties": {"path": _path_param(PATH_WORDS)}, "required": ["path"]},
        handler=_trash,
        trigger_phrases=("delete the file", "trash the file", "put it in the trash", "throw it away", "delete that file",
                         "delete the folder", "get rid of the file"),
    ))
    disk_words = {"disk": {"type": "string", "description": "The disk's name (its label, like Windows or Data) or "
                                                                  "its device (/dev/...), as list_pc_disks shows it."}}
    registry.register(AssistantAction(
        name="list_pc_disks", domain=DOMAIN,
        description="List the disks inside this PC (not MIA's own drive), which stay closed unless the user approves "
                    "opening one.",
        parameters={"type": "object", "properties": {}},
        handler=_list_pc_disks,
        trigger_phrases=("this pc's disks", "the pc's own disks", "disks in this pc", "this computer's drives",
                         "the internal drive", "the pc's drive", "what disks"),
    ))
    registry.register(AssistantAction(
        name="open_pc_disk", domain=DOMAIN,
        description="Ask to open one of this PC's own disks for reading (or for writing, only when the user asked to "
                    "change something on it). Only proposes it; the user approves.",
        parameters={"type": "object", "properties": {**disk_words, "mode": {
            "type": "string", "enum": ["read", "write"], "description": "read, or write when he wants changes made"}},
            "required": ["disk"]},
        handler=_open_pc_disk,
        trigger_phrases=("open the pc's disk", "open this pc's drive", "open the internal drive", "open the windows drive",
                         "read the pc's disk", "write to the pc's disk"),
    ))
    registry.register(AssistantAction(
        name="close_pc_disk", domain=DOMAIN,
        description="Close one of this PC's own disks that was opened, giving it back.",
        parameters={"type": "object", "properties": disk_words, "required": ["disk"]},
        handler=_close_pc_disk,
        trigger_phrases=("close the pc's disk", "close the internal drive", "close the windows drive",
                         "give the disk back"),
    ))
