"""
core.printer
==============

His 3D printer in MIA (docs/future/PRINT_BUSINESS_PLAN.md step 1): the Printer page's data, his print files, the watcher
and the actions, on top of the printer's own protocol and its kept-open link (core/bambu.py).

- **Setting it up** (`setup`, `forget`): its name, address on his own network (a private address or a local name:
  the access code is never sent off his network), serial and access code, typed on the Printer page and kept sealed in
  the device's `printers.json` (never an action: a proposal would show and keep the code). A Test runs at once; the
  printer is kept even when it can't be reached yet (LAN mode still to turn on). Each port's certificate is kept the
  first time a connection to it works (`_pinning`), and kept while the address and serial stay the same; a new address
  with no certificate kept, or a new serial, needs the access code typed again, so it's never handed to another device
  on the code kept for this one. Forgetting it removes the code, the file's kept older copy with it.
- **His print files** (`print_files`, `file_named`): the sliced projects (.3mf) in his prints folder (core/print_parts:
  the household's `prints`, where parts MIA makes and slices land), each with the time and grams Bambu Studio worked
  out (`slice_info`, from the project's own Metadata/slice_info.config), newest first. A file is named by its place in
  the folder, and nothing outside the folder is ever started.
- **The page** (`page`): the printer (never its code), what it's doing, the files, the latest camera frame, the queue.
- **Watching** (`watch`, the background job "printer", every minute): reads the link's report (no network wait) and
  compares it with the last state really read (`live`), so a moment offline never loses a finish. A print finishing,
  failing, pausing at the printer or with an error is said at once, directly (he started it, like an alarm), with a
  camera frame kept beside it; a print stopped at the printer is said as stopped, not failed; the printer gone
  quiet mid-print is said only after three looks in a row; what he asked for himself (a pause, a stop) isn't said back
  to him. The watch's state is kept in the device's `printer_watch.json`, written only when it changes.
- **The actions** (core/actions.py's contract, on the page and by voice): `printer.print` (start a sliced file: the
  printer must be read as free, one start at a time, and he's reminded the plate must be clear), `printer.pause`,
  `printer.resume`, `printer.stop`, `printer.light`, `printer.speed`. Each reaches the printer (core/action_effects.py),
  so none offers Undo; starting, resuming and stopping need his yes every time. Each counts as done only when the
  printer takes it (core/bambu.Link.send).

Tests give the context a simulated printer (`printer_opener`, `printer_uploader`, core/bambu_sim.py) and a
`device_dir`; nothing here reaches a network without a printer set up.
"""

from __future__ import annotations

import ipaddress
import json
import os
import re
import threading
import xml.etree.ElementTree as ElementTree
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from core import bambu
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_root import DATA_DIR
from core.logger import get_logger

log = get_logger(__name__)

BUSY = ("preparing", "printing", "paused")
ASKED_FOR = timedelta(minutes=10)  # what he asked for himself isn't said back to him within this long
LOST_AFTER = 3  # looks in a row with the printer quiet mid-print before it's said
FRAMES_KEPT = 30  # camera frames kept from prints' ends
_starting = threading.Lock()  # one start at a time (two approvals at once never both upload)
_asked: dict[str, dict] = {}  # what he asked the printer to do, by device folder: in memory, never an undo


def _device(context) -> Path:
    """The device's own data folder (this PC's printer is never a profile's or a household's)."""
    return Path(getattr(context, "device_dir", None) or DATA_DIR)


def printers_path(context) -> Path:
    """Where the printers are kept: the device's `printers.json` (sealed)."""
    return _device(context) / "printers.json"


def the_printer(context) -> Optional[bambu.Printer]:
    """His printer, or None with none set up."""
    return bambu.the_printer(printers_path(context))


def _opener(context):
    """How to reach the printer: a test's simulated one, else the network (None)."""
    return getattr(context, "printer_opener", None)


def _pinning(context, printer: bambu.Printer, port: int):
    """An opener that notes the certificate a port showed, and `keep()` to save it as that port's own after a
    connection that worked, when none is kept for that port yet (the same printer: its address and serial)."""
    seen = {}
    base = _opener(context)

    def opening(host, at_port, timeout, p):
        sock = (base or bambu._open)(host, at_port, timeout, p)
        seen["fingerprint"] = bambu.fingerprint(sock)
        return sock

    def keep() -> None:
        _keep_pin(context, printer, port, seen.get("fingerprint", ""))

    return opening, keep


