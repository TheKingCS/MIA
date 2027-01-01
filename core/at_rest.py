"""
core.at_rest
==============

MIA encrypts her own data at rest (DEC-0126, docs/SECURITY.md step 2): the most private stores' files are sealed with
AES-256-GCM under one data key, so a drive read on another computer (a stolen PC, a pulled disk, a backup copied off)
shows nothing but noise.

**Where it happens.** In the one place stores already write through: `core.atomic_write.atomic_write_text` calls
`seal_text`, which seals a file whose name is in `SEALED` and leaves every other file as it was. The matching read is
`open_text` (and `open_bytes`, for sync and export, which want the person's real content): a sealed file is opened, a
plain one is returned as it is, so each store reads both ways while it moves. A store moves the next time it saves.

**The history, a line at a time.** `life_events.jsonl` is appended and never rewritten, so it can't be one envelope:
it's in `LINE_SEALED`, each line sealed as it's appended (`seal_line`) and opened line by line (`open_lines`), plain
lines from before reading as they are and a line that won't open kept as it is, never the whole history lost. It's
sealed because the history repeats what sealed stores keep ("Added a person: ..."). Its older plain lines are sealed
only when the person asks, once, with MIA closed (`seal_history`, `python -m tools.data_key seal --history`).

**The data key.** 32 random bytes, kept in data/.keys/data_key.json, protected the way the system it's on can
(`_own_kind`). On Windows, by DPAPI (`_protect`): tied to the Windows sign-in. On Linux (MIA OS, the Pi), wrapped
under an unlock secret that systemd keeps encrypted for this user on this machine, with the TPM chip where there is
one (`_wrap`, `core/key_unlock.py`). Either way there's nothing to type when MIA starts, and the file is useless
anywhere else. A sealed file names the key it was sealed with (`_kid`); the key file can hold more than one, so a
recovered key (`restore`) opens old files while new ones use the current key. Each entry says how it's protected
(`by`; none means DPAPI), a system opens only its own kind and keeps the others as they are, so one key file can
serve Windows and Linux on a dual boot. Where nothing protects a key (the phone until its Keystore step, a Linux
with no unlock secret made) nothing is sealed: files stay plain and `status()` says so.

**Never losing a file.** Two rules: a file that can't be opened (a key that's gone, a damaged file) is copied aside
(`<name>.unreadable-<time>`) before the error goes up, because a store that can't read its file starts empty and its
next save would replace it; and a key file that exists but won't open (another Windows account, Windows reinstalled)
is never replaced: sealing stops (`status()` reports it, the security log alerts, once no lock is held:
`flush_alerts`) until the recovery key is entered.
And a MIA with no window doesn't start at all over files she can't open (`start_problem`, asked by
`core.runtime`): she'd start those stores empty with no screen to say so.
The recovery key (`recovery_key()`, `python -m tools.data_key recovery`) is the data key written out to keep in a
password manager: with it, the files open on any computer.

Envelope: one text line, ``MIA-SEALED-1:<kid>:<base64(nonce + ciphertext)>``, so a sealed file is still a text file
(sync, undo and backups move it unchanged). The prefix and key id are the GCM associated data.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import base64
import hashlib
import json
import os
import secrets
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

ROOT = Path(__file__).resolve().parent.parent
KEY_DIR = DATA_DIR / ".keys"
KEY_NAME = "data_key.json"
PREFIX = "MIA-SEALED-1:"
_ENTROPY = b"MIA data key (DEC-0126)"
SCRYPT = {"n": 2 ** 17, "r": 8, "p": 1}  # the cost of deriving the wrapping key from the unlock secret (Linux)

# The files sealed, most private first (DEC-0126: moved store by store). A name here is sealed in every folder.
SEALED = frozenset({
    "conversations.json",  # every conversation with MIA
    "chat_projects.json",  # the projects his chats are kept in, and their instructions (2026-12-08)
    "chat_project_files.json",  # the text of the files put in his chat projects (2026-12-08)
    "user_memories.json",  # what she remembers about the person
    "journal_entries.json",  # their notes
    "life_notes.json",  # promises, decisions, ideas set aside
    # stage 2 (2026-11-08): people, money, where they've been, how they live
    "relationships_people.json",  # the people in their life, birthdays, notes
    "relationships_pets.json",
    "financial_snapshots.json",  # net worth, accounts, balances
    "savings_goals.json",  # what he's saving for, how much, and by when (sealed from its first save)
    "insurance.json",  # policies, numbers, coverage
    "gps_tracks.json",  # walks, rides and drives
    "operating_journal.json",  # how they mean to operate, and how they do
    "turn_traces.jsonl",  # what they asked and what she said, turn by turn
    "youtube_key.json",  # his YouTube Data API key (core/youtube_music.py)
    "printers.json",  # his 3D printer's address, serial and access code (core/bambu.py)
    "print_queue.json",  # his print queue: orders' titles, as the business book (core/print_queue.py)
    "brand_kit.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "channel_profit.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "consignment.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "content_library.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "cure_dry.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "engagement.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "event_debriefs.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "festivals.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "listing_links.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "maker_balance.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "maker_classes.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "maker_experiments.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "maker_marketing.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "maker_requests.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "post_results.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "publish_queue.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "square_sales.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "wood_lineage.json",  # the maker business (docs/future/MAKER_BUSINESS_OS_PLAN.md)
    "etsy_key.json",  # his Etsy app's keys and sign-in (core/etsy_api.py)
    # 2026-11-08 (DEC-0129): health is sealed from its first save
    "health.json",  # sleep, doctor and dentist visits, medications, health records
    "id_wallet.json",  # IDs, passports, insurance cards, registrations (their photos are sealed one by one)
    # stage 3 (2026-11-08): the rest of the private personal stores
    "intents.json",  # their reasons: why they do what they do
    "communication_log.json",  # what MIA chose to say to them, or hold back
    "freedom_log.json",  # the freedom fund's balance over time
    "recreation.json",  # games and sports played
    "paths.json",  # learning paths: practice and checks
    "browser_routines.json",  # tasks they showed MIA in her browser
    "living_worlds.json",  # their universes, campaigns and characters (DEC-0134)
    "response_styles.json",  # how they like MIA to answer (DEC-0138)
    "directions.json",  # the standing values they steer by (DEC-0141)
    "connections.json",  # what they said and what it ties into (core/connections.py)
    # 2026-11-08 (DEC-0126, "any remaining personal stores"): the most private of the rest
    "email_drafts.json",  # emails MIA drafted for them
    "places.json",  # the places they keep
    "work_dungeon.json",  # their job, its pay and hours
    "smart_closet.json",  # their clothes and outfits (DEC-0162)
    "world_intel.json",  # what they watch the world for, and what it found (DEC-0170)
    "price_observations.json",  # what they've seen things cost, and where (DEC-0172)
    "focus_sessions.json",  # what they focused on, and how long (DEC-0318)
    "ious.json",  # who owes them money, and how much (DEC-0301)
    "taught_skills.json",  # what they taught her: steps hold their own words and records (DEC-0123)
    "notifications.json",  # what MIA told them
    "workout_exercises.json", "workout_templates.json", "workout_sessions.json",  # their training
    "fitness.json",  # their fitness plan and records
    # 2026-11-08, the rest of their own stores: the game layer, learning, ratings, what MIA made for them
    "reward_shop.json",
    "boss_battles.json",
    "questlines.json",
    "world_map.json",
    "classroom_subjects.json",
    "classroom_courses.json",
    "classroom_lessons.json",
    "answer_ratings.json",
    "creations.json",
    "record_sets.json",
    "online_reminders.json",
    "activity.json",  # the windows he worked in (DEC-0197)
    "recall_index.json",  # his records' vectors (DEC-0210)
    "art.json",
    "loop.json",
    "training_session.json",
    "cooking_session.json",
    "saga_moments.json",
    # 2026-11-08: where MIA stumbled (what was said, redacted) and what they taught her; written whole, so sealable
    "failures.jsonl",
    "failure_state.json",
    "trade_session.json",  # the job or diagnosis being walked through (DEC-0149)
    # 2026-11-20 (WP-04): stores that already read through open_text
    "requirements.json",  # what each project needs
    "shelf.json",  # what he set aside for later
    "step_plans.json",  # plans worked step by step
    "project_plans.json",  # plans made together, then missions (T-0060)
    "inventions.json",  # his homestead tech ideas and their designs (core/inventions.py)
    "teamwork.json",  # a project's workspace and teams
    # 2026-11-20 (WP-04): the household's records, their readers moved to open_text
    "alarms.json",
    "business.json",
    "craft_recipes.json",
    "energy_sources.json",
    "flock.json",
    "grow_lab.json",
    "jobs.json",
    "links.json",
    "maintenance.json",
    "obligations.json",
    "projects.json",
    "tasks.json",
    "trips.json",
    "waypoints.json",
    "business_use.json",
    "component_usage_log.json",
    "components.json",
    "bench_builds.json",  # his builds on My Bench (core/bench_builds.py)
    "insights.json",
    "recommendations.json",
    "inventory_items.json",
    "inventory_usage_log.json",
    "material_usage_log.json",
    "materials.json",
    "product_usage_log.json",
    "products.json",
    "properties.json",
    "scripts.json",
    "expeditions.json",
    "kitchen_recipes.json",
    "kitchen_pantry.json",
    "kitchen_grocery_list.json",
    "kitchen_meal_log.json",
    "kitchen_recipe_user_stats.json",
    "expenses.json",
    "revenue.json",
    "net_worth_history.json",
    "plans.json",
    "sensors.json",
    "capture_proposals.json",
    "homestead_snapshots.json",
    "inbox.json",
    "textbooks.json",
    "calendar_events.json",
    # 2026-11-21 (WP-04): stores kept by functions, tested through their readers
    "capability_gaps.json",
    "good_news_heard.json",
    "good_news_following.json",
    "inbox_mail_state.json",
    "seasons.json",
    # 2026-11-21 (WP-04): stores whose file is a module constant
    "pathway_progress.json",
    "mission_proposals.json",
    "trail_maps.json",
    "missions.json",
    "skill_progress.json",
    "skill_xp_log.json",
    "music_tracks.json",
    "music_playlists.json",
    "recurring_mission_templates.json",
    # 2026-11-21 (WP-04): the vault, the private journal, the data logger, the why checkpoints, sync's game
    "data_logger_readings.json",
    "why_checkpoints.json",
    "password_vault.json",
    "private_journal.json",
    "private_journal_keys.json",
    "game.json",
    # 2026-11-25: what he asked her to watch in his own world (core/condition_watch.py), in his words
    "condition_watches.json",
    "standing_reports.json",  # 2026-11-26: his questions answered on a schedule (core/standing_reports.py)
})
# Sealed a line at a time (2026-11-08): an append-only history, where a whole-file envelope would mean rewriting it
# (CLAUDE.md: never rewrite it). Each line is its own envelope as it's appended (seal_line); a file can hold plain lines
# from before, and a line that won't open is kept as it is, never the whole file lost (open_text reads it leniently).
# The person's history repeats the names sealed stores keep ("Added a person: ..."), so it's sealed too.
# 2026-11-21 (WP-04): the appended logs, each line sealed as it's written, read through open_text
LINE_SEALED = frozenset({"life_events.jsonl", "corrections.jsonl", "inbox_reading.jsonl", "maker_log.jsonl",
                         "memory_corrections.jsonl", "projections.jsonl", "security_log.jsonl", "sight_log.jsonl",
                         "sureness.jsonl"})

# Personal stores NOT sealed yet, each with why (WP-04, 2026-11-20). Every record, log or derived file in the
# retention registry (core/retention.py) is SEALED, LINE_SEALED, PUBLIC (with why) or here; tests/test_sealed_stores.py
# fails on a new one in none of them, and this list may only shrink. Sealing one: its store reads through open_text
# (catching ValueError and OSError) and writes through atomic_write_text; then its name moves to SEALED.
NOT_SEALED_YET: dict[str, str] = {
    "bills.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "budget_expenses.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "budget_targets.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "business_entities.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "debts.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "income.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
    "income_sources.json": "the budget's files wait on the Plaid work (core/budget_manager.py)",
}
# Names in the retention registry that no store keeps as a file (WP-04, 2026-11-21): nothing on disk to seal.
NO_FILE: dict[str, str] = {
    "maker.json": "no store writes it: the maker extras' base class's placeholder; each extra has its own file",
    "boss_book.json": "no store writes it: the boss book is kept in boss_battles.json (sealed)",
    "kitchen.json": "no store writes it: the kitchen is kept in its kitchen_*.json files (sealed)",
    "profile.json": "never kept on disk: only the name of the account in a data export's archive",
    "failure_log.json": "no store writes it: the Fix-It Log is failures.jsonl and failure_state.json (sealed)",
}
# Records that aren't anyone's: nothing personal to seal.
PUBLIC: dict[str, str] = {
    "edits.json": "a photo or video edit's log beside its output: which bounded fixes and by how much, never a name",
    "skill_definitions.json": "the skills MIA ships with (the person's progress is skill_progress.json)",
    "mission_pathways.json": "the pathways MIA ships with (the person's progress is pathway_progress.json)",
    "vocab.json": "a model's vocabulary card, not about anyone",
    "quote_followups.json": "which quotes had a follow-up drafted and when: ids and dates, never a name or a word of "
                            "the email (the drafts are sealed in his own folder)",
    "posts.json": "which posts he marked posted or skipped and when: build and recipe ids and dates, never a word of "
                  "a post",
    "customer_care.json": "when orders were delivered and which had a review request or note drafted: ids and "
                          "dates, never a name or a word of the email",
    "meaning.json": "a cache of example sentences' vectors for matching words, not his records",
    "decided.json": "the Chronicle candidates accepted or dropped: the project's history in work/saga/, read by every session",
    "part_specs.json": "electronics parts' pins and voltages from their datasheets (core/part_specs.py), not about anyone",
}

# Every store reading a SEALED file uses open_text and catches ValueError (UnreadableFile is one) with OSError, so a
# file that won't open is copied aside and the store starts empty instead of MIA failing to start. Not yet: the
# budget's files (bills, income, expenses, debts) wait on the Plaid work in core/budget_manager.py.

# Re-entrant, and a key problem met while it's held is recorded only once it's let go (flush_alerts): the security
# log's lines are sealed (LINE_SEALED), so recording one asks for the key again.
_lock = threading.RLock()
_keys: Optional[dict] = None  # kid -> key, opened once
_current: Optional[str] = None
_blocked = ""  # why sealing stopped ("" while it works)
_test_key: Optional[bytes] = None


class UnreadableFile(ValueError):
    """A sealed file that couldn't be opened; it was copied aside first (`aside`)."""

    def __init__(self, path: Path, aside: Optional[Path], why: str) -> None:
        """The file, where its copy went, and why it didn't open."""
        super().__init__(f"{path.name} couldn't be opened ({why}); a copy is kept at {aside.name if aside else '-'}")
        self.path, self.aside = path, aside


