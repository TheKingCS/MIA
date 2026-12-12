"""
core.content_library
======================

His content library (Zac, 2026-12-09: "a button in marketing for add photo/video and be able to tag those uploads to
a specific craft... all the crafts able to be opened like a folder with the content inside"): every photo and video he
adds for the business, each tagged to one of his crafts (a product), shown on the Maker Desk's Marketing tab as one
folder per craft holding its raw photos and clips, the stock photos and edits the studio made from them
(core/photo_studio.py), and the posts made with them (core/publish_queue.py).

How: the household's `content_library.json` beside products.json (written through atomic_write_text, so "undo that"
restores it) lists the items; each file is kept in `content/<item id>/` beside it. An item comes in from the screen's
Add button (`add_bytes`, its size checked), from a file already on the PC (`add_file`), or from what he shared to MIA's
Inbox (`from_inbox`). Tagging, untagging and removing are action kinds (core/content_actions.py), so voice and screen do
the same thing. Removing only hides an item (`removed`), so it can be brought back; its files stay. `folders` and
`folder` are what the Maker Desk shows; `say` answers "what content do I have for the walnut wand?".
"""

from __future__ import annotations

import json
import re
import shutil
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)

_FILE = "content_library.json"
FOLDER = "content"
PHOTO_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".heic")
VIDEO_SUFFIXES = (".mp4", ".mov", ".m4v", ".webm")
MAX_BYTES = 200 * 1024 * 1024  # a phone video of a build, as the Inbox allows
UNTAGGED = ""  # the product id of an item not tagged to a craft yet


def kind_of(name: str) -> str:
    """Pure logic. "photo" or "video" from a file's name; "" for anything else."""
    suffix = Path(name).suffix.lower()
    return "photo" if suffix in PHOTO_SUFFIXES else "video" if suffix in VIDEO_SUFFIXES else ""


def _safe_name(name: str) -> str:
    """Pure logic. A file name safe to keep: no folders, only plain characters, never empty."""
    base = Path(str(name or "")).name.strip()
    base = re.sub(r"[^A-Za-z0-9._ -]+", "_", base).strip(" .")
    return base[:120] or "upload"