def _keep_pin(context, printer: bambu.Printer, port: int, fingerprint: str) -> None:
    """Keeps a port's certificate fingerprint for this printer (its address and serial) when none is kept yet."""
    if not fingerprint or printer.pins.get(str(port)):
        return
    printers = bambu.load(printers_path(context))
    changed = False
    for p in printers:
        if p.host == printer.host and p.serial == printer.serial and not p.pins.get(str(port)):
            p.pins[str(port)] = fingerprint
            changed = True
    if changed:
        bambu.save(printers, printers_path(context))


def link(context) -> Optional[bambu.Link]:
    """His printer's kept-open link (started the first time it's asked for), or None with no printer."""
    printer = the_printer(context)
    return bambu.link_for(printer, _opener(context)) if printer is not None else None


def status(context) -> bambu.Status:
    """What his printer is doing now, from its link (offline or connecting, with why, when it can't be read); the MQTT
    certificate is kept the first time it connects."""
    printer = the_printer(context)
    got = bambu.status(printer, _opener(context))
    if printer is not None and got.state not in ("offline", "connecting"):
        found = bambu.link_for(printer, _opener(context))
        _keep_pin(context, printer, bambu.MQTT_PORT, found.first_pin)
    return got


# ------------------------------------------------------------------ setting it up


_LOCAL_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,62}(?:\.(?:local|lan|home|internal))?$")
_SERIAL = re.compile(r"^[A-Za-z0-9]{6,32}$")


def local_address(host: str) -> bool:
    """Pure logic. Whether an address is on his own network: a private or link-local IP, or a local name (one word, or
    ending .local, .lan, .home, .internal); never a public address or a site."""
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return bool(_LOCAL_NAME.match(host))
    return ip.is_private or ip.is_link_local


def setup(context, name: str, host: str, serial: str, access_code: str = "") -> str:
    """Keeps his printer (one: a second replaces the first) and tests it at once. An empty access code keeps the one
    kept, but only for the same serial, and for a new address only when a certificate is kept to check it by (the
    printer moved on his network). ValueError for an address off his network, a serial or code that can't be right,
    or a code needed again. Says what the Test found."""
    name = " ".join(str(name or "").split())[:40] or "My printer"
    host, serial, access_code = str(host or "").strip(), str(serial or "").strip().upper(), str(access_code or "").strip()
    if not local_address(host):
        raise ValueError("The printer's address is its IP on your own network, like 192.168.1.50 (Settings, Network "
                         "on the printer).")
    if not _SERIAL.match(serial):
        raise ValueError("The serial number is letters and digits, on the printer's device information screen.")
    before = the_printer(context)
    same_printer = before is not None and before.serial == serial
    if not access_code:
        if not same_printer or not before.access_code:
            raise ValueError("Type the access code: it's on the printer's screen (Settings, Network, LAN Only mode).")
        if before.host != host and not before.pins:
            raise ValueError("The address changed and no certificate is kept to check it by: type the access code "
                             "again.")
        access_code = before.access_code
    if len(access_code) > 32 or not access_code.isalnum():
        raise ValueError("The access code is the 8 letters or digits on the printer's screen (Settings, Network).")
    pins = dict(before.pins) if same_printer else {}
    printer = bambu.Printer("printer", name, host, serial, access_code, pins=pins)
    bambu.close_links()
    bambu.save([printer], printers_path(context))
    opening, keep = _pinning(context, printer, bambu.MQTT_PORT)
    try:
        got, _ = bambu.test(printer, opening)
    except bambu.PrinterError as problem:
        return f"Kept {name}, but the Test didn't connect: {problem}"
    keep()
    return f"Connected to {name}: {say_status(got)}"


def forget(context) -> str:
    """Lets his printer go: its access code, the file's older copy kept beside it, and its link."""
    from core.atomic_write import prev_path

    if the_printer(context) is None:
        return "No printer is set up."
    bambu.close_links()
    path = printers_path(context)
    bambu.save([], path)
    try:
        prev_path(path).unlink(missing_ok=True)
    except OSError:
        log.exception("Couldn't remove the printers file's older copy")
    return "Your printer is forgotten, its access code with it."