# ------------------------------------------------------------------ DPAPI (Windows)


def dpapi_available() -> bool:
    """Whether Windows DPAPI is here to protect the key."""
    return sys.platform == "win32"


def _blob(data: bytes):
    """A DPAPI DATA_BLOB over `data` (and the buffer, which must outlive the call)."""
    import ctypes
    from ctypes import wintypes

    class DataBlob(ctypes.Structure):
        """crypt32's DATA_BLOB: a length and a pointer."""
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buffer = ctypes.create_string_buffer(data, len(data))
    return DataBlob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer, DataBlob


def _dpapi(data: bytes, protect: bool) -> bytes:
    """CryptProtectData / CryptUnprotectData for the current Windows user, with MIA's entropy and no prompt."""
    import ctypes

    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    given, keep, DataBlob = _blob(data)
    entropy, keep2, _ = _blob(_ENTROPY)
    out = DataBlob()
    call = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    ok = call(ctypes.byref(given), None, ctypes.byref(entropy), None, None, 0x1, ctypes.byref(out))
    if not ok:
        raise OSError(f"DPAPI refused ({ctypes.GetLastError()})")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(out.pbData)


def _protect(key: bytes) -> bytes:
    """The key protected for this Windows user."""
    return _dpapi(key, True)


def _unprotect(blob: bytes) -> bytes:
    """The key back from its protected form; OSError when this Windows user can't open it."""
    return _dpapi(blob, False)


