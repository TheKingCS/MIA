"""
core.computer_files
=====================

MIA's hands on the computer's files (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H1): from Talk she finds, lists,
opens, reads, writes, renames, moves, copies and puts in the Trash the person's own files and folders, the way he
would in the file manager, and moves or copies many at once ("all the PDFs in there": `matching`, `move_many`, one
change that one undo puts back). This module is the rules and the doing; the tools that call it are in
core/assistant_computer_files_actions.py.

**Where she may reach** (`resolve`): his home folder and the drives plugged in (on MIA OS, /run/media/<him>/...),
never:
- a hidden file or folder (a name starting with "."): settings, keys, browser profiles live there;
- MIA's own home and code (`core.data_root.HOME`, `CODE_ROOT`): her records change only through her own stores, so
  undo, history and the read-back keep working;
- a file that holds secrets by its name or kind (`secret_name`): keys, certificates, password databases, wallets.
A path is resolved (symlinks followed) before it's checked, so a link can't lead outside.

**Words for places**: "Documents", "Downloads", "Desktop", "Pictures", "Music", "Videos", "home" and his drives by
name (`places`), from the desktop's own XDG user-dirs file on Linux. A path without a place is taken inside the folder
she's working in (`focus`, per person, in memory), else his home.

**Exact undo** (his "act, ask on risky", DEC-0305): before a file is written, made, copied or moved, its bytes (or
that it didn't exist) are kept by core/undo_log.py's `before_write`, the same record every tool's change goes into,
so "undo that" puts it back exactly; a folder she makes is noted too (`undo_log.made_dir`) and removed again while
it's empty. A file she writes goes through `_plain_write`, never core.atomic_write (which seals files named like
her stores). The lasting history (core/change_history.py) keeps the old bytes, compressed and sealed, for 30 days,
so undo still works after a restart. That's why these run without asking. What can't be put back exactly asks first,
as an approval card (`ACTION_TYPES` below): putting something in the Trash (`computer.trash`), and moving or renaming a
whole folder (`computer.move_folder`). A file over `UNDO_LIMIT` is moved only that way too.

**The PC's own disks, on MIA OS's portable drive** (DEC-0308): the disks inside the PC she was started on aren't his,
so they're never opened by themselves (os/files/50-mia-host-disks.rules). `pc_disks()` lists them; one opens only
through his approval card (`system.open_pc_disk`, core/system_helper.py), for reading or for writing, and is then one
of `drives()` (under PC_DISK_ROOT) until he closes it or the PC restarts. On Windows every drive is already his.

Opening runs through the desktop's own opener in his session (`gio open`, core/linux_apps.in_session), so a file
opens in the app he'd open it in. On Windows (where MIA is built today) the system's own opener is used, so the
tools can be tried here before MIA OS.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

UNDO_LIMIT = 50 * 1024 * 1024  # a file this big or bigger is moved only with his yes: undo keeps bytes in memory
WRITE_LIMIT = 1024 * 1024  # what she may write into one text file in one go
READ_LIMIT = 6000  # about two pages, as read_my_file
LIST_LIMIT = 40
FIND_LIMIT = 15
FIND_VISITS = 60000  # entries a search looks at before it stops and says so

# Files she reads and writes as plain text (beside core/document_text.py's PDFs, web pages and emails).
TEXT_LIKE = {".txt", ".md", ".markdown", ".csv", ".tsv", ".log", ".json", ".xml", ".yaml", ".yml", ".ini", ".cfg",
             ".conf", ".toml", ".py", ".js", ".ts", ".css", ".html", ".htm", ".sh", ".c", ".h", ".cpp", ".hpp", ".rs",
             ".go", ".java", ".kt", ".ino", ".gcode", ".scad", ".svg", ".srt", ".tex", ".rst"}
KINDS = {  # "find my spreadsheets"
    "document": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md"},
    "spreadsheet": {".xls", ".xlsx", ".ods", ".csv"},
    "presentation": {".ppt", ".pptx", ".odp"},
    "picture": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".bmp", ".tif", ".tiff", ".svg"},
    "music": {".mp3", ".flac", ".ogg", ".wav", ".m4a", ".opus"},
    "video": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "pdf": {".pdf"},
    "archive": {".zip", ".7z", ".tar", ".gz", ".rar"},
    "3d model": {".stl", ".3mf", ".obj", ".step", ".stp", ".scad", ".gcode"},
}
SECRET_SUFFIXES = {".kdbx", ".kdb", ".pem", ".key", ".p12", ".pfx", ".gpg", ".asc", ".keystore", ".jks", ".ovpn"}
SECRET_WORDS = ("password", "passwd", "id_rsa", "id_ed25519", "id_ecdsa", "wallet", "seed phrase", "recovery code",
                "2fa", "backup codes", "private key")
SKIP_DIRS = {"node_modules", "__pycache__", "venv", ".venv", "site-packages", "$recycle.bin", "appdata"}
PLACE_NAMES = ("desktop", "documents", "downloads", "pictures", "music", "videos", "home")

_focus: dict[str, Path] = {}
_focus_lock = threading.Lock()


class FileProblem(ValueError):
    """Why she can't do that with a file, in words said back to him."""