@dataclass
class ContentItem:
    """One photo or clip: its id, the file's name in its folder, photo or video, the craft (product id, "" untagged),
    his note, when it came in and from where (screen, phone, inbox, file), the studio's files made from it (each a path
    relative to the library's folder), whether he removed it, and the posts made with it."""

    item_id: str
    name: str
    kind: str
    product_id: str = UNTAGGED
    note: str = ""
    added: str = ""
    source: str = "screen"
    made: list = field(default_factory=list)
    removed: bool = False
    posts: list = field(default_factory=list)  # the posts made with it (publish queue ids), oldest first

    @classmethod
    def from_dict(cls, data: dict) -> "ContentItem":
        """An item from its saved dict, ignoring keys this version doesn't know."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class ContentLibrary:
    """The household's content library: the items in `content_library.json` and their files under `content/`."""

    def __init__(self, context=None, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (data/ by default) and loads it."""
        from core.data_root import DATA_DIR

        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
        self.path = self.data_dir / _FILE
        self.items: list[ContentItem] = []
        self._load()

    def _load(self) -> None:
        """Reads the file (undo calls this to reload); a damaged one is logged, reported and starts empty."""
        self.items = []
        if not self.path.exists():
            return
        try:
            raw = json.loads(open_text(self.path))
            self.items = [ContentItem.from_dict(d) for d in raw.get("items") or []]
        except (ValueError, OSError, AttributeError, TypeError):
            log.exception("Failed to load %s: starting empty.", _FILE)
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again."""
        self._load()

    def _save(self) -> None:
        """Writes the file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps({"items": [asdict(i) for i in self.items]}, indent=2),
                          encoding="utf-8")

    def folder_of(self, item_id: str) -> Path:
        """Where one item's files are kept."""
        return self.data_dir / FOLDER / item_id

    def file_of(self, item: ContentItem) -> Path:
        """The item's own file (his photo or clip as he sent it)."""
        return self.folder_of(item.item_id) / item.name

    def get(self, item_id: str) -> Optional[ContentItem]:
        """The item with this id, or None."""
        return next((i for i in self.items if i.item_id == item_id), None)

    def _new(self, name: str, product_id: str, note: str, source: str) -> ContentItem:
        """A new item's record for a file called `name`; ValueError when it isn't a photo or a video."""
        safe = _safe_name(name)
        kind = kind_of(safe)
        if not kind:
            raise ValueError(f"{safe} isn't a photo or a video (jpg, png, webp, heic, mp4, mov, webm).")
        return ContentItem(item_id=uuid.uuid4().hex[:12], name=safe, kind=kind, product_id=product_id or UNTAGGED,
                           note=str(note or "").strip(), added=datetime.now().isoformat(timespec="seconds"),
                           source=source)

    def add_bytes(self, name: str, data: bytes, product_id: str = UNTAGGED, note: str = "",
                  source: str = "screen") -> ContentItem:
        """A photo or clip he added (the screen's Add button), kept and tagged; ValueError when it's empty, too big
        or not a photo or video."""
        if not data:
            raise ValueError("No file received.")
        if len(data) > MAX_BYTES:
            raise ValueError(f"That file is over {MAX_BYTES // (1024 * 1024)} MB.")
        item = self._new(name, product_id, note, source)
        folder = self.folder_of(item.item_id)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / item.name).write_bytes(data)
        self.items.append(item)
        self._save()
        return item

    def add_file(self, path, product_id: str = UNTAGGED, note: str = "", source: str = "file") -> ContentItem:
        """A photo or clip already on this PC, copied in and tagged; ValueError when it's missing or not media."""
        path = Path(path)
        if not path.is_file():
            raise ValueError(f"I can't find {path.name}.")
        if path.stat().st_size > MAX_BYTES:
            raise ValueError(f"That file is over {MAX_BYTES // (1024 * 1024)} MB.")
        item = self._new(path.name, product_id, note, source)
        folder = self.folder_of(item.item_id)
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, folder / item.name)
        self.items.append(item)
        self._save()
        return item

    def tag(self, item_id: str, product_id: str) -> ContentItem:
        """The item put in a craft's folder ("" takes it out to Not tagged yet); ValueError for an unknown item."""
        item = self._must(item_id)
        item.product_id = product_id or UNTAGGED
        self._save()
        return item

    def set_note(self, item_id: str, note: str) -> ContentItem:
        """His note on the item (what it shows, which piece)."""
        item = self._must(item_id)
        item.note = str(note or "").strip()
        self._save()
        return item

    def remove(self, item_id: str, removed: bool = True) -> ContentItem:
        """The item hidden from his folders (or brought back with removed=False); its files stay."""
        item = self._must(item_id)
        item.removed = bool(removed)
        self._save()
        return item

    def record_made(self, item_id: str, paths: list) -> ContentItem:
        """The studio's files made from the item (stock photos, cut videos), kept with it, newest last."""
        item = self._must(item_id)
        for p in paths:
            try:
                rel = str(Path(p).resolve().relative_to(self.data_dir.resolve())).replace("\\", "/")
            except ValueError:
                continue  # outside the household folder: not something the library can show
            if rel not in item.made:
                item.made.append(rel)
        self._save()
        return item

    def link_post(self, item_ids: list, post_id: str) -> None:
        """A post made with these items, kept on each (so each shows where it went and how it did)."""
        for item_id in item_ids:
            item = self._must(item_id)
            if post_id and post_id not in item.posts:
                item.posts.append(post_id)
        self._save()

    def _must(self, item_id: str) -> ContentItem:
        """The item, or ValueError."""
        item = self.get(item_id)
        if item is None:
            raise ValueError("That photo or clip isn't in the library.")
        return item

    def shown(self) -> list[ContentItem]:
        """The items not removed, newest first."""
        return sorted((i for i in self.items if not i.removed), key=lambda i: i.added, reverse=True)


def library_for(context) -> ContentLibrary:
    """The household's library: the context's own when it has one, else beside its products (as listing_links.json
    is)."""
    found = getattr(context, "content_library", None)
    if found is not None:
        return found
    products = getattr(context, "products", None)
    return ContentLibrary(context, data_dir=getattr(products, "data_dir", None))


def from_inbox(context, inbox_item_id: str, product_id: str = UNTAGGED, note: str = "") -> list[ContentItem]:
    """The photos and clips of an item he shared to MIA's Inbox, copied into the library and tagged, and the Inbox item
    taken off the waiting list ("Put in the content library."). ValueError when the Inbox item has none."""
    inbox = getattr(context, "inbox", None)
    if inbox is None:
        raise ValueError("The Inbox isn't available on this MIA.")
    found = next((i for i in inbox.pending() if i.item_id == inbox_item_id), None)
    if found is None:
        raise ValueError("That Inbox item isn't waiting any more.")
    lib = library_for(context)
    added = [lib.add_file(Path(inbox.item_folder(found.item_id)) / n, product_id, note, source="phone")
             for n in getattr(found, "files", []) or [] if kind_of(n)]
    if not added:
        raise ValueError("That Inbox item has no photos or clips.")
    try:  # it's been filed: off the Inbox's waiting list, saying where it went
        inbox.dismiss(found.item_id)
        found.filed_note = "Put in the content library."
        inbox._save()
    except (ValueError, AttributeError, OSError):
        log.exception("Content library: couldn't take the Inbox item off the waiting list")
    return added


