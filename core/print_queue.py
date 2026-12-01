"""
core.print_queue
==================

The print queue (docs/future/PRINT_BUSINESS_PLAN.md step 2): orders turned into prints, each print started on his
press, and a finished print counted into the books, so an order says "ready to pack" by itself.

**How a print is tied to what it makes.** A recipe (core/craft_recipes.py, the shop card for a product) names its
sliced file (`CraftRecipe.print_file`, his prints folder's file id, set by `recipe.print_file`), and its `makes` is how
many pieces one print (one plate) makes. A build of that recipe (a Job, core/job_manager.py) of `times` N is N prints,
and makes N × `makes` pieces, the way every build in the workshop counts. So an order's quantity is how many prints
(each making `makes` pieces), and Delivered takes out exactly what its build made (core/business_actions.order.status).
Finishing the build (core/craft_actions.craft.finish) uses up the recipe's materials (its filament line, in grams) and
puts the pieces in stock.

**The queue** (`print_queue.json`, the device's own: it's this PC's printer's; sealed, since it names orders) holds
entries, in order:

- **an order** (`queue_order`): its build started as the order's (core/business_actions.order.build's own path, the
  order marked Building) and an entry for the prints still to do (what earlier entries of that build printed is
  counted, so a re-queue never prints them again); an order already built is refused;
- **stock** (`queue_recipe`): a build of so many prints (or pieces, made into prints) of a recipe, for the shelf;
- **a plain file** (`queue_file`): prints that make nothing for the books (a prototype, a part for the house).

**Starting the next** (`start_next`, the action `printqueue.next`, which names the entry he approved) checks the
entry is still next, its order still open, and prints the recipe's file as it is now; the printer's own start does
the rest (core/printer.py: a free printer, his yes). The entry keeps the print's name, so the watcher's end is only
counted for the print the queue started (`printed`, with the file the printer reports). A finished print counts a
plate, writes it down first, and then, when every plate is done, finishes the build and marks the order Ready
(anything going wrong there is said, never lost). A failed print counts a failure and the plate goes back in the
queue; a print he stopped goes back without counting as a failure. An entry left "printing" when the printer is found
free with nothing running (MIA closed while it ended) is put back in the queue and said (`reconcile`).

**Taking one out** (`remove`): before anything printed, its build is cancelled and its order goes back to Open; after
some printed, the build stays open with what's printed, and queueing the order again prints only the rest. The
watcher's bookkeeping runs as MIA's own change under the grant check and is undoable (core/printer.watch). Undoing a
queue action puts back only the entries it touched, never a print counted since (`merge_on_undo`).

**Changing it** is actions (records, undoable): `printqueue.order`, `printqueue.recipe`, `printqueue.file`,
`printqueue.remove`, `recipe.print_file`; and `printqueue.next` (reaches the printer, his yes). The history keeps each
print's file, when, how long and whether it came out (`history`); an entry's `hours` are the printer's own (machine
time, never his labor). From it (Jarvis round 20): how long his printer really takes for a file (`real_time`, said
beside Bambu's estimate when a print is started), and "print another egg rack" queued from the last one (`again`).
"""

from __future__ import annotations

import json
import math
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

OPEN = ("queued", "printing")
MOST = 100  # prints in one entry (a workshop build's own limit)
_KEYS = {"entry_id": "", "name": "", "file": "", "plates": 1, "printed": 0, "failed": 0, "status": "queued",
         "job_id": "", "order_id": "", "recipe_id": "", "added_at": "", "started_at": "", "started_name": "",
         "hours": 0.0}


def _path(context) -> Path:
    """The queue's file: the device's `print_queue.json`, beside the printer it feeds."""
    from core.printer import _device

    return _device(context) / "print_queue.json"


