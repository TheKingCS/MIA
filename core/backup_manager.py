"""
core.backup_manager
=====================

Export/import MIA's config + data directory as a single backup
file, per docs/ROADMAP.md milestone 2.7. Optionally passphrase-encrypted
via core/secrets_manager.py.

A restore chosen while MIA runs (2026-11-10) is checked by
`schedule_restore()` and kept, opened, as `restore_pending.zip`;
`apply_pending_restore()` restores it at the next start, before the
config or any store is built, so no running store can save its old
contents over the restored files. Nightly backups: core/auto_backup.py.

File format:
    - Unencrypted: the raw zip bytes, completely unmodified — a plain
      backup is a genuinely standard zip file, openable with any zip
      tool (unzip, Windows Explorer, etc.), not just this codebase.
    - Encrypted: b"MIAB1" + secrets_manager.encrypt_bytes(zip_bytes, passphrase).
      An encrypted blob isn't a valid zip on its own regardless, so
      prepending a marker there costs nothing — and it's what lets
      restore (and the GUI, via is_backup_encrypted()) tell a
      passphrase is needed without depending on the file's extension,
      which a user could rename.
    (An earlier version prepended the same marker to plain backups
    too, for a uniform format — but that broke `unzip` and other
    standard tools, which choke on leading bytes before the zip
    signature. Not worth it for files meant to be tool-compatible.)

The zip itself contains:
    - manifest.json    — {"app": "M.I.A.", "manifest_version": 1, "created_at": ...}
    - config.json      — a copy of config/config.json
    - data/...          — a full copy of the data/ directory tree
    - content/<name>/... — real user-generated content that lives
      OUTSIDE data/ (see "External content directories" below)

Restoring is a destructive operation — it overwrites the live
config/config.json and replaces the entire data/ directory (and every
external content directory it covers) with the backup's contents.
This module performs that unconditionally when asked; confirming with
the user is the GUI layer's job (see modules/settings/module.py), the
same division of responsibility as core/module_manager.py's install
vs. the Modules screen's confirmation dialogs.

**External content directories (2026-09-14, a real stabilization
gap found and fixed)**: trip photos (`core.trip_manager`), trail maps
(`core.trail_map_library`), MIA Lite field captures
(`core.lite_capture_manager`), homestead snapshot imports
(`core.homestead_manager`), financial snapshot imports
(`core.finance_manager`), and maintenance asset documents
(`core.maintenance_manager`, the one entry with no configurable
override at all — always the one fixed path) all resolve to a real
directory OUTSIDE `data/` — `data/`'s own `rglob("*")` walk above
never touched any of them, so a backup taken before this pass silently
excluded real, often-irreplaceable content (trip photos, pending field
voice notes, imported snapshot files, maintenance receipts/manuals)
while faithfully covering every JSON record about them. Found by
checking each manager's actual `_resolve_*_path()`/default constant
against what `_build_zip_bytes()` actually walks, not assumed safe —
the first pass at this fix only caught three of the six real
directories, found by re-checking the full list of top-level project
folders rather than trusting the first sweep was exhaustive.
`create_backup()`/`restore_backup()` now take an optional `config`
parameter (a `core.config_manager.ConfigManager`, or anything duck-
typing `.get(key, default)`) used ONLY to resolve these directories
the same way their owning managers do — `None` (the default, every
pre-existing call site unaffected) means "skip external content," not
"error," so this stays fully backward compatible. `modules/settings/
module.py`'s real Backup/Restore buttons
now pass `self.context.config` for full coverage.
"""

from __future__ import annotations

from core.data_root import CONFIG_DIR, DATA_DIR, HOME, home_dir

import io
import json
import os
import shutil
import tempfile
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.logger import get_logger
from core.secrets_manager import SecretsError, decrypt_bytes, encrypt_bytes

log = get_logger(__name__)

_CONFIG_FILE = CONFIG_DIR / "config.json"  # where ConfigManager keeps it: MIA_HOME, else the code's folder (D-013)
_DATA_DIR = DATA_DIR

_MAGIC = b"MIAB1"
_MANIFEST_VERSION = 1