# ------------------------------------------------------------------ where she may reach


def home() -> Path:
    """His home folder (on MIA OS her runtime runs as him, so this is his)."""
    return Path.home()


def _user_dirs(home_dir: Path) -> dict[str, Path]:
    """The desktop's own names for his folders, from ~/.config/user-dirs.dirs (XDG_DOCUMENTS_DIR="$HOME/Documents");
    the usual English names where it says nothing."""
    found = {name: home_dir / name.capitalize() for name in PLACE_NAMES if name != "home"}
    if sys.platform == "win32" and home_dir == Path.home():  # Explorer's folders belong to the real home only
        found.update(_windows_folders())
        return found
    config = home_dir / ".config" / "user-dirs.dirs"
    try:
        text = config.read_text(encoding="utf-8")
    except OSError:
        return found
    for key, value in re.findall(r'^XDG_([A-Z]+)_DIR="([^"]*)"', text, re.MULTILINE):
        name = key.lower()
        if name in found:
            found[name] = Path(value.replace("$HOME", str(home_dir)))
    return found


WINDOWS_FOLDERS = {"desktop": "Desktop", "documents": "Personal", "pictures": "My Pictures", "music": "My Music",
                   "videos": "My Video", "downloads": "{374DE290-123F-4565-9164-39C4925E467B}"}


def _windows_folders() -> dict[str, Path]:
    """Where Windows really keeps his folders (a Desktop moved into OneDrive, a Documents on another drive), from
    Explorer's own User Shell Folders; only the ones that exist."""
    found: dict[str, Path] = {}
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
            for name, value_name in WINDOWS_FOLDERS.items():
                try:
                    value, _ = winreg.QueryValueEx(key, value_name)
                except OSError:
                    continue
                path = Path(os.path.expandvars(str(value)))
                if path.is_dir():
                    found[name] = path
    except OSError:
        pass
    return found


PC_DISK_ROOT = Path("/run/mia-pc")  # where the system helper opens one of the PC's own disks he approved
PC_DISK_PREFIX = "/run/mia-pc/"  # the same, as lsblk writes it (Path's str would be backslashed on Windows)


def drives() -> list[Path]:
    """The drives plugged in that he can open: /run/media/<him>/* on Linux (where the desktop mounts them), and any of
    the PC's own disks he opened (PC_DISK_ROOT); on Windows the other lettered drives (a USB stick, an SD card)."""
    if sys.platform.startswith("linux"):
        found = []
        for base in (Path("/run/media") / (os.environ.get("USER") or home().name), PC_DISK_ROOT):
            try:
                found += sorted(p for p in base.iterdir() if p.is_dir() and (base != PC_DISK_ROOT or p.is_mount()))
            except OSError:
                pass
        return found
    if sys.platform == "win32":
        system = (os.environ.get("SystemDrive") or "C:").upper()
        return [Path(f"{letter}:\\") for letter in "DEFGHIJKLMNOPQRSTUVWXYZ"
                if f"{letter}:" != system and Path(f"{letter}:\\").exists()]
    return []


LSBLK_COLUMNS = "PATH,TYPE,FSTYPE,RM,TRAN,MOUNTPOINTS,LABEL,SIZE"


def _shown_mounted(node: dict) -> bool:
    """Pure logic. Whether lsblk shows this device or anything in it mounted outside PC_DISK_ROOT (her own drive)."""
    here = [m for m in (node.get("mountpoints") or []) if m and not str(m).startswith(PC_DISK_PREFIX)]
    return bool(here) or any(_shown_mounted(child) for child in node.get("children") or [])


