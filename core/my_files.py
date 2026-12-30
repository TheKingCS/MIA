"""
core.my_files
===============

Files on the web (Zac, 2026-10-16: the Files app was empty on the phone).
Each person has their own MIA files folder, `my_files/` inside their own
data folder (core/personal_data.py), the same folder as their journal:
upload from the phone, open, make folders, rename, delete. It is never
the computer's whole disk: MIA's server can be reachable from the phone
(Tailscale), and a page on a phone must not be able to browse or delete
anything else on the machine. The desktop Files app keeps its full file
manager.

Every path a request names is relative to that folder and is checked to
stay inside it (no "..", no absolute paths, no links out).
"""

from __future__ import annotations

import os
import shutil
from datetime import datetime
from pathlib import Path

FOLDER = "my_files"
MAX_UPLOAD = 50 * 1024 * 1024
_BAD = set('<>:"|?*\\/') | {chr(c) for c in range(32)}


def clean_name(name: str) -> str:
    """Pure logic. A file or folder name as typed, made safe, or ValueError."""
    name = str(name or "").strip().strip(".").strip()
    if not name:
        raise ValueError("Give it a name.")
    if any(ch in _BAD for ch in name) or name in (".", ".."):
        raise ValueError("A name can't have / \\ : * ? \" < > | in it.")
    if len(name) > 120:
        raise ValueError("That name is too long.")
    return name