def read_file(path: Path) -> dict:
    """A queue file as {"entries", "history"} (both empty for a file that's missing, won't open or isn't a queue:
    open_text sets a sealed one that won't open aside), read through `_parsed`: each entry has every field, so a
    damaged one can't break a page."""
    try:
        got = json.loads(open_text(path)) if Path(path).exists() else {}
    except Exception:  # noqa: BLE001 - a queue that can't be read starts empty
        log.exception("Couldn't read the print queue")
        got = {}
    return _parsed(got)


def _parsed(got) -> dict:
    """Pure logic. A queue's JSON as {"entries", "history"}, every entry with every field (a damaged one skipped)."""
    if not isinstance(got, dict):
        got = {}
    entries = []
    for e in got.get("entries") or []:
        if isinstance(e, dict) and e.get("entry_id"):
            entry = dict(_KEYS)
            entry.update({k: e[k] for k in _KEYS if k in e})
            try:
                entry["plates"], entry["printed"], entry["failed"] = (int(entry["plates"]), int(entry["printed"]),
                                                                      int(entry["failed"]))
            except (TypeError, ValueError):
                continue
            entries.append(entry)
    history = [h for h in got.get("history") or [] if isinstance(h, dict)]
    return {"entries": entries, "history": history}


def merge_on_undo(path: Path, old: Optional[bytes], label: str) -> Optional[bytes]:
    """What "undo" writes back to the queue file (core/undo_log._restore): for an action on the queue, only the entries
    that action touched go back (an entry it added is taken out, one it took out comes back), while every print the
    watcher counted since stays counted and the history is kept whole, so undoing an older change never loses a
    plate; an entry added since that's on the printer or has printed is never taken out. Undoing the watcher's own count (`printqueue_printed`) puts the whole file back. Another file, or a queue
    that can't be read, is left to the plain restore."""
    from core import at_rest

    path = Path(path)
    if path.name != "print_queue.json" or label == "printqueue_printed" or not path.exists():
        return old
    try:
        text = old.decode("utf-8") if old is not None else "{}"
        if at_rest.is_sealed(text):
            text = at_rest.unseal(text)
        before = _parsed(json.loads(text))
    except Exception:  # noqa: BLE001 - a copy that can't be read is restored as it was
        log.exception("Couldn't merge the print queue's undo")
        return old
    now = read_file(path)
    current = {e["entry_id"]: e for e in now["entries"]}
    merged = []
    before_ids = set()
    for entry in before["entries"]:
        before_ids.add(entry["entry_id"])
        kept = current.get(entry["entry_id"])
        if kept is None:
            merged.append(entry)  # one the undone action took out (or nothing changed it since)
        elif kept["status"] == "cancelled" and entry["status"] != "cancelled":
            merged.append({**kept, "status": entry["status"]})  # its removal undone, its count kept
        else:
            merged.append(kept)  # everything counted since stays
    for entry in now["entries"]:  # one added since that's on the printer or has printed is never taken out
        if entry["entry_id"] not in before_ids and (entry["status"] == "printing" or entry["printed"] > 0):
            merged.append(entry)
    text = json.dumps({"entries": merged, "history": now["history"]}, indent=1)
    return at_rest.seal_text(path, text).encode("utf-8")


def entries_in(path: Path) -> list[dict]:
    """A queue file's entries ([] for one that's missing or won't open)."""
    return read_file(path)["entries"]


def _read(context) -> dict:
    """The queue as kept. Read every time, so undo's restore is seen."""
    return read_file(_path(context))


def _write(context, queue: dict) -> None:
    """Keeps the queue through atomic_write_text, so "undo that" restores it."""
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(queue, indent=1))


def entries(context) -> list[dict]:
    """The queue's open entries, in order (queued and the one printing)."""
    return [e for e in _read(context)["entries"] if e["status"] in OPEN]


def history(context, many: int = 20) -> list[dict]:
    """The last prints, newest first: {file, name, entry_id, at, ok, seconds, stopped}."""
    return list(reversed(_read(context)["history"]))[:many]


