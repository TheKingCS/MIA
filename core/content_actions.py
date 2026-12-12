"""
core.content_actions
======================

The content library's action kinds (core/content_library.py): photos and clips brought in from the Inbox, tagged to a
craft, noted, removed and brought back, made into stock photos or posting cuts, and made into a post draft, on the
action contract (core/actions.py: Propose, Approve, Execute, Record, Undo), so the Maker Desk's buttons and her voice
tools do exactly the same thing.

How: each kind is a describe (the sentence on the card, its checks first) and an execute; a ValueError from the library
or the studio is said as an ActionError. `content.studio` runs the photo studio (core/photo_studio.py) or the video
studio (core/content_studio.py) into the library's own folder and records what it made on the item, so a craft's
folder shows the edits beside the raw file. `content.post` drafts a post (core/publish_queue.draft) from the items'
best files (a stock photo or vertical cut when the studio made one, else the raw file); nothing is published without
his yes on the post. `register()` runs on import (core/actions.py imports this module).
"""

from __future__ import annotations

from pathlib import Path

from core.logger import get_logger

log = get_logger(__name__)


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        """`do` with the params, its ValueError said as an ActionError."""
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _lib(context):
    """The household's content library."""
    from core.content_library import library_for

    return library_for(context)


def _craft(context, product_id: str) -> str:
    """The craft's name ("Not tagged yet" for ""), or ValueError for a product id that isn't his."""
    if not product_id:
        return "Not tagged yet"
    products = getattr(context, "products", None)
    found = products.get_product(product_id) if products is not None else None
    if found is None:
        raise ValueError("That craft isn't one of your products.")
    return found.name


def _item(context, params):
    """The item the params name, or ValueError."""
    return _lib(context)._must(str(params.get("item_id") or ""))


def _ids(params) -> list:
    """The item ids in params["item_ids"] (a list, or one a line or comma), or params["item_id"]."""
    raw = params.get("item_ids") or params.get("item_id") or ""
    if isinstance(raw, str):
        raw = raw.replace(",", "\n").splitlines()
    return [str(i).strip() for i in raw if str(i).strip()]


# ------------------------------------------------------------------ bringing in and filing


def _describe_inbox(context, params) -> str:
    """The approval sentence for content.from_inbox."""
    return (f"Put the photos and clips you shared into the content library, in "
            f"{_craft(context, str(params.get('product_id') or ''))}'s folder")


def _do_inbox(context, params) -> str:
    """Runs content.from_inbox."""
    from core.content_library import from_inbox

    pid = str(params.get("product_id") or "")
    added = from_inbox(context, str(params.get("inbox_item_id") or ""), pid, str(params.get("note") or ""))
    return f"Added {len(added)} to {_craft(context, pid)}'s folder."


def _describe_tag(context, params) -> str:
    """The approval sentence for content.tag."""
    item = _item(context, params)
    return f"Put {item.name} in {_craft(context, str(params.get('product_id') or ''))}'s folder"


def _do_tag(context, params) -> str:
    """Runs content.tag."""
    pid = str(params.get("product_id") or "")
    item = _lib(context).tag(_item(context, params).item_id, pid)
    return f"{item.name} is in {_craft(context, pid)}'s folder."


def _describe_note(context, params) -> str:
    """The approval sentence for content.note."""
    return f"Note on {_item(context, params).name}: {str(params.get('note') or '').strip() or '(none)'}"


def _do_note(context, params) -> str:
    """Runs content.note."""
    item = _lib(context).set_note(_item(context, params).item_id, str(params.get("note") or ""))
    return f"Noted on {item.name}."


def _describe_remove(context, params) -> str:
    """The approval sentence for content.remove."""
    return f"Take {_item(context, params).name} out of your folders (kept, so it can come back)"


def _do_remove(context, params) -> str:
    """Runs content.remove."""
    item = _lib(context).remove(_item(context, params).item_id)
    return f"{item.name} is out of your folders."


def _describe_restore(context, params) -> str:
    """The approval sentence for content.restore."""
    return f"Bring {_item(context, params).name} back into your folders"


def _do_restore(context, params) -> str:
    """Runs content.restore."""
    item = _lib(context).remove(_item(context, params).item_id, removed=False)
    return f"{item.name} is back."


# ------------------------------------------------------------------ the studio


def _describe_studio(context, params) -> str:
    """The approval sentence for content.studio."""
    item = _item(context, params)
    if item.kind == "photo":
        background = str(params.get("background") or "white")
        return (f"Make stock photos from {item.name} (square, 4:5, a before/after; background "
                f"{'kept' if background == 'keep' else background}), with only the bounded, logged fixes")
    return f"Make posting cuts from {item.name} (silence trimmed, vertical and wide, captions when available)"