def pc_disks_from(lsblk_json: str) -> list[dict]:
    """Pure logic. The PC's own disks from `lsblk --json -o LSBLK_COLUMNS`: each with a filesystem, on a disk that
    isn't her drive (nothing on it mounted) and isn't removable or USB. Each: device, label, size, filesystem, whether
    it's open now, and `locked` for one BitLocker keeps shut. lsblk's paths are compared as it writes them
    (PC_DISK_PREFIX), so the same answer on any machine. The system helper decides again for itself."""
    import json

    try:
        disks = json.loads(lsblk_json).get("blockdevices") or []
    except (ValueError, AttributeError):
        return []
    found = []
    for disk in disks:
        if _shown_mounted(disk) or disk.get("rm") in (True, "1", 1) or (disk.get("tran") or "") == "usb":
            continue
        for node in [disk] + list(disk.get("children") or []):
            kind = (node.get("fstype") or "").lower()
            if not kind or kind in ("crypto_luks", "swap", "linux_raid_member", "lvm2_member"):
                continue
            found.append({"device": node.get("path") or "", "label": node.get("label") or "",
                          "size": node.get("size") or "", "filesystem": kind, "locked": kind == "bitlocker",
                          "open": any(str(m or "").startswith(PC_DISK_PREFIX)
                                      for m in node.get("mountpoints") or [])})
    return found