# ------------------------------------------------------------------ his print files


def prints_folder(context) -> Path:
    """His prints folder (core/print_parts._folder: the household's `prints`)."""
    from core.print_parts import _folder

    return _folder(context)


def slice_info(path: Path) -> tuple[Optional[int], Optional[float]]:
    """A sliced project's print time in seconds and filament in grams (its first plate), from Bambu Studio's own
    Metadata/slice_info.config; (None, None) for a project that doesn't say, None for a value that isn't a finite
    number."""
    try:
        with zipfile.ZipFile(path) as project:
            text = project.read("Metadata/slice_info.config").decode("utf-8", "replace")
        plate = ElementTree.fromstring(text).find("plate")
    except (KeyError, OSError, zipfile.BadZipFile, ElementTree.ParseError):
        return None, None
    if plate is None:
        return None, None
    values = {m.get("key"): m.get("value") for m in plate.findall("metadata")}
    seconds = bambu._num(values.get("prediction"))
    grams = bambu._num(values.get("weight"))
    return (int(seconds) if seconds is not None and seconds >= 0 else None,
            round(grams, 1) if grams is not None and grams >= 0 else None)


def said_time(seconds: Optional[int]) -> str:
    """Pure logic. A print's time in words ("2 h 5 min", "45 min"); "" unknown."""
    if not seconds:
        return ""
    hours, minutes = divmod(round(seconds / 60), 60)
    return f"{hours} h {minutes} min" if hours else f"{minutes} min"


def _sliced(path: Path) -> bool:
    """Whether a project holds sliced G-code for its first plate."""
    try:
        with zipfile.ZipFile(path) as project:
            return "Metadata/plate_1.gcode" in project.namelist()
    except (OSError, zipfile.BadZipFile):
        return False


def print_files(context, many: int = 40) -> list[dict]:
    """His sliced projects, newest first: {id (its place in the prints folder), name, seconds, grams, time}."""
    folder = prints_folder(context)
    found = sorted(folder.rglob("*.3mf"), key=lambda p: p.stat().st_mtime, reverse=True)
    out = []
    for path in found:
        if not _sliced(path):
            continue
        seconds, grams = slice_info(path)
        out.append({"id": path.relative_to(folder).as_posix(), "name": _name(path), "seconds": seconds,
                    "grams": grams, "time": said_time(seconds)})
        if len(out) >= many:
            break
    return out


def _name(path: Path) -> str:
    """Pure logic. A project's name as he'd say it: its file name without ".3mf" or a slicer's "_plate_1"."""
    return re.sub(r"[_-]?plate[_-]?\d+$", "", path.stem).replace("_", " ").strip() or path.stem


def file_path(context, file_id: str) -> Path:
    """The sliced project a file id names, inside his prints folder only. ValueError for one that isn't there or
    reaches outside the folder."""
    folder = prints_folder(context).resolve()
    path = (folder / str(file_id or "")).resolve()
    if folder not in path.parents or path.suffix.lower() != ".3mf" or not path.is_file():
        raise ValueError("That print file isn't in your prints folder.")
    return path


def file_named(context, words: str) -> Optional[dict]:
    """The print file his words name (every word he said in its name), newest first; None."""
    said = {w for w in re.findall(r"[a-z0-9]+", str(words or "").lower()) if len(w) > 2 and w not in
            {"the", "print", "file", "start", "printing", "please", "for", "and"}}
    if not said:
        return None
    for row in print_files(context, many=200):
        named = set(re.findall(r"[a-z0-9]+", row["name"].lower()))
        if said <= named:
            return row
    return None


# ------------------------------------------------------------------ the camera and the page


def snapshot_path(context) -> Path:
    """Where the latest camera frame is kept: the device's `printer/latest.jpg`."""
    return _device(context) / "printer" / "latest.jpg"


def _write_frame(path: Path, frame: bytes) -> None:
    """Writes a frame whole (a temporary file, then replaced), so a page reading it never gets half a picture."""
    temp = path.with_name(f".{path.name}.tmp")
    temp.write_bytes(frame)
    os.replace(temp, path)


