"""
core.maker_store
==================

The small household store the maker extras share (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6): cure and dry
timers, customer requests, profit settings, the booth sign-up list, debriefs, wood lineage, experiments, classes,
consignment, the brand kit and the hours guard each keep their own JSON file through this one class, so each is a few
lines and all of them behave the same.

**What it does.** A `MakerStore` subclass names its file (`FILE`), the attribute it's kept under on the context
(`ATTR`) and its lists (`LISTS`); the file holds those lists of plain dicts and one `settings` dict. Records get a
short id and a `created_at` stamp when added; `get`, `update`, `remove` work by id.

**How.** Written through `core.atomic_write.atomic_write_text`, so "undo that" restores the file and calls `_load()`
to read it again (core/undo_log.reload_stores finds the store by its Path attribute on the context). Read through
`core.at_rest.open_text`. The folder is the household's: the `data_dir` given, else beside the products' or ledger's
file, else the context's `home_dir`, else data/ (`home_of`). `store_for(context, cls)` returns the one kept on the
context, making it the first time.
"""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)


def new_id() -> str:
    """A short random id for a record."""
    return uuid.uuid4().hex[:8]


def now_text() -> str:
    """The local time now, to the second, as ISO text."""
    return datetime.now().isoformat(timespec="seconds")


def home_of(context) -> Path:
    """The household's folder: beside the products', ledger's or business book's file, else the context's home_dir,
    else data/."""
    for name in ("products", "ledger", "business", "craft_recipes"):
        found = getattr(getattr(context, name, None), "data_dir", None)
        if found:
            return Path(found)
    home = getattr(context, "home_dir", None)
    if home:
        return Path(home)
    from core.data_root import DATA_DIR

    return Path(DATA_DIR)


class MakerStore:
    """One maker-extras file: named lists of dicts plus a settings dict, written atomically (undoable). Subclasses set
    FILE, ATTR and LISTS."""

    FILE = "maker.json"
    ATTR = "maker_store"
    LISTS: tuple = ("items",)

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (`data_dir`, else `home_of(context)`) and loads it."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else home_of(context)
        self.path = self.data_dir / self.FILE
        self.lists: dict = {}
        self.settings: dict = {}
        self._load()

    def _load(self) -> None:
        """Reads the file (undo calls this to reload); a damaged one is logged, reported and starts empty."""
        self.lists = {name: [] for name in self.LISTS}
        self.settings = {}
        if not self.path.exists():
            return
        try:
            raw = json.loads(open_text(self.path))
            for name in self.LISTS:
                self.lists[name] = [dict(r) for r in (raw.get(name) or []) if isinstance(r, dict)]
            self.settings = dict(raw.get("settings") or {})
        except (ValueError, OSError, AttributeError, TypeError):
            log.exception("Failed to load %s: starting empty.", self.FILE)
            notify_data_corruption(self.context, self.FILE)

    def reload(self) -> None:
        """Reads the file again."""
        self._load()

    def save(self) -> None:
        """Writes the file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        body = {name: self.lists.get(name, []) for name in self.LISTS}
        body["settings"] = self.settings
        atomic_write_text(self.path, json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")

    def items(self, name: str) -> list:
        """The records of one list (the live list)."""
        return self.lists.setdefault(name, [])

    def add(self, name: str, record: dict) -> dict:
        """Adds a record (given an id and created_at if it has none), saves, and returns it."""
        record = dict(record)
        record.setdefault("id", new_id())
        record.setdefault("created_at", now_text())
        self.items(name).append(record)
        self.save()
        return record

    def get(self, name: str, record_id: str) -> Optional[dict]:
        """The record with this id in a list, or None."""
        return next((r for r in self.items(name) if r.get("id") == str(record_id or "")), None)

    def update(self, name: str, record_id: str, /, **fields) -> dict:
        """Changes a record's fields and saves; ValueError when it isn't there."""
        record = self.get(name, record_id)
        if record is None:
            raise ValueError("That record isn't there anymore.")
        record.update(fields)
        self.save()
        return record

    def remove(self, name: str, record_id: str) -> dict:
        """Takes a record out and saves; ValueError when it isn't there."""
        record = self.get(name, record_id)
        if record is None:
            raise ValueError("That record isn't there anymore.")
        self.items(name).remove(record)
        self.save()
        return record

    def set_settings(self, **fields) -> dict:
        """Sets settings (a None value clears that one) and saves; the settings."""
        for key, value in fields.items():
            if value is None:
                self.settings.pop(key, None)
            else:
                self.settings[key] = value
        self.save()
        return dict(self.settings)


def store_for(context, cls):
    """The household's store of this class kept on the context (`cls.ATTR`), made the first time."""
    found = getattr(context, cls.ATTR, None)
    if isinstance(found, cls):
        return found
    found = cls(context)
    try:
        setattr(context, cls.ATTR, found)
    except AttributeError:
        pass
    return found


def day(text) -> Optional[date]:
    """Pure logic. The date at the start of a YYYY-MM-DD stamp, or None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def number(raw, label: str, default: Optional[float] = None) -> Optional[float]:
    """Pure logic. A number from what was given (the default when blank); ValueError when it isn't one or is
    negative."""
    if raw in (None, ""):
        return default
    try:
        value = float(str(raw).replace(",", "").lstrip("$"))
    except (TypeError, ValueError):
        raise ValueError(f"{label} has to be a number.") from None
    if value < 0:
        raise ValueError(f"{label} can't be negative.")
    return value


def money(amount) -> str:
    """An amount in the person's currency (core.region.money)."""
    from core.region import money as _money

    return _money(amount)


def plural(n: float, word: str) -> str:
    """Pure logic. "1 piece", "3 pieces"."""
    return f"{n:g} {word}" + ("" if n == 1 else "s")
