"""
core.night_homework
=====================

MIA's homework: what happens after she fails a Night School exercise
(DEC-0308; Zac, 2026-12-30: "when she fails a test what kind of help is she
getting to do better next time, she needs like homework or something, and
structure to follow"). Before this, a failed exercise was thrown away with
a two-sentence note.

**The same steps every time**, for each failure (an *item*):

1. **What went wrong** (`GAPS`): her teacher names the kind of mistake and
   the one lesson, and works a small example of doing it right, on a
   different case so it isn't the answer.
2. **Drill**: a smaller exercise on only that, when the teacher set one.
3. **Redo**: the same exercise, the same test, with the diagnosis, the
   example and what she wrote last time in front of her.
4. **Check**: `REVIEW_DAYS` later, a new exercise on the same thing with no
   help. Passing it is what counts as learned; failing it starts new
   homework.

Homework is done first each night (core/night_school.py), graded by the same
code as any lesson. A step failed `TRIES` times is parked: her teacher is
told to build up to it from something smaller. The kinds of mistake she
makes most (`habits()`) go in front of her on every exercise.

Kept in `homework.json` beside her nights (data/dev/night_school). On the
lab's protected list: she can't mark her own homework.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from core.atomic_write import atomic_write_text

GAPS = {
    "edit": "an edit didn't land, or broke the file: copy the passage exactly, and replace only that",
    "missed": "a requirement was missed: list every one before starting, and tick each off at the end",
    "logic": "the code did the wrong thing: work one example through by hand",
    "unchecked": "it was called done without running its test and reading the result",
    "rules": "one of MIA's own rules was broken: look at how a similar file does it first",
    "knowledge": "something about Python or the library was wrong: look at how it's used elsewhere in the code",
    "other": "something else",
}
DRILL, REDO, CHECK, LEARNED, PARKED, CLOSED = "drill", "redo", "check", "learned", "parked", "closed"
TRIES = 3
REVIEW_DAYS = 7
EXERCISE_KEYS = ("title", "skill", "files", "task", "test_name", "test_code", "real", "objective")


def items(folder: Path) -> list[dict]:
    """Every item, oldest first ([] when there's none or it can't be read)."""
    try:
        found = json.loads((Path(folder) / "homework.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [i for i in found if isinstance(i, dict) and i.get("id")] if isinstance(found, list) else []


def _put(folder: Path, item: dict) -> dict:
    """Saves one item over its earlier self, or adds it."""
    rows = items(folder)
    at = next((n for n, i in enumerate(rows) if i["id"] == item["id"]), None)
    if at is None:
        rows.append(item)
    else:
        rows[at] = item
    Path(folder).mkdir(parents=True, exist_ok=True)
    atomic_write_text(Path(folder) / "homework.json", json.dumps(rows, indent=1))
    return item


def get(folder: Path, item_id: str) -> Optional[dict]:
    """One item, or None."""
    return next((i for i in items(folder) if i["id"] == item_id), None)


def _taught(item: dict, graded: dict, change: str) -> None:
    """Puts the teacher's latest diagnosis on an item (what it didn't say keeps its earlier words), and her change."""
    if graded.get("gap") in GAPS:
        item["gap"] = graded["gap"]
    for key, most in (("note", 600), ("example", 2500)):
        if str(graded.get(key) or "").strip():
            item[key] = str(graded[key]).strip()[:most]
    item["last_change"] = (change or "")[:4000]


def assign(folder: Path, exercise: dict, graded: dict, change: str, today: date, drill_ok: bool = False) -> dict:
    """Homework for an exercise she failed: a drill first when the teacher set a usable one, else straight to the
    redo, due the next night. A failed check closes the item it was checking. One already open for the same test is
    returned as it is."""
    old = get(folder, str(exercise.get("review_of") or ""))
    if old is not None and old["step"] == CHECK:
        _put(folder, {**old, "step": CLOSED, "why": "the check wasn't passed: new homework took its place"})
    same = next((i for i in items(folder) if i["exercise"].get("test_name") == exercise.get("test_name")
                 and i["step"] in (DRILL, REDO)), None)
    if same is not None:
        return same
    n = max([int(i["id"][3:]) for i in items(folder) if i["id"][3:].isdigit()], default=0) + 1
    item = {"id": f"HW-{n:04d}", "set": today.isoformat(), "due": (today + timedelta(days=1)).isoformat(),
            "exercise": {k: exercise[k] for k in EXERCISE_KEYS if k in exercise},
            "skill": exercise.get("skill") or "engine changes", "gap": "other", "note": "", "example": "",
            "drill": None, "step": REDO, "tries": 0, "why": ""}
    _taught(item, graded, change)
    if drill_ok:
        item["drill"] = {**{k: graded["drill"][k] for k in EXERCISE_KEYS if k in graded["drill"]}, "real": False}
        item["step"] = DRILL
    return _put(folder, item)


def due(folder: Path, today: date, limit: int = 2) -> list[dict]:
    """The drills and redos due by today, longest waiting first."""
    rows = [i for i in items(folder) if i["step"] in (DRILL, REDO) and i["due"] <= today.isoformat()]
    return sorted(rows, key=lambda i: (i["due"], i["id"]))[:limit]


def exercise_of(item: dict) -> dict:
    """The exercise an item is on now: its drill, or the one she failed."""
    return item["drill"] if item["step"] == DRILL and item.get("drill") else item["exercise"]


def guide(item: dict) -> str:
    """Pure logic. The help she has in front of her for this step."""
    lines = ["This is homework: you've met this before, and here's what you learned from it.",
             f"What went wrong: {GAPS.get(item['gap'], GAPS['other'])}."]
    if item.get("note"):
        lines.append(f"Your teacher's lesson: {item['note']}")
    if item.get("example"):
        lines.append(f"A worked example of doing it right (a different case, not the answer):\n{item['example']}")
    if item["step"] == REDO and item.get("last_change"):
        lines.append("What you wrote last time, which did not pass (none of it is in the files now):\n"
                     + item["last_change"])
    return "\n\n".join(lines)


def record(folder: Path, item_id: str, outcome: str, today: date, graded: Optional[dict] = None,
           change: str = "") -> Optional[dict]:
    """How a homework step went: passed, on to the next step (drill, redo, then the check a week on); failed, tried
    again the next night with the teacher's new words, or parked after TRIES; an exercise that no longer applies is
    closed."""
    item = get(folder, item_id)
    if item is None:
        return None
    if outcome == "pass":
        item["tries"] = 0
        item["step"] = REDO if item["step"] == DRILL else CHECK
        item["due"] = (today + timedelta(days=1 if item["step"] == REDO else REVIEW_DAYS)).isoformat()
    elif outcome == "fail":
        item["tries"] += 1
        drill = item["step"] == DRILL  # what she wrote for the drill isn't her last try at the exercise itself
        _taught(item, graded or {}, item.get("last_change", "") if drill else change)
        item["due"] = (today + timedelta(days=1)).isoformat()
        if item["tries"] >= TRIES:
            item["step"], item["why"] = PARKED, f"not passed in {TRIES} tries: build up to it from something smaller"
    else:
        item["step"], item["why"] = CLOSED, "the exercise no longer applies to the code as it is"
    return _put(folder, item)


def checks_due(folder: Path, today: date) -> list[dict]:
    """The items waiting for their check with no help, longest waiting first."""
    return sorted((i for i in items(folder) if i["step"] == CHECK and i["due"] <= today.isoformat()),
                  key=lambda i: i["due"])


def learned(folder: Path, item_id: str, today: date) -> Optional[dict]:
    """Her check passed with no help: this one is learned. None when that item isn't waiting for its check."""
    item = get(folder, str(item_id))
    if item is None or item["step"] != CHECK:
        return None
    return _put(folder, {**item, "step": LEARNED, "learned": today.isoformat()})