def take_snapshot(context, keep_as: str = "") -> Optional[Path]:
    """A camera frame, kept as the latest (and as `keep_as` beside it, for a print's end: the last FRAMES_KEPT stay);
    None when it can't be had. The camera's certificate is kept the first time it answers."""
    printer = the_printer(context)
    if printer is None:
        return None
    opening, keep = _pinning(context, printer, bambu.CAMERA_PORT)
    try:
        frame = bambu.snapshot(printer, opening)
    except bambu.PrinterError as problem:
        log.info("No camera frame: %s", problem)
        return None
    keep()
    path = snapshot_path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_frame(path, frame)
    if keep_as:
        _write_frame(path.parent / keep_as, frame)
        kept = sorted((p for p in path.parent.glob("*.jpg") if p.name != path.name), key=lambda p: p.name)
        for old in kept[:-FRAMES_KEPT]:
            old.unlink(missing_ok=True)
    return path


def _why(got: bambu.Status) -> str:
    """Pure logic. A paused or failed print's codes explained (core/print_failure.explain), with a space before it;
    "" when none is known."""
    from core import print_failure

    told = print_failure.explain(got.errors)
    return f" {told}" if told else ""


def say_status(got: bambu.Status) -> str:
    """Pure logic. What the printer is doing, in a sentence or two; a paused or failed print's codes with what part of
    the printer they're from and what to check (`_why`)."""
    if got.state in ("offline", "connecting"):
        return got.problem or ("Connecting to the printer…" if got.state == "connecting" else "I can't reach the "
                                                                                               "printer.")
    name = f"\"{got.file}\"" if got.file else "the print"
    big = name[:1].upper() + name[1:]
    if got.state in ("printing", "preparing"):
        far = f"{got.percent}%" if got.percent is not None else "under way"
        layer = f", layer {got.layer} of {got.layers}" if got.layer and got.layers else ""
        left = f", about {said_time((got.minutes_left or 0) * 60)} left" if got.minutes_left else ""
        said = f"It's {'warming up for' if got.state == 'preparing' else 'printing'} {name}: {far}{layer}{left}."
    elif got.state == "paused":
        said = f"{big} is paused" + (f" ({', '.join(got.errors)})" if got.errors else "") + "." + _why(got)
    elif got.state == "finished":
        said = f"{big} finished. Clear the plate before the next print."
    elif got.state == "failed" and got.stopped_here:
        said = f"{big} was stopped."
    elif got.state == "failed":
        said = f"{big} didn't finish" + (f" ({', '.join(got.errors)})" if got.errors else "") + "." + _why(got)
    elif got.state == "idle":
        said = "It's idle."
    else:
        said = f"It says it's {got.state}."
    temps = ""
    if got.nozzle is not None and got.bed is not None:
        temps = f" Nozzle {got.nozzle:.0f}°C, bed {got.bed:.0f}°C."
    spool = f" Loaded: {got.spool}." if got.spool else ""
    return said + temps + spool


def page(context) -> dict:
    """The Printer page: the printer (never its access code), what it's doing in words and parts, his sliced files,
    whether a camera frame is kept, the print queue (core/print_queue.py): its entries, what's next, the open
    orders that print and aren't queued, the recipes with the file each prints from (for Makes), recent prints, the
    filament (`_filament`), the shop (`_shop`), the Etsy connection (`_etsy`), the print catalog (`_catalog`) and the
    finished prints' pictures to make listing photos of (`_photos`)."""
    from core import print_queue

    printer = the_printer(context)
    got = status(context) if printer is not None else bambu.status(None)
    recipes = getattr(context, "craft_recipes", None)
    return {"printer": printer.public() if printer is not None else None, "status": got.to_dict(),
            "said": say_status(got), "busy": got.state in BUSY, "free": got.state in bambu.FREE,
            "files": print_files(context), "snapshot": snapshot_path(context).exists(),
            "folder": str(prints_folder(context)),
            "queue": print_queue.entries(context), "next": print_queue.up_next(context),
            "orders": print_queue.orders_to_print(context),
            "recipes": [{"id": r.recipe_id, "name": r.name, "file": getattr(r, "print_file", ""),
                         "makes": float(r.makes or 1)} for r in (recipes.all_recipes() if recipes is not None else [])],
            "history": print_queue.history(context, many=10), "filament": _filament(context), "shop": _shop(context),
            "etsy": _etsy(context), "catalog": _catalog(context), "photos": _photos(context)}


