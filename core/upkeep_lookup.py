"""
core.upkeep_lookup
====================

Finding the maintenance schedule for a vehicle or machine from public information (DEC-0319; Zac, 2026-12-30: "MIA
should be able to look up newly added assets and build maintenance schedules based on public information"). This file
only finds and checks; core/asset_upkeep.py decides when, and puts what's found on the asset.

Where it looks, best first (`find`):
1. **The carmaker's own schedule** (`vehicle_schedule`): VehicleSymptoms.com copies each maker's published intervals
   by model year and names the manual they came from, and invites programs to read it (its robots.txt and
   `/agent/v1/index.json`, checked 2026-12-30). The model is matched in code against its list of 585 (`match_vehicle`),
   and the page's interval tables are read in code (`parse_schedule`): no model, so no guessed number. With the year
   known, that year's table (`pick`); without it, or for a year the page skips by a few, the jobs its tables share at
   the middle of their intervals (`combined`), said as that. Only the page's address is asked for: nothing about the person.
2. **A page about the machine** (`page_schedule`): for a mower, a generator or a car that list doesn't have, his own
   search engine (core/online_lookup.py) with the make and model only. Pages are read as content from the web
   (`browser_safety.untrusted`), her local model lists the jobs, and code keeps a job only when the page names that
   very model, the words quoted for it are really on the page, and its numbers are in them (`grounded`).
3. **What's typical for its kind** (`TYPICAL_JOBS`): the usual intervals core/maintenance_said.py already tells him,
   used when nothing better can be reached, always said as typical and never as the maker's.

A job (`Job`) is a title, its intervals (miles, hours, days, and a later first service) and the words it was read
from. `job_keys` says which known jobs a title covers, so a task he already has is never added twice. Titles and
notes from a page are cut to plain characters and a job has to start with a maintenance verb (`_title`), so a page
can't put anything else on his list.
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, replace
from statistics import median_low
from typing import Callable, Optional
from urllib.parse import urlparse

from core.logger import get_logger

log = get_logger(__name__)

SITE = "https://www.vehiclesymptoms.com"
VEHICLES = f"{SITE}/agent/v1/vehicles.json"
SITE_NAME = "VehicleSymptoms.com"
EXACT, SHARED, PAGE, TYPICAL, NONE = "exact", "shared", "page", "typical", "none"
MAX_JOBS = 30
_PAGES_READ = 3
_PAGE_WORDS = 5000

# A known job: its key, how it's named in the wild, and the plain title used when several schedules are put together.
KNOWN = (
    ("timing_belt", r"(?:timing|camshaft) belt", "Timing belt"),
    ("belts_check", r"(?:inspect|check)[^.;]*\bbelt", "Check the drive belt"),
    ("belts", r"(?:accessory|serpentine|drive|mower|deck) belt", "Replace the drive belt"),
    ("brake_fluid", r"brake fluid", "Brake fluid"),
    ("cabin_filter", r"cabin", "Cabin air filter"),
    ("air_filter", r"air (?:filter|cleaner)", "Engine air filter"),
    ("fuel_filter", r"fuel filter", "Fuel filter"),
    ("plugs", r"spark plug", "Spark plugs"),
    ("coolant", r"coolant|antifreeze", "Engine coolant"),
    ("manual_trans", r"manual (?:transmission|gearbox|transaxle)", "Manual transmission fluid"),
    ("auto_trans", r"(?:automatic transmission|transmission fluid|\bcvt\b|transaxle|\batf\b)",
     "Automatic transmission fluid"),
    ("transfer_case", r"transfer case", "Transfer case fluid"),
    ("front_axle", r"front (?:axle|differential)", "Front axle fluid"),
    ("rear_axle", r"rear (?:axle|differential)|differential fluid", "Rear axle fluid"),
    ("pcv", r"\bpcv\b", "PCV valve"),
    ("oil", r"engine oil|oil (?:and|&) (?:oil )?filter|oil change|change (?:the )?oil", "Engine oil and filter"),
    ("tires", r"rotat\w*[^.;]*\btires?|\btires?[^.;]*rotat", "Rotate the tires"),
    ("blades", r"blades?\b", "Sharpen the blades"),
    ("water_filter", r"water filter", "Water filter"),
    ("coils", r"(?:condenser|coils?)\b", "Clean the condenser coils"),
)
_VERB = re.compile(r"^(?:adjust|change|check|clean|drain|exercise|fill|flush|grease|inspect|lubricate|oil|replace|"
                   r"rotate|run|service|sharpen|test|tighten|top up|wash)\b", re.I)
_INTERVAL = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(?:-\s*)?(miles?|mi|hours?|hrs?|h|days?|weeks?|months?|years?|yrs?)\b",
                       re.I)
_DAYS = {"d": 1, "w": 7}
MAKES = {"chevy": "chevrolet", "vw": "volkswagen", "mercedes": "mercedes-benz", "merc": "mercedes-benz"}
# Makers whose vehicles are cars and trucks, so an unlisted one can still have a gas car's usual upkeep.
_CAR_MAKES = re.compile(r"\b(?:acura|audi|bmw|buick|cadillac|chevrolet|chevy|chrysler|dodge|fiat|ford|gmc|honda|hyundai|"
                        r"infiniti|jaguar|jeep|kia|land rover|lexus|lincoln|mazda|mercedes|mercury|mini|mitsubishi|nissan|"
                        r"oldsmobile|plymouth|pontiac|porsche|ram|saab|saturn|scion|subaru|suzuki|toyota|volkswagen|vw|"
                        r"volvo)\b", re.I)
_NEAR_YEARS = 5  # a table further from the year than this is another generation's: not used
_LITERS = re.compile(r"(?<![\d.])(\d\.\d)(?:\s?l\b|\s*(?:liter|litre))?", re.I)


@dataclass(frozen=True)
class Job:
    """One job of a schedule: its key (one of `KNOWN`'s, or its title as words), title, how often (miles, hours, days:
    whichever are given, whichever comes first), a first service later than the rest, and the words it was read from."""
    key: str
    title: str
    miles: Optional[float] = None
    hours: Optional[float] = None
    days: Optional[int] = None
    first_miles: Optional[float] = None
    note: str = ""

    def shape(self) -> list:
        """What MIA set for it, to tell later whether a person changed it: [title, meter interval, days]."""
        return [self.title, self.miles or self.hours, self.days]


@dataclass(frozen=True)
class Facts:
    """What a lookup may know and send about an asset: kind, make, model, year, and its other words (its name and
    notes), which are only read here to tell engines and kinds apart and never sent."""
    category: str = ""
    make: str = ""
    model: str = ""
    year: Optional[int] = None
    words: str = ""


@dataclass(frozen=True)
class Found:
    """What a lookup found: how good it is (`exact`: the maker's own for that year; `shared`: the maker's, across
    years; `page`; `typical`; `none`), its jobs, the source's name and address, the vehicle's reminder system in a
    sentence, and whether a better look needs his search engine running (`waiting`)."""
    status: str
    jobs: tuple = ()
    source: str = ""
    url: str = ""
    reminder: str = ""
    years: str = ""
    waiting: bool = False


# ------------------------------------------------------------------ words


def plain(text, limit: int = 300) -> str:
    """Pure logic. Text from a page as plain words: tags and entities out, only letters, digits and ordinary
    punctuation, at most `limit` characters, cut at a word."""
    out = html.unescape(re.sub(r"<[^>]+>", " ", str(text or "")))
    out = out.replace("–", "-").replace("—", "-").replace("’", "'").replace("‘", "'")
    out = " ".join(re.sub(r"[^A-Za-z0-9 .,;:()/&%$'+\-]", " ", out).split())
    return out if len(out) <= limit else out[:limit].rsplit(" ", 1)[0] + "..."


def job_keys(title: str) -> set:
    """Pure logic. The known jobs a task's title covers ("Timing belt + water pump + spark plugs": two of them); a
    title that names none is its own key."""
    low = str(title or "").lower()
    keys = {key for key, pattern, _t in KNOWN if re.search(pattern, low)}
    if "belts_check" in keys and not re.search(r"replac", low):
        keys.discard("belts")
    if "manual_trans" in keys and "automatic" not in low:
        keys.discard("auto_trans")
    if "transfer_case" in keys or "brake_fluid" in keys:
        keys.discard("oil")
    if re.match(r"(?:check|inspect)\b", low) and not re.search(r"replac|chang|rotat", low):
        # looking at the fluid level is not changing the fluid
        keys = {key if key == "belts_check" else f"{key}_check" for key in keys}
    return keys or {"_".join(re.findall(r"[a-z0-9]+", low))[:60]}


def _title(text: str) -> str:
    """Pure logic. A job's title from a page's words: its asides in brackets out, at most 80 characters; "" when it
    doesn't start with a maintenance verb or name a known job."""
    words = re.sub(r"\s+([,.;])", r"\1", re.sub(r"\([^)]*\)", " ", plain(text, 400)))
    words = re.sub(r"(?:\s+(?:and|or|the|if|on|for))+$", "", plain(words, 80).removesuffix("...").strip(" .,;:"))
    known = any(re.search(pattern, words.lower()) for _k, pattern, _t in KNOWN)
    return words[:1].upper() + words[1:] if words and (known or _VERB.match(words)) else ""