def _products(context) -> list:
    """His products, or [] when this MIA has none."""
    products = getattr(context, "products", None)
    try:
        return list(products.all_products()) if products is not None else []
    except Exception:  # noqa: BLE001 - an unreadable product list is said as none
        log.exception("Content library: couldn't read the products")
        return []


def _posts(context) -> list:
    """The publish queue's posts (core/publish_queue.py), or [] without one."""
    try:
        from core.publish_queue import queue_for

        return queue_for(context).all()
    except Exception:  # noqa: BLE001 - no queue yet is no posts
        return []


def _url(item: ContentItem, rel: str = "") -> str:
    """The address the Maker Desk loads a file from (served by /api/maker/content/file)."""
    from urllib.parse import quote

    return f"/api/maker/content/file/{item.item_id}?path={quote(rel)}" if rel else \
        f"/api/maker/content/file/{item.item_id}"


def folders(context) -> list[dict]:
    """Pure assembly. The Content view's folders: one per craft (his products, those with content first, then by
    name), each with its photo, video and post counts, where its posts went and the people they reached, a cover photo
    and when it last got something; then Not tagged yet, when anything is."""
    lib = library_for(context)
    shown = lib.shown()
    posts = _posts(context)
    views = post_views(context) if posts else {}
    out = []
    for p in _products(context):
        mine = [i for i in shown if i.product_id == p.product_id]
        cover = next((i for i in mine if i.kind == "photo"), None)
        theirs = [views[q.post_id] for q in posts if getattr(q, "product_id", "") == p.product_id and q.post_id in views]
        added = totals(theirs)
        out.append({"product_id": p.product_id, "name": p.name,
                    "photos": sum(1 for i in mine if i.kind == "photo"),
                    "videos": sum(1 for i in mine if i.kind == "video"),
                    "posts": len(theirs), "posted_on": added["where"], "reach": added["numbers"].get("reach"),
                    "cover": _url(cover) if cover else "", "latest": mine[0].added if mine else ""})
    out.sort(key=lambda f: (-(f["photos"] + f["videos"]), f["name"].lower()))
    loose = [i for i in shown if not i.product_id or i.product_id not in {p.product_id for p in _products(context)}]
    if loose:
        cover = next((i for i in loose if i.kind == "photo"), None)
        out.append({"product_id": UNTAGGED, "name": "Not tagged yet",
                    "photos": sum(1 for i in loose if i.kind == "photo"),
                    "videos": sum(1 for i in loose if i.kind == "video"), "posts": 0, "posted_on": [], "reach": None,
                    "cover": _url(cover) if cover else "", "latest": loose[0].added})
    return out


STATUS_WORDS = {"published": "posted", "posted": "posted", "sent_to_you": "ready for you to post",
                "pending": "waiting", "failed": "didn't go", "skipped": "skipped"}


def _sales_words(sales: Optional[dict]) -> str:
    """Pure logic. The product's sales the week after a post against the week before, said as "after", never
    "because"; "" without numbers."""
    if not sales:
        return ""
    after, before = sales.get("after", 0), sales.get("before", 0)
    so_far = "" if sales.get("complete") else " so far"
    return f"{after:g} sold in the week after{so_far} ({before:g} the week before)"


def post_views(context, today=None) -> dict:
    """Each post in the publish queue as Content shows it, by post id: {post_id, status, created, product, sales (the
    week after against the week before), platforms: [{platform, name, status (in words), url, at, numbers (the newest
    read: reach, likes, comments, shares, saves, clicks, views), no_numbers, error}]}. The numbers come from
    core/post_results.py; a platform with no API for them (TikTok, Marketplace, Etsy, Reddit) has none, and that's
    said, not guessed."""
    names, no_numbers, read = {}, (), []
    try:
        from core import post_results

        names, no_numbers = post_results.NAMES, post_results.NO_NUMBERS
        read = post_results.rows(context, today)
    except Exception:  # noqa: BLE001 - no results yet is no numbers, never a broken folder
        log.exception("Content library: couldn't read post results")
    numbers = {(r["post_id"], r["platform"]): r for r in read}
    out = {}
    for post in _posts(context):
        platforms, sales = [], None
        for platform, state in (post.platforms or {}).items():
            state = state if isinstance(state, dict) else {"status": str(state)}
            got = numbers.get((post.post_id, platform)) or {}
            sales = sales or got.get("sales")
            platforms.append({"platform": platform, "name": names.get(platform, platform.title()),
                              "status": STATUS_WORDS.get(state.get("status", ""), state.get("status", "")),
                              "url": str(state.get("url") or got.get("url") or ""),
                              "at": str(state.get("at") or "")[:16], "numbers": dict(got.get("numbers") or {}),
                              "no_numbers": platform in no_numbers, "error": str(state.get("error") or "")})
        out[post.post_id] = {"post_id": post.post_id, "status": post.status, "created": post.created[:16],
                             "product": post.product_name, "sales": _sales_words(sales), "platforms": platforms}
    return out


