"""
core.fitness_manager
======================

A person's fitness plan and what they log against it (DEC-0020,
docs/KITCHEN_FITNESS_PLAN.md, Muse's H-0026): weigh-ins and their trend,
what they ate and its nutrition, timed skill practice (handstand holds in
seconds), and milestones. Personal (core/personal_data.py
PERSONAL_STORES): each person's own file, `fitness.json`, never shared.

**The plan** is Muse's schema (H-0026), with every value the person's:

    targets:    protein_g, calories, calorie_approach ("maintenance" /
                "deficit" / "surplus"), weigh_in_days ["Mon", "Thu"],
                target_weight, target_date, workouts_per_week
    training:   days ["Mon", "Wed", "Fri"], rotation [{name, template_id,
                exercises: [{name, sets, reps, hold_seconds}]}]
    skill_tree: [{skill, daily_minutes, practice: [names], steps:
                [{name, target_seconds | target_reps}]}]
    milestones: [{id, name, done_on}]
    meals:      packed_lunch, lunch_rotation [recipe ids], prep_day "Sun",
                preferences {dislikes, allergies, diet}
    units:      "lb" or "kg" (from the person's country until they choose)

The repo holds this shape and the logic; the numbers live on the device
(DEC-0002). Missions made from the plan: core/fitness_missions.py.

Never punitive (DEC-0014): a missed weigh-in or a heavier day is just a
point on a line; the trend is a 7-day average and a weekly rate, worded
plainly.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import json
import re
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from core import life_events
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
MEALS = ("breakfast", "lunch", "dinner", "snack")
NUTRIENTS = ("kcal", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g", "sodium_mg")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
KG_PER_LB = 0.45359237


def empty_plan() -> dict:
    """A blank fitness plan: targets (protein, calories and approach, weigh-in days, target weight and date, workouts a
    week), training (days and the rotation), the skill tree, milestones, meals (packed lunch, lunch rotation, prep
    day, preferences: dislikes, allergies, diet) and units. None means not set, never a made-up value.
    """
    return {"targets": {"protein_g": None, "calories": None, "calorie_approach": "", "weigh_in_days": [],
                        "target_weight": None, "target_date": None, "workouts_per_week": None},
            "training": {"days": [], "rotation": []},
            "skill_tree": [], "milestones": [],
            "meals": {"packed_lunch": False, "lunch_rotation": [], "prep_day": "",
                      "preferences": {"dislikes": [], "allergies": [], "diet": ""}},
            "units": ""}


def _merge(base: dict, extra: dict) -> dict:
    """Pure logic. `extra` over `base`, key by key, nested dicts merged."""
    out = dict(base)
    for key, value in (extra or {}).items():
        out[key] = _merge(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    return out


# ------------------------------------------------------------------ the plan as text (typed on a phone)

_SETS = re.compile(r"^(?P<name>.*?)\s+(?P<sets>\d+)\s*(?:[x×]|sets?\s+of)\s*(?P<n>\d+)\s*(?P<s>s|sec|secs|seconds)?"
                   r"(?:\s*(?:reps?))?(?P<side>\s+(?:each|per)\s+\w+)?$", re.IGNORECASE)
_HOLD = re.compile(r"^(?P<name>.*?)\s+(?P<n>\d+)\s*(?P<s>s|sec|secs|seconds)(?P<side>\s+(?:each|per)\s+\w+)?$", re.IGNORECASE)


def _exercise_name(m) -> str:
    """The name before the numbers, without a trailing dash or colon; "each leg" kept with it."""
    name = m["name"].rstrip(" -—–:·")
    return f"{name} ({m['side'].strip()})" if m["side"] else name


def parse_exercise(line: str) -> Optional[dict]:
    """Pure logic. "Dips 3x8" → 3 sets of 8; "L-sit 3x20s" → 3 holds of
    20 s; "Plank 60s" → one 60 s hold; anything else is just the name."""
    text = " ".join(str(line or "").split()).strip(" -•*")
    if not text:
        return None
    m = _SETS.match(text)
    if m and m["name"].rstrip(" -—–:·"):
        return {"name": _exercise_name(m), "sets": int(m["sets"]),
                **({"hold_seconds": int(m["n"])} if m["s"] else {"reps": int(m["n"])})}
    m = _HOLD.match(text)
    if m and m["name"].rstrip(" -—–:·"):
        return {"name": _exercise_name(m), "sets": 1, "hold_seconds": int(m["n"])}
    return {"name": text}


def exercise_text(e: dict) -> str:
    """Pure logic. The other way: an exercise as one typed line."""
    name, sets = e.get("name", ""), e.get("sets")
    if e.get("hold_seconds"):
        return f"{name} {sets}x{e['hold_seconds']}s" if sets and sets != 1 else f"{name} {e['hold_seconds']}s"
    if sets and e.get("reps"):
        return f"{name} {sets}x{e['reps']}"
    return name


def parse_skill_step(line: str) -> Optional[dict]:
    """Pure logic. "Wall hold 60s" → a step with a 60 s target; "Tuck 10 reps" → 10 reps."""
    text = " ".join(str(line or "").split()).strip(" -•*")
    if not text:
        return None
    m = _HOLD.match(text)
    if m and m["name"]:
        return {"name": m["name"], "target_seconds": int(m["n"])}
    m = re.match(r"^(?P<name>.*?)\s+(?P<n>\d+)\s*reps?$", text, re.IGNORECASE)
    if m and m["name"]:
        return {"name": m["name"], "target_reps": int(m["n"])}
    return {"name": text}


def skill_step_text(step: dict) -> str:
    """A skill step in words: its name and target ("Handstand 30s", "Pull-up 10 reps")."""
    if step.get("target_seconds"):
        return f"{step.get('name', '')} {step['target_seconds']}s"
    if step.get("target_reps"):
        return f"{step.get('name', '')} {step['target_reps']} reps"
    return step.get("name", "")


def convert(weight: float, unit: str, to: str) -> float:
    """Pure logic. A weight in `unit` ("lb"/"kg") as `to`."""
    if unit == to:
        return weight
    return weight * KG_PER_LB if to == "kg" else weight / KG_PER_LB


def trend(points: list[tuple[date, float]], today: date) -> dict:
    """Pure logic. The weight picture from (day, weight) points, oldest
    first: latest, the 7-day average, the weekly rate over the last 4
    weeks (least squares, needs 3 weigh-ins spread over a week), and the
    change since the first weigh-in."""
    if not points:
        return {"latest": None, "average_7d": None, "weekly_change": None, "since_start": None, "count": 0}
    recent = [w for d, w in points if d > today - timedelta(days=7)]
    window = [(d, w) for d, w in points if d > today - timedelta(days=28)]
    weekly = None
    if len(window) >= 3 and (window[-1][0] - window[0][0]).days >= 7:
        xs = [(d - window[0][0]).days for d, _ in window]
        ys = [w for _, w in window]
        mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
        spread = sum((x - mean_x) ** 2 for x in xs)
        if spread:
            weekly = round(7 * sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / spread, 2)
    return {"latest": points[-1][1], "latest_on": points[-1][0].isoformat(),
            "average_7d": round(sum(recent) / len(recent), 1) if recent else None,
            "weekly_change": weekly, "since_start": round(points[-1][1] - points[0][1], 1), "count": len(points)}


def eta(latest: Optional[float], weekly: Optional[float], target: Optional[float], today: date) -> Optional[str]:
    """Pure logic. When the trend reaches the target weight, or None
    (no target, no trend, or heading the other way)."""
    if latest is None or weekly in (None, 0) or target is None:
        return None
    gap = target - latest
    if gap == 0:
        return today.isoformat()
    if (gap > 0) != (weekly > 0):
        return None
    weeks = gap / weekly
    return (today + timedelta(days=round(weeks * 7))).isoformat() if weeks < 520 else None


def add_up(entries: list[dict]) -> dict:
    """Pure logic. Nutrient totals; a nutrient no entry knows stays None
    (unknown is not zero)."""
    totals: dict = {}
    for n in NUTRIENTS:
        known = [e[n] for e in entries if e.get(n) is not None]
        totals[n] = round(sum(known), 1) if known else None
    return totals


class FitnessManager:
    """`context.fitness`: one person's plan, weigh-ins, food and practice."""

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Opens the person's fitness file (fitness.json in their folder, data/ by default)."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self.path = self.data_dir / "fitness.json"
        self._data: dict = {}
        self._load()

    # ------------------------------------------------------------------ storage

    def _load(self) -> None:
        """Reads the file into its parts: the plan (merged over a blank one so new fields appear), weigh-ins, food, skill
        practice, training days and steps done, habits, the meal plan and prep sessions. A damaged file is logged and
        starts fresh. Undo calls this to reload. Sealed at rest (DEC-0126): a sealed file is opened, one that won't open is copied aside and starts empty.
        """
        try:
            raw = json.loads(open_text(self.path)) if self.path.exists() else {}
        except (OSError, ValueError):
            log.exception("Couldn't read %s; starting fresh.", self.path)
            raw = {}
        self._data = {"plan": _merge(empty_plan(), raw.get("plan") or {}),
                      "weigh_ins": list(raw.get("weigh_ins") or []),
                      "food": list(raw.get("food") or []),
                      "skill_sessions": list(raw.get("skill_sessions") or []),
                      "training_done": list(raw.get("training_done") or []),
                      "training_steps": dict(raw.get("training_steps") or {}),  # date -> [step indexes done]
                      "habits": dict(raw.get("habits") or {}),
                      # date -> meal -> {recipe_id, servings, prep_id}: what's planned (core/meal_plan.py)
                      "meal_plan": dict(raw.get("meal_plan") or {}),
                      # [{id, date, recipe_id, servings, covers: ["2026-10-13:lunch", ...]}]
                      "prep": list(raw.get("prep") or [])}  # date (or week's Monday) -> ["lunch", "prep", ...]

    def _save(self) -> None:
        """Writes the whole file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps(self._data, indent=1, ensure_ascii=False), encoding="utf-8")

    def _record(self, type_: str, summary: str, payload: dict) -> None:
        """Records a fitness change in the life-event history."""
        life_events.record(self, type_, summary, [], payload)

    # ------------------------------------------------------------------ the plan

    @property
    def plan(self) -> dict:
        """A copy of the plan with units filled in, and the training days taken from the Loop's training rhythm when it has
        one (DEC-0052: which days you train is the Loop's; the plan says what each day is).
        """
        plan = json.loads(json.dumps(self._data["plan"]))
        plan["units"] = plan.get("units") or self.default_units()
        # DEC-0052: which days you train is the Loop's; the plan says what each day is.
        rhythm = self._training_rhythm()
        if rhythm is not None:
            from core.the_loop import WEEKDAY_NAMES

            plan["training"]["days"] = [WEEKDAY_NAMES[d] for d in sorted(rhythm.days)]
        return plan

    def _training_rhythm(self):
        """The Loop's training rhythm for this person, or None (logged) when it can't be read: the plan works without
        it.
        """
        try:
            from core.the_loop import training_rhythm

            return training_rhythm(self.context, store=self)
        except Exception:  # the plan still works without the Loop
            log.exception("Couldn't read the training rhythm")
            return None

    def move_training_days_to_loop(self) -> bool:
        """DEC-0052: the plan's own training days become the Loop's
        training rhythm, once, and stop being kept here."""
        from core.the_loop import set_training_days

        days = list(self._data["plan"]["training"].get("days") or [])
        if not (days or self._data["plan"]["training"].get("rotation")):
            return False
        if not set_training_days(self.context, days, store=self):
            return False
        self._data["plan"]["training"]["days"] = []
        self._save()
        return True

    def default_units(self) -> str:
        """lb in the US, Liberia and Myanmar, kg everywhere else (lb when the country can't be told)."""
        from core.region import country_of

        try:
            return "lb" if country_of(self.context) in ("US", "LR", "MM") else "kg"
        except Exception:
            return "lb"

    def update_plan(self, changes: dict) -> dict:
        """Merges `changes` into the plan (nested parts merge; lists replace).
        Training days go to the Loop when this person has one (DEC-0052)."""
        changes = json.loads(json.dumps(changes or {}))
        days = (changes.get("training") or {}).get("days") if isinstance(changes.get("training"), dict) else None
        if days is not None:
            from core.the_loop import set_training_days

            if set_training_days(self.context, days, store=self):
                changes["training"].pop("days")
                changes["training"]["days"] = []  # kept by the Loop, not here
        self._data["plan"] = _merge(self._data["plan"], changes)
        for milestone in self._data["plan"].get("milestones", []):
            milestone.setdefault("id", uuid.uuid4().hex[:8])
            milestone.setdefault("done_on", None)
        self._save()
        self._record("plan_changed", "Updated the fitness plan", {"parts": sorted((changes or {}).keys())})
        return self.plan

    # ------------------------------------------------------------------ weigh-ins

    def log_weight(self, weight: float, on: Optional[str] = None, unit: Optional[str] = None, note: str = "") -> dict:
        """Logs a weigh-in (one per day: a second replaces the first), rejecting a number that can't be a body weight,
        and records it in the history.
        """
        if not 20 <= float(weight) <= 1500:
            raise ValueError("That doesn't look like a body weight.")
        day = on or date.today().isoformat()
        entry = {"id": uuid.uuid4().hex[:10], "date": day, "weight": round(float(weight), 1),
                 "unit": unit or self.plan["units"], "note": note}
        self._data["weigh_ins"] = [w for w in self._data["weigh_ins"] if w["date"] != day] + [entry]
        self._data["weigh_ins"].sort(key=lambda w: w["date"])
        self._save()
        self._record("weigh_in", f"Weighed in at {entry['weight']:g} {entry['unit']}",
                     {"weight": entry["weight"], "unit": entry["unit"], "date": day})
        return entry

    def delete_weight(self, entry_id: str) -> None:
        """Deletes a weigh-in."""
        self._data["weigh_ins"] = [w for w in self._data["weigh_ins"] if w["id"] != entry_id]
        self._save()

    def weigh_ins(self) -> list[dict]:
        """Every weigh-in, oldest first."""
        return list(self._data["weigh_ins"])

    def weight_trend(self, today: Optional[date] = None) -> dict:
        """The weight picture up to today in the plan's units: latest, weekly change, the target and the date it's on
        track for.
        """
        today = today or date.today()
        units = self.plan["units"]
        points = [(date.fromisoformat(w["date"]), convert(w["weight"], w.get("unit", units), units))
                  for w in self._data["weigh_ins"] if w["date"] <= today.isoformat()]
        picture = trend(points, today)
        picture["units"] = units
        target = self.plan["targets"].get("target_weight")
        picture["target"] = target
        picture["on_track_for"] = eta(picture["latest"], picture["weekly_change"], target, today)
        return picture

    # ------------------------------------------------------------------ food

    def log_food(self, meal: str, name: str, nutrients: Optional[dict] = None, on: Optional[str] = None,
                 recipe_id: str = "", servings: float = 1.0, source: str = "quick", planned_id: str = "",
                 out: Optional[dict] = None) -> dict:
        """Logs something eaten (an unknown meal becomes a snack), with whatever nutrients are known (None when not), and
        records it in the history. `out` is what a meal out also keeps: {place, item, count, from (where the numbers
        came from)}, so the same thing there is known next time (core/meal_lookup.py).
        """
        meal = meal if meal in MEALS else "snack"
        entry = {"id": uuid.uuid4().hex[:10], "date": on or date.today().isoformat(), "meal": meal, "name": name,
                 "recipe_id": recipe_id, "servings": servings, "source": source, "planned_id": planned_id}
        for n in NUTRIENTS:
            value = (nutrients or {}).get(n)
            entry[n] = round(float(value), 1) if value is not None else None
        entry.update({k: v for k, v in (out or {}).items() if k in ("place", "item", "count", "from") and v})
        self._data["food"].append(entry)
        self._save()
        protein = f", {entry['protein_g']:g} g protein" if entry["protein_g"] is not None else ""
        self._record("food_logged", f"Ate {name} ({meal}){protein}", {"meal": meal, "date": entry["date"],
                                                                        "recipe_id": recipe_id})
        return entry

    def delete_food(self, entry_id: str) -> None:
        """Deletes a food entry."""
        self._data["food"] = [f for f in self._data["food"] if f["id"] != entry_id]
        self._save()

    def edit_food(self, entry_id: str, nutrients: dict) -> Optional[dict]:
        """Puts the person's own numbers in a food entry (only the ones given); the entry, or None when it's gone."""
        entry = next((f for f in self._data["food"] if f["id"] == entry_id), None)
        if entry is None:
            return None
        for n in NUTRIENTS:
            if nutrients.get(n) is not None:
                entry[n] = round(float(nutrients[n]), 1)
        entry["from"] = "your numbers"
        self._save()
        return entry

    def food_entries(self, since: str = "") -> list[dict]:
        """Everything logged as eaten, in the order it was logged, from a day on when `since` is given."""
        return [f for f in self._data["food"] if f["date"] >= since]

    def food_for_recipe(self, recipe_id: str) -> list[dict]:
        """Every time this person logged eating a recipe."""
        return [f for f in self._data["food"] if f.get("recipe_id") == recipe_id]

    def food_on(self, day: str) -> list[dict]:
        """What was logged as eaten on a day."""
        return [f for f in self._data["food"] if f["date"] == day]

    def day_totals(self, day: Optional[str] = None) -> dict:
        """What was eaten on a day, its totals, and the targets beside them."""
        day = day or date.today().isoformat()
        eaten = self.food_on(day)
        targets = self.plan["targets"]
        return {"date": day, "entries": eaten, "totals": add_up(eaten),
                "targets": {"kcal": targets.get("calories"), "protein_g": targets.get("protein_g")},
                "meals_logged": sorted({e["meal"] for e in eaten}, key=MEALS.index)}

    def daily_history(self, days: int = 28, today: Optional[date] = None) -> list[dict]:
        """Each of the last `days` days' food totals, oldest first, for the charts."""
        today = today or date.today()
        return [{"date": d, **self.day_totals(d)["totals"]}
                for d in ((today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1))]

    # ------------------------------------------------------------------ skill practice

    def log_skill(self, skill: str, step: str = "", seconds: Optional[float] = None, reps: Optional[int] = None,
                  minutes: Optional[float] = None, on: Optional[str] = None, note: str = "") -> dict:
        """Logs skill practice (a hold in seconds, reps or minutes) and records it in the history."""
        entry = {"id": uuid.uuid4().hex[:10], "date": on or date.today().isoformat(), "skill": skill, "step": step,
                 "seconds": seconds, "reps": reps, "minutes": minutes, "note": note}
        self._data["skill_sessions"].append(entry)
        self._save()
        what = f"{seconds:g} s" if seconds else f"{reps} reps" if reps else f"{minutes:g} min" if minutes else "practice"
        self._record("skill_practice", f"{skill}: {step or 'practice'}, {what}", {"skill": skill, "step": step})
        return entry

    def skill_sessions(self, skill: Optional[str] = None) -> list[dict]:
        """Every practice logged, or one skill's (case-insensitive)."""
        return [s for s in self._data["skill_sessions"] if skill is None or s["skill"].lower() == skill.lower()]

    def best_hold(self, skill: str, step: str = "") -> Optional[float]:
        """The longest hold logged for a skill (and step), or None."""
        holds = [s["seconds"] for s in self.skill_sessions(skill) if s.get("seconds") and (not step or s["step"] == step)]
        return max(holds) if holds else None

    def best_reps(self, skill: str, step: str = "") -> Optional[int]:
        """The most reps logged for a skill (and step), or None."""
        counts = [s["reps"] for s in self.skill_sessions(skill) if s.get("reps") and (not step or s["step"] == step)]
        return max(counts) if counts else None

    def practice_minutes(self, skill: str, day: Optional[str] = None) -> float:
        """Minutes practiced on a skill on a day (today by default)."""
        day = day or date.today().isoformat()
        return sum(s.get("minutes") or 0 for s in self.skill_sessions(skill) if s["date"] == day)

    # ------------------------------------------------------------------ training rotation

    def today_training(self, today: Optional[date] = None) -> Optional[dict]:
        """Today's strength day: the next one in the rotation, on a
        training day; None on a rest day (or with no rotation)."""
        today = today or date.today()
        training = self.plan["training"]
        rotation = training.get("rotation") or []
        if not rotation or WEEKDAYS[today.weekday()] not in (training.get("days") or WEEKDAYS):
            return None
        done_before = [t for t in self._data["training_done"] if t["date"] < today.isoformat()]
        done_today = next((t for t in self._data["training_done"] if t["date"] == today.isoformat()), None)
        index = done_today["index"] if done_today else len(done_before) % len(rotation)
        return {**rotation[index], "index": index, "done": done_today is not None}

    def complete_training(self, today: Optional[date] = None) -> Optional[dict]:
        """Marks today's training done (once) and records it; returns today's training, or None on a rest day."""
        day = (today or date.today()).isoformat()
        todays = self.today_training(today)
        if todays is None or todays["done"]:
            return todays
        self._data["training_done"].append({"date": day, "index": todays["index"], "name": todays.get("name", "")})
        self._save()
        self._record("training_done", f"Finished {todays.get('name') or 'training'}", {"date": day})
        return {**todays, "done": True}

    def complete_step(self, index: int, today: Optional[date] = None) -> Optional[dict]:
        """One step (exercise) of today's training; the last one finishes the day."""
        day = (today or date.today()).isoformat()
        todays = self.today_training(today)
        if todays is None:
            return None
        steps = todays.get("exercises") or []
        if steps and not 0 <= index < len(steps):
            raise ValueError(f"Today's training has {len(steps)} steps.")
        done = sorted(set(self._data["training_steps"].get(day, [])) | {index})
        self._data["training_steps"][day] = done
        self._save()
        name = (steps[index].get("name") if steps else todays.get("name")) or f"step {index + 1}"
        self._record("training_step", f"Done: {name}", {"date": day, "step": index})
        if not steps or len(done) >= len(steps):
            return self.complete_training(today)
        return {**todays, "steps_done": done}

    def steps_done(self, day: Optional[str] = None) -> list[int]:
        """Which of a day's training steps are done: all of them when the day's training is done, else the ones ticked
        plus the ones a logged workout covered.
        """
        day = day or date.today().isoformat()
        if any(t["date"] == day for t in self._data["training_done"]):
            todays = self.today_training(date.fromisoformat(day))
            return list(range(len((todays or {}).get("exercises") or []))) or [0]
        ticked = set(self._data["training_steps"].get(day, []))
        return sorted(ticked | self._steps_from_workouts(day))

    def _steps_from_workouts(self, day: str) -> set[int]:
        """DEC-0052/0055: what was performed is the workout log's. An
        exercise of the day's training is done when that day's logged
        workouts hold its prescribed number of sets (a live session, or a
        session logged by hand); a tick still counts on its own."""
        workout = getattr(self.context, "workout", None)
        if workout is None or Path(getattr(workout, "data_dir", "") or "") != self.data_dir:
            return set()
        try:
            todays = self.today_training(date.fromisoformat(day)) or {}
            names = {e.exercise_id: e.name.strip().lower() for e in workout.all_exercises()}
            sets: dict[str, int] = {}
            for session in workout.all_sessions():
                if session.date != day:
                    continue
                for entry in session.sets_logged:
                    name = str(entry.get("name") or names.get(entry.get("exercise_id"), "")).strip().lower()
                    if name and ((entry.get("reps") or 0) > 0 or entry.get("seconds") or entry.get("counted") == "tapped"):
                        sets[name] = sets.get(name, 0) + 1
        except Exception:
            log.exception("Couldn't read the day's workouts for its training steps")
            return set()
        return {i for i, e in enumerate(todays.get("exercises") or [])
                if sets.get(str(e.get("name", "")).strip().lower(), 0) >= max(1, int(e.get("sets") or 1))}

    def mark_habit(self, name: str, day: Optional[str] = None, done: bool = True) -> None:
        """A yes/no for a day (or a week, keyed by its Monday): "lunch", "prep", "protein"."""
        day = day or date.today().isoformat()
        have = set(self._data["habits"].get(day, []))
        have = have | {name} if done else have - {name}
        self._data["habits"][day] = sorted(have)
        self._save()
        if done:
            self._record("habit", f"Done: {name}", {"habit": name, "date": day})

    def has_habit(self, name: str, day: Optional[str] = None) -> bool:
        """Whether a daily yes (packed lunch, protein hit...) is marked for a day."""
        return name in self._data["habits"].get(day or date.today().isoformat(), [])

    def training_days_done(self, since: str) -> list[dict]:
        """The training days finished since a date."""
        return [t for t in self._data["training_done"] if t["date"] >= since]

    # ------------------------------------------------------------------ meal plan (core/meal_plan.py has the logic)

    def planned(self, day: str) -> dict:
        """A day's planned meals (meal -> recipe, servings and the prep session it comes from)."""
        return dict(self._data["meal_plan"].get(day, {}))

    def plan_meal(self, day: str, meal: str, recipe_id: Optional[str], servings: float = 1.0, prep_id: str = "") -> None:
        """Sets (or, with no recipe, clears) one meal of one day."""
        meal = meal if meal in MEALS else "snack"
        slots = self._data["meal_plan"].setdefault(day, {})
        if recipe_id:
            slots[meal] = {"recipe_id": recipe_id, "servings": servings, "prep_id": prep_id}
        else:
            slots.pop(meal, None)
        if not slots:
            self._data["meal_plan"].pop(day, None)
        self._save()

    def prep_sessions(self, since: str = "", until: str = "9999") -> list[dict]:
        """The meal-prep sessions between two dates."""
        return [p for p in self._data["prep"] if since <= p["date"] <= until]

    def add_prep(self, day: str, recipe_id: str, servings: float, covers: list[str]) -> dict:
        """Plans a prep session: cook a recipe on a day for the meals it covers, putting each covered meal on the meal
        plan from that session, and records it.
        """
        session = {"id": uuid.uuid4().hex[:8], "date": day, "recipe_id": recipe_id, "servings": servings,
                   "covers": list(covers), "done": False}
        self._data["prep"].append(session)
        for slot in covers:
            covered_day, meal = slot.split(":")
            slots = self._data["meal_plan"].setdefault(covered_day, {})
            slots[meal] = {"recipe_id": recipe_id, "servings": 1.0, "prep_id": session["id"]}
        self._save()
        self._record("prep_planned", f"Planned meal prep for {day}", {"date": day, "covers": len(covers)})
        return session

    def finish_prep(self, prep_id: str) -> dict:
        """Marks a prep session cooked and records it (ValueError when it's gone)."""
        session = next((p for p in self._data["prep"] if p["id"] == prep_id), None)
        if session is None:
            raise ValueError("There's no prep session like that.")
        session["done"] = True
        self._save()
        self._record("prep_done", "Meal prep done", {"prep": prep_id})
        return dict(session)

    def delete_prep(self, prep_id: str) -> None:
        """Deletes a prep session and the planned meals that came from it."""
        self._data["prep"] = [p for p in self._data["prep"] if p["id"] != prep_id]
        for slots in self._data["meal_plan"].values():
            for meal in [m for m, v in slots.items() if v.get("prep_id") == prep_id]:
                slots.pop(meal)
        self._save()

    def eaten_planned(self, day: str) -> set:
        """The planned meals of a day already logged as eaten."""
        return {f["meal"] for f in self.food_on(day) if f.get("planned_id") == f"{day}:{f['meal']}"}

    # ------------------------------------------------------------------ milestones

    def complete_milestone(self, milestone_id: str, on: Optional[str] = None) -> dict:
        """Marks a plan milestone reached (once) and records it (ValueError when it isn't in the plan)."""
        plan = self._data["plan"]
        milestone = next((m for m in plan.get("milestones", []) if m.get("id") == milestone_id), None)
        if milestone is None:
            raise ValueError("There's no milestone like that in your plan.")
        if not milestone.get("done_on"):
            milestone["done_on"] = on or date.today().isoformat()
            self._save()
            self._record("milestone", f"Milestone: {milestone['name']}", {"milestone": milestone["name"]})
        return dict(milestone)
