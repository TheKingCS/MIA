"""
core.planting_now
===================

What to plant now, and when to plant one crop (Jarvis brainstorm, round 5), for crops he hasn't planned yet: "what
can I plant now?", "when should I plant potatoes?", "is it too late for tomatoes?". The Planner's crop calendar
(core/garden_plans.py `CROPS`, from US land-grant extension planting calendars) dated from his last spring frost
(`garden.last_frost`, kept when he plans a garden or says it), never an assumed date: without it, she asks. Also a
named month's planting (`say_next_month`), when to order seeds (`say_order_seeds`, a month before the first indoor
start), seed starting, garlic and the fall garden from his first fall frost.

How: `window(crop, last_frost, today)` (pure) says where today falls for a crop: start indoors, transplant or sow,
coming up (with its date), or past its spring window. `now(last_frost, today)` lists the crops whose step falls in
the next DUE_DAYS days or the last LATE_DAYS (still fine). A crop is named by whole words (`crop_named`: "sweet
potatoes" are never potatoes, "peanuts" never peas); a crop sown again and again is still sowable through the summer,
until its days to harvest before his first frost (`garden.first_frost`). `say_now` and `say_crop` read his frost date and put it in
words; `say_garlic` is fall's garlic, from his first frost. `keep_frost` keeps a frost date from his words ("my last
frost is April 20"); everything else is read-only. With nothing due yet (winter), `say_now` says the next ones
coming and when (`coming_up`), so "what should I plant this month?" in December says what's next. `say_next_month`
answers "what about next month?": what falls in next calendar month, with the days counted from today.
`say_seed_starting` answers "when do I start the seeds?": each crop started indoors and its date, still ahead, from
his frost (the nineteenth live sweep, 2026-12-01). `say_fall` answers "what should I plant in the fall?": each
cold-hardy crop's last day to sow or transplant, counted back from his first frost (`fall_dates`), this year's still
ahead, else next year's (a sweep, 2026-12-01: she had asked for his spring frost).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

DUE_DAYS = 14  # a step this soon is "now"
LATE_DAYS = 14  # and one this recent is still fine to do
SEASON_AFTER_DAYS = 90  # this long after the last frost, the spring that counts is next year's


_WORDS = {  # what he'd call each crop, whole words; several words before one ("sweet potato" before "potato")
    "tomato": ("tomato", "tomatoes"), "pepper": ("pepper", "peppers", "bell pepper", "hot peppers", "chili", "chilies"),
    "eggplant": ("eggplant", "eggplants"), "basil": ("basil",), "okra": ("okra",), "melon": ("melon", "melons",
    "cantaloupe", "cantaloupes", "muskmelon"), "watermelon": ("watermelon", "watermelons"),
    "cucumber": ("cucumber", "cucumbers", "cukes"), "zucchini": ("zucchini", "summer squash", "yellow squash"),
    "winter_squash": ("winter squash", "acorn squash", "butternut", "butternut squash", "squash"),
    "pumpkin": ("pumpkin", "pumpkins"), "bean_bush": ("bush beans", "bush bean", "green beans", "snap beans",
    "string beans", "beans", "bean"), "bean_pole": ("pole beans", "pole bean"), "corn": ("sweet corn", "corn"),
    "sweet_potato": ("sweet potato", "sweet potatoes", "slips"), "lettuce": ("lettuce", "salad greens"),
    "spinach": ("spinach",), "chard": ("swiss chard", "chard"), "kale": ("kale",), "broccoli": ("broccoli",),
    "cabbage": ("cabbage", "cabbages"), "cauliflower": ("cauliflower",), "peas": ("peas", "pea", "snap peas",
    "snow peas", "sugar snap peas"), "carrot": ("carrot", "carrots"), "beet": ("beet", "beets"),
    "radish": ("radish", "radishes"), "turnip": ("turnip", "turnips"), "onion": ("onion", "onions", "onion sets",
    "scallions", "green onions"), "leek": ("leek", "leeks"), "potato": ("potato", "potatoes", "seed potatoes"),
    "cilantro": ("cilantro", "coriander"), "parsley": ("parsley",), "dill": ("dill",),
}


def crop_named(said: str):
    """Pure logic. The crop his words name, by whole words, the longest name first ("sweet potatoes" is never
    potatoes, "peppermint" never peppers, "acorn squash" never corn), or None."""
    from core.garden_plans import CROPS

    text = " " + " ".join(re.sub(r"[^a-z ]", " ", str(said or "").lower()).split()) + " "
    pairs = sorted(((w, cid) for cid, words in _WORDS.items() for w in words), key=lambda p: -len(p[0]))
    for words, cid in pairs:
        if f" {words} " in text and cid in CROPS:
            return CROPS[cid]
    return None


def _frost(context, today: date) -> Optional[date]:
    """His last spring frost for the season ahead, from `garden.last_frost`, or None: this year's until three months
    after it, then the same day next year (in November the spring that counts is the coming one); a date saved with
    its year is moved to this year's or next year's the same way, never two years on (the nineteenth sweep's review)."""
    from core.garden_plans import parse_day

    config = getattr(context, "config", None)
    said = str(config.get("garden.last_frost", "") if config is not None else "")
    found = parse_day(said, today.year) if said else None
    if found is not None and (today - found).days > SEASON_AFTER_DAYS:
        try:  # "2026-04-20" as saved, or "April 20": this year's day if it's still in season, else next year's
            here = found.replace(year=today.year)
        except ValueError:  # Feb 29
            here = found.replace(year=today.year, day=28)
        found = here if (today - here).days <= SEASON_AFTER_DAYS else here.replace(year=today.year + 1)
    return found


def _first_frost(context, today: date) -> Optional[date]:
    """His first fall frost this year, from `garden.first_frost`, or None."""
    from core.garden_plans import parse_day

    config = getattr(context, "config", None)
    said = str(config.get("garden.first_frost", "") if config is not None else "")
    found = parse_day(said, today.year) if said else None
    return found.replace(year=today.year) if found is not None else None


def window(crop, last_frost: date, today: date) -> dict:
    """Pure logic. Where today falls for one crop: {"step", "on", "days"} for its next step (start indoors,
    transplant or sow; `days` from today, negative when it was that many days ago), or {"step": "past"} when its
    spring sowing is more than LATE_DAYS behind; `missed_indoors` when the seed-starting date has gone by (buy
    transplants instead)."""
    from core.garden_plans import schedule

    when = schedule(crop, last_frost)
    steps = [("start indoors", when["start_indoors"]), (when["how"], when["out"])]
    missed = False
    for step, on in steps:
        if on is None:
            continue
        days = (on - today).days
        if days >= -LATE_DAYS:
            return {"step": step, "on": on, "days": days, "missed_indoors": missed}
        missed = missed or step == "start indoors"
    return {"step": "past", "on": when["out"], "days": (when["out"] - today).days, "missed_indoors": False}


def now(last_frost: date, today: date) -> list[dict]:
    """Pure logic. The crops whose next step falls from LATE_DAYS ago to DUE_DAYS ahead: [{name, step, on, days}],
    soonest first."""
    from core.garden_plans import CROPS

    out = []
    for crop in CROPS.values():
        w = window(crop, last_frost, today)
        if w["step"] != "past" and w["days"] <= DUE_DAYS:
            out.append({"name": crop.name, **w})
    return sorted(out, key=lambda x: (x["days"], x["name"]))


def _when(days: int, on: date) -> str:
    """Pure logic. "today", "in 5 days (Mar 3)", "now (it was due Feb 20)"."""
    if days < 0:
        return f"now (it was due {on:%b} {on.day})"
    if days == 0:
        return "today"
    return f"in {days} day{'s' if days != 1 else ''} ({on:%b} {on.day})"


_MONTH_DAY = (r"(?P<day>(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|"
              r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?\s+\d{1,2}(?:st|nd|rd|th)?|\d{1,2}/\d{1,2})")
# his own average date ("my last frost is"), never a frost that happened ("the last frost was November 20": the
# Fable review)
_KEEP_FROST = re.compile(r"^\s*(?:hey mia,? )?(?:ok(?:ay)?,?\s+)?(?:my|our)\s+(?:average\s+)?(?P<which>last|first)\s+(?:spring\s+|"
                         r"fall\s+|autumn\s+)?frost(?:\s+date)?\s+(?:is|'s|falls on|is on|is around|is about|is usually)"
                         r"\s+(?:around\s+|about\s+|usually\s+|on\s+)?" + _MONTH_DAY + r"\s*[.!]?\s*$", re.I)
_BARE_DAY = re.compile(r"^\s*(?:it'?s\s+|around\s+|about\s+|usually\s+)*" + _MONTH_DAY + r"\s*[.!]?\s*$", re.I)


def keep_frost(context, said: str, which: str = "") -> Optional[str]:
    """"My last frost is April 20" (or "my first frost is October 15"), kept as his frost date (`garden.last_frost` /
    `garden.first_frost`, the household's, saved so "undo that" restores it), then what's due to plant from it: the
    garden conversation check (2026-11-26) found her own suggested words kept nothing. `which` given ("last") reads a
    bare date ("April 20", after her ask). Only his own average ("my last frost is"), a month spelled whole or short,
    a last frost from January to July and a first from August to December, recorded for "undo that". None when the
    words aren't that."""
    from core.garden_plans import parse_day

    found = _KEEP_FROST.match(said or "") if not which else _BARE_DAY.match(said or "")
    config = getattr(context, "config", None)
    if not found or config is None:
        return None
    which = which or found.group("which").lower()
    day_words = re.sub(r"(\d)(?:st|nd|rd|th)\b", r"\1", found.group("day").replace(".", ""))
    if "/" in day_words:
        month, day = day_words.split("/")
        day_words = f"{int(month):02d}-{int(day):02d}"
    on = parse_day(day_words, date.today().year)
    if on is None or (which == "last" and not 1 <= on.month <= 7) or (which == "first" and not 8 <= on.month <= 12):
        return None  # a spring frost in December is no average last frost
    key = "garden.last_frost" if which == "last" else "garden.first_frost"
    from core import undo_log
    from core.person_settings import person_id

    with undo_log.recording(f"frost_{which}", person_id(context)) as change:  # "undo that" takes this back
        config.set(key, on.strftime("%m-%d"))
        try:
            config.save()
        except Exception:  # noqa: BLE001 - kept in memory either way
            pass
    undo = getattr(context, "undo", None)
    if undo is not None:
        undo.add(change)
    said_back = f"Kept: your {which} {'spring' if which == 'last' else 'fall'} frost is {on:%B} {on.day}."
    if which == "last":
        return said_back + " " + say_now(context)
    return said_back


_ASK = ("When's your last spring frost? Tell me (\"my last frost is April 20\") and I'll work it out; your local "
        "extension office or a frost-date lookup by zip code has it.")


def coming_up(last_frost: date, today: date, many: int = 4) -> list[dict]:
    """Pure logic. The next crops whose step comes after the two weeks `now` covers: [{name, step, on, days}], soonest
    first (for "what should I plant this month?" in winter, when nothing's due yet)."""
    from core.garden_plans import CROPS

    out = []
    for crop in CROPS.values():
        w = window(crop, last_frost, today)
        if w["step"] != "past" and w["days"] > DUE_DAYS:
            out.append({"name": crop.name, **w})
    return sorted(out, key=lambda x: (x["days"], x["name"]))[:many]


def say_next_month(context, today: Optional[date] = None, month: str = "") -> str:
    """For "what about next month?": the crops whose step falls in next calendar month, each with its date and the
    days from today; with none, the next ones after it (`coming_up`). His frost date asked for when it isn't set.
    With a month named ("what should I plant in March?", the seasonal sweep, 2026-12-12), that month instead: this
    one when it's now, else its next one."""
    import calendar as _cal

    today = today or date.today()
    frost = _frost(context, today)
    if frost is None:
        return _ASK
    names = [_cal.month_name[i].lower() for i in range(1, 13)]
    if month and month.lower() in names:
        m = names.index(month.lower()) + 1
        y = today.year + (1 if m < today.month else 0)
    else:
        y, m = (today.year + 1, 1) if today.month == 12 else (today.year, today.month + 1)
    start, end = date(y, m, 1), date(y, m, _cal.monthrange(y, m)[1])
    from core.garden_plans import CROPS

    due = []
    for crop in CROPS.values():
        w = window(crop, frost, today)
        if w["step"] != "past" and start <= w["on"] <= end:
            due.append({"name": crop.name, **w})
    due.sort(key=lambda x: (x["on"], x["name"]))
    if due:
        return (f"In {start:%B} (your last frost is {frost:%b} {frost.day}): " + "; ".join(
            f"{x['name']}: {x['step']} {_when(x['days'], x['on'])}" for x in due[:8]) + ".")
    after = [x for x in coming_up(frost, today, 12) if x["on"] > end][:3]
    if after:
        return (f"Nothing falls in {start:%B}. After it: " + "; ".join(
            f"{x['name']}: {x['step']} {_when(x['days'], x['on'])}" for x in after) + ".")
    return f"Nothing on the spring calendar falls in {start:%B} (your last frost is {frost:%b} {frost.day})."


def say_now(context, today: Optional[date] = None) -> str:
    """For "what can I plant now?": the crops due now or just past, by step, from his last frost; with none, the
    next ones coming and when (`coming_up`)."""
    today = today or date.today()
    frost = _frost(context, today)
    if frost is None:
        return _ASK
    found = now(frost, today)
    if not found:
        coming = coming_up(frost, today)
        if coming:
            lines = [f"{x['name']}: {x['step']} {_when(x['days'], x['on'])}" for x in coming]
            return (f"Nothing's due in the next two weeks (your last frost is {frost:%b} {frost.day}). Next up: "
                    + "; ".join(lines) + ". Order seed and get the seed-starting setup ready before then.")
        return (f"Nothing on the spring calendar is due in the next two weeks (your last frost is {frost:%b} "
                f"{frost.day}). Ask me about one crop, like \"when do I plant tomatoes?\"")
    lines = [f"{x['name']}: {x['step']} {_when(x['days'], x['on'])}" for x in found]
    return f"From your last frost ({frost:%b} {frost.day}): " + "; ".join(lines) + "."


def say_seed_starting(context, today: Optional[date] = None, many: int = 8) -> str:
    """For "when do I start the seeds?" (the nineteenth live sweep: the model said "late February or early March"
    without his frost): each crop started indoors and its date, from his last frost for the season ahead, earliest
    first, the ones still ahead; without his frost, his frost asked for (`_ASK`)."""
    from core.garden_plans import CROPS, schedule

    today = today or date.today()
    frost = _frost(context, today)
    if frost is None:
        return _ASK
    rows = []
    for crop in CROPS.values():
        on = schedule(crop, frost)["start_indoors"]
        if on is not None and on >= today:
            rows.append((on, crop.name))
    if not rows:
        return (f"Nothing's left to start indoors before your last frost ({frost:%b} {frost.day}); sow the rest "
                "straight in the garden, or buy transplants.")
    rows.sort()
    first = rows[0][0]
    lines = [f"{name.lower()} {on:%b} {on.day}" + (f", {on.year}" if on.year != today.year else "")
             for on, name in rows[:many]]
    return (f"Seed starting, from your last frost ({frost:%b} {frost.day}): " + "; ".join(lines)
            + (f", and {len(rows) - many} more" if len(rows) > many else "") + f". The first is {first:%b} "
            f"{first.day}: have the lights, trays and seed-starting mix ready a week before.")


def say_order_seeds(context, today: Optional[date] = None) -> str:
    """For "when should I order seeds?" (the seasonal sweep, 2026-12-12: it went to the model): a month before his
    first indoor start of the season ahead (`say_seed_starting`'s dates from his last frost), when the catalogs are
    full and popular kinds haven't sold out; without his frost, the rule and his frost asked for."""
    from core.garden_plans import CROPS, schedule

    today = today or date.today()
    frost = _frost(context, today)
    rule = ("Check what's left from last year first (most seed keeps 2 to 4 years in a cool, dry jar; onion, parsnip "
            "and spinach only about 1), and order potatoes, onion sets and fruit early too, for spring delivery.")
    if frost is None:
        return ("Order seeds in winter, by about a month before your first indoor start, while the catalogs have "
                "everything; popular kinds sell out by late winter. " + rule + " Tell me your last frost date and "
                "I'll put a date on it.")
    starts = sorted(on for on in (schedule(crop, frost)["start_indoors"] for crop in CROPS.values())
                    if on is not None and on >= today)
    if not starts:
        return (f"Your indoor starts are past for this season (last frost {frost:%b} {frost.day}): buy what's still "
                "to sow straight in the garden now. " + rule)
    first = starts[0]
    order_by = first - timedelta(days=30)
    when = ("now: your first indoor start is " if order_by <= today else f"by about {order_by:%b} {order_by.day}, a "
            "month before your first indoor start on ")
    return f"Order seeds {when}{first:%b} {first.day} (from your last frost, {frost:%b} {frost.day}). " + rule


def say_garlic(context, today: Optional[date] = None) -> str:
    """For "when should I plant garlic?" (the skills sweep, 2026-11-26: the model said 6 to 8 weeks before frost):
    garlic goes in in the fall, from about his first fall frost to four weeks after, so the cloves root before the
    ground freezes (land-grant extension garlic guides); without his first frost, said as the rule and asked for."""
    today = today or date.today()
    first = _first_frost(context, today)
    how = ("Plant the cloves pointed end up, 2 in deep and 6 in apart, and mulch them with 4 to 6 in of straw once "
           "the ground cools; harvest next summer when about half the leaves have browned.")
    if first is None:
        return ("Garlic goes in in the fall, from about your first fall frost to a few weeks after, so it roots before "
                "the ground freezes. " + how + " Tell me your first fall frost date and I'll put dates on it.")
    end = first + timedelta(days=28)
    if today > end:
        return (f"Garlic's window this fall was about {first:%b} {first.day} to {end:%b} {end.day}, after your first "
                f"frost; if the ground isn't frozen yet, you can still get it in now. " + how)
    return (f"Garlic goes in this fall, from about your first frost ({first:%b} {first.day}) to {end:%b} {end.day}, so "
            f"the cloves root before the ground freezes. " + how)


FALL_FACTOR = 14  # days added for fall's shorter, cooler days (the extension guides' "fall factor")
_NOT_FALL = ("onion", "leek", "potato", "parsley")  # too slow, or spring's only


def fall_dates(first_frost: date) -> list[dict]:
    """Pure logic. The fall garden from his first frost: each hardy or half-hardy crop and its last day to sow
    (or transplant), counted back by its days to harvest and `FALL_FACTOR`; a transplant's seed starts 6 weeks
    before. Soonest first: [{name, step, on, start}]."""
    from core.garden_plans import CROPS

    out = []
    for crop in CROPS.values():
        if crop.frost == "tender" or crop.id in _NOT_FALL:
            continue
        on = first_frost - timedelta(days=crop.days + FALL_FACTOR)
        indoors = crop.start == "indoors"
        out.append({"name": crop.name, "step": "transplant by" if indoors else "sow by", "on": on,
                    "start": on - timedelta(weeks=6) if indoors else None})
    return sorted(out, key=lambda x: x["on"])


def say_fall(context, today: Optional[date] = None) -> str:
    """For "what should I plant in the fall?": the fall garden's last days from his first frost (`fall_dates`), the
    ones still ahead this year, else next year's, and garlic after the frost; without his first frost, asked for."""
    today = today or date.today()
    first = _first_frost(context, today)
    if first is None:
        return ("For a fall garden I count back from your first fall frost: tell me it (\"my first frost is October "
                "15\") and I'll give each crop its last day to sow. The fall crops are the cold-hardy ones: lettuce, "
                "spinach, kale, chard, peas, carrots, beets, radishes, turnips, broccoli and cabbage, and garlic after "
                "the frost.")
    garlic_end = first + timedelta(days=42)  # garlic still goes in until about six weeks past the frost
    garlic = (f" Garlic goes in now: from your first frost ({first:%b} {first.day}) to about {garlic_end:%b} "
              f"{garlic_end.day}, while the ground isn't frozen." if first <= today <= garlic_end else "")
    ahead = [x for x in fall_dates(first) if x["on"] >= today - timedelta(days=7)]
    label = "this fall"
    if not ahead:
        try:
            first = first.replace(year=first.year + 1)
        except ValueError:  # a Feb 29 frost
            first = first.replace(year=first.year + 1, day=28)
        ahead, label = fall_dates(first), f"next year's fall (your first frost about {first:%b} {first.day})"
    lines = [f"{x['name']} {x['step']} {x['on']:%b} {x['on'].day}"
             + (f" (seed indoors about {x['start']:%b} {x['start'].day})" if x["start"] else "") for x in ahead[:14]]
    garlic = garlic or f" Garlic goes in after the frost, from about {first:%b} {first.day}."
    return (f"For {label}, counted back from your first frost by each crop's days to harvest plus two weeks for the "
            f"shorter days: " + "; ".join(lines) + "." + garlic + " Kale, spinach and carrots taste sweeter after a "
            "frost; a row cover stretches the season.")


def say_crop(context, said: str, today: Optional[date] = None) -> str:
    """For "when should I plant potatoes?": that crop (`crop_named`, whole words) and its next step and date; a
    seed-starting date gone by said (buy transplants); once this spring is well behind, next spring's said as that,
    and a crop sown again and again still sowable until its days before his first frost; or its window passed."""
    from core.garden_plans import CROPS

    today = today or date.today()
    crop = crop_named(said)
    if crop is None:
        return "Which crop? I have the planting dates for " + ", ".join(sorted(c.name.lower() for c in CROPS.values())) + "."
    frost = _frost(context, today)
    if frost is None:
        return _ASK
    rolled = frost.year > today.year  # this spring's well behind: the dates are next spring's
    if rolled and crop.again_days:
        first = _first_frost(context, today)
        if first is not None:
            last_sow = first - timedelta(days=crop.days)
            if today <= last_sow:
                return (f"{crop.name}: you can still sow them, every {crop.again_days} days for a steady harvest, "
                        f"until about {last_sow:%b} {last_sow.day} ({crop.days} days before your first frost).")
        elif today.month <= 8:
            return (f"{crop.name} can still be sown through the summer. Tell me your first fall frost and I'll say "
                    f"until when.")
    w = window(crop, frost, today)
    if w["step"] == "past":
        return f"The spring window for {crop.name.lower()} has passed: it was {w['on']:%b} {w['on'].day}."
    note = f" {crop.note[0].upper()}{crop.note[1:]}." if crop.note else ""
    late = (" It's too late to start them from seed indoors: buy transplants." if w.get("missed_indoors") else "")
    lead = "This year's spring window has passed; next spring: " if rolled and today.month >= 5 else ""
    return (f"{lead}{crop.name}: {w['step']} {_when(w['days'], w['on'])}, from your last frost "
            f"({frost:%b} {frost.day}).{late}{note}")