def _item_view(item: ContentItem, views: Optional[dict] = None) -> dict:
    """One item as the Maker Desk shows it: its file's address, the studio's files made from it, the posts made with
    it (each with where it went and its numbers) and, in a list, where it's been posted."""
    made = [{"name": Path(rel).name, "url": _url(item, rel), "kind": kind_of(rel) or "file"} for rel in item.made]
    posts = [views[p] for p in item.posts if views and p in views]
    where = sorted({pl["name"] for p in posts for pl in p["platforms"] if pl["status"] == "posted"})
    return {"item_id": item.item_id, "name": item.name, "kind": item.kind, "note": item.note, "added": item.added,
            "source": item.source, "url": _url(item), "made": made, "posts": posts, "posted_on": where}


def folder(context, product_id: str = UNTAGGED) -> dict:
    """Pure assembly. One craft's folder: its name, its photos and clips (each with what the studio made from it and
    the posts made with it), the posts made for the craft with where each went and its numbers, and those added up
    (`totals`). `product_id` "" is Not tagged yet."""
    lib = library_for(context)
    names = {p.product_id: p.name for p in _products(context)}
    if product_id and product_id not in names:
        raise ValueError("That craft isn't one of your products.")
    shown = lib.shown()
    mine = [i for i in shown if i.product_id == product_id] if product_id else \
        [i for i in shown if not i.product_id or i.product_id not in names]
    views = post_views(context)
    posts = [views[q.post_id] for q in _posts(context)
             if product_id and getattr(q, "product_id", "") == product_id and q.post_id in views]
    return {"product_id": product_id, "name": names.get(product_id, "Not tagged yet"),
            "items": [_item_view(i, views) for i in mine], "posts": posts, "totals": totals(posts)}


def totals(posts: list) -> dict:
    """Pure logic. A folder's posts added up: how many went out, on which platforms, and each metric's sum over the
    newest reads (only metrics a platform gave)."""
    sums: dict = {}
    went, where = 0, set()
    for p in posts:
        for pl in p["platforms"]:
            if pl["status"] != "posted":
                continue
            went += 1
            where.add(pl["name"])
            for k, v in pl["numbers"].items():
                try:
                    sums[k] = sums.get(k, 0) + float(v)
                except (TypeError, ValueError):
                    continue
    return {"posted": went, "where": sorted(where), "numbers": {k: round(v) for k, v in sums.items()}}


def resolve(context, item_id: str, rel: str = "") -> Path:
    """The file the Maker Desk asked for: the item's own file, or one of its made files (`rel`, only one recorded on
    the item, so no other path in the household folder can be asked for). ValueError otherwise."""
    lib = library_for(context)
    item = lib._must(item_id)
    if not rel:
        path = lib.file_of(item)
    elif rel in item.made:
        path = lib.data_dir / rel
    else:
        raise ValueError("That file isn't part of this item.")
    if not path.is_file():
        raise ValueError("That file is missing.")
    return path


def _count(n, noun: str) -> str:
    """Pure logic. "1 photo", "3 photos", "0 clips": a count with its noun in the right number."""
    return f"{n} {noun}" + ("" if n == 1 else "s")


def say(context, words: str = "") -> str:
    """For "what content do I have?" or "what content do I have for the walnut wand?": a craft's folder in a line, or
    the folders with content, and how many photos are waiting to be tagged; each count in the right number ("1 photo,
    0 clips", `_count`)."""
    found = folders(context)
    low = (words or "").lower()
    named = next((f for f in found if f["product_id"] and f["name"].lower() in low), None)
    if named:
        if not (named["photos"] or named["videos"]):
            return f"{named['name']}'s folder is empty. Add photos or clips on the Maker Desk's Marketing tab."
        return (f"{named['name']}: {_count(named['photos'], 'photo')}, {_count(named['videos'], 'clip')}, "
                f"{_count(named['posts'], 'post')}. "
                "Open it under Marketing, Content.")
    full = [f for f in found if f["product_id"] and (f["photos"] or f["videos"])]
    loose = next((f for f in found if not f["product_id"]), None)
    if not full and not loose:
        return "Your content library is empty. Add photos or clips with Add photo/video on the Marketing tab."
    parts = [f"{f['name']} ({_count(f['photos'], 'photo')}, {_count(f['videos'], 'clip')})" for f in full[:6]]
    said = ("Content by craft: " + "; ".join(parts) + ".") if parts else "No craft has content yet."
    if loose:
        count = loose['photos'] + loose['videos']
        said += f" {_count(count, 'item')} {'isn' if count == 1 else 'aren'}'t tagged to a craft yet."
    return said