def pc_disks(run: Callable = subprocess.run) -> list[dict]:
    """The PC's own disks (`pc_disks_from`), on Linux; [] elsewhere (on Windows every drive is already his)."""
    if not sys.platform.startswith("linux"):
        return []
    try:
        done = run(["lsblk", "--json", "-o", LSBLK_COLUMNS], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return []
    return pc_disks_from(done.stdout or "")


def places(home_dir: Optional[Path] = None, plugged: Optional[list[Path]] = None) -> dict[str, Path]:
    """Every place she knows by name: his home, his user folders and each drive by its name or letter ("Ventoy",
    "e"), on Windows or Linux."""
    home_dir = home_dir or home()
    found = {"home": home_dir, **_user_dirs(home_dir)}
    for drive in (drives() if plugged is None else plugged):
        found[(drive.name or str(drive)).rstrip("\\/").lower().rstrip(":")] = drive  # "ventoy", "d" (also off Windows)
    return found


def roots(home_dir: Optional[Path] = None, plugged: Optional[list[Path]] = None) -> list[Path]:
    """Where she may reach at all: his home and the drives plugged in."""
    home_dir = home_dir or home()
    return [home_dir.resolve()] + [d.resolve() for d in (drives() if plugged is None else plugged)]


def secret_name(path: Path) -> bool:
    """Pure logic. Whether a file's name or kind says it holds secrets (keys, certificates, password databases,
    wallets): never read, written, moved or opened by her."""
    name = path.name.lower()
    return path.suffix.lower() in SECRET_SUFFIXES or any(word in name for word in SECRET_WORDS) or name == ".env"


def _forbidden_roots() -> list[Path]:
    """MIA's own home and code: changed only through her stores."""
    from core.data_root import CODE_ROOT, HOME

    return [Path(HOME).resolve(), Path(CODE_ROOT).resolve()]


def _inside(path: Path, folder: Path) -> bool:
    """Pure logic. Whether `path` is `folder` or under it."""
    try:
        path.relative_to(folder)
        return True
    except ValueError:
        return False


def check(path: Path, allowed: Optional[list[Path]] = None, forbidden: Optional[list[Path]] = None) -> Path:
    """The resolved path when she may reach it, else FileProblem saying why. Hidden names, MIA's own folders, secret
    files and anything outside his home and drives are refused."""
    resolved = Path(path).expanduser().resolve()
    allowed = roots() if allowed is None else allowed
    forbidden = _forbidden_roots() if forbidden is None else forbidden
    base = next((r for r in allowed if _inside(resolved, r)), None)
    if base is None:
        raise FileProblem("That's outside your home folder and your drives, so I leave it alone.")
    if any(_inside(resolved, f) for f in forbidden):
        raise FileProblem("That's my own folder: I change my records through my own pages, so undo keeps working.")
    if any(part.startswith(".") or part.lower() == "appdata" for part in resolved.relative_to(base).parts):
        raise FileProblem("That's a hidden file or folder (settings and keys live there), so I leave it alone.")
    if secret_name(resolved):
        raise FileProblem("That file looks like it holds passwords or keys, so I don't touch it.")
    return resolved


# ------------------------------------------------------------------ the folder she's working in


def focus(person: Optional[str]) -> Path:
    """The folder she's working in for this person: the last one she listed or opened, else his home."""
    with _focus_lock:
        return _focus.get(person or "", home())


def set_focus(person: Optional[str], folder: Path) -> None:
    """Remembers the folder she's working in, so "open the second one" or "rename it" means there."""
    with _focus_lock:
        _focus[person or ""] = Path(folder)


def resolve(words: str, person: Optional[str] = None, base: Optional[Path] = None,
            known: Optional[dict[str, Path]] = None) -> Path:
    """The path he means: a place's name ("Downloads"), a place and more ("Documents/taxes/2026.pdf"), a full path, or
    a name inside the folder she's working in. Checked (`check`) before it's returned when it exists; a new path's
    folder is checked instead."""
    text = str(words or "").strip().strip('"').strip("'")
    if not text:
        raise FileProblem("Which file or folder? Say its name or where it is.")
    known = places() if known is None else known
    parts = re.split(r"[\\/]", text, maxsplit=1)
    head = re.sub(r"^(?:the |my )?(?:drive|usb stick|stick) ", "", parts[0].strip().lower()).rstrip(":")
    head = {"my documents": "documents", "my downloads": "downloads", "my desktop": "desktop", "my pictures":
            "pictures", "photos": "pictures", "my music": "music", "my videos": "videos", "~": "home",
            "my home": "home", "home folder": "home"}.get(head, head)
    candidate = Path(text).expanduser()
    if candidate.is_absolute():
        path = candidate
    elif head in known:
        path = known[head] / parts[1] if len(parts) > 1 and parts[1] else known[head]
    else:
        path = (base or focus(person)) / text
    if path.exists():
        return check(path)
    check(path.parent)
    return path.resolve()


def locate(words: str, person: Optional[str] = None, known: Optional[dict[str, Path]] = None) -> Path:
    """An existing file or folder he means: where he said, else the one thing of that name under the place he said
    (or the folder she's working in, else his home): "START_HERE.txt on drive D" finds D:/mia/START_HERE.txt. Several
    of that name, or none, says so (FileProblem) rather than guessing."""
    path = resolve(words, person, known=known)
    if path.exists():
        return path
    known = places() if known is None else known
    start = next((p for p in [path.parent, *path.parents] if p.exists()), focus(person))
    try:
        start = check(start)
    except FileProblem:
        start = focus(person)
    name = path.name.lower()
    hits, seen = [], 0
    for folder, dirs, names in os.walk(start):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in SKIP_DIRS]
        hits += [Path(folder) / n for n in names + dirs if n.lower() == name]
        seen += len(names) + len(dirs)
        if len(hits) > 5 or seen > FIND_VISITS:
            break
    hits = [h for h in hits if visible(h)]
    if len(hits) == 1:
        return check(hits[0])
    if not hits:
        raise FileProblem(f"I don't see {path.name} there.")
    raise FileProblem(f"There are {len(hits)} called {path.name}: " + "; ".join(str(h) for h in hits[:5]) +
                      ". Which one?")


# ------------------------------------------------------------------ reading


def _size(n: int) -> str:
    """Pure logic. A file's size in words: 512 bytes, 12 KB, 3.4 MB, 1.2 GB."""
    for unit, scale in (("GB", 1 << 30), ("MB", 1 << 20), ("KB", 1 << 10)):
        if n >= scale:
            value = n / scale
            return f"{value:.1f} {unit}" if value < 10 else f"{value:.0f} {unit}"
    return f"{n} bytes"


def _when(ts: float, today: Optional[datetime] = None) -> str:
    """Pure logic. When a file changed: "today 14:02", "yesterday", "on Dec 3", "on Dec 3, 2025"."""
    when = datetime.fromtimestamp(ts)
    today = today or datetime.now()
    days = (today.date() - when.date()).days
    if days == 0:
        return f"today {when:%H:%M}"
    if days == 1:
        return "yesterday"
    return f"on {when:%b} {when.day}" + (f", {when.year}" if when.year != today.year else "")