def habits(folder: Path, most: int = 3) -> list[tuple[str, int]]:
    """The kinds of mistake behind her last 30 items, most often first, with how many."""
    return Counter(i["gap"] for i in items(folder)[-30:] if i["gap"] in GAPS and i["gap"] != "other").most_common(most)


def checklist(folder: Path) -> str:
    """Her usual mistakes as a short list to work against; "" when there are none yet."""
    return "\n".join(f"- {GAPS[g]}" for g, _n in habits(folder))


def for_teacher(folder: Path, today: date) -> str:
    """What her teacher needs when setting the night: the check that's due (one a night), what's parked, and her usual
    mistakes; "" when there's nothing."""
    parts = []
    check = next(iter(checks_due(folder, today)), None)
    if check is not None:
        parts.append(f"One exercise tonight is a check of homework she finished: give it \"review_of\": \"{check['id']}\". "
                     f"A new exercise, no harder than \"{check['exercise'].get('title', '')}\" ({check['skill']}), that "
                     f"needs the same thing ({GAPS[check['gap']]}). Don't say in it that it's a check.")
    parked = [i for i in items(folder) if i["step"] == PARKED][-3:]
    if parked:
        parts.append("Too hard for her so far; build towards one of these with something smaller: "
                     + "; ".join(f"{i['exercise'].get('title', '')} ({i['note'][:160]})" for i in parked) + ".")
    usual = habits(folder)
    if usual:
        parts.append("Her usual mistakes: " + "; ".join(f"{GAPS[g]} ({n})" for g, n in usual) + ".")
    return "\n".join(parts)


def summary(folder: Path) -> dict:
    """For the dev window and the terminal: how many are at each step, what's open, and her usual mistakes."""
    rows = items(folder)
    return {"counts": dict(Counter(i["step"] for i in rows)),
            "habits": [{"gap": g, "what": GAPS[g], "times": n} for g, n in habits(folder)],
            "open": [{"id": i["id"], "title": exercise_of(i).get("title", ""), "step": i["step"], "due": i["due"],
                      "tries": i["tries"]} for i in rows if i["step"] in (DRILL, REDO, CHECK)]}