def _entry(name: str, file: str, plates: int, **links) -> dict:
    """A new queued entry."""
    entry = dict(_KEYS)
    entry.update({"entry_id": uuid.uuid4().hex[:10], "name": name, "file": file, "plates": plates,
                  "added_at": datetime.now().isoformat(timespec="seconds"), **links})
    return entry


def _add(context, entry: dict) -> dict:
    """Puts an entry at the end of the queue."""
    queue = _read(context)
    queue["entries"].append(entry)
    _write(context, queue)
    return entry


def _count(value, what: str = "prints") -> int:
    """A count from his words or a form: a whole number from 1 to MOST; ValueError otherwise."""
    try:
        got = int(float(value))
    except (TypeError, ValueError):
        raise ValueError(f"How many {what}: a number from 1 to {MOST}.") from None
    if not 1 <= got <= MOST:
        raise ValueError(f"How many {what}: a number from 1 to {MOST}.")
    return got


# ------------------------------------------------------------------ what's printable


def print_recipe(context, recipe_id: str):
    """The recipe, when it has a print file that's still in his prints folder; ValueError otherwise."""
    from core import printer

    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(recipe_id) if recipes is not None else None
    if recipe is None:
        raise ValueError("That recipe isn't there.")
    if not getattr(recipe, "print_file", ""):
        raise ValueError(f"{recipe.name} has no print file: choose its sliced file on the Printer page (Makes).")
    printer.file_path(context, recipe.print_file)
    return recipe


def recipes_printed(context) -> list:
    """The recipes that print from a file."""
    recipes = getattr(context, "craft_recipes", None)
    return [r for r in (recipes.all_recipes() if recipes is not None else []) if getattr(r, "print_file", "")]


def _printed_for_job(queue: dict, job_id: str) -> int:
    """How many prints every entry of a build has printed (cancelled ones too)."""
    return sum(e["printed"] for e in queue["entries"] if job_id and e["job_id"] == job_id)


def _open_job(context, order):
    """The order's build still being made, or None."""
    jobs = getattr(context, "jobs", None)
    return next((j for j in (jobs.all_jobs() if jobs is not None else []) if j.job_id in order.job_ids
                 and j.status not in ("Complete", "Cancelled")), None)


def orders_to_print(context) -> list[dict]:
    """Open orders whose recipe prints and that have nothing in the queue now: {order_id, title, quantity (prints),
    pieces, recipe, plates (prints still to do)}."""
    book = getattr(context, "business", None)
    if book is None:
        return []
    queue = _read(context)
    queued = {e["order_id"] for e in queue["entries"] if e["order_id"] and e["status"] in OPEN}
    printed = {r.recipe_id: r for r in recipes_printed(context)}
    out = []
    for order in book.orders:
        recipe = printed.get(order.recipe_id)
        if order.status not in ("Open", "Building") or order.order_id in queued or recipe is None:
            continue
        job = _open_job(context, order)
        if job is None and order.job_ids and order.status == "Building":
            continue  # built already: nothing to print
        left = (int(job.times or 1) - _printed_for_job(queue, job.job_id)) if job is not None else int(order.quantity)
        if left <= 0:
            continue
        out.append({"order_id": order.order_id, "title": order.title, "quantity": order.quantity,
                    "pieces": round(order.quantity * float(recipe.makes or 1)), "recipe": recipe.name, "plates": left})
    return out


# ------------------------------------------------------------------ queueing