def _photos(context) -> list:
    """The page's finished prints' pictures (core/print_photos.finished), each one his to make a listing photo of."""
    try:
        from core import print_photos

        return print_photos.finished(context)
    except Exception:  # noqa: BLE001 - the page never fails for its photos
        log.exception("Couldn't list the prints' pictures")
        return []


def _catalog(context) -> dict:
    """The page's print catalog (core/print_catalog.page): what MIA can make and print, homestead first."""
    from core import print_catalog

    try:
        return print_catalog.page(context)
    except Exception:  # noqa: BLE001 - the page never fails for its catalog
        log.exception("Couldn't read the print catalog")
        return {"areas": []}


def _etsy(context) -> dict:
    """The page's Etsy connection (core/etsy_api.state): never a key or token."""
    from core import etsy_api

    try:
        return etsy_api.state(context)
    except Exception:  # noqa: BLE001 - the page never fails for Etsy
        log.exception("Couldn't read the Etsy connection")
        return {"has_keys": False, "connected": False}


def _shop(context) -> dict:
    """The page's shop (core/print_shop.page): the shop picked, and each printed product's cost, price and listing."""
    from core import print_shop

    try:
        return print_shop.page(context)
    except Exception:  # noqa: BLE001 - the page never fails for its shop
        log.exception("Couldn't read the print shop")
        return {"platform": "", "platforms": [], "products": []}


def _filament(context) -> dict:
    """The page's filament (core/filament.py): each spool with its grams and days left, and what to reorder."""
    from core import filament

    try:
        return {"spools": filament.stock(context), "reorder": filament.reorder(context)}
    except Exception:  # noqa: BLE001 - the page never fails for its filament
        log.exception("Couldn't read the filament")
        return {"spools": [], "reorder": {"rows": [], "total": None, "total_text": "", "unknown": []}}


# ------------------------------------------------------------------ watching a print


def _watch_path(context) -> Path:
    """The watch's state: the device's `printer_watch.json`."""
    return _device(context) / "printer_watch.json"


def _watched(context) -> dict:
    """The watch's state ({} at first): `live` (the last state really read), `file`, `misses`, `lost_said`."""
    path = _watch_path(context)
    try:
        return json.loads(open_text(path)) if path.exists() else {}
    except Exception:  # noqa: BLE001 - a watch that can't be read starts again
        return {}


def _keep_watch(context, state: dict, before: dict) -> None:
    """Keeps the watch's state, only when it changed (each write tells every open screen to read again)."""
    if state == before:
        return
    path = _watch_path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(state))


def asked(context, what: str, now: Optional[datetime] = None) -> None:
    """Notes what he asked the printer to do (print, pause, resume, stop), so the watch doesn't say it back. Kept in
    memory, never in a file: an action's files are what its Undo restores, and this can't be undone."""
    _asked[str(_device(context))] = {"what": what, "at": now or datetime.now()}


def _recently(context, what: str, now: datetime) -> bool:
    """Whether he asked for this within the last ten minutes."""
    got = _asked.get(str(_device(context))) or {}
    return got.get("what") == what and abs(now - got.get("at", datetime.min)) <= ASKED_FOR