def visible(path: Path) -> bool:
    """Whether she shows a file in a listing: not hidden, not a secret, not a system folder."""
    name = path.name
    return not name.startswith(".") and not secret_name(path) and name.lower() not in SKIP_DIRS \
        and name.lower() not in {"desktop.ini", "thumbs.db"}


def listing(folder: Path, limit: int = LIST_LIMIT) -> dict:
    """A folder's folders and files, folders first, newest first within each: name, size, changed (words), and how
    many there are in all."""
    folders, files = [], []
    try:
        entries = list(folder.iterdir())
    except OSError as problem:
        raise FileProblem(f"I couldn't open {folder.name or folder}: {problem.strerror or problem}.") from problem
    for entry in entries:
        if not visible(entry):
            continue
        try:
            stat = entry.stat()
        except OSError:
            continue
        row = {"name": entry.name, "changed": stat.st_mtime}
        if entry.is_dir():
            folders.append(row)
        else:
            files.append({**row, "size": stat.st_size})
    folders.sort(key=lambda r: r["changed"], reverse=True)
    files.sort(key=lambda r: r["changed"], reverse=True)
    return {"folders": folders[:limit], "files": files[:max(0, limit - min(len(folders), limit))],
            "folder_count": len(folders), "file_count": len(files)}


def find(words: str, start: Path, kind: str = "", within_days: int = 0, limit: int = FIND_LIMIT,
         visits: int = FIND_VISITS, now: Optional[float] = None) -> dict:
    """Files under `start` whose names hold every one of the words (any order), of a kind ("spreadsheet", "pdf")
    and changed in the last days when asked, newest first; skips hidden and system folders. Says when it stopped
    early (`stopped`)."""
    wanted = [w for w in re.split(r"[\s_\-.]+", str(words or "").lower()) if w]
    suffixes = KINDS.get(str(kind or "").strip().lower().rstrip("s"), KINDS.get(str(kind or "").strip().lower()))
    since = ((now or datetime.now().timestamp()) - within_days * 86400) if within_days else 0
    found, seen, stopped = [], 0, False
    for folder, dirs, names in os.walk(start):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in SKIP_DIRS]
        for name in names:
            seen += 1
            if seen > visits:
                stopped = True
                break
            low = name.lower()
            path = Path(folder) / name
            if name.startswith(".") or secret_name(path):
                continue
            if wanted and not all(w in low for w in wanted):
                continue
            if suffixes and path.suffix.lower() not in suffixes:
                continue
            try:
                stat = path.stat()
            except OSError:
                continue
            if since and stat.st_mtime < since:
                continue
            found.append({"path": path, "changed": stat.st_mtime, "size": stat.st_size})
        if stopped:
            break
    found.sort(key=lambda r: r["changed"], reverse=True)
    return {"files": found[:limit], "count": len(found), "stopped": stopped}


def read_text(path: Path, limit: int = READ_LIMIT) -> dict:
    """A file's text to talk about: `text`, `title`, whether it was `cut`, or `note` when it can't be read as text
    (a picture, a Word file, something binary)."""
    from core.document_text import READABLE_SUFFIXES, extract

    if path.is_dir():
        raise FileProblem(f"{path.name} is a folder.")
    suffix = path.suffix.lower()
    if suffix in READABLE_SUFFIXES and suffix not in {".txt", ".md", ".markdown", ".csv"}:
        document = extract(path)
        if not document.readable:
            return {"text": "", "note": document.note}
        text, title = document.text.strip(), document.title
    elif suffix in TEXT_LIKE or not suffix:
        try:
            data = path.read_bytes()[: limit * 4 + 4]
        except OSError as problem:
            raise FileProblem(f"I couldn't read {path.name}: {problem.strerror or problem}.") from problem
        if b"\x00" in data[:2048]:
            return {"text": "", "note": "It isn't a text file."}
        text, title = data.decode("utf-8", errors="replace").strip(), None
    else:
        return {"text": "", "note": f"I can't read {suffix} files as text yet; I can open it in its app."}
    return {"text": text[:limit], "title": title, "cut": len(text) > limit}


# ------------------------------------------------------------------ changing (each kept for "undo that")