def kind_of(name: str) -> str:
    """Pure logic. What a file is, for its icon and how it opens."""
    ext = Path(name).suffix.lower()
    if ext in (".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".bmp"):
        return "image"
    if ext == ".pdf":
        return "pdf"
    if ext in (".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac"):
        return "audio"
    if ext in (".mp4", ".mov", ".webm", ".mkv"):
        return "video"
    if ext in (".txt", ".md", ".csv", ".json", ".log"):
        return "text"
    return "file"


def size_text(size: int) -> str:
    """Pure logic. 1536 -> "1.5 KB"."""
    value = float(size)
    for unit in ("bytes", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{int(value)} bytes" if unit == "bytes" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def _changed() -> None:
    """Screens re-read on the live version (core/live.py); file changes
    don't go through atomic_write_text, so they move it themselves."""
    from core.live import bump

    bump()


class MyFiles:
    """A person's own files folder (my_files/ in their folder), never the computer's whole disk: every path a request
    names is relative to it and checked to stay inside (no "..", no absolute paths, no links out).
    """
    def __init__(self, root: Path) -> None:
        """The folder these files live in."""
        self.root = Path(root)

    @classmethod
    def for_context(cls, context) -> "MyFiles":
        """The signed-in person's files folder (beside their journal); ValueError when it isn't set up."""
        journal = getattr(context, "journal", None)
        if journal is None or getattr(journal, "data_dir", None) is None:
            raise ValueError("Files aren't set up on this MIA.")
        return cls(Path(journal.data_dir) / FOLDER)

    def resolve(self, relative: str) -> Path:
        """The real path for a relative one, never outside the folder."""
        self.root.mkdir(parents=True, exist_ok=True)
        rel = str(relative or "").replace("\\", "/").strip("/")
        if rel.startswith("/") or any(part in ("..",) for part in rel.split("/")):
            raise ValueError("That isn't in your files.")
        path = (self.root / rel).resolve() if rel else self.root.resolve()
        root = self.root.resolve()
        if path != root and root not in path.parents:
            raise ValueError("That isn't in your files.")
        return path

    def relative(self, path: Path) -> str:
        """A path inside the folder, as the relative path a screen uses."""
        return path.resolve().relative_to(self.root.resolve()).as_posix()

    def listing(self, folder: str = "") -> dict:
        """One folder's contents for the screen: its subfolders (with how many things each holds) and files (kind, size,
        when changed), links and an upload a forced stop left part way (a hidden `.part`) left out, the breadcrumb
        trail, and how much the whole folder uses.
        """
        here = self.resolve(folder)
        if not here.is_dir():
            raise ValueError("That folder isn't there anymore.")
        folders, files = [], []
        for entry in sorted(here.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_symlink() or (entry.name.startswith(".") and entry.name.endswith(".part")):
                continue  # a link out, or an upload a forced stop left part way (`save`)
            stat = entry.stat()
            when = datetime.fromtimestamp(stat.st_mtime).date().isoformat()
            if entry.is_dir():
                folders.append({"name": entry.name, "path": self.relative(entry), "count": sum(1 for _ in entry.iterdir()),
                                "modified": when})
            else:
                files.append({"name": entry.name, "path": self.relative(entry), "kind": kind_of(entry.name),
                              "size": stat.st_size, "size_text": size_text(stat.st_size), "modified": when})
        rel = "" if here == self.root.resolve() else self.relative(here)
        crumbs = [{"name": "My Files", "path": ""}]
        so_far = []
        for part in [p for p in rel.split("/") if p]:
            so_far.append(part)
            crumbs.append({"name": part, "path": "/".join(so_far)})
        total = sum(p.stat().st_size for p in self.root.rglob("*") if p.is_file() and not p.is_symlink())
        return {"path": rel, "crumbs": crumbs, "folders": folders, "files": files,
                "used": total, "used_text": size_text(total)}

    def make_folder(self, folder: str, name: str) -> str:
        """Makes a folder (its name checked; ValueError if something has that name already)."""
        target = self.resolve(folder) / clean_name(name)
        if target.exists():
            raise ValueError(f"There's already something called {target.name} here.")
        target.mkdir(parents=True)
        _changed()
        return target.name

    def save(self, folder: str, name: str, data: bytes) -> str:
        """Saves an upload; a name already used gets " (2)" added. It's written whole to a hidden `.<name>.part` beside it
        and then put in place, so a forced stop part way leaves no half file under the name (D-019); a `.part` left
        that way is never listed."""
        if len(data) > MAX_UPLOAD:
            raise ValueError("That file is over 50 MB.")
        here = self.resolve(folder)
        if not here.is_dir():
            raise ValueError("That folder isn't there anymore.")
        name = clean_name(Path(str(name)).name)
        target, n = here / name, 2
        while target.exists():
            target = here / f"{Path(name).stem} ({n}){Path(name).suffix}"
            n += 1
        part = target.with_name(f".{target.name}.part")  # written whole first, then put in place (D-019)
        try:
            with part.open("wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(part, target)
        except BaseException:
            part.unlink(missing_ok=True)
            raise
        _changed()
        return self.relative(target)

    def file(self, relative: str) -> Path:
        """A file's real path, for opening or downloading; ValueError when it isn't a file there."""
        path = self.resolve(relative)
        if not path.is_file() or path.is_symlink():
            raise ValueError("That file isn't there anymore.")
        return path

    def is_folder(self, relative: str) -> bool:
        """Whether a path is a folder (ValueError for the whole files folder itself, or something that isn't there)."""
        path = self.resolve(relative)
        if path == self.root.resolve():
            raise ValueError("That's your whole files folder.")
        if not path.exists():
            raise ValueError("That isn't there anymore.")
        return path.is_dir()

    def rename(self, relative: str, name: str) -> str:
        """Renames a file or folder (its new name checked; not the whole folder); returns its new relative path."""
        path = self.resolve(relative)
        if path == self.root.resolve() or not path.exists():
            raise ValueError("That isn't there anymore.")
        target = path.with_name(clean_name(name))
        if target.exists():
            raise ValueError(f"There's already something called {target.name} here.")
        path.rename(target)
        _changed()
        return self.relative(target)

    def delete(self, relative: str) -> None:
        """Deletes a file, or a folder with everything in it (this can't be undone)."""
        if self.is_folder(relative):
            shutil.rmtree(self.resolve(relative))
        else:
            self.resolve(relative).unlink()
        _changed()