def queue_order(context, order_id: str) -> str:
    """Queues an order's prints still to do: its build started as the order's (marked Building) when it has none, then
    an entry for the prints that build still needs. ValueError when the order isn't there, isn't open, is queued
    already, is built already, or doesn't print."""
    book = getattr(context, "business", None)
    jobs = getattr(context, "jobs", None)
    order = book.get_order(order_id) if book is not None else None
    if order is None:
        raise ValueError("That order isn't there.")
    if jobs is None:
        raise ValueError("The workshop's builds aren't on this MIA.")
    if order.status not in ("Open", "Building"):
        raise ValueError(f"{order.title} is {order.status}: nothing to print for it.")
    if any(e["order_id"] == order_id for e in entries(context)):
        raise ValueError(f"{order.title} is in the print queue already.")
    recipe = print_recipe(context, order.recipe_id)
    job = _open_job(context, order)
    if job is None and order.job_ids and order.status == "Building":
        raise ValueError(f"{order.title}'s build is done already: mark it Ready when it's packed.")
    if job is None:  # the order's build, the way order.build starts it
        from core.business_actions import _build

        _count(order.quantity)
        _build(context, {"order_id": order_id})
        order = book.get_order(order_id)
        job = jobs.get_job(order.job_ids[0])
    left = int(job.times or 1) - _printed_for_job(_read(context), job.job_id)
    if left <= 0:
        raise ValueError(f"{order.title}'s prints are all printed: finish its build in the Workshop.")
    _add(context, _entry(order.title, recipe.print_file, left, job_id=job.job_id, order_id=order_id,
                         recipe_id=recipe.recipe_id))
    pieces = left * float(recipe.makes or 1)
    return (f"Queued {left} print{'s' if left != 1 else ''} of {recipe.name} for {order.title}"
            + (f" ({pieces:g} pieces)." if float(recipe.makes or 1) != 1 else "."))


def plates_for(recipe, plates=None, pieces=None) -> int:
    """Pure logic. Prints asked for, or worked out from pieces (as many prints as make at least that many); ValueError
    for neither, or a count out of range."""
    if pieces not in (None, ""):
        try:
            wanted = int(float(pieces))
        except (TypeError, ValueError):
            raise ValueError(f"How many pieces: a whole number.") from None
        if wanted < 1:
            raise ValueError("How many pieces: one at least.")
        return _count(math.ceil(wanted / max(1.0, float(recipe.makes or 1))))
    return _count(plates)


def queue_recipe(context, recipe_id: str, plates=None, pieces=None) -> str:
    """Queues prints of a recipe for stock: a build of that many prints (or enough prints for so many pieces), then
    its entry. ValueError for a recipe that doesn't print or a count out of range."""
    from core.craft_actions import _start

    recipe = print_recipe(context, recipe_id)
    plates = plates_for(recipe, plates, pieces)
    jobs = getattr(context, "jobs", None)
    if jobs is None:
        raise ValueError("The workshop's builds aren't on this MIA.")
    before = {j.job_id for j in jobs.all_jobs()}
    _start(context, {"recipe_id": recipe_id, "times": plates})
    job = next(j for j in jobs.all_jobs() if j.job_id not in before)
    _add(context, _entry(f"{recipe.name} for stock", recipe.print_file, plates, job_id=job.job_id,
                         recipe_id=recipe_id))
    pieces_made = plates * float(recipe.makes or 1)
    return (f"Queued {plates} print{'s' if plates != 1 else ''} of {recipe.name} for stock"
            + (f" ({pieces_made:g} pieces)." if float(recipe.makes or 1) != 1 else "."))


def queue_file(context, file_id: str, plates=1) -> str:
    """Queues prints of a file that make nothing for the books. ValueError for a file that isn't his or a bad
    count."""
    from core import printer

    plates = _count(plates)
    path = printer.file_path(context, file_id)
    _add(context, _entry(printer._name(path), file_id, plates))
    return f"Queued {plates} print{'s' if plates != 1 else ''} of {printer._name(path)}."