def _keep_for_undo(*paths: Path) -> None:
    """Keeps each file's bytes (or that it didn't exist) in the change being recorded, so undo puts it back."""
    from core import undo_log

    for path in paths:
        undo_log.before_write(Path(path))


def _wrote(*paths: Path) -> None:
    """Notes what each file holds now, for the read-back after a change."""
    from core import undo_log

    for path in paths:
        undo_log.after_write(Path(path))


def _writable_text(path: Path) -> None:
    """Refuses a file she shouldn't write as text: only text kinds."""
    if path.suffix.lower() not in TEXT_LIKE:
        raise FileProblem(f"I only write text files ({path.suffix or 'no ending'} isn't one); I can open it in its app.")


def write_text(path: Path, text: str, mode: str = "create", find_text: str = "", replace_text: str = "") -> str:
    """Writes a text file: `create` (a new file; refuses one that exists), `replace` (all of it), `append` (at the
    end), or `edit` (every `find_text` becomes `replace_text`). Its old bytes are kept for undo first. Returns what
    happened, in words."""
    _writable_text(path)
    exists = path.exists()
    if mode == "create" and exists:
        raise FileProblem(f"There's already a {path.name}. Say if I should replace it or add to it.")
    if mode in {"replace", "append", "edit"} and not exists:
        raise FileProblem(f"There's no {path.name} there.")
    old = ""
    if exists:  # read exactly as it is: its own line endings stay (newline="")
        with open(path, encoding="utf-8", errors="replace", newline="") as handle:
            old = handle.read()
    if mode == "edit":
        if not find_text:
            raise FileProblem("What should I change in it?")
        count = old.count(find_text)
        if not count:
            raise FileProblem(f"I don't see \"{find_text[:60]}\" in {path.name}.")
        new = old.replace(find_text, replace_text)
        said = f"Changed {count} place{'s' if count != 1 else ''} in {path.name}."
    elif mode == "append":
        ending = "\r\n" if "\r\n" in old else "\n"  # the file's own line ending
        new = old + ("" if not old or old.endswith("\n") else ending) + text.replace("\r\n", "\n").replace("\n", ending)
        said = f"Added to the end of {path.name}."
    else:
        new = text
        said = f"{'Replaced what was in' if exists else 'Made'} {path.name}."
    if len(new.encode("utf-8")) > WRITE_LIMIT:
        raise FileProblem("That's more than I write into one file at a time.")
    _make_folders(path.parent)
    _keep_for_undo(path)
    _plain_write(path, new)
    _wrote(path)
    return said + " Say \"undo that\" to put it back."