# ------------------------------------------------------------------ an unlock secret (Linux)


def _own_kind() -> str:
    """How this system protects the data key: "dpapi" on Windows, else "secret" (wrapped under an unlock secret)."""
    return "dpapi" if dpapi_available() else "secret"


def _unlock_secret() -> tuple[Optional[bytes], str]:
    """This system's unlock secret, or None and why there isn't one (core/key_unlock.py)."""
    from core import key_unlock

    return key_unlock.find()


def _wrapping_key(secret: bytes, salt: bytes, cost: dict) -> bytes:
    """The 32-byte key that wraps the data key, derived from the unlock secret with scrypt at the cost stored
    beside it."""
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

    return Scrypt(salt=salt, length=32, n=int(cost["n"]), r=int(cost["r"]), p=int(cost["p"])).derive(secret)


def _wrap(key: bytes, secret: bytes) -> dict:
    """A key-file entry holding `key` wrapped under the unlock secret: AES-256-GCM with a fresh salt and nonce, the
    key's id bound in so an entry can't be passed off as another key's."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    kid, salt, nonce = _kid(key), secrets.token_bytes(16), secrets.token_bytes(12)
    blob = AESGCM(_wrapping_key(secret, salt, SCRYPT)).encrypt(nonce, key, _ENTROPY + kid.encode("ascii"))
    return {"id": kid, "by": "secret", "salt": base64.b64encode(salt).decode("ascii"),
            "blob": base64.b64encode(nonce + blob).decode("ascii"), **SCRYPT}


def _unwrap(entry: dict, secret: bytes) -> bytes:
    """The key in a wrapped entry; ValueError when the secret isn't the one it was wrapped under, or the entry was
    changed."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    raw = base64.b64decode(entry["blob"])
    kek = _wrapping_key(secret, base64.b64decode(entry["salt"]), entry)
    try:
        key = AESGCM(kek).decrypt(raw[:12], raw[12:], _ENTROPY + str(entry["id"]).encode("ascii"))
    except InvalidTag:
        raise ValueError("the unlock secret doesn't open this key") from None
    if _kid(key) != entry["id"]:
        raise ValueError("the key isn't the one its entry names")
    return key