def remove(context, entry_id: str) -> str:
    """Takes an entry out of the queue. Before any of its build printed, the build is cancelled and its order goes
    back to Open; after some printed, the build stays open with what's printed (queueing the order again prints the
    rest). One on a running print can't be taken out (stop the print first); one marked printing on a free printer
    can. ValueError when it isn't there."""
    from core import printer

    queue = _read(context)
    entry = next((e for e in queue["entries"] if e["entry_id"] == entry_id and e["status"] in OPEN), None)
    if entry is None:
        raise ValueError("That isn't in the print queue.")
    if entry["status"] == "printing" and printer.status(context).state in printer.BUSY:
        raise ValueError(f"{entry['name']} is on the printer now: stop the print first.")
    entry["status"] = "cancelled"
    _write(context, queue)
    said = f"Took {entry['name']} out of the queue."
    jobs, book = getattr(context, "jobs", None), getattr(context, "business", None)
    if entry["job_id"] and jobs is not None and jobs.get_job(entry["job_id"]) is not None:
        done = _printed_for_job(queue, entry["job_id"])
        if done == 0:
            jobs.update_job(entry["job_id"], status="Cancelled")
            order = book.get_order(entry["order_id"]) if book is not None and entry["order_id"] else None
            if order is not None and order.status == "Building":
                book.update_order(order.order_id, status="Open", job_ids=[j for j in order.job_ids
                                                                          if j != entry["job_id"]])
            said += " Its build is cancelled" + (", and the order is open again." if entry["order_id"] else ".")
        else:
            said += f" Its build stays open with {done} printed; queue it again to print the rest."
    return said


def link_file(context, recipe_id: str, file_id: str) -> str:
    """Names the sliced file a recipe prints from ("" takes it off). ValueError for a recipe or file that isn't
    there."""
    from core import printer

    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(recipe_id) if recipes is not None else None
    if recipe is None:
        raise ValueError("That recipe isn't there.")
    if not file_id:
        recipes.update_recipe(recipe_id, print_file="")
        return f"{recipe.name} no longer prints from a file."
    path = printer.file_path(context, file_id)
    recipes.update_recipe(recipe_id, print_file=file_id)
    each = f", {recipe.makes:g} a print" if float(recipe.makes or 1) != 1 else ""
    return f"{recipe.name} prints from {printer._name(path)}{each}."


# ------------------------------------------------------------------ printing


def up_next(context) -> Optional[dict]:
    """The entry to print next: the first queued one with plates left."""
    return next((e for e in entries(context) if e["status"] == "queued" and e["printed"] < e["plates"]), None)


def on_printer(context) -> Optional[dict]:
    """The entry on the printer now, if the queue started it."""
    return next((e for e in entries(context) if e["status"] == "printing"), None)


def _entry_file(context, entry: dict) -> str:
    """The file an entry prints now: its recipe's file as it is now (re-sliced since it was queued), else its own."""
    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(entry["recipe_id"]) if recipes is not None and entry["recipe_id"] else None
    return getattr(recipe, "print_file", "") or entry["file"]


def _check_next(context, entry_id: str = "") -> dict:
    """The entry to start: the next one (the one named, which must still be next), its order still open. ValueError
    otherwise."""
    entry = up_next(context)
    if entry is None:
        raise ValueError("Nothing is waiting in the print queue.")
    if entry_id and entry["entry_id"] != entry_id:
        raise ValueError("The queue changed: look again before starting the next print.")
    book = getattr(context, "business", None)
    order = book.get_order(entry["order_id"]) if book is not None and entry["order_id"] else None
    if entry["order_id"] and (order is None or order.status not in ("Open", "Building")):
        raise ValueError(f"{entry['name']}'s order is {order.status if order else 'gone'}: take it out of the queue.")
    return entry


def start_next(context, now: Optional[datetime] = None, entry_id: str = "") -> str:
    """Starts the next entry's print on the printer (core/printer's own start: a free printer, a sliced file) and
    marks it as on the printer, with the print's name the watcher will see. ValueError when there's nothing to start
    or the entry named isn't next."""
    from core import printer

    entry = _check_next(context, entry_id)
    file_id = _entry_file(context, entry)
    said = printer._do_print(context, {"file": file_id})
    queue = _read(context)
    for e in queue["entries"]:
        if e["entry_id"] == entry["entry_id"]:
            e["status"], e["file"] = "printing", file_id
            e["started_at"] = (now or datetime.now()).isoformat(timespec="seconds")
            e["started_name"] = printer._name(printer.file_path(context, file_id))
    _write(context, queue)
    return f"{said} It's {entry['name']}, {entry['printed'] + 1} of {entry['plates']}."


