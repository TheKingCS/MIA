"""
core.maker_classes
====================

Teaching classes (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Classes: teaching carving as paid workshops"):
a class on a day, its seats and price, who signed up, what each student's materials take, and the money.

**What it does.**
- `class.add`: a class: its title, day and time, place, seats, price a seat, and the recipe each student makes
  (core/craft_recipes.py), so the materials for the class are that recipe once per student.
- `class.signup`: a student: name, how to reach them, paid or not. A full class says so instead.
- `class.cancel`: one student's sign-up off the class, or the whole class cancelled (its sign-ups kept on it, so he
  can let them know).
- `materials(context, cls)`: the recipe checked against his shelf for every student signed up (craft_recipes.check:
  what's short and its shopping cost); `revenue`: price × students (paid and owed).

**How.** The household's `maker_classes.json` (core/maker_store.py, undoable). Money is said through
core.region.money. `offer(context, now)` is the day-before reminder (TIMELY, topic `maker_class_eve`): who's coming,
who hasn't paid, and materials short. `say(context, words)` answers "how's the spoon carving class filling?".
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, money, new_id, number, store_for

log = get_logger(__name__)

OPEN, CANCELLED = "open", "cancelled"


class ClassBook(MakerStore):
    """The household's classes (`classes`: {id, title, date, time, place, seats, price, recipe_id, status, signups
    [{id, name, contact, paid, at, cancelled}]})."""

    FILE = "maker_classes.json"
    ATTR = "maker_classes"
    LISTS = ("classes",)


def book(context) -> ClassBook:
    """The household's ClassBook, kept on the context."""
    return store_for(context, ClassBook)


def _yes(raw) -> bool:
    """Pure logic. Whether a param says yes."""
    return raw is True or str(raw or "").strip().lower() in ("yes", "y", "true", "1", "paid")


def students(cls: dict) -> list:
    """Pure logic. The sign-ups still coming (not cancelled)."""
    return [s for s in cls.get("signups") or [] if not s.get("cancelled")]


def revenue(cls: dict) -> dict:
    """Pure logic. {students, paid, owed, money}: price × students, split paid and owed."""
    coming = students(cls)
    paid = sum(1 for s in coming if s.get("paid"))
    price = float(cls.get("price") or 0)
    return {"students": len(coming), "paid": round(paid * price, 2), "owed": round((len(coming) - paid) * price, 2),
            "money": round(len(coming) * price, 2)}


def add(context, title: str, on: str, seats, price=None, time: str = "", place: str = "", recipe_id: str = "") -> dict:
    """A class on a day with its seats, price a seat, and the recipe each student makes."""
    title = str(title or "").strip()
    when = day(on)
    if not title or when is None:
        raise ValueError("A class needs its title and day (YYYY-MM-DD).")
    count = number(seats, "The seats")
    if not count:
        raise ValueError("How many seats?")
    recipes = getattr(context, "craft_recipes", None)
    if recipe_id and (recipes is None or recipes.get_recipe(recipe_id) is None):
        raise ValueError("That recipe isn't there anymore.")
    return book(context).add("classes", {"title": title, "date": when.isoformat(), "time": str(time or "").strip(),
                                         "place": str(place or "").strip(), "seats": int(count),
                                         "price": number(price, "The price", 0.0), "recipe_id": recipe_id or "",
                                         "status": OPEN, "signups": []})


def _class(context, class_id: str) -> dict:
    """The class by id; ValueError when it isn't there."""
    found = book(context).get("classes", class_id)
    if found is None:
        raise ValueError("That class isn't there anymore.")
    return found