def _entry(key: bytes, secret: Optional[bytes]) -> dict:
    """A key-file entry for `key`, protected the way this system does."""
    if _own_kind() == "dpapi":
        return {"id": _kid(key), "blob": base64.b64encode(_protect(key)).decode("ascii")}
    return _wrap(key, secret)


def _open_entry(entry: dict, secret: Optional[bytes]) -> bytes:
    """The key in one of this system's own entries; OSError or ValueError when it won't open."""
    if entry.get("by", "dpapi") == "dpapi":
        return _unprotect(base64.b64decode(entry["blob"]))
    return _unwrap(entry, secret)


# ------------------------------------------------------------------ the data key


def _kid(key: bytes) -> str:
    """A key's short id, written in each file it seals (not secret: a hash of the key, cut to 8 hex)."""
    return hashlib.sha256(b"MIA key id" + key).hexdigest()[:8]


def key_file() -> Path:
    """Where the protected data key lives."""
    return KEY_DIR / KEY_NAME


def use_key(key: Optional[bytes]) -> None:
    """For tests: seal with this key instead of the key file's (None goes back to the real one)."""
    global _test_key
    _test_key = key
    forget()


def forget() -> None:
    """Drops the opened keys so the next use reads the key file again."""
    global _keys, _current, _blocked
    with _lock:
        _keys, _current, _blocked = None, None, ""