def watch(context, now: Optional[datetime] = None) -> list[str]:
    """One look at the printer through its link (no network wait): says (directly, with a camera frame kept) a print
    finishing, failing, stopped at the printer, pausing (with its error, or at the printer) or the printer quiet for
    three looks mid-print; never what he asked for himself. Transitions are against the last state really read, so a
    moment offline loses nothing; while it prints, the spool loaded and how far it got are kept. A print that ended is
    counted (`_book`: the print queue's plate, the build finished, the order made Ready, the filament taken), as MIA's
    own change under the grant check, undoable; one held back (he said stop everything) is counted when it's allowed
    again. A queue entry still marked printing on a free printer is put back (core/print_queue.reconcile). The watch's
    state is kept before anything is said. Returns what was said."""
    now = now or datetime.now()
    if the_printer(context) is None:
        return []
    before = _watched(context)
    state = dict(before)
    got = status(context)
    live, name = state.get("live", ""), got.file or state.get("file", "") or "the print"
    said = []
    if got.state in ("offline", "connecting"):
        state["misses"] = int(state.get("misses", 0)) + 1
        if live in ("printing", "preparing") and state["misses"] >= LOST_AFTER and not state.get("lost_said"):
            said.append(("Printer unreachable", f"I've lost touch with the printer while it was printing \"{name}\": "
                                                f"{got.problem or 'it stopped answering'}. I'll keep trying.",
                         "warning", ""))
            state["lost_said"] = True
    else:
        state["misses"], state["lost_said"] = 0, False
        if state.get("pending"):  # a print's count held back: counted once allowed
            extra = _book(context, state, state["pending"], now)
            if extra:
                said.append(("Print counted", extra, "info", ""))
        if got.state != live:
            said += _transition(context, live, got, name, now, state)
        if got.state in BUSY:
            if got.spool:
                state["spool"] = got.spool
            if got.percent is not None:
                state["percent"] = got.percent
        elif live not in BUSY:
            from core import print_queue

            try:
                lost = print_queue.reconcile(context)
            except Exception:  # noqa: BLE001 - never stops the watch
                log.exception("Couldn't reconcile the print queue")
                lost = ""
            if lost:
                said.append(("Print queue", lost, "warning", ""))
        state["live"] = got.state
        state["file"] = got.file or state.get("file", "")
    _keep_watch(context, state, before)  # before anything is said: a failure below never repeats a count
    for title, message, level, kind in said:
        try:
            if kind:
                take_snapshot(context, keep_as=f"{now:%Y%m%d-%H%M%S}-{kind}.jpg")
            notifications = getattr(context, "notifications", None)
            if notifications is not None:
                notifications.notify(title=title, message=message, level=level, source="printer")
        except Exception:  # noqa: BLE001 - one message that can't be shown never stops the rest
            log.exception("Couldn't say the printer's %s", title)
    return [message for _, message, _, _ in said]


def _book(context, state: dict, ended: dict, now: datetime) -> str:
    """Counts a print that ended, as MIA's own change (the grant check first, then recorded so "undo that" takes it
    back): the print queue's plate and what follows it (core/print_queue.printed), and the filament: a finished print
    no recipe booked takes its sliced grams from the loaded spool, a failed or stopped one the share it got through.
    Held back (a stop-everything), it's kept as `pending` in the watch state and "" is returned."""
    from core import grants
    from core.actions import ActionError
    from core.person_settings import person_id
    from core.undo_log import recording

    try:
        grants.require("printqueue.printed", grants.MIA, granted=True)  # counting a print he started
    except ActionError:
        state["pending"] = ended
        return ""
    state.pop("pending", None)
    with recording("printqueue_printed", person_id(context)) as change:
        said = _count_print(context, ended, now)
    undo = getattr(context, "undo", None)
    if undo is not None and change.files:
        change.by, change.summary = "mia", f"Counted the print {ended.get('file') or 'that ended'}"
        undo.add(change)
    return said


def _count_print(context, ended: dict, now: datetime) -> str:
    """The count itself (the action printqueue.printed's body): the queue's plate (core/print_queue.printed) and the
    filament."""
    from core import filament, print_queue

    ok, stopped, file, spool = (bool(ended.get("ok")), bool(ended.get("stopped")), str(ended.get("file") or ""),
                                str(ended.get("spool") or ""))
    said = ""
    entry = print_queue.on_printer(context)
    booked = bool(entry and entry.get("job_id") and (not file or not entry.get("started_name")
                                                     or entry["started_name"] == file))
    try:
        said = print_queue.printed(context, ok=ok, now=now, file=file, stopped=stopped, loaded=spool)
    except Exception:  # noqa: BLE001 - the queue never stops the watch from saying the print ended
        log.exception("The print queue couldn't count the print")
    try:
        row = file_named(context, file) if file else None
        grams = slice_info(file_path(context, row["id"]))[1] if row else None
        share = 1.0 if ok else max(0.0, min(1.0, float(ended.get("percent") or 0) / 100))
        used = "" if (ok and booked) or not grams else filament.use(context, grams * share, spool)
        said = f"{said} Used {used}.".strip() if used else said
    except Exception:  # noqa: BLE001 - counting the filament never stops the watch
        log.exception("Couldn't count the print's filament")
    return said