def intervals(text: str) -> dict:
    """Pure logic. How often, from words like "Every 10,000 miles or 12 months" or "First at 200,000 miles or 10
    years, then every 100,000 miles or 5 years": {miles, hours, days, first_miles}, only the ones given, the shortest
    of each when it's said twice."""
    low = str(text or "").lower().replace("–", "-")
    first, then, rest = low.partition("then every")
    if not then:
        first, rest = "", low
    out: dict = {}
    for number, unit in _INTERVAL.findall(rest):
        value = float(number.replace(",", ""))
        if value <= 0:
            continue
        if unit.startswith("mi"):
            name = "miles"
        elif unit.startswith("h"):
            name = "hours"
        else:
            name = "days"
            value = round(value * (365 / 12 if unit.startswith("mo") else 365 if unit.startswith("y")
                                   else _DAYS[unit[0]]))
        out[name] = min(value, out.get(name, value))
    for number, unit in _INTERVAL.findall(first):
        if unit.lower().startswith("mi"):
            out["first_miles"] = float(number.replace(",", ""))
    if "days" in out:
        out["days"] = int(out["days"])
    if out.get("first_miles") == out.get("miles") or "miles" not in out:
        out.pop("first_miles", None)
    return out


def _sane(every: dict) -> bool:
    """Pure logic. Whether the intervals can be a maintenance schedule's: at least one, and none absurd."""
    return (bool({"miles", "hours", "days"} & set(every)) and 100 <= every.get("miles", 100) <= 300000
            and 1 <= every.get("hours", 1) <= 10000 and 1 <= every.get("days", 1) <= 5500
            and every.get("first_miles", 100) <= 400000)