def _save(entries: list[dict], current: str) -> None:
    """Writes the key file (directly, never through atomic_write_text: it isn't a store, and must never be undone),
    saying which kind of protection wrote it; off Windows it's made readable by the person only."""
    KEY_DIR.mkdir(parents=True, exist_ok=True)
    tmp = key_file().with_name(KEY_NAME + ".tmp")
    tmp.write_text(json.dumps({"v": 1, "protection": _own_kind(), "current": current, "keys": entries}, indent=1),
                   encoding="utf-8")
    if sys.platform != "win32":
        os.chmod(tmp, 0o600)
    os.replace(tmp, key_file())


def _open_keys() -> None:
    """Opens the key file once (making the first key when there's none). Sets `_blocked` when it can't. Only this
    system's own kind of entry is opened; another system's are left alone."""
    global _keys, _current, _blocked
    if _keys is not None or _blocked:
        return
    if _test_key is not None:
        _keys, _current = {_kid(_test_key): _test_key}, _kid(_test_key)
        return
    kind, secret, why = _own_kind(), None, ""
    if kind == "secret":
        secret, why = _unlock_secret()
    path = key_file()
    if not path.exists():
        if kind == "secret" and secret is None:
            _blocked = f"nothing here protects a data key ({why}); files stay plain"
            return
        key = secrets.token_bytes(32)
        _save([_entry(key, secret)], _kid(key))
        _keys, _current = {_kid(key): key}, _kid(key)
        log.info("Made MIA's data key (DEC-0126), protected by %s",
                 "this Windows sign-in" if kind == "dpapi" else "this machine's unlock secret")
        return
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        mine = [e for e in record["keys"] if e.get("by", "dpapi") == kind]
        if kind == "secret" and mine and secret is None:
            _blocked = f"the data key is locked ({why})"
            log.error("MIA's data key is locked: %s", why)
            _alert("data_key_unopened")
            return
        opened = {e["id"]: _open_entry(e, secret) for e in mine}
        if record["current"] not in opened:
            raise KeyError(record["current"])
        _keys, _current = opened, record["current"]
    except (OSError, ValueError, KeyError, TypeError) as problem:
        _blocked = f"the data key couldn't be opened ({type(problem).__name__}); enter the recovery key"
        log.error("MIA's data key couldn't be opened; sealing has stopped until the recovery key is entered")
        _alert("data_key_unopened")