def _transition(context, live: str, got: bambu.Status, name: str, now: datetime, state: dict) -> list[tuple]:
    """What a change from the last live state to this one says: (title, message, level, the frame's kind). A print
    that ended is counted first (`_book`); a failed or paused one says what its codes are about and what to check
    (`_why`)."""
    queue = ""
    if got.state in ("finished", "failed") and live in BUSY:
        stopped = got.state == "failed" and (_recently(context, "stop", now) or got.stopped_here)
        queue = _book(context, state, {"ok": got.state == "finished", "stopped": stopped, "file": got.file,
                                       "spool": state.get("spool", "") or got.spool,
                                       "percent": state.get("percent", 0)}, now)
        state.pop("spool", None)
        state.pop("percent", None)
    queue = f" {queue}" if queue else ""
    if got.state == "finished" and live in BUSY:
        return [("Print finished", f"\"{name}\" finished. Clear the plate before the next print.{queue}", "info",
                 "finished")]
    if got.state == "failed" and live in BUSY:
        if _recently(context, "stop", now):
            return [("Print stopped", f"{queue.strip()}", "info", "")] if queue else []
        if got.stopped_here:
            return [("Print stopped", f"\"{name}\" was stopped at the printer.{queue}", "info", "stopped")]
        why = f": {', '.join(got.errors)}" if got.errors else ""
        return [("Print failed", f"\"{name}\" didn't finish{why}.{_why(got)} A picture from the camera is on the "
                                 f"Printer page.{queue}", "warning", "failed")]
    if got.state == "paused" and live in ("printing", "preparing") and not _recently(context, "pause", now):
        if got.errors:
            told = _why(got) or " It may need you (filament, a clog)."
            return [("Print paused", f"The printer paused \"{name}\" ({', '.join(got.errors)}).{told} Resume it on "
                                     "the Printer page.", "warning", "paused")]
        return [("Print paused", f"\"{name}\" was paused at the printer.", "info", "paused")]
    return []


# ------------------------------------------------------------------ the actions


def _need_printer(context) -> bambu.Printer:
    """His printer, or ActionError."""
    from core.actions import ActionError

    printer = the_printer(context)
    if printer is None:
        raise ActionError("No printer is set up yet: add it on the Printer page.")
    return printer


def _now_state(context) -> bambu.Status:
    """What the printer is doing, or ActionError when it can't be read."""
    from core.actions import ActionError

    _need_printer(context)
    got = status(context)
    if got.state in ("offline", "connecting"):
        raise ActionError(got.problem or "I can't reach the printer.")
    return got


def _file(context, params):
    """The print file the params name (by id, else by name), or ActionError."""
    from core.actions import ActionError

    wanted = str((params or {}).get("file") or "")
    try:
        return file_path(context, wanted)
    except ValueError:
        row = file_named(context, wanted)
        if row is None:
            raise ActionError("I don't see that print file in your prints folder.") from None
        return file_path(context, row["id"])


def _describe_print(context, params) -> str:
    """The approval sentence for printer.print: the file, its time and grams (and how long it really took last time,
    when that differs: core/print_queue.real_time), and that the plate must be clear."""
    from core.actions import ActionError

    path = _file(context, params)
    got = _now_state(context)
    if got.state not in bambu.FREE:
        raise ActionError(f"The printer isn't free: {say_status(got)}")
    seconds, grams = slice_info(path)
    how = ", ".join(x for x in (f"about {said_time(seconds)}" if seconds else "", f"{grams:g} g of filament"
                                if grams else "") if x)
    from core.print_queue import real_time

    real = real_time(context, path.relative_to(prints_folder(context).resolve()).as_posix())
    if real and seconds and abs(real - seconds) >= 300:  # his printer's own time, when it differs by 5 minutes or more
        how += f"; it really took about {said_time(real)} last time"
    return (f"Start \"{_name(path)}\" on {the_printer(context).name}" + (f" ({how})" if how else "")
            + ". The plate must be clear and the filament loaded.")