def _plain_write(path: Path, text: str) -> None:
    """Writes his file whole or not at all (a temporary file beside it, then a rename), exactly as given. Not
    core.atomic_write: that seals a file named like one of MIA's own stores and keeps `.prev` copies, neither of which
    belongs in his folders."""
    temporary = path.with_name(f".{path.name}.mia-writing")
    try:
        with open(temporary, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _make_folders(folder: Path) -> None:
    """Makes a folder and any missing above it, each noted for undo (core/undo_log.made_dir), which removes them
    again when they're empty."""
    from core import undo_log

    missing = [p for p in [folder, *folder.parents] if not p.exists()]
    folder.mkdir(parents=True, exist_ok=True)
    for made in reversed(missing):  # outermost first
        undo_log.made_dir(made)


def make_folder(path: Path) -> str:
    """Makes a folder (and any missing above it); undo removes it while it's still empty."""
    if path.exists():
        raise FileProblem(f"There's already a {path.name} there.")
    _make_folders(path)
    return f"Made the folder {path.name}."


def _too_big_for_undo(path: Path) -> bool:
    """Whether a file is too big to keep its bytes for undo (moved only with his yes)."""
    try:
        return path.stat().st_size >= UNDO_LIMIT
    except OSError:
        return True


def move_file(source: Path, target: Path) -> str:
    """Moves or renames one file, kept for undo (its bytes at the old place, and that the new place was empty).
    A folder, or a file too big to keep, raises NeedsYes: that goes through an approval card."""
    if source.is_dir():
        raise NeedsYes("computer.move_folder")
    if target.is_dir():
        target = target / source.name
    if target.exists():
        raise FileProblem(f"There's already a {target.name} there; I won't write over it.")
    if _too_big_for_undo(source):
        raise NeedsYes("computer.move_folder")
    _make_folders(target.parent)
    _keep_for_undo(source, target)
    shutil.move(str(source), str(target))
    _wrote(target)
    where = "Renamed" if source.parent == target.parent else "Moved"
    return f"{where} {source.name} to {target.name if where == 'Renamed' else target.parent.name + '/' + target.name}."


MANY_LIMIT = 200  # files one "move all the PDFs" takes at once


def matching(folder: Path, words: str = "", kind: str = "") -> list[Path]:
    """The files directly in a folder (not in folders below) whose names hold every one of the words and are of the
    kind ("pdf", "pictures", an ending like "csv"), oldest first, skipping hidden and secret ones."""
    wanted = [w for w in re.split(r"[\s_\-.]+", str(words or "").lower()) if w]
    kind = str(kind or "").strip().lower()
    suffixes = KINDS.get(kind) or KINDS.get(kind.rstrip("s")) or (
        {"." + kind.lstrip(".")} if kind and kind.lstrip(".").isalnum() else None)
    found = []
    for path in folder.iterdir():
        if not path.is_file() or not visible(path):
            continue
        if wanted and not all(w in path.name.lower() for w in wanted):
            continue
        if suffixes and path.suffix.lower() not in suffixes:
            continue
        found.append(path)
    return sorted(found, key=lambda p: p.stat().st_mtime)


def move_many(paths: list[Path], target: Path, copy: bool = False) -> str:
    """Moves (or copies) every one of the files into a folder, each kept for undo in the same change, so one "undo
    that" puts them all back; one already there, or too big to keep for undo, is left and said."""
    if not paths:
        raise FileProblem("There are no files like that there.")
    if len(paths) > MANY_LIMIT:
        raise FileProblem(f"That's {len(paths)} files; I move up to {MANY_LIMIT} at once. Narrow it down a little.")
    if target.exists() and not target.is_dir():
        raise FileProblem(f"{target.name} is a file, not a folder.")
    _make_folders(target)
    done, left = [], []
    for path in paths:
        try:
            (copy_file if copy else move_file)(path, target)
            done.append(path.name)
        except (FileProblem, NeedsYes):
            left.append(path.name)
    verb = "Copied" if copy else "Moved"
    said = f"{verb} {len(done)} file{'s' if len(done) != 1 else ''} into {target.name}"
    said += (": " + ", ".join(done[:8]) + ("..." if len(done) > 8 else "")) if done else ""
    if left:
        said += f". Left {', '.join(left[:5])} (already there, or too big for me to undo)"
    return said + ". Say \"undo that\" to put them back."


def copy_file(source: Path, target: Path) -> str:
    """Copies one file; undo removes the copy."""
    if source.is_dir():
        raise FileProblem("I copy files one at a time for now, not whole folders.")
    if target.is_dir():
        target = target / source.name
    if target.exists():
        raise FileProblem(f"There's already a {target.name} there; I won't write over it.")
    _make_folders(target.parent)
    _keep_for_undo(target)
    shutil.copy2(source, target)
    _wrote(target)
    return f"Copied {source.name} to {target.parent.name}/{target.name}."


class NeedsYes(Exception):
    """The change can't be put back exactly, so it waits for his yes as an approval card of this kind."""

    def __init__(self, kind: str) -> None:
        """Which approval card it needs."""
        super().__init__(kind)
        self.kind = kind


# ------------------------------------------------------------------ opening and the Trash


def _run(argv: list[str]) -> bool:
    """Runs a desktop command that hands the opening on and returns (systemd-run, gio open, open): whether it said it
    worked. The opened app stays open on its own."""
    try:
        done = subprocess.run(argv, capture_output=True, timeout=20, check=False, start_new_session=True,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0


def opener(path: Path, platform: str = sys.platform) -> Optional[list[str]]:
    """Pure logic. The command that opens `path` with the desktop's own opener, in his session on Linux (gio open
    through core/linux_apps.in_session); None on Windows, which opens through os.startfile instead."""
    if platform.startswith("linux"):
        from core.linux_apps import in_session

        return in_session(["gio", "open", str(path)])
    if platform == "darwin":
        return ["open", str(path)]
    if platform == "win32":
        return None
    raise FileProblem("I can't open things on this computer.")


def open_path(path: Path, run: Callable[[list[str]], bool] = _run, platform: str = sys.platform) -> str:
    """Opens a file in the app he'd open it in, or a folder in the file manager, in his desktop session; when his
    session's manager can't take it (systemd-run fails: a test, a developer's session), the opener alone; FileProblem
    when neither did, so she never says she opened something that didn't open."""
    argv = opener(path, platform)
    if argv is None:
        os.startfile(str(path))  # noqa: S606 - Windows' own opener, on a path checked before
    elif not run(argv) and not (argv[0] == "systemd-run" and "--" in argv and run(argv[argv.index("--") + 1:])):
        raise FileProblem(f"I couldn't open {path.name or path}: the desktop didn't take it.")
    return f"Opened {path.name or path}{' in the file manager' if path.is_dir() else ''}."


def _trash(path: Path) -> None:
    """Puts a file or folder in the desktop's Trash (Linux: gio trash; Windows: the Recycle Bin)."""
    if sys.platform.startswith("linux"):
        done = subprocess.run(["gio", "trash", str(path)], capture_output=True, text=True, timeout=60, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if done.returncode != 0:
            raise FileProblem(f"The Trash didn't take it: {done.stderr.strip()[:120]}")
        return
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class SHFILEOPSTRUCTW(ctypes.Structure):
            """The Windows shell's file operation request."""
            _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT), ("pFrom", wintypes.LPCWSTR),
                        ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_uint16), ("fAnyOperationsAborted",
                        wintypes.BOOL), ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]

        op = SHFILEOPSTRUCTW(None, 3, str(path) + "\0\0", None, 0x0040 | 0x0010 | 0x0400 | 0x0004, False, None, None)
        if ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) != 0:
            raise FileProblem("The Recycle Bin didn't take it.")
        return
    raise FileProblem("There's no Trash I can use on this computer.")