_pending: list[str] = []  # key problems waiting to be recorded (flush_alerts)
_pending_guard = threading.Lock()


def _alert(kind: str) -> None:
    """Notes a key problem for the security log, recorded at once when no lock is held, else as soon as it's let go
    (flush_alerts)."""
    with _pending_guard:
        _pending.append(kind)
    flush_alerts()


def flush_alerts() -> None:
    """Records the key problems noted so far in the security log, never raising; waits (leaves them noted) while this
    thread holds the key's lock or a security log's: recording then would take the other lock, and a thread holding
    that one and wanting this one would never let go (WP-05)."""
    from core import security_log

    if getattr(_lock, "_is_owned", lambda: False)() or security_log.writing():
        return
    while True:
        with _pending_guard:
            if not _pending:
                return
            kind = _pending.pop(0)
        try:
            security_log.SecurityLog().record(kind, None, detail="data key (DEC-0126)")
        except Exception:
            log.exception("Couldn't record %s in the security log", kind)


def _current_key() -> Optional[tuple[str, bytes]]:
    """(kid, key) to seal with, or None when sealing isn't possible here (a key problem met is recorded once the lock
    is let go)."""
    with _lock:
        _open_keys()
        held = None if _keys is None or _current not in _keys else (_current, _keys[_current])
    flush_alerts()
    return held


def _key_for(kid: str) -> Optional[bytes]:
    """The key with this id, if it's held (a key problem met is recorded once the lock is let go)."""
    with _lock:
        _open_keys()
        found = (_keys or {}).get(kid)
    flush_alerts()
    return found


# ------------------------------------------------------------------ sealing and opening


def sealed_name(path: Path) -> bool:
    """Whether a file of this name is one MIA seals."""
    return Path(path).name in SEALED


def line_sealed(path: Path) -> bool:
    """Whether a file of this name is sealed a line at a time (LINE_SEALED)."""
    return Path(path).name in LINE_SEALED


def seal_line(path: Path, line: str) -> str:
    """One line as it's appended to `path`: its own envelope when the file is LINE_SEALED (and there's a key), else
    as it is."""
    return seal(line) if line_sealed(path) and line.strip() else line


def open_lines(text: str) -> tuple[list[str], int]:
    """Pure-ish. A line-sealed file's lines, each sealed one opened; one that won't open (a key not held here, a
    damaged line) is kept as it was and counted, so nothing is ever dropped. Returns (lines, how many wouldn't open)."""
    out, failed = [], 0
    for line in text.split("\n"):
        if is_sealed(line.strip()):
            try:
                out.append(unseal(line.strip()))
                continue
            except ValueError:
                failed += 1
        out.append(line)
    return out, failed


def is_sealed(text) -> bool:
    """Whether some file content (text or bytes) is a sealed envelope."""
    return text.startswith(PREFIX if isinstance(text, str) else PREFIX.encode("ascii"))


def seal(text: str) -> str:
    """Pure-ish: `text` sealed under the current key, or unchanged when there's no key here (or already sealed)."""
    if is_sealed(text):
        return text
    held = _current_key()
    if held is None:
        return text
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    kid, key = held
    nonce = secrets.token_bytes(12)
    head = f"{PREFIX}{kid}:"
    body = AESGCM(key).encrypt(nonce, text.encode("utf-8"), head.encode("ascii"))
    return head + base64.b64encode(nonce + body).decode("ascii")