def printed(context, ok: bool, now: Optional[datetime] = None, file: str = "", stopped: bool = False,
            loaded: str = "") -> str:
    """The print on the printer ended (core/printer.watch): counted only when it's the print the queue started (its
    name, when the printer gives one). A good print counts a plate, written down first; every plate done finishes the
    build and marks the order Ready. A failed print counts a failure and goes back in the queue; a print he stopped
    goes back without one. Returns what to add to the watcher's words ("" when it isn't the queue's)."""
    now = now or datetime.now()
    queue = _read(context)
    entry = next((e for e in queue["entries"] if e["status"] == "printing"), None)
    if entry is None or (file and entry["started_name"] and file != entry["started_name"]):
        return ""
    try:
        seconds = int((now - datetime.fromisoformat(entry["started_at"])).total_seconds())
    except ValueError:
        seconds = 0
    queue["history"].append({"entry_id": entry["entry_id"], "file": entry["file"], "name": entry["name"],
                             "at": now.isoformat(timespec="seconds"), "ok": ok, "stopped": stopped,
                             "seconds": max(0, seconds)})
    queue["history"] = queue["history"][-500:]
    entry["hours"] = round(float(entry["hours"] or 0) + max(0, seconds) / 3600, 2)
    done = False
    if ok:
        entry["printed"] += 1
        done = entry["printed"] >= entry["plates"]
        entry["status"] = "done" if done else "queued"
        said = "" if done else f"{entry['name']}: {entry['printed']} of {entry['plates']} printed."
    else:
        entry["failed"] += 0 if stopped else 1
        entry["status"] = "queued"
        said = f"That plate of {entry['name']} goes back in the queue."
    _write(context, queue)  # the count first: whatever happens next, the plate isn't lost
    if done:
        said = _finished(context, entry, loaded)
    nxt = up_next(context)
    if nxt is not None and not stopped:
        said += f" Next up: {nxt['name']} ({nxt['printed'] + 1} of {nxt['plates']}): clear the plate and press Print " \
                f"Next."
    return said.strip()


def _finished(context, entry: dict, loaded: str = "") -> str:
    """Every plate of an entry printed: its build finished (no labor hours: the printer's time isn't his, it's kept as
    the entry's `hours`), its filament taken from the loaded spool when the recipe's lines don't name one, and the
    order marked Ready. Says it; a build that can't be finished is said, never lost."""
    problem = ""
    if entry["job_id"]:
        jobs = getattr(context, "jobs", None)
        job = jobs.get_job(entry["job_id"]) if jobs is not None else None
        if job is not None and job.status not in ("Complete", "Cancelled"):
            from core.craft_actions import _finish

            try:
                untaken = _spool_untaken(context, job)
                _finish(context, {"job_id": job.job_id, "hours": 0})
                if untaken:
                    from core import filament

                    filament.use(context, untaken, loaded)
            except Exception as error:  # noqa: BLE001 - the count is kept; the build is said and left to finish
                log.exception("Couldn't finish the print build %s", job.job_id)
                problem = f" I couldn't finish its build in the Workshop ({error}): finish it there."
    book = getattr(context, "business", None)
    order = book.get_order(entry["order_id"]) if book is not None and entry["order_id"] else None
    if order is not None and order.status in ("Open", "Building"):
        book.update_order(order.order_id, status="Ready")
        return f"{order.title} is printed ({entry['plates']} of {entry['plates']}): ready to pack.{problem}"
    if entry["job_id"]:
        return f"{entry['name']} is printed and in stock.{problem}"
    return f"{entry['name']} is printed."