# External content directories — each (config key, default path, archive
# name under "content/") mirrors the exact resolution logic its owning
# manager uses (core.trip_manager._resolve_photo_root_path(),
# core.trail_map_library's own resolver, core.lite_capture_manager's
# capture_folder_path property) — kept as literals here rather than
# importing those modules, since backup_manager.py stays a dependency-
# light filesystem/zip utility otherwise. If any of those managers' own
# default folder name or config key ever changes, this list needs the
# matching update — there's no other coupling enforcing that today.
_DEFAULT_TRIP_PHOTOS_DIR = home_dir("trip_photos")
_DEFAULT_TRAIL_MAPS_DIR = home_dir("trail_maps")
_DEFAULT_LITE_CAPTURES_DIR = home_dir("lite_captures")
_DEFAULT_HOMESTEAD_SNAPSHOTS_DIR = home_dir("homestead_snapshots")
_DEFAULT_FINANCIAL_SNAPSHOTS_DIR = home_dir("financial_snapshots")
_DEFAULT_MAINTENANCE_DOCUMENTS_DIR = home_dir("maintenance_documents")
# `config key` is None for a directory with no configurable override
# at all (core.maintenance_manager._DOCUMENT_ROOT is always this exact
# path) — always resolves to its default, see _resolve_external_content_dirs.
_EXTERNAL_CONTENT_DIRS = (
    ("trips.photo_root_path", _DEFAULT_TRIP_PHOTOS_DIR, "trip_photos"),
    ("maps.trail_map_root_path", _DEFAULT_TRAIL_MAPS_DIR, "trail_maps"),
    ("lite_capture.import_folder", _DEFAULT_LITE_CAPTURES_DIR, "lite_captures"),
    ("homestead.snapshot_import_folder", _DEFAULT_HOMESTEAD_SNAPSHOTS_DIR, "homestead_snapshots"),
    ("finance.snapshot_import_folder", _DEFAULT_FINANCIAL_SNAPSHOTS_DIR, "financial_snapshots"),
    (None, _DEFAULT_MAINTENANCE_DOCUMENTS_DIR, "maintenance_documents"),
)


def _mark_restored(config_file: Path) -> None:
    """Notes in the restored config when this restore happened (`sync.restored_at`), so each phone's next sync takes
    the computer's copies first instead of merging its older ones in (core/sync.py, REQ-IMP-005). Never raises."""
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
        data.setdefault("sync", {})["restored_at"] = datetime.now().isoformat(timespec="seconds")
        config_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except (OSError, ValueError, AttributeError):
        log.exception("Couldn't note the restore for the phones' sync.")


def _resolve_external_content_dirs(config) -> list[tuple[str, Path]]:
    """(archive_name, real resolved directory) for every external
    content directory config knows how to place — empty if `config`
    is None (the "skip external content" case, see module docstring)."""
    if config is None:
        return []
    resolved = []
    for key, default_dir, archive_name in _EXTERNAL_CONTENT_DIRS:
        configured = config.get(key, "") if key is not None else ""
        resolved.append((archive_name, Path(configured) if configured else default_dir))
    return resolved


class BackupError(Exception):
    """Raised internally for failures surfaced back to callers as a result object."""


@dataclass
class BackupResult:
    """How a backup went: whether it passed, the errors if not, the file it was written to, and the files left out
    because another program held them locked (`skipped`, archive names)."""
    passed: bool
    errors: list[str] = field(default_factory=list)
    destination: Optional[Path] = None
    skipped: list[str] = field(default_factory=list)  # files that couldn't be read (locked by another program)


@dataclass
class RestoreResult:
    """How a restore went: whether it passed, and the errors if not."""
    passed: bool
    errors: list[str] = field(default_factory=list)


def is_backup_encrypted(path: Path) -> bool:
    """
    Peek at a backup file's header to tell whether it needs a
    passphrase, without reading/decrypting the whole file. Returns
    False for anything that isn't a recognized MIA backup at all —
    callers should rely on restore_backup()'s own validation for that;
    this is only for deciding whether to show a passphrase prompt.
    """
    try:
        with path.open("rb") as f:
            header = f.read(len(_MAGIC))
    except OSError:
        return False
    return header == _MAGIC