def unseal(envelope: str) -> str:
    """The text inside a sealed envelope; ValueError when the key isn't held or the file was changed or damaged."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    try:
        kid, body = envelope[len(PREFIX):].strip().split(":", 1)
        raw = base64.b64decode(body, validate=True)
    except ValueError:
        raise ValueError("not a whole sealed file") from None
    key = _key_for(kid)
    if key is None:
        raise ValueError(f"its key ({kid}) isn't held here")
    try:
        return AESGCM(key).decrypt(raw[:12], raw[12:], f"{PREFIX}{kid}:".encode("ascii")).decode("utf-8")
    except InvalidTag:
        raise ValueError("it was changed or damaged") from None


def seal_text(path: Path, text: str) -> str:
    """What atomic_write_text writes for `path`: sealed when its name is in SEALED, each line sealed when it's in
    LINE_SEALED (a sync merge writing the history back), else `text` as it is."""
    if line_sealed(path):
        return "\n".join(seal_line(path, line) for line in text.split("\n"))
    return seal(text) if sealed_name(path) else text


def _set_aside(path: Path) -> Optional[Path]:
    """A copy of an unopenable file beside it, so a store that starts empty can't lose it."""
    aside = path.with_name(f"{path.name}.unreadable-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    try:
        if not aside.exists():
            aside.write_bytes(path.read_bytes())
        return aside
    except OSError:
        log.exception("Couldn't keep a copy of %s", path.name)
        return None


def open_text(path: Path, encoding: str = "utf-8") -> str:
    """A store file's text, sealed or plain. A sealed one that won't open is copied aside, then UnreadableFile. A
    line-sealed file (LINE_SEALED) opens each sealed line; one that won't open stays as it was (logged), never the
    whole file."""
    path = Path(path)
    text = path.read_text(encoding=encoding)
    if line_sealed(path):
        if PREFIX not in text:
            return text
        lines, failed = open_lines(text)
        if failed:
            log.warning("%d line(s) of %s wouldn't open; kept as they are.", failed, path.name)
        return "\n".join(lines)
    if not is_sealed(text):
        return text
    try:
        return unseal(text)
    except ValueError as problem:
        raise UnreadableFile(path, _set_aside(path), str(problem)) from None


def open_bytes(path: Path) -> bytes:
    """A file's real content as bytes (sync and export): a sealed one opened (a line-sealed one line by line,
    wherever its sealed lines are), any other read as it is."""
    path = Path(path)
    data = path.read_bytes()
    sealed = is_sealed(data) or (line_sealed(path) and PREFIX.encode("ascii") in data)
    return open_text(path).encode("utf-8") if sealed else data


# ------------------------------------------------------------------ status and the recovery key


def status() -> dict:
    """Whether sealing works here, how the key is protected ("dpapi" on Windows, "secret" on Linux, "none" when it
    isn't), why not when it doesn't, which files are sealed, and which a line at a time."""
    held = _current_key()
    return {"sealing": held is not None, "protection": "test" if _test_key is not None else
            (_own_kind() if held is not None else "none"), "why_not": _blocked, "files": sorted(SEALED),
            "lines": sorted(LINE_SEALED),
            "key_id": held[0] if held else ""}


def _group(text: str) -> str:
    """Groups of five for reading out and typing."""
    return "-".join(text[i:i + 5] for i in range(0, len(text), 5))


def recovery_key() -> str:
    """The current data key written out (base32, in groups of five), to keep in a password manager."""
    held = _current_key()
    if held is None:
        raise ValueError(_blocked or "there's no data key here")
    return _group(base64.b32encode(held[1]).decode("ascii").rstrip("="))


def restore(code: str) -> str:
    """Takes a recovery key back: protected the way this system does and made the current key, keeping any other key
    the key file opens, and every entry that belongs to another system (a Windows entry on Linux, and the other way)
    as it is. Returns its id. ValueError for a code that isn't a key, or when nothing here can protect one."""
    global _keys, _current, _blocked
    clean = "".join(c for c in code.upper() if c.isalnum())
    try:
        key = base64.b32decode(clean + "=" * (-len(clean) % 8))
    except ValueError:
        raise ValueError("that isn't a recovery key") from None
    if len(key) != 32:
        raise ValueError("that isn't a recovery key")
    kind, secret = _own_kind(), None
    if _test_key is None and kind == "secret":
        secret, why = _unlock_secret()
        if secret is None:
            raise ValueError(f"nothing here protects a data key ({why})")
    with _lock:
        entries, held = [], {}
        if _test_key is None and key_file().exists():
            try:
                for e in json.loads(key_file().read_text(encoding="utf-8"))["keys"]:
                    if e.get("by", "dpapi") != kind:
                        entries.append(e)  # another system's entry: kept as it is, for when the file is read there
                        continue
                    try:
                        held[e["id"]] = _open_entry(e, secret)
                        entries.append(e)
                    except (OSError, ValueError, KeyError, TypeError):
                        pass  # a key this system can no longer open: the recovered one replaces it
            except (OSError, ValueError, KeyError, TypeError):
                pass
        kid = _kid(key)
        if _test_key is None:
            if kid not in held:
                entries.append(_entry(key, secret))
            _save(entries, kid)
        held[kid] = key
        _keys, _current, _blocked = held, kid, ""
    _alert("data_key_restored")
    return kid


# ------------------------------------------------------------------ before a MIA with no window starts


def data_folders(data: Optional[Path] = None) -> list[Path]:
    """The data folder and each profile's and household's folder in it: everywhere a sealed file can be."""
    data = Path(data) if data is not None else DATA_DIR
    out = [data]
    for parent in (data / "profiles", data / "households"):
        if parent.is_dir():
            out += sorted(p for p in parent.iterdir() if p.is_dir() and not p.name.startswith("_deleted_"))
    return out


def unopenable(folders: Optional[list[Path]] = None) -> list[Path]:
    """The sealed files in these folders (every data folder when not given) whose key isn't held here. Reads only
    each file's first bytes: the mark and the key's id."""
    out = []
    mark = PREFIX.encode("ascii")
    for folder in (folders if folders is not None else data_folders()):
        for name in sorted(SEALED):
            path = Path(folder) / name
            try:
                with open(path, "rb") as handle:
                    head = handle.read(len(mark) + 32)
            except OSError:
                continue
            if head.startswith(mark):
                kid = head[len(mark):].split(b":", 1)[0].decode("ascii", "replace")
                if _key_for(kid) is None:
                    out.append(path)
    return out


def start_problem(folders: Optional[list[Path]] = None) -> str:
    """Why a MIA with no window mustn't start on this data, or "" when she may: a data key that's there but won't
    open, or sealed files whose key isn't held here (her data copied from another computer before the recovery key
    was entered). Started anyway, she would copy each aside and start those stores empty, with no screen to say so."""
    _current_key()
    if _blocked and _test_key is None and key_file().exists():
        return f"MIA's sealed files can't be opened here: {_blocked}."
    stuck = unopenable(folders)
    if stuck:
        return (f"{len(stuck)} sealed files here were sealed with a key this system doesn't hold "
                f"(the first: {stuck[0].name}). Enter the recovery key: python -m tools.data_key restore")
    return ""


def seal_history(folders: list[Path]) -> int:
    """Seals the plain lines already in each folder's history (LINE_SEALED files), the one time the history is
    rewritten (`python -m tools.data_key seal --history`, only with MIA closed: an event appended meanwhile could be
    lost). Every line stays, in order; lines already sealed, and any that won't open here, are kept as they are.
    Returns how many files were sealed."""
    from core.atomic_write import atomic_write_text

    if _current_key() is None:
        return 0
    done = 0
    for folder in folders:
        for name in sorted(LINE_SEALED):
            path = Path(folder) / name
            if not path.is_file():
                continue
            raw = path.read_text(encoding="utf-8")
            if all(is_sealed(line.strip()) for line in raw.splitlines() if line.strip()):
                continue
            atomic_write_text(path, open_text(path))  # seal_text seals each plain line; sealed ones stay as they are
            done += 1
    return done


def seal_now(folders: list[Path]) -> int:
    """Seals every plain SEALED file in these folders now (`python -m tools.data_key seal`) rather than at its
    store's next save, sync's base copies of them too (`.sync/<scope>/`); returns how many. Each goes through
    atomic_write_text."""
    from core.atomic_write import atomic_write_text

    if _current_key() is None:
        return 0
    done = 0
    for folder in folders:
        for name in sorted(SEALED):
            for path in [Path(folder) / name, *sorted((Path(folder) / ".sync").glob(f"*/{name}"))]:
                if path.is_file():
                    text = path.read_text(encoding="utf-8")
                    if not is_sealed(text):
                        atomic_write_text(path, text)
                        done += 1
    return done