def _spool_untaken(context, job) -> float:
    """Grams the build's prints used that its recipe's lines won't take from a spool (no filament line, or one naming
    no spool he has): the sliced grams times its prints; 0 when a line does."""
    from core import filament, printer
    from core.craft_recipes import uses

    recipes, materials = getattr(context, "craft_recipes", None), getattr(context, "materials", None)
    recipe = recipes.get_recipe(job.recipe_id) if recipes is not None else None
    if recipe is None or materials is None:
        return 0.0
    taken = uses(recipe, materials.all_materials(), job.times)["used"]
    if any(filament.is_spool(material) for material, _ in taken):
        return 0.0
    try:
        grams = printer.slice_info(printer.file_path(context, recipe.print_file))[1]
    except ValueError:
        return 0.0
    return float(grams or 0) * int(job.times or 1)


def reconcile(context) -> str:
    """An entry still marked printing while the printer is free with nothing running (MIA was closed when it ended,
    or it was cleared at the printer) goes back in the queue, said once; "" when there's none."""
    queue = _read(context)
    stuck = [e for e in queue["entries"] if e["status"] == "printing"]
    if not stuck:
        return ""
    for e in stuck:
        e["status"] = "queued"
    _write(context, queue)
    names = ", ".join(e["name"] for e in stuck)
    return (f"I lost track of {names}'s print while I wasn't watching, so it's back in the queue. If it printed, take "
            f"it out of the queue and finish its build in the Workshop.")


# ------------------------------------------------------------------ what the history knows (Jarvis round 20)