def _in_browser_profile(relative: Path) -> bool:
    """Pure logic. Whether a path under data/ is inside a browser profile (core/browser: profiles/<id>/browser/profile,
    browser/<person>/profile). Those are left out of a backup (2026-12-12): Edge holds their files locked while it
    runs, which failed every nightly backup with the everyday browser open (DEC-0196), and their saved sign-ins are
    sealed to this Windows account, so they couldn't be restored anywhere else; a restore keeps the live ones."""
    parts = relative.parts
    return "browser" in parts and "profile" in parts[parts.index("browser") + 1:]


def _browser_profiles(data_dir: Path) -> list[Path]:
    """The browser profile folders under `data_dir`, as paths relative to it (outermost only)."""
    if not data_dir.exists():
        return []
    found = sorted(p.relative_to(data_dir) for p in data_dir.rglob("profile")
                   if p.is_dir() and _in_browser_profile(p.relative_to(data_dir)))
    return [p for p in found if not any(q != p and q in p.parents for q in found)]


def _put_back_browser_profiles(kept: Optional[Path], live_profiles: list[Path]) -> None:
    """The live browser profiles a restore set aside, moved back into data/ (over any an older backup brought); the
    holding folder is removed only once it's empty, so a failure leaves them there, logged, never deleted."""
    if kept is None:
        return
    for relative in live_profiles:
        held = kept / relative
        if not held.exists():
            continue
        try:
            if (_DATA_DIR / relative).exists():
                shutil.rmtree(_DATA_DIR / relative)
            (_DATA_DIR / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(held), str(_DATA_DIR / relative))
        except OSError:
            log.exception("A browser profile set aside for the restore is still in %s", held)
    if not any(p.is_file() for p in kept.rglob("*")):
        shutil.rmtree(kept, ignore_errors=True)


def create_backup(destination_path: Path, passphrase: Optional[str] = None, config=None) -> BackupResult:
    """Build a backup archive at destination_path, encrypted if `passphrase` is given.
    `config` resolves external content directories (trip photos, trail
    maps, lite captures) to include — omit to back up config+data only,
    same as before this parameter existed. The browser profiles are left
    out, and a locked file is left out and named in the result's
    `skipped` (logged) instead of failing the backup (2026-12-12)."""
    destination_path = Path(destination_path)

    skipped: list[str] = []
    try:
        zip_bytes = _build_zip_bytes(config, skipped)
    except OSError as exc:
        return BackupResult(passed=False, errors=[f"Could not read config/data to back up: {exc}"])

    try:
        with destination_path.open("wb") as f:
            if passphrase:
                f.write(_MAGIC)
                f.write(encrypt_bytes(zip_bytes, passphrase))
            else:
                f.write(zip_bytes)
    except OSError as exc:
        return BackupResult(passed=False, errors=[f"Could not write backup file: {exc}"])

    log.info("Created backup at %s%s", destination_path, " (encrypted)" if passphrase else "")
    if skipped:
        log.warning("The backup left out %d file(s) another program held open, the first %s", len(skipped), skipped[0])
    return BackupResult(passed=True, destination=destination_path, skipped=skipped)