# ------------------------------------------------------------------ the carmaker's schedule


def _squash(text: str) -> str:
    """Pure logic. Letters and digits only, lower case ("F-150" is "f150")."""
    return re.sub(r"[^a-z0-9]+", "", str(text or "").lower())


def _names(model: str, words: str) -> bool:
    """Pure logic. Whether the words name this model as whole words, however it's joined ("F-150", "F 150", "f150")."""
    parts = re.findall(r"[a-z0-9]+", str(model or "").lower())
    if not parts:
        return False
    return bool(re.search(r"(?<![a-z0-9])" + r"[^a-z0-9]*".join(map(re.escape, parts)) + r"(?![a-z0-9])", words.lower()))


def match_vehicle(vehicles: list, facts: Facts) -> Optional[dict]:
    """Pure logic. The list's entry for this vehicle: its make, and the longest model name his words hold (a "Mustang
    Mach-E" is never the Mustang); None when there's no make, no model, or it's outside the model's years."""
    said = f"{facts.make} {facts.model}" if facts.make and facts.model else f"{facts.make} {facts.model} {facts.words}"
    for short, full in MAKES.items():
        said = re.sub(rf"\b{short}\b", full, said, flags=re.I)
    best, length = None, 0
    for v in vehicles or []:
        if not isinstance(v, dict) or not _names(v.get("make", ""), said):
            continue
        years = v.get("years") or []
        if facts.year and len(years) == 2 and not years[0] <= facts.year <= years[1]:
            continue
        for name in (v.get("model", ""), *(v.get("also_called") or [])):
            if len(_squash(name)) > length and _names(name, said):
                best, length = v, len(_squash(name))
    return best