def real_time(context, file_id: str) -> Optional[int]:
    """How long his printer really takes for a file: the middle of its good prints' times (seconds), or None before
    one has printed."""
    times = sorted(h["seconds"] for h in _read(context)["history"]
                   if h.get("file") == file_id and h.get("ok") and int(h.get("seconds") or 0) > 0)
    return times[len(times) // 2] if times else None


def again(context, words: str) -> str:
    """"Print another egg rack": the last print whose name his words name, queued again, one print (as stock of its
    recipe when it had one, else the file). ValueError when nothing he printed is called that."""
    import re

    said = {w for w in re.findall(r"[a-z0-9]+", str(words or "").lower()) if len(w) > 2 and w not in
            {"print", "another", "again", "one", "more", "the", "those", "that", "for", "stock"}}
    singular = lambda ws: {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in ws}  # noqa: E731
    said = singular(said)
    if not said:
        raise ValueError("Print another what? Say its name, like \"print another egg rack\".")
    queue = _read(context)
    by_id = {e["entry_id"]: e for e in queue["entries"]}
    for h in reversed(queue["history"]):
        if not h.get("ok"):
            continue
        entry = by_id.get(h.get("entry_id"), {})
        name = entry.get("name") or h.get("name", "")
        if said <= singular(set(re.findall(r"[a-z0-9]+", name.lower()))) | singular(
                set(re.findall(r"[a-z0-9]+", str(h.get("file", "")).lower()))):
            if entry.get("recipe_id"):
                return queue_recipe(context, entry["recipe_id"], 1)
            return queue_file(context, h["file"], 1)
    raise ValueError(f"I don't see a print called {words} in what you've printed.")


# ------------------------------------------------------------------ the actions


def _wrap(do):
    """An execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _describe_order(context, params) -> str:
    """The approval sentence for printqueue.order: the prints still to do, and the pieces they make."""
    book = getattr(context, "business", None)
    order = book.get_order(str(params.get("order_id") or "")) if book is not None else None
    if order is None:
        raise ValueError("That order isn't there.")
    recipe = print_recipe(context, order.recipe_id)
    row = next((o for o in orders_to_print(context) if o["order_id"] == order.order_id), None)
    if row is None:
        raise ValueError(f"{order.title} has nothing to print now.")
    pieces = row["plates"] * float(recipe.makes or 1)
    return (f"Queue {row['plates']} print{'s' if row['plates'] != 1 else ''} of {recipe.name} for {order.title}"
            + (f" ({pieces:g} pieces)" if float(recipe.makes or 1) != 1 else ""))


def _describe_recipe(context, params) -> str:
    """The approval sentence for printqueue.recipe."""
    recipe = print_recipe(context, str(params.get("recipe_id") or ""))
    plates = plates_for(recipe, params.get("plates"), params.get("pieces"))
    pieces = plates * float(recipe.makes or 1)
    return (f"Queue {plates} print{'s' if plates != 1 else ''} of {recipe.name} for stock"
            + (f" ({pieces:g} pieces)" if float(recipe.makes or 1) != 1 else ""))


def _describe_file(context, params) -> str:
    """The approval sentence for printqueue.file."""
    from core import printer

    path = printer.file_path(context, str(params.get("file") or ""))
    plates = _count(params.get("plates") or 1)
    return f"Queue {plates} print{'s' if plates != 1 else ''} of {printer._name(path)}"


def _describe_remove(context, params) -> str:
    """The approval sentence for printqueue.remove."""
    entry = next((e for e in entries(context) if e["entry_id"] == str(params.get("entry_id") or "")), None)
    if entry is None:
        raise ValueError("That isn't in the print queue.")
    return f"Take {entry['name']} out of the print queue"


def _describe_next(context, params) -> str:
    """The approval sentence for printqueue.next: the printer's own sentence for the file, naming the entry it was
    proposed for."""
    from core.printer import _describe_print

    entry = _check_next(context, str(params.get("entry_id") or ""))
    return f"{_describe_print(context, {'file': _entry_file(context, entry)})} ({entry['name']}, " \
           f"{entry['printed'] + 1} of {entry['plates']})"


def _describe_link(context, params) -> str:
    """The approval sentence for recipe.print_file."""
    from core import printer

    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(str(params.get("recipe_id") or "")) if recipes is not None else None
    if recipe is None:
        raise ValueError("That recipe isn't there.")
    file_id = str(params.get("file") or "")
    if not file_id:
        return f"Take {recipe.name}'s print file off"
    return f"{recipe.name} prints from {printer._name(printer.file_path(context, file_id))}"


def _register() -> None:
    """Puts the queue's actions on the contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    for kind, label, doc, describe, do in (
            ("printqueue.order", "Queue Prints", {"order_id": "the order"}, _describe_order,
             lambda c, p: queue_order(c, str(p.get("order_id") or ""))),
            ("printqueue.recipe", "Print For Stock",
             {"recipe_id": "the recipe", "plates": "how many prints", "pieces": "or how many pieces"},
             _describe_recipe, lambda c, p: queue_recipe(c, str(p.get("recipe_id") or ""), p.get("plates"),
                                                         p.get("pieces"))),
            ("printqueue.file", "Queue", {"file": "a print file's id", "plates": "how many prints"}, _describe_file,
             lambda c, p: queue_file(c, str(p.get("file") or ""), p.get("plates") or 1)),
            ("printqueue.remove", "Remove", {"entry_id": "the queue entry"}, _describe_remove,
             lambda c, p: remove(c, str(p.get("entry_id") or ""))),
            ("printqueue.next", "Print Next", {"entry_id": "the entry he saw as next"}, _describe_next,
             lambda c, p: start_next(c, entry_id=str(p.get("entry_id") or ""))),
            ("recipe.print_file", "Makes", {"recipe_id": "the recipe", "file": "a print file's id, or empty"},
             _describe_link, lambda c, p: link_file(c, str(p.get("recipe_id") or ""), str(p.get("file") or "")))):
        ACTION_TYPES[kind] = ActionType(kind, label, doc, _wrap(describe), _wrap(do))


_register()