def _build_zip_bytes(config=None, skipped: Optional[list] = None) -> bytes:
    """The whole backup as zip bytes, in memory: a manifest (app, manifest version, when), config.json (an empty one,
    meaning the defaults, when no setting was ever saved, so the backup still restores), everything under data/ (as
    data/...) but the browser profiles (`_in_browser_profile`), and each external content folder the config names (as
    content/<name>/...). A file another program holds locked is left out and its name added to `skipped` (2026-12-12:
    one locked file had failed the whole backup); config.json that can't be read still fails it."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        manifest = {
            "app": "M.I.A.",
            "manifest_version": _MANIFEST_VERSION,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))

        if _CONFIG_FILE.exists():
            zf.write(_CONFIG_FILE, arcname="config.json")
        else:  # a MIA that has never saved a setting runs on the defaults: an empty config restores exactly that
            zf.writestr("config.json", "{}")

        def add(file_path: Path, arcname: str) -> None:
            """One file into the archive; a locked one is noted in `skipped` instead."""
            try:
                zf.write(file_path, arcname=arcname)
            except PermissionError:
                if skipped is not None:
                    skipped.append(arcname)

        if _DATA_DIR.exists():
            for file_path in _DATA_DIR.rglob("*"):
                relative = file_path.relative_to(_DATA_DIR)
                if file_path.is_file() and not _in_browser_profile(relative):
                    add(file_path, "data/" + str(relative))

        for archive_name, content_dir in _resolve_external_content_dirs(config):
            if content_dir.exists():
                for file_path in content_dir.rglob("*"):
                    if file_path.is_file():
                        add(file_path, f"content/{archive_name}/" + str(file_path.relative_to(content_dir)))

    return buffer.getvalue()


def restore_backup(source_path: Path, passphrase: Optional[str] = None, config=None) -> RestoreResult:
    """
    Restore config/config.json, the data/ directory, and (when `config`
    is given) every external content directory from a backup file
    created by create_backup(). Destructive: replaces each live
    location with the backup's contents. Extracts into a staging
    temp directory first and validates it before touching anything
    live, so a bad/corrupt/wrong-passphrase backup can't leave a
    half-restored mess. A backup taken before external content
    directories existed simply has no "content/" members — restoring
    one just leaves those directories untouched, not an error. The
    same applies if a directory was genuinely empty at backup time
    (zip archives don't record empty directories, so this case is
    indistinguishable from "predates the feature") — restore favors
    never wiping real content over faithfully reproducing "this was
    empty," the safer default for a destructive operation. What
    couldn't be read is cleared (core/data_recovery.recovered). The
    restored config notes when (`sync.restored_at`, `_mark_restored`), so a
    linked phone's next sync takes this computer's copies (REQ-IMP-005).
    The live browser profiles, which backups leave out, are set aside and
    put back (`_put_back_browser_profiles`), never replaced or lost.
    """
    source_path = Path(source_path)

    try:
        raw = source_path.read_bytes()
    except OSError as exc:
        return RestoreResult(passed=False, errors=[f"Could not read '{source_path}': {exc}"])

    if raw.startswith(_MAGIC):
        if not passphrase:
            return RestoreResult(passed=False, errors=["This backup is encrypted — a passphrase is required."])
        try:
            zip_bytes = decrypt_bytes(raw[len(_MAGIC):], passphrase)
        except SecretsError as exc:
            return RestoreResult(passed=False, errors=[str(exc)])
    else:
        # No magic prefix means "not encrypted" — a plain backup is
        # just a raw zip, so there's nothing to strip. Whether it's
        # actually a MIA backup (vs. an unrelated file) is checked
        # below via the zip-open + manifest.json checks.
        zip_bytes = raw

    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        return RestoreResult(passed=False, errors=["Backup contents are not a valid archive (corrupted?)."])

    if "manifest.json" not in zf.namelist():
        return RestoreResult(passed=False, errors=["Not a MIA backup file (missing manifest)."])

    staging_dir = Path(tempfile.mkdtemp(prefix="mia_restore_staging_"))
    try:
        try:
            safe_extract_zip(zf, staging_dir)
        except BackupError as exc:
            return RestoreResult(passed=False, errors=[str(exc)])

        staged_config = staging_dir / "config.json"
        if not staged_config.exists():
            return RestoreResult(passed=False, errors=["Backup is missing config.json."])

        try:
            json.loads(staged_config.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return RestoreResult(passed=False, errors=[f"Backup's config.json is not valid JSON: {exc}"])

        # Everything validated — now touch the live filesystem.
        _CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(staged_config, _CONFIG_FILE)
        _mark_restored(_CONFIG_FILE)
        from core import data_recovery

        data_recovery.recovered()  # what couldn't be read is back

        staged_data = staging_dir / "data"
        live_profiles = _browser_profiles(_DATA_DIR)  # backups leave them out: the live ones stay (2026-12-12)
        kept = Path(tempfile.mkdtemp(prefix="mia_restore_browser_")) if live_profiles else None
        try:
            for relative in live_profiles:
                (kept / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(_DATA_DIR / relative), str(kept / relative))
            if _DATA_DIR.exists():
                shutil.rmtree(_DATA_DIR)
            if staged_data.exists():
                shutil.copytree(staged_data, _DATA_DIR)
            else:
                _DATA_DIR.mkdir(parents=True, exist_ok=True)
        finally:
            _put_back_browser_profiles(kept, live_profiles)
        for archive_name, content_dir in _resolve_external_content_dirs(config):
            staged_content = staging_dir / "content" / archive_name
            if not staged_content.exists():
                continue  # backup predates this content dir, or it was genuinely empty
            if content_dir.exists():
                shutil.rmtree(content_dir)
            shutil.copytree(staged_content, content_dir)

    except OSError as exc:
        return RestoreResult(passed=False, errors=[f"Restore failed while writing to disk: {exc}"])
    finally:
        shutil.rmtree(staging_dir, ignore_errors=True)

    log.info("Restored config and data from backup '%s'.", source_path)
    return RestoreResult(passed=True)


# A restore chosen while MIA runs waits here, opened and checked, until the next start (2026-11-10): restoring under
# the running app let any store's next save write its old contents over the restored files.
PENDING_RESTORE = HOME / "restore_pending.zip"  # the person's MIA folder, never the code's when they differ (D-010)


def schedule_restore(source_path: Path, passphrase: Optional[str] = None) -> RestoreResult:
    """Checks a backup the way restore_backup does (readable, the passphrase right, a MIA backup with a valid
    config) and keeps its opened contents as PENDING_RESTORE for apply_pending_restore() at the next start. Nothing
    live is touched now."""
    source_path = Path(source_path)
    try:
        raw = source_path.read_bytes()
    except OSError as exc:
        return RestoreResult(passed=False, errors=[f"Could not read '{source_path}': {exc}"])
    if raw.startswith(_MAGIC):
        if not passphrase:
            return RestoreResult(passed=False, errors=["This backup is encrypted — a passphrase is required."])
        try:
            raw = decrypt_bytes(raw[len(_MAGIC):], passphrase)
        except SecretsError as exc:
            return RestoreResult(passed=False, errors=[str(exc)])
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
        names = zf.namelist()
        config_text = zf.read("config.json").decode("utf-8") if "config.json" in names else None
    except (zipfile.BadZipFile, UnicodeDecodeError):
        return RestoreResult(passed=False, errors=["Backup contents are not a valid archive (corrupted?)."])
    if "manifest.json" not in names:
        return RestoreResult(passed=False, errors=["Not a MIA backup file (missing manifest)."])
    if config_text is None:
        return RestoreResult(passed=False, errors=["Backup is missing config.json."])
    try:
        json.loads(config_text)
    except json.JSONDecodeError as exc:
        return RestoreResult(passed=False, errors=[f"Backup's config.json is not valid JSON: {exc}"])
    tmp = PENDING_RESTORE.with_name(PENDING_RESTORE.name + ".tmp")
    try:
        tmp.write_bytes(raw)
        os.replace(tmp, PENDING_RESTORE)
    except OSError as exc:
        tmp.unlink(missing_ok=True)
        return RestoreResult(passed=False, errors=[f"Could not keep the backup for the restart: {exc}"])
    log.info("Restore from '%s' waits for the next start.", source_path)
    return RestoreResult(passed=True)


def apply_pending_restore() -> Optional[RestoreResult]:
    """At the very start of a boot, before any store or the config is built: restores PENDING_RESTORE if one waits
    (its outside content folders by the config it holds), then removes it. None when nothing waits. A restore that
    fails leaves the file for the log and the next start to try again."""
    if not PENDING_RESTORE.is_file():
        return None
    from core.config_manager import ConfigManager

    result = restore_backup(PENDING_RESTORE, config=ConfigManager())
    if result.passed:
        PENDING_RESTORE.unlink(missing_ok=True)
        log.info("The restore chosen before the restart is done.")
    else:
        log.error("The restore chosen before the restart failed: %s", "; ".join(result.errors))
    return result


def safe_extract_zip(zf: zipfile.ZipFile, target_dir: Path) -> None:
    """
    Extract every member of `zf` into `target_dir`, refusing to write
    outside it. zipfile has sanitized path traversal since Python 3.6,
    but this is cheap, explicit, and matches the same defense-in-depth
    core/module_validator.py already applies to untrusted archives.

    Public (not module-private) because core/expedition_sync.py reuses
    it verbatim for the same "extract an untrusted zip safely" need —
    one implementation, not two.
    """
    target_dir = target_dir.resolve()
    for member in zf.namelist():
        member_path = (target_dir / member).resolve()
        if member_path != target_dir and target_dir not in member_path.parents:
            raise BackupError(f"Refusing to extract unsafe path in archive: {member}")
    zf.extractall(target_dir)