@dataclass(frozen=True)
class Era:
    """One table of a schedule page: its model years, the engines its heading names, its jobs, the manual it came from
    and the reminder system's sentence."""
    first: int
    last: int
    engines: tuple
    jobs: tuple
    source: str = ""
    reminder: str = ""


def _for_this(title: str, model: str) -> str:
    """Pure logic. A row's title when it's for this model: a maker's shared guide has rows for others ("Escort/ZX2:
    replace the belt"), which are "" here; one named for this model loses the name."""
    who, colon, rest = title.partition(": ")
    if not colon:
        return title
    return rest[:1].upper() + rest[1:] if _names(model, who) else ""


def parse_schedule(page: str, model: str = "") -> list[Era]:
    """Pure logic. The interval tables of a VehicleSymptoms.com maintenance page, one per span of model years: each
    row's normal interval, with its note and its shorter hard-use interval kept as words; rows for another model left
    out (`_for_this`), and two rows for one job (two kinds of coolant) keyed apart. [] when the page isn't laid out
    that way (it changed): nothing is guessed."""
    eras = []
    for section in re.findall(r'<section[^>]*class="[^"]*\bmx-era\b[^"]*"[^>]*>(.*?)</section>', page or "", re.S):
        heading = re.search(r"<h2[^>]*>(.*?)</h2>", section, re.S)
        head = plain(heading.group(1)) if heading else ""
        years = re.search(r"\b((?:19|20)\d\d)(?:\s*-\s*((?:19|20)\d\d))?", head)
        if not years:
            continue
        jobs: list = []
        for row in re.findall(r"<tr>\s*<th scope=\"row\">(.*?)</tr>", section, re.S):
            name, _end, cells = row.partition("</th>")
            note = re.search(r'<span class="mx-note">(.*?)</span>', name, re.S)
            title = _for_this(_title(re.sub(r'<span class="mx-note">.*?</span>', " ", name, flags=re.S)), model)
            cell = [plain(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", cells, re.S)]
            every = intervals(cell[0]) if cell else {}
            if not title or not _sane(every) or any(j.title == title for j in jobs):
                continue
            said = [cell[0] + "."]
            if note:
                said.append(plain(note.group(1), 160).rstrip(".") + ".")
            if len(cell) > 1 and cell[1].lower() not in ("", "same", "-"):
                said.append(f"In hard use: {cell[1][:1].lower()}{cell[1][1:]}.")
            key = _one_key(title)
            if any(j.key == key for j in jobs):
                key = f"{key}:{'_'.join(re.findall(r'[a-z0-9]+', title.lower()))[:60]}"
            jobs.append(Job(key, title, note=" ".join(said), **every))
        source = re.search(r'<p class="[^"]*\bmx-src\b[^"]*">(.*?)</p>', section, re.S)
        named = re.sub(r'<span class="sr-only">.*?</span>', " ", source.group(1), flags=re.S) if source else ""
        named = (re.findall(r"<a\b[^>]*>(.*?)</a>", named, re.S) or [named])[0]  # the first manual it names
        minder = re.search(r'<p class="[^"]*\bmx-mon\b[^"]*">(.*?)</p>', section, re.S)
        if jobs:
            eras.append(Era(int(years.group(1)), int(years.group(2) or years.group(1)),
                            tuple(_LITERS.findall(head)), tuple(jobs[:MAX_JOBS]),
                            re.sub(r"^Sources?:\s*", "", plain(named, 200)),
                            re.sub(r"^How the reminder works:\s*", "", plain(minder.group(1), 400)) if minder else ""))
    return eras


def _one_key(title: str) -> str:
    """Pure logic. The one key a schedule's own row is kept under: the first known job it names, in KNOWN's order."""
    keys = job_keys(title)
    order = [k for key, _p, _t in KNOWN for k in (key, f"{key}_check")]
    return next((key for key in order if key in keys), next(iter(keys)))


def pick(eras: list, facts: Facts) -> Optional[Era]:
    """Pure logic. The table for this vehicle's year: the one whose engine his words name ("5.2"), else the one for
    the most engines (the ordinary car, not its special edition); None when no table covers the year."""
    fits = [e for e in eras if facts.year and e.first <= facts.year <= e.last]
    if not fits:
        return None
    said = set(_LITERS.findall(f"{facts.model} {facts.words}"))
    named = [e for e in fits if said & set(e.engines)]
    return max(named or fits, key=lambda e: len(e.engines))


def combined(eras: list, year: Optional[int] = None) -> tuple[list, str]:
    """Pure logic. One careful schedule from several tables, for a year that isn't known (all of them) or that the
    page skips (the nearest before and after, within `_NEAR_YEARS`): the jobs at least two thirds of them have, each
    at the middle of its intervals (the shorter middle one), and the years they cover. ([], "") without tables."""
    if year:
        before = [e for e in eras if year - _NEAR_YEARS <= e.last < year]
        after = [e for e in eras if year < e.first <= year + _NEAR_YEARS]
        eras = ([max(before, key=lambda e: (e.last, len(e.engines)))] if before else []) + (
            [min(after, key=lambda e: (e.first, -len(e.engines)))] if after else [])
    if not eras:
        return [], ""
    titles = {key: title for key, _p, title in KNOWN}
    start, end = min(e.first for e in eras), max(e.last for e in eras)
    years = f"{start} to {end}" if start != end else str(start)
    out = []
    for key in dict.fromkeys(j.key for e in eras for j in e.jobs):
        same = [next(j for j in e.jobs if j.key == key) for e in eras if any(j.key == key for j in e.jobs)]
        if 3 * len(same) < 2 * len(eras):
            continue

        def middle(name: str):
            """The middle of one measure, when at least half the tables give it."""
            values = [getattr(j, name) for j in same if getattr(j, name)]
            return median_low(values) if 2 * len(values) >= len(same) else None

        miles, hours, days, first = middle("miles"), middle("hours"), middle("days"), middle("first_miles")
        if miles or hours or days:
            out.append(Job(key, titles.get(key, same[0].title), miles, hours, days,
                           first if first and miles and first > miles else None,
                           f"The middle of its published intervals for {years}."))
    return out[:MAX_JOBS], years


def _where_fitted(jobs: list) -> list:
    """Pure logic. The jobs for parts only some of a model have say so: both gearboxes' fluids when both are listed,
    a transfer case or front axle, a timing (camshaft) belt."""
    families = [j.key.partition(":")[0] for j in jobs]
    said = {"transfer_case": " (4x4 or AWD only)", "front_axle": " (4x4 or AWD only)", "timing_belt": " (if it has one)"}
    if {"manual_trans", "auto_trans"} <= set(families):
        said.update(manual_trans=" (if it's a manual)", auto_trans=" (if it's an automatic)")
    return [replace(j, title=j.title + said[family]) if family in said else j for j, family in zip(jobs, families)]


def vehicle_schedule(facts: Facts, get_text: Callable[[str], str]) -> Found:
    """The carmaker's schedule for a vehicle (see the module's opening), or `none` when the list doesn't have it.
    OSError (or world_sources.SourceRefused) when the site can't be read now."""
    try:
        listed = json.loads(get_text(VEHICLES)).get("vehicles")
    except (ValueError, AttributeError):
        listed = []
    entry = match_vehicle(listed if isinstance(listed, list) else [], facts)
    url = str((entry or {}).get("maintenance_url") or "")
    if not url.startswith(SITE + "/"):
        return Found(NONE)
    eras = parse_schedule(get_text(url), str(entry.get("model") or ""))
    era = pick(eras, facts)
    if era is not None:
        return Found(EXACT, tuple(_where_fitted(list(era.jobs))), f"{era.source}, by way of {SITE_NAME}", url,
                     era.reminder, str(facts.year))
    jobs, years = combined(eras, facts.year)
    if not jobs:
        return Found(NONE)
    make = plain(entry.get("make"), 40)
    return Found(SHARED, tuple(_where_fitted(jobs)), f"{make}'s published schedules for {years}, by way of {SITE_NAME}",
                 url, "", years)


# ------------------------------------------------------------------ a page about the machine


ASK = (
    "From the web page text below, list the maintenance schedule of the {what} as JSON only, no other words: "
    "{{\"jobs\": [{{\"do\": the job in a few words starting with a verb (\"Change engine oil\"), \"every\": how often, "
    "as the page says it (\"50 hours\", \"12 months\", \"50 hours or 1 year\"), \"quote\": the page's own words that say "
    "it, copied exactly}}]}}. Only jobs whose interval the page gives for this machine. None: {{\"jobs\": []}}.")


def _flat(text: str) -> str:
    """Pure logic. Text for comparing: plain, lower case, letters, digits and single spaces only."""
    return " ".join(re.findall(r"[a-z0-9]+", plain(text, 10 ** 7).lower().replace(",", "")))


def grounded(raw: dict, page: str) -> Optional[Job]:
    """Pure logic. A job the model listed, kept only when its quote is really on the page, every number of its
    interval is in that quote, and the quote is about that job; None otherwise."""
    if not isinstance(raw, dict):
        return None
    title, every = _title(str(raw.get("do", ""))), str(raw.get("every", ""))
    quote, found = _flat(raw.get("quote", "")), intervals(every)
    if not title or not _sane(found) or len(quote) < 8 or quote not in _flat(page):
        return None
    numbers = [n.replace(",", "") for n, _u in _INTERVAL.findall(every)]
    about = {w for w in re.findall(r"[a-z]{3,}", title.lower())} - {"change", "check", "replace", "clean", "the", "and",
                                                                  "inspect", "service", "engine"}
    if not all(n in quote.split() for n in numbers) or (about and not any(w.rstrip("s") in quote for w in about)):
        return None
    return Job(_one_key(title), title, note=plain(raw.get("quote"), 200).rstrip(".") + ".", **found)


def page_text(markup: str) -> str:
    """Pure logic. A page's words, scripts and styles left out."""
    text = re.sub(r"(?is)<(script|style|noscript|svg|head)\b.*?</\1>", " ", markup or "")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def _about_upkeep(text: str) -> str:
    """Pure logic. The part of a long page most about intervals: the stretch of `_PAGE_WORDS` characters with the most
    of them."""
    if len(text) <= _PAGE_WORDS:
        return text
    marks = [m.start() for m in _INTERVAL.finditer(text)]
    starts = [max(0, m - 200) for m in marks] or [0]
    best = max(starts, key=lambda s: sum(1 for m in marks if s <= m < s + _PAGE_WORDS))
    return text[best:best + _PAGE_WORDS]


def page_schedule(facts: Facts, search: Callable[[str], dict], get_text: Callable[[str], str],
                  ask: Callable[[list], str]) -> Found:
    """A schedule read off a page about the machine, found with his search engine (see the module's opening): the
    first of `_PAGES_READ` pages that names the model and gives two jobs or more. `none` when none does.
    core.online_lookup.LookupUnavailable when the search can't run."""
    from core.browser_safety import untrusted

    what = " ".join(p for p in (str(facts.year or ""), facts.make, facts.model) if p)
    if not facts.model or len(_squash(facts.model)) < 2:
        return Found(NONE)
    results = search(f"{what} maintenance schedule intervals owner's manual").get("results") or []
    for r in results[:_PAGES_READ]:
        url = str(r.get("url", ""))
        try:
            text = page_text(get_text(url))
        except Exception as problem:  # noqa: BLE001 - a page that won't open is a page not read
            log.info("Upkeep lookup: %s wasn't read (%s)", urlparse(url).hostname, type(problem).__name__)
            continue
        if not _names(facts.model, text):
            continue
        part = _about_upkeep(text)
        reply = ask([{"role": "system", "content": ASK.format(what=plain(what, 80))},
                     {"role": "user", "content": untrusted(part, url)}])
        match = re.search(r"\{.*\}", reply or "", re.S)
        try:
            listed = json.loads(match.group(0)).get("jobs") if match else []
        except (ValueError, AttributeError):
            listed = []
        jobs: list = []
        for raw in listed if isinstance(listed, list) else []:
            job = grounded(raw, part)
            if job is not None and all(job.key != j.key for j in jobs):
                jobs.append(job)
        if len(jobs) >= 2:
            return Found(PAGE, tuple(jobs[:MAX_JOBS]), plain(urlparse(url).hostname, 80).removeprefix("www."), url)
    return Found(NONE)


# ------------------------------------------------------------------ typical for its kind


def _jobs(*rows) -> tuple:
    """The jobs of a typical schedule from (title, how often) rows."""
    return tuple(Job(_one_key(title), title, note=f"Usually every {every}.", **intervals(every)) for title, every in rows)


# (what its words say, the usual jobs), the most exact first: the intervals core/maintenance_said.TYPICAL says.
TYPICAL_JOBS = (
    (r"\bchain ?saws?\b", _jobs(("Replace the spark plug", "1 year"), ("Replace the fuel filter", "1 year"))),
    (r"\bgenerators?\b", _jobs(("Change the engine oil", "50 hours or 1 year"), ("Run it under load", "30 days"),
                               ("Replace the air filter", "1 year"), ("Replace the spark plug", "100 hours or 1 year"))),
    (r"\b(?:mowers?|tillers?|snow ?blowers?|splitters?|pressure washers?|ztrak|zero.?turns?)\b",
     _jobs(("Change the engine oil", "50 hours or 1 year"), ("Clean the air filter", "25 hours"),
           ("Replace the spark plug", "100 hours or 1 year"))),
    (r"\b(?:fridge|refrigerators?|freezers?)\b", _jobs(("Clean the condenser coils", "1 year"))),
    (r"\bwater heaters?\b", _jobs(("Flush the tank", "1 year"), ("Check the anode rod", "3 years"),
                                  ("Test the relief valve", "1 year"))),
    (r"\b(?:furnaces?|hvac|heat pumps?|air conditioners?)\b", _jobs(("Replace the filter", "90 days"))),
    (r"\bdryers?\b", _jobs(("Clean the vent duct", "1 year"))),
)
_CAR = _jobs(("Change engine oil and filter", "5,000 miles or 1 year"), ("Rotate the tires", "5,000 miles"),
             ("Replace the engine air filter", "15,000 miles"), ("Replace the cabin air filter", "15,000 miles or 1 year"),
             ("Change the brake fluid", "2 years"), ("Change the engine coolant", "100,000 miles or 5 years"),
             ("Replace the spark plugs", "60,000 miles"))
_NOT_A_CAR = re.compile(r"\b(?:motor ?cycles?|motorbikes?|scooters?|trailers?|campers?|boats?|atvs?|utvs?|bikes?|"
                        r"bicycles?|e-?bikes?|tractors?|electric|ev|tesla|bolt|leaf|mach-?e|lightning)\b", re.I)


def typical_schedule(facts: Facts) -> Found:
    """Pure logic. The usual upkeep for its kind, by its words, else an ordinary gas car's for a carmaker's vehicle
    that isn't plainly something else; `none` for anything the table doesn't know."""
    said = f"{facts.make} {facts.model} {facts.words}"
    for pattern, jobs in TYPICAL_JOBS:
        if re.search(pattern, said, re.I):
            return Found(TYPICAL, jobs, "what's usual for its kind, not its maker's schedule")
    if facts.category == "Vehicle" and _CAR_MAKES.search(f"{facts.make} {facts.words}") and not _NOT_A_CAR.search(said):
        return Found(TYPICAL, _CAR, "what's usual for a gas car, not its maker's schedule")
    return Found(NONE)


# ------------------------------------------------------------------ the whole look


def find(facts: Facts, get_text: Callable[[str], str], search: Optional[Callable[[str], dict]] = None,
         ask: Optional[Callable[[list], str]] = None, get_page: Optional[Callable[[str], str]] = None) -> Found:
    """The best schedule there is for it now (see the module's opening). A vehicle's list that can't be reached raises
    OSError or SourceRefused, so the caller tries again later rather than settling for less; with no search engine
    answering, the typical schedule comes back `waiting` for one."""
    from core.online_lookup import LookupUnavailable

    if facts.category == "Vehicle":
        found = vehicle_schedule(facts, get_text)
        if found.jobs:
            return found
    waiting = False
    if search is not None and ask is not None and facts.make and facts.model:
        try:
            found = page_schedule(facts, search, get_page or get_text, ask)
            if found.jobs:
                return found
        except LookupUnavailable:
            waiting = True
    return replace(typical_schedule(facts), waiting=waiting)