def signup(context, class_id: str, name: str, contact: str = "", paid=False) -> dict:
    """A student signed up; ValueError when the class is full, cancelled or past. The class."""
    cls = _class(context, class_id)
    name = str(name or "").strip()
    if not name:
        raise ValueError("Who's signing up?")
    if cls["status"] != OPEN:
        raise ValueError(f"{cls['title']} is cancelled.")
    if len(students(cls)) >= cls["seats"]:
        raise ValueError(f"{cls['title']} is full ({cls['seats']} seats).")
    entry = {"id": new_id(), "name": name, "contact": str(contact or "").strip(), "paid": _yes(paid),
             "at": date.today().isoformat(), "cancelled": False}
    return book(context).update("classes", cls["id"], signups=list(cls["signups"]) + [entry])


def cancel(context, class_id: str, signup_id: str = "") -> dict:
    """One sign-up cancelled (`signup_id`), else the whole class. The class."""
    cls = _class(context, class_id)
    if signup_id:
        if not any(s["id"] == signup_id for s in cls["signups"]):
            raise ValueError("That sign-up isn't on the class.")
        signups = [{**s, "cancelled": True} if s["id"] == signup_id else s for s in cls["signups"]]
        return book(context).update("classes", cls["id"], signups=signups)
    return book(context).update("classes", cls["id"], status=CANCELLED)


def materials(context, cls: dict) -> Optional[dict]:
    """The class's recipe checked against his shelf once per student (craft_recipes.check): {rows, short,
    shopping_cost, ready}, or None without a recipe or students."""
    from core.craft_recipes import check

    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(cls.get("recipe_id", "")) if recipes is not None and cls.get("recipe_id") else None
    n = len(students(cls))
    if recipe is None or not n:
        return None
    stock = getattr(context, "materials", None)
    state = check(recipe, stock.all_materials() if stock is not None else [], times=n)
    state["short"] = state["shopping"]
    return state


def line(context, cls: dict) -> str:
    """One class in words: day, seats filled, money, materials short."""
    r = revenue(cls)
    text = (f"{cls['title']} on {cls['date']}{' ' + cls['time'] if cls['time'] else ''}: {r['students']} of "
            f"{cls['seats']} seats, {money(r['money'])}")
    if r["owed"]:
        text += f" ({money(r['owed'])} not paid yet)"
    if cls["status"] == CANCELLED:
        return f"{cls['title']} on {cls['date']}: cancelled"
    m = materials(context, cls)
    if m and m["short"]:
        text += "; short: " + ", ".join(f"{x['short']:g} {x['name']}" for x in m["short"][:4])
        if m.get("shopping_cost"):
            text += f" (about {money(m['shopping_cost'])})"
    return text


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """The classes ahead: seats filled, money, materials short; the one his words name when they do."""
    today = today or date.today()
    ahead = [c for c in book(context).items("classes") if day(c["date"]) and day(c["date"]) >= today]
    if not ahead:
        return "No classes ahead. Say \"add a spoon carving class on 2027-01-16, 6 seats, $65\" to set one up."
    said = str(words or "").lower()
    chosen = [c for c in ahead if c["title"].lower() in said] or ahead
    return "; ".join(line(context, c) for c in sorted(chosen, key=lambda c: c["date"])[:5]) + "."


def offer(context, now: datetime) -> list:
    """The daily check: tomorrow's classes (TIMELY): who's coming, who hasn't paid, materials short."""
    from core.communication_gate import TIMELY, Candidate

    out = []
    try:
        tomorrow = (now.date() + timedelta(days=1)).isoformat()
        for c in book(context).items("classes"):
            if c["date"] == tomorrow and c["status"] == OPEN and students(c):
                names = ", ".join(s["name"] for s in students(c)[:8])
                unpaid = [s["name"] for s in students(c) if not s.get("paid")]
                message = f"{line(context, c)}. Coming: {names}." + (
                    f" Not paid yet: {', '.join(unpaid)}." if unpaid else "")
                out.append(Candidate(topic="maker_class_eve", title=f"Class tomorrow: {c['title']}", message=message,
                                     urgency=TIMELY, fingerprint=f"class-eve-{c['id']}"))
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Classes: couldn't be read")
    return out