def _params_path(params: dict, key: str = "path") -> Path:
    """A card's path, checked again when it runs (it may have changed since it was proposed)."""
    path = check(Path(str(params.get(key) or "")))
    if not path.exists():
        raise FileProblem(f"{path.name} isn't there any more.")
    return path


def _describe_trash(context, params: dict) -> str:
    """The sentence he approves for putting something in the Trash."""
    from core.actions import ActionError

    try:
        path = _params_path(params)
    except FileProblem as problem:
        raise ActionError(str(problem)) from problem
    what = "the folder" if path.is_dir() else "the file"
    return f"Put {what} {path.name} (in {path.parent.name or path.parent}) in the Trash; you can restore it from there"


def _do_trash(context, params: dict) -> str:
    """Puts it in the Trash."""
    path = _params_path(params)
    _trash(path)
    return f"{path.name} is in the Trash."


def _describe_move(context, params: dict) -> str:
    """The sentence he approves for moving or renaming a folder (or a very big file), which undo can't put back."""
    from core.actions import ActionError

    try:
        source = _params_path(params, "source")
        target = check(Path(str(params.get("target") or "")).parent) / Path(str(params.get("target") or "")).name
    except FileProblem as problem:
        raise ActionError(str(problem)) from problem
    if target.exists():
        raise ActionError(f"There's already a {target.name} there.")
    what = "the folder" if source.is_dir() else f"the file ({_size(source.stat().st_size)})"
    verb = "Rename" if source.parent == target.parent else "Move"
    return (f"{verb} {what} {source.name} to {target.name if verb == 'Rename' else str(target)}; "
            "Undo can't put this back, but you can move it back yourself")


def _do_move(context, params: dict) -> str:
    """Moves or renames it."""
    source = _params_path(params, "source")
    raw = Path(str(params.get("target") or ""))
    target = check(raw.parent) / raw.name
    if target.exists():
        raise FileProblem(f"There's already a {target.name} there.")
    shutil.move(str(source), str(target))
    return f"Moved {source.name} to {target}."


def _register() -> None:
    """Adds the two approval cards to the action contract (core/actions.py)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES.update({a.kind: a for a in (
        ActionType("computer.trash", "Put in the Trash", {"path": "the file or folder, as a full path"},
                   _describe_trash, _do_trash),
        ActionType("computer.move_folder", "Move it", {"source": "the folder or file, as a full path",
                                                       "target": "where it goes, as a full path with its name"},
                   _describe_move, _do_move),
    )})


_register()