def studio_files(done: dict) -> list:
    """Pure logic. The files a studio run made that the folder shows (never the copy of his original)."""
    files = done.get("files") or {}
    return [v for k, v in files.items() if v and k not in ("original", "edits")]


def _do_studio(context, params) -> str:
    """Runs content.studio: the photo or video studio into the library's folder, what it made kept on the item."""
    lib = _lib(context)
    item = _item(context, params)
    source = lib.file_of(item)
    if item.kind == "photo":
        from core import photo_studio

        options = {"background": str(params.get("background") or "white")}
        if params.get("watermark"):
            options["watermark"] = str(params["watermark"])
        done = photo_studio.process(source, lib.data_dir, options)
    else:
        from core import content_studio

        done = content_studio.make_video(source, lib.data_dir, {})
    lib.record_made(item.item_id, studio_files(done))
    return str(done.get("said") or "Done.")


# ------------------------------------------------------------------ a post


def best_file(lib, item) -> Path:
    """The file a post uses for an item: the studio's square stock photo or vertical cut when it made one, else his
    own file."""
    wanted = ("square", ".jpg") if item.kind == "photo" else ("vertical", ".mp4")
    for rel in reversed(item.made):
        name = Path(rel).name.lower()
        if wanted[0] in name and name.endswith(wanted[1]) and (lib.data_dir / rel).is_file():
            return lib.data_dir / rel
    return lib.file_of(item)


def _post_parts(context, params):
    """(the items, their files, the craft's product id) for a post; ValueError when they aren't one craft's."""
    lib = _lib(context)
    items = [lib._must(i) for i in _ids(params)]
    if not items:
        raise ValueError("Which photos or clips go in the post?")
    pid = str(params.get("product_id") or "") or items[0].product_id
    if not pid:
        raise ValueError("Tag them to a craft first: a post needs the craft's name and details.")
    return items, [best_file(lib, i) for i in items], pid


def _describe_post(context, params) -> str:
    """The approval sentence for content.post ("from 1 photo or clip", "from 3 photos and clips")."""
    items, _files, pid = _post_parts(context, params)
    return (f"Draft a post for {_craft(context, pid)} from {len(items)} {'photo or clip' if len(items) == 1 else 'photos and clips'}, waiting for your yes before "
            "anything is published")


def _do_post(context, params) -> str:
    """Runs content.post: the draft made and kept in the queue for his yes, and linked to each item it was made from
    (so the item shows where it went and how it did)."""
    from core import publish_queue

    items, files, pid = _post_parts(context, params)
    record = publish_queue.record_for(context, pid)
    platforms = params.get("platforms") or None
    if isinstance(platforms, str):
        platforms = [p.strip() for p in platforms.split(",") if p.strip()] or None
    post, _made = publish_queue.draft(context, [str(f) for f in files], record, platforms=platforms, product_id=pid)
    _lib(context).link_post([i.item_id for i in items], post.post_id)
    return f"Drafted a post for {record.get('name') or 'it'}: it's waiting for your yes under Marketing, Posts."


def register() -> None:
    """Puts the content library's kinds on the action contract (a post's platforms include Reddit, packaged for him)."""
    from core.actions import ACTION_TYPES, ActionType

    item = {"item_id": "the photo or clip"}
    table = (
        ("content.from_inbox", "Add To Library", {"inbox_item_id": "what he shared", "product_id": "the craft",
                                                  "note": "his note (optional)"}, _describe_inbox, _do_inbox),
        ("content.tag", "Tag To Craft", {**item, "product_id": "the craft (blank: not tagged)"}, _describe_tag,
         _do_tag),
        ("content.note", "Note", {**item, "note": "his note"}, _describe_note, _do_note),
        ("content.remove", "Remove", item, _describe_remove, _do_remove),
        ("content.restore", "Bring Back", item, _describe_restore, _do_restore),
        ("content.studio", "Edit For Selling", {**item, "background": "white, transparent or keep (photos)",
                                                "watermark": "his logo's file (optional)"}, _describe_studio,
         _do_studio),
        ("content.post", "Make A Post", {"item_ids": "the photos and clips", "product_id": "the craft",
                                         "platforms": "facebook, instagram, tiktok, etsy, marketplace, "
                                                      "reddit (optional)"},
         _describe_post, _do_post),
    )
    for kind, label, params, describe, execute in table:
        ACTION_TYPES[kind] = ActionType(kind, label, params, _wrap(describe), _wrap(execute))


register()