def _do_print(context, params) -> str:
    """Starts the print, one start at a time, the printer read as free first; it counts once the printer has left
    idle (core/bambu.start)."""
    from core.actions import ActionError

    path = _file(context, params)
    printer = _need_printer(context)
    if not _starting.acquire(blocking=False):
        raise ActionError("A print is being started already.")
    try:
        got = _now_state(context)
        if got.state not in bambu.FREE:
            raise ActionError(f"The printer isn't free: {say_status(got)}")
        opening, keep = _pinning(context, printer, bambu.FTP_PORT)
        uploader = getattr(context, "printer_uploader", None) or (
            lambda p, n, d: bambu.ftps_upload(p, n, d, opening))
        try:
            bambu.start(printer, path, name=_name(path), opener=_opener(context), uploader=uploader)
        except (bambu.PrinterError, ValueError) as problem:
            raise ActionError(str(problem)) from None
        keep()
    finally:
        _starting.release()
    asked(context, "print")
    return f"Started \"{_name(path)}\". I'll tell you when it finishes, or if it stops."


_CONTROLS = {"pause": (("printing", "preparing"), "Pause the print", "Paused."),
             "resume": (("paused",), "Resume the print", "Resumed."),
             "stop": (BUSY, "Stop the print for good (it can't be resumed)", "Stopped.")}


def _control(what: str):
    """The describe and execute pair for pause, resume or stop."""
    from core.actions import ActionError

    states, sentence, done = _CONTROLS[what]

    def describe(context, params) -> str:
        got = _now_state(context)
        if got.state not in states:
            raise ActionError(f"There's nothing to {what}: {say_status(got)}")
        return f"{sentence}: \"{got.file or 'the print'}\" at {got.percent or 0}%."

    def execute(context, params) -> str:
        describe(context, params)
        asked(context, what)
        try:
            bambu.command(_need_printer(context), what, opener=_opener(context))
        except bambu.PrinterError as problem:
            raise ActionError(str(problem)) from None
        return done

    return describe, execute


def _light_word(params) -> str:
    """Pure logic. The light's wanted state from printer.light's params ({"on": true/false}): "on" or "off"."""
    return "on" if bool((params or {}).get("on")) else "off"


def _describe_light(context, params) -> str:
    """The approval sentence for printer.light."""
    _now_state(context)
    return f"Turn the printer's light {_light_word(params)}"


def _do_light(context, params) -> str:
    """Turns the light on or off."""
    from core.actions import ActionError

    word = _light_word(params)
    try:
        bambu.command(_need_printer(context), "light", word, opener=_opener(context))
    except bambu.PrinterError as problem:
        raise ActionError(str(problem)) from None
    return f"The light is {word}."


def _describe_speed(context, params) -> str:
    """The approval sentence for printer.speed."""
    from core.actions import ActionError

    speed = str((params or {}).get("speed") or "").lower()
    if speed not in bambu.SPEEDS:
        raise ActionError("The speed is silent, standard, sport or ludicrous.")
    got = _now_state(context)
    if got.state not in BUSY:
        raise ActionError("The speed is set while a print runs.")
    return f"Set the print speed to {speed}"


def _do_speed(context, params) -> str:
    """Sets the print speed."""
    from core.actions import ActionError

    _describe_speed(context, params)
    speed = str(params.get("speed")).lower()
    try:
        bambu.command(_need_printer(context), "speed", speed, opener=_opener(context))
    except bambu.PrinterError as problem:
        raise ActionError(str(problem)) from None
    return f"Printing at {speed} speed."


def _register() -> None:
    """Puts the printer's actions on the contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["printer.print"] = ActionType("printer.print", "Print", {"file": "a print file's id or name"},
                                               _describe_print, _do_print)
    for what, label in (("pause", "Pause"), ("resume", "Resume"), ("stop", "Stop")):
        describe, execute = _control(what)
        ACTION_TYPES[f"printer.{what}"] = ActionType(f"printer.{what}", label, {}, describe, execute)
    ACTION_TYPES["printer.light"] = ActionType("printer.light", "Light", {"on": "true or false"}, _describe_light,
                                               _do_light)
    ACTION_TYPES["printqueue.printed"] = ActionType(
        "printqueue.printed", "Count The Print",
        {"ok": "it finished", "stopped": "he stopped it", "file": "the print's name", "spool": "the spool loaded",
         "percent": "how far it got"},
        lambda c, p: f"Count the print {(p or {}).get('file') or 'that ended'}",
        lambda c, p: _count_print(c, p or {}, datetime.now()) or "Counted.")
    ACTION_TYPES["printer.speed"] = ActionType("printer.speed", "Speed",
                                               {"speed": "silent, standard, sport or ludicrous"}, _describe_speed,
                                               _do_speed)


_register()
