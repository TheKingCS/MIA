"""
core.capabilities
===================

What MIA can do, built from the code (DEC-0041; the intelligence spec's
Phase 2B, docs/INTELLIGENCE_AUDIT.md). Never a hand-written brochure:

- **Apps** come from `core/web_surfaces.APPS`: name, what it's for,
  where it runs (the web and the desktop, the web only, the desktop only:
  no web screen yet), and whether this person can open it (a child's
  apps are fewer).
- **Tools** come from the Assistant's own registry: for each app, the
  things MIA can look up and the things she can change by being asked,
  from the tool domains the app lists.
- **Changes on screens** come from the action contract
  (`core/actions.ACTION_TYPES`): how many kinds of change each screen can
  propose for approval.
- **Limits** are the one curated part, `LIMITS` below: what an app
  can't do yet, in a sentence. A test fails when an app has no entry
  (an empty string means "none worth saying").

- **The overview** groups the apps into `AREAS`, each app said in a few
  words (`GIST`), the other curated part: "what can you do?" answered in
  a breath, not 42 descriptions. A test fails when an app is in no area.

- **Specialties** (`specialty_list()`, Zac 2026-11-08): what she's trained
  for and built to do (aquaponics greenhouse scientist, specialists, Night
  School, teacher, builder, planner, experimenter, game master, model
  maker, browser, painter), each line read from the module that makes it
  true and left out when that module or its data isn't there.

- **A status per capability** (`capability_status()`, DEC-0057):
  implemented, partial (something not done *yet*), unavailable here,
  malfunctioning (it broke this week, inferred), or planned (a parity
  gap decided and not built), never a planned one said as working.

`capability_map()` gathers it; `overview()`, `introduction()`,
`specialties()`, `status_summary()`, `can_i()` and `know_about()` (what her tools answer on one topic: "what do you
know about goats?") say it.
The overview can be said for the areas his words name (`focus_areas`, AREA_WORDS): "on the homestead", "for my
woodworking business".
"""

from __future__ import annotations

from core.data_root import work_path

import re
from typing import Optional

# What each app can't do yet (DEC-0041: every app has an entry; "" = nothing worth saying).
LIMITS = {
    "web_home": "",
    "dashboard": "Retired: Home shows what it showed.",
    "issues": "MIA finds and groups the problems; fixing her code is Claude's job, tested before it ships, never hers.",
    "dungeon": "Loot is pay before taxes, worked out from your hours with any shift differential and the tips you enter; what reaches the bank comes from the bank sync.",
    "operating_journal": "Lines MIA can't see in your records (sleep, mood, focus) are yours to rate; she never judges the gap.",
    "play": "Training load needs how hard it was; without it she counts a middle effort and asks next time.",
    "closet": "Suggestions are worked out from the pieces you've added, the weather and the day's plans; MIA can't see your clothes, so photos and details are yours to add.",
    "world_intel": "Reads public feeds and your own search engine for your watches' words; ranking by your projects and goals, MIA's own watches, listings and store prices come in the next phases.",
    "life_notes": "Kept only on your yes, from plain first-person words (\"I promised...\", \"we're going with...\"); some slip by, so tell her again.",
    "taught_skills": "A taught skill is made only of things she can already do, and runs with you there until two clean runs; anything that pays, buys, sends, publishes or deletes asks every time. Browser, phone and scheduled steps aren't in it yet.",
    "browser": "Her own Edge window on your PC, none of your sign-ins: anything that submits, buys, sends, signs in or deletes waits for your OK, and she never types passwords or card numbers; a taught task stops when a site changes.",
    "sight": "Looks on your PC with a local model: a judgment from the picture, said as one; never who a person is; the photo isn't kept.",
    "good_news": "Reads its 16 sources once a day, only when you switch it on; stories are picked by rules in code, so one can slip through that isn't quite good news: say it was misleading.",
    "freedom": "The estimate assumes the last three months' pace; transfers between your own accounts can look like spending until the bank sync sorts them.",
    "compliance": "MIA keeps the list and reminds you; she never files, pays or signs anything, and a deadline isn't confirmed until you verify it.",
    "calendar": "",
    "greenhouse": "Readings come from the greenhouse node once MIA has taken it over (DEC-0150), from sensors you add (the Sensors page), or by hand; MIA warns on a range, never runs equipment.",
    "flock": "",
    "garage": "",
    "kitchen": "",
    "household": "",
    "workout": "",
    "real_estate": "Sale figures (the cash after the mortgage, the gain) are estimates in plain arithmetic, never a tax figure.",
    "missions": "",
    "skills": "",
    "budget": "Connecting and syncing banks needs the desktop on the home computer (the vault passphrase).",
    "maintenance": "Folded into Garage, Property and Greenhouse.",
    "property": "Folded into Real Estate.",
    "workshop": "Cups compare to pounds only for materials on MIA's density table (flour, sugars, honey, oils, salt, glycerin...).",
    "business": "",
    "printer": "A Bambu Lab printer on your own network (LAN mode, never Bambu's cloud); MIA starts, resumes or stops a print only on your yes, and can't clear the plate or load filament.",
    "insurance": "MIA compares the quotes you collect; she never shops or buys for you.",
    "security": "Cameras need a local stream (no cloud-only cameras).",
    "power": "Readings come by hand or from sensors you add (the Sensors page); MIA never switches anything.",
    "character": "",
    "reward_shop": "",
    "observations": "Read only: each is resolved where it lives (the upkeep, the mission, the bill).",
    "relationships": "",
    "notes": "",
    "classroom": "Lesson notes, skill rewards and the textbook tutor are on the desktop.",
    "inbox": "Email intake reads one mailbox you set up for MIA.",
    "expeditions": "",
    "vault": "",
    "memories": "Recaps come from Expeditions' trips; the photos are on the Expeditions page.",
    "maps": "Vector areas are the ones cut onto the PC (names in Latin script); topo tiles are US-only.",
    "navigation": "Waypoints are added by voice or on the map; sun times are for the day, not live.",
    "knowledge": "Only packs copied onto this computer; articles read as plain text, without pictures.",
    "toolbox": "Alarms ring on the PC.",
    "lab": "Readings come by hand or from sensors you add (the Sensors page).",
    "field_kit": "Ejecting drives, running scripts and the port scan are on the PC.",
    "passwords": "MIA's assistant never sees a password; on the phone, other apps and sites fill from it only when you pick a login.",
    "files": "",
    "music": "",
    "assistant": "",
    "diagnostics": "Looks only: it reads the PC's health and never changes anything; for the PC's owner.",
    "module_browser": "",
    "settings": "Phone access and offline updates change on the PC only, on purpose.",
}


# The overview, area by area (each app in exactly one, or in OVERVIEW_SKIP).
AREAS = (
    ("Money", ("budget", "insurance", "compliance", "business", "real_estate")),
    ("Home and land", ("kitchen", "household", "greenhouse", "flock", "garage", "security", "power")),
    ("Health and growth", ("workout", "play", "operating_journal", "dungeon", "missions", "skills", "character", "reward_shop",
                           "classroom")),
    ("Your days and people", ("calendar", "relationships", "notes", "life_notes", "inbox", "observations", "vault",
                              "memories", "closet")),
    ("Making things", ("workshop", "printer", "lab", "field_kit", "toolbox")),
    ("Outdoors", ("expeditions", "maps", "navigation", "knowledge")),
    ("Everyday", ("music", "good_news", "sight", "files", "passwords")),
)
# The words that point the overview at an area ("what can you help me with on the homestead?", "and for my
# woodworking business?"): an area is said alone when his words name it.
AREA_WORDS = {
    "Money": r"money|financ\w*|budget\w*|business\w*|bills?|taxes|debts?|rentals?|insurance",
    "Home and land": r"homestead\w*|home|land|garden\w*|greenhouse|chickens?|hens|flock|power|house|kitchen|garage",
    "Health and growth": r"health|fitness|workouts?|learn\w*|skills?|growth",
    "Your days and people": r"calendar|schedule|people|family|friends|notes|email|inbox",  # never "these days"
    "Making things": r"woodwork\w*|workshop|shop|making|build\w*|crafts?|3d print\w*|electronics|projects?",
    "Outdoors": r"outdoors?|fishing|hunting|hik\w*|camping|survival|bushcraft|maps?|trips?",
    "Everyday": r"music|songs?|files|passwords",
}


def focus_areas(words: str) -> list:
    """Pure logic. The areas his words name, a follow-up's own words first ("and for my woodworking business?" after
    a homestead question is Making things and Money, not Home and land); [] when none."""
    said = str(words or "").lower()
    own, _sep, before = said.partition(" (after:")
    for text in (own, before):
        found = [area for area, pattern in AREA_WORDS.items() if re.search(rf"\b(?:{pattern})\b", text)]
        if found:
            return found
    return []


# Not listed in the overview. MIA herself (Home, the chat, Apps, Settings,
# Diagnostics, the Fix-It Log) gets the closing line instead; Freedom stays out at the
# owner's request (2026-10-29), though "can you…?" still finds it.
OVERVIEW_SKIP = {"web_home", "assistant", "module_browser", "settings", "diagnostics", "issues", "freedom",
                 "browser",  # her browser is part of her, like the chat (DEC-0117)
                 "taught_skills",  # so is what she's been taught (DEC-0123)
                 "world_intel"}  # and what she watches the world for: it speaks up through her own messages (DEC-0170)
# Each app in a few words, for the overview.
GIST = {
    "budget": "bills, income, spending and debts", "insurance": "your policies and quotes compared",
    "compliance": "tax deadlines, permits and renewals", "business": "quotes, orders and what customers owe", "printer": "3D printing",
    "real_estate": "property values and rental income", "kitchen": "recipes, the pantry and the grocery list",
    "household": "chores and routines", "greenhouse": "the garden and greenhouse", "flock": "your chickens and eggs",
    "garage": "vehicle and equipment upkeep", "security": "your home cameras", "power": "battery and energy",
    "workout": "workouts and records", "play": "games and sports",
    "operating_journal": "how you mean to live", "good_news": "daily good news", "sight": "looking at a photo", "dungeon": "your work shifts, as loot you earn", "closet": "what to wear", "missions": "goals you're working toward", "skills": "a skill tree",
    "character": "a record of what you've done", "reward_shop": "rewards you earn",
    "classroom": "courses and lessons", "calendar": "your calendar", "relationships": "people, pets and birthdays",
    "notes": "notes and a journal", "life_notes": "your promises", "inbox": "receipts and documents I file",
    "observations": "what I notice over time", "vault": "your phone's photos",
    "memories": "trip recaps", "workshop": "builds, materials and goods you sell",
    "lab": "sensor experiments", "field_kit": "connected devices and scripts",
    "toolbox": "units and calculators", "expeditions": "trips, routes and gear",
    "maps": "offline maps and trail maps", "navigation": "waypoints, distances and sun and moon times",
    "knowledge": "offline reference", "music": "your music", "files": "your files",
    "passwords": "a password vault I never see into",
}


def _tools_by_domain(context) -> dict[str, list]:
    """Every Assistant tool, grouped by its domain."""
    registry = getattr(context, "assistant_actions", None)
    out: dict[str, list] = {}
    if registry is None:
        return out
    for action in getattr(registry, "_actions", {}).values():
        out.setdefault(action.domain, []).append(action)
    return out


def _screen_changes() -> dict[str, int]:
    """How many kinds of change each record prefix proposes ("craft", "flock"...)."""
    from core.actions import ACTION_TYPES

    counts: dict[str, int] = {}
    for kind in ACTION_TYPES:
        prefix = kind.split(".", 1)[0].split("_", 1)[0]
        counts[prefix] = counts.get(prefix, 0) + 1
    return counts


def capability_map(context=None) -> list[dict]:
    """Every app: what it's for, where it runs (Settings and Diagnostics count their own web pages,
    core/parity.PAGE_ELSEWHERE), whether this person can open it, the tools MIA can use in it
    (look up / change), and its limits."""
    from core.assistant_actions import changes_records
    from core.web_surfaces import APPS, RETIRED, WEB_ONLY

    tools = _tools_by_domain(context) if context is not None else {}
    allowed = None
    if context is not None:
        try:
            from core.child_accounts import app_allowed

            allowed = lambda app_id: app_allowed(context, app_id)  # noqa: E731
        except ImportError:
            allowed = None
    from core.parity import PAGE_ELSEWHERE

    out = []
    for app in APPS:
        mine = [a for domain in app.domains for a in tools.get(domain, [])]
        if app.module_id in RETIRED:
            where = "retired"
        elif app.module_id in WEB_ONLY:
            where = "web"
        elif app.page or app.module_id in PAGE_ELSEWHERE:  # Settings and Diagnostics have web pages of their own
            where = "web and desktop"
        else:
            where = "desktop"
        out.append({
            "id": app.module_id, "name": app.name, "where": where,
            "what": re.sub(r"\s*\(DEC-\d{4}\)", "", app.description),  # a decision number means nothing said aloud
            "open_to_you": True if allowed is None else bool(allowed(app.module_id)),
            "look_up": sorted({a.name for a in mine if not changes_records(a.name)}),
            "change": sorted({a.name for a in mine if changes_records(a.name)}),
            "ask": app.ask, "limits": LIMITS.get(app.module_id, ""),
        })
    return out


def overview(context, words: str = "") -> str:
    """Plain words: what MIA does, area by area, from the code (see AREAS); only the areas his words name
    (`focus_areas`) when they name one."""
    apps = {a["id"]: a for a in capability_map(context) if a["where"] != "retired" and a["open_to_you"]}
    registry = getattr(context, "assistant_actions", None)
    count = len(getattr(registry, "_actions", {})) if registry is not None else 0
    focus = focus_areas(words)
    lines = [] if focus else [f"I have {len(apps)} apps and {count} things I can look up or do when you ask."]
    tries = []
    for area, ids in AREAS:
        if focus and area not in focus:
            continue
        mine = [apps[i] for i in ids if i in apps]
        if not mine:
            continue
        lines.append(f"{area}: " + "; ".join(GIST[a["id"]] for a in mine) + ".")
        ask = next((a["ask"] for a in mine if a["ask"]), "")
        if ask and len(tries) < 3:
            tries.append(f"\"{ask.rstrip('.')}\"")
    if not focus:
        lines.append("I can also change my own settings, check how the computer is doing, keep a log of where I go wrong so I get fixed, and undo my last change.")
    if tries:
        lines.append("Try " + ", ".join(tries[:-1]) + (" or " if len(tries) > 1 else "") + tries[-1] + ".")
    lines.append("Ask \"can you…?\" about anything and I'll say whether I can, and what's missing if I can't.")
    return " ".join(lines)


def introduction(context) -> str:
    """Plain words: who MIA is, for "tell me about yourself" (2026-10-29:
    the model's own answer sounded like a therapist and pitched the
    freedom plan). Scripted in her voice (docs/design/MIA_VOICE.md), the
    numbers from the code, so it's instant and says what she really is."""
    from core.child_accounts import is_child

    apps = [a for a in capability_map(context) if a["where"] != "retired" and a["open_to_you"]]
    registry = getattr(context, "assistant_actions", None)
    count = len(getattr(registry, "_actions", {})) if registry is not None else 0
    child = is_child(context)
    life = ("your chores, your pets, your lessons, your trips and the things you build" if child else
            "your money, your home and land, your training, the things you make, your trips and the people "
            "you care about")
    lines = [
        "I'm MIA, your own assistant. I run on your computer and your phone, not in someone else's cloud.",
        f"I keep track of {life}, all in one place, so you don't have to hold it in your head.",
        f"That's {len(apps)} apps and {count} things I can look up or do the moment you ask, and every answer "
        "comes from your real records. If I don't know something, I'll tell you.",
        "I work offline. The internet is only for a few things, like the weather" +
        ("." if child else " and syncing your bank."),
        "I suggest, you decide: nothing changes unless you say so, and I can undo what I did." +
        ("" if child else " I never send an email or spend a cent on my own."),
        "What's yours stays yours: no one else sees it unless you share a household.",
        "Ask me what I can do or what I'm trained for, or just tell me what you're working on.",
    ]
    return " ".join(lines)


def _join(names: list) -> str:
    """Pure logic. "a, b and c" (or "a and b", or "a")."""
    names = [str(n) for n in names if n]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1] if names else ""


def _soft(name: str) -> str:
    """Pure logic. A name mid-sentence: each word lowercased except acronyms ("Software and AI engineering" to
    "software and AI engineering")."""
    return " ".join(w if len(w) > 1 and w.isupper() else w.lower() for w in str(name).split())


def _first_person(directive: str) -> str:
    """Pure logic. The first sentence of a directive written to her ("Build yourself into a top-tier AI."), in her own
    voice ("build myself into a top-tier AI")."""
    first = re.split(r"(?<=[.!?])\s", directive.strip(), maxsplit=1)[0].rstrip(".!? ")
    first = re.sub(r"\byourself\b", "myself", first, flags=re.I)
    first = re.sub(r"\byour\b", "my", first, flags=re.I)
    return first[:1].lower() + first[1:] if first else ""


def specialty_list(context=None) -> list[tuple[str, str]]:
    """What MIA is trained for and built to do (Zac, 2026-11-08: she should know "all the cool things about her
    programming"), each a (title, line) read from the code that makes it true, never a brochure (DEC-0041). A
    specialty whose code or data isn't there is left out, so she never claims what she can't do; the person's own
    numbers (batches growing, experiments running) join when they exist. Long on purpose (the weekly audit asks): one
    short, guarded block per specialty, read top to bottom like the list it makes; split, the checks would sit far
    from the words they guard."""
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    out: list[tuple[str, str]] = []

    def grow() -> str:
        """The grow lab (DEC-0030 D), and MIA Homestead when it's part of her (DEC-0145)."""
        from core import grow_lab

        measures = _join([label if label.isupper() or label == "pH" else label.lower()
                          for label, _ in grow_lab.MEASURES.values()])
        line = ("I run a greenhouse, aquaponics tanks and grow beds like a scientist: every planting is a batch with "
                "its yield and losses, experiments put batches side by side until you write the conclusion, and the "
                f"water is read against safe ranges you set ({measures}). I warn; I never run a pump on my own.")
        lab = getattr(context, "grow_lab", None)
        if lab is not None:
            growing = sum(b.status == "Growing" for b in lab.batches)
            running = sum(e.status == "Running" for e in lab.experiments)
            if growing or running:
                line += f" Right now: {growing} batch{'es' if growing != 1 else ''} growing, " \
                        f"{running} experiment{'s' if running != 1 else ''} running."
        home = root / "homestead"
        if (home / "drivers" / "simulator.py").exists():
            line += (" And MIA Homestead is part of me: a whole greenhouse and aquaponics control system, built and "
                     "proven in a simulator first" + (", with safety firmware of its own." if (home / "firmware").exists()
                                                       else "."))
        return line

    def specialists() -> str:
        """The knowledge workers (DEC-0109)."""
        from core.specialists import SPECIALISTS

        return (f"I keep {len(SPECIALISTS)} specialists, each with a workbook of sourced notes I study at night: "
                f"{_join([_soft(s.name) for s in SPECIALISTS])}. You can ask any of them a question.")

    def night_school() -> str:
        """Her curriculum (DEC-0107) and standing aim (DEC-0100)."""
        from core.curriculum import TRACKS
        from core.night_school import settings

        line = (f"Every night I go to Night School: {len(TRACKS)} tracks of computing, from "
                f"{_soft(TRACKS[0].name)} to {_soft(TRACKS[-1].name)}, a lesson at a time.")
        aim = _first_person(str(settings().get("directive") or ""))
        return line + (f" My standing aim: to {aim}." if aim else "")

    def teacher() -> str:
        """Learning paths (DEC-0112)."""
        from core import paths

        paths._builtins()
        built = [f"{_soft(p.name)} ({len(p.stages)} stages)" for p in paths.PROGRAMS.values()]
        return ("I teach anything you want to get good at as a learning path: stages, lessons, your practice logged, "
                "weekly homework, and checks I verify from your own records" +
                (f". Built in so far: {_join(built)}." if built else "."))

    def builder() -> str:
        """Plans with material and cut lists worked out in code (DEC-0118)."""
        from core.plan_library import BUILT_IN

        some = [_soft(p["title"]) for p in BUILT_IN[:4]]
        return (f"I'm a builder's helper: {len(BUILT_IN)} plans I size to you, like {_join(some)}, with the "
                "materials and cuts worked out in code, never guessed, and a cut list for anything of your own.")

    def planner() -> str:
        """The development engine (DEC-0144)."""
        from core.development_engine import homestead_catalog

        return (f"I plan a homestead from what you actually have: I weigh {len(homestead_catalog())} projects by cost, "
                "payoff and what each one unlocks, and name the one move worth making next.")

    def experimenter() -> str:
        """How she tests and improves herself: answer-style A/B (DEC-0138) and the improvement loops (DEC-0094)."""
        from core.loops import LOOPS
        from core.response_style import DIMENSIONS

        return (f"I'm built to experiment: I try two ways of answering you across {len(DIMENSIONS)} things "
                f"({_join(list(DIMENSIONS))}) and keep what you pick, I compare grow batches to learn what really "
                f"works, and {len(LOOPS)} improvement loops measure me and open work when I slip.")

    def game_master() -> str:
        """Living Worlds (DEC-0134) and the Dungeon (DEC-0046)."""
        import core.dungeon_master  # noqa: F401 - present means she can run a world
        import core.work_dungeon  # noqa: F401

        return ("I'm a game master: I run living fantasy worlds as their Dungeon Master (you act, I narrate, the dice "
                "decide, and nothing there ever touches your real life), and I turn your work week into a dungeon "
                "you clear for loot.")

    def model_maker() -> str:
        """Her model forge (DEC-0106)."""
        from core.model_forge import cards

        made = cards()
        if made:
            names = _join([str(c.get("name", "")) for c in made])
            return (f"I train small models of my own on my own records: {len(made)} so far ({names}), each measured "
                    "honestly and kept with a card saying what it is.")
        return "I can train small models of my own on my own records, each measured honestly and kept with a card."

    def browser() -> str:
        """Her browser (DEC-0117)."""
        import core.browser  # noqa: F401

        return ("I have a web browser of my own, without your sign-ins: I read, search and follow links myself, and "
                "anything that commits waits for your OK.")

    def painter() -> str:
        """Painting (DEC-0140): said as ready only when the engine is running."""
        from core.art_studio import status

        if status(context)["engine"]["available"]:
            return "I paint on your PC's own graphics card: describe a scene and I'll make it, even a page's background."
        return ("I can paint pictures, like a scene for a page's background, on your PC's own graphics card once its "
                "art engine is set up.")

    for title, fn in (("Aquaponics greenhouse scientist and manager", grow), ("Specialists", specialists),
                      ("Night School", night_school), ("Teacher", teacher), ("Builder", builder),
                      ("Homestead planner", planner), ("Experimenter", experimenter), ("Game master", game_master),
                      ("Model maker", model_maker), ("Browser", browser), ("Painter", painter)):
        try:
            line = fn()
        except Exception:  # noqa: BLE001 - a specialty that can't be read is left out, never claimed
            line = ""
        if line:
            out.append((title, line))
    return out


def specialties(context) -> str:
    """Plain words: what MIA is trained for and built to do, for "what are you trained for?", from
    `specialty_list` (so the answer is instant and true)."""
    rows = specialty_list(context)
    if not rows:
        return "I can't read my own specialties right now. Ask me what I can do instead."
    return "Here's what I'm trained for and built to do.\n" + "\n".join(f"{title}: {line}" for title, line in rows)


_WORD = re.compile(r"[a-z0-9']+")
_SKIP = {"can", "you", "your", "mia", "do", "does", "a", "an", "the", "my", "me", "i", "to", "for", "of", "and", "or",
         "it", "is", "are", "be", "with", "on", "in", "at", "how", "what", "help", "please", "able", "will", "would"}


_SUFFIXES = ("ings", "ing", "ies", "es", "ed", "er", "s")


def _stem(word: str) -> str:
    """Pure logic. A crude stem, enough to match "taxes" with "tax",
    "filings" with "file", "chickens" with "chicken"."""
    for suffix in _SUFFIXES:
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    return word[:-1] if len(word) > 3 and word.endswith("e") else word


def _words(text: str) -> set[str]:
    """Pure logic. A text's words, stemmed, the little ones left out."""
    return {_stem(w) for w in _WORD.findall(text.lower()) if w not in _SKIP}


_ABOUT = re.compile(r"\b(?:know|tell me|help me|help|answer|have)\b[^?]*?\b(?:about|with|on|for|in)\b\s+(?:(?:on|for|about|in) )?"
                    r"(?:the |my |our |a |an |raising |keeping |growing |making |doing )*(?P<topic>[^?]+?)\s*[?.!]*\s*$", re.I)
_NOT_A_TOPIC = {"thing", "stuff", "anything", "everything", "this", "that", "it", "today", "life", "me", "new", "next",
                "day", "week", "chang", "time", "good", "best", "way", "all", "about"}
# his own things ("my goals", "my bills"), a time ("tomorrow", "the weekend") or the weather are his records' and the
# plans', never a list of tools (the review, 2026-12-02)
_HIS_OWN_OR_TIME = re.compile(r"\b(?:my|our)\b|\b(?:today|tonight|tomorrow|yesterday|this (?:week|month|year|morning|"
                              r"evening|weekend)|next (?:week|month)|the weekend|weekend|monday|tuesday|wednesday|thursday|"
                              r"friday|saturday|sunday|weather|forecast|news|moon)\b", re.I)
# a description's first clause, for him, unless it's an instruction to the model or an action's
_FOR_THE_MODEL = re.compile(r"\b(?:the user|use this|use \w+_\w+|NOT\b|when (?:the user|they|he) (?:wants|asks|names)|"
                            r"they name)|\b[a-z]+_[a-z_]+\b", re.I)
_ACTION = re.compile(r"^(?:add|create|delete|remove|pause|play|resume|stop|start|set|log|change|rename|update|mark|save|"
                     r"schedule|cancel|edit|move|open|show|send|draft|record|undo|archive|complete|finish|toggle|turn|"
                     r"switch|clear|reset|import|export|link|unlink|assign|book|buy|order|pay|post|run|take|give)\b", re.I)


def _topic_stem(word: str) -> str:
    """Pure logic. A topic word's stem, its plurals and possessive folded ("batteries" and "battery", "sheep's" and
    "sheep" alike), the trailing "e" kept so "car" is never "care"."""
    word = word.lower().rstrip("'").removesuffix("'s")
    if word.endswith("ies") and len(word) > 4:
        word = word[:-3] + "y"
    for suffix in ("ings", "ing", "es", "ed", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def _topic_words(text: str) -> set:
    """Pure logic. A text's words as `_topic_stem`s, the little and general ones left out."""
    return {_topic_stem(w) for w in _WORD.findall(text.lower()) if w not in _SKIP} - _NOT_A_TOPIC


def _for_him(description: str) -> Optional[str]:
    """Pure logic. A tool's description as a line for him: its first clause, his said as yours, or None when it's an
    action ("Add a ..."), an instruction to the model, or names another tool (the review: "you says", "When the user
    wants" and "use add_maintenance_task" had reached him)."""
    text = re.split(r"(?<=[a-z0-9)])[.;:](?:\s|$)", (description or "").strip(), maxsplit=1)[0].strip()
    if not text or _ACTION.match(text) or _FOR_THE_MODEL.search(text):
        return None
    text = re.sub(r"\b[Hh]is\b", lambda m: "Your" if m.group(0)[0] == "H" else "your", text)
    if re.search(r"\b(?:[Hh]e|[Hh]im|[Hh]e's|[Hh]e'd|[Hh]e'll)\b", text):
        return None  # a verb's person can't be turned safely ("he has", "he says"): left out, never garbled
    return text


def know_about(context, words: str = "") -> Optional[str]:
    """For "what do you know about goats?" or "what can you tell me about canning?": her tools whose names and
    descriptions name every word of the topic (`_topic_words`), up to five, name hits first, each said as its first
    clause for him (`_for_him`), so the answer is what she actually answers in code (a sweep, 2026-12-02: "about goats"
    had asked which person, "about canning" went to the model). None when the words name no topic, a whole area (the
    overview's), his own things, a time or the weather (`_HIS_OWN_OR_TIME`: his records' and the plans'), a person in
    People & Pets, or nothing matches."""
    found = _ABOUT.search(str(words or ""))
    if not found:
        return None
    topic = found.group("topic").strip()
    if re.fullmatch(r"(?:the |my |our )?(?:homestead|home|land|house|money|business|outdoors|finances?|work|life|"
                    r"farm|shop)", topic, re.I) or _HIS_OWN_OR_TIME.search(str(words or "")):
        return None  # a whole area is the overview's; his own things and times are his records' and the plans'
    try:
        from core.question_plans import _named_person

        if _named_person(context, str(words or "")) is not None:
            return None  # Max the dog, Bill the neighbor: People & Pets' (the person plan)
    except Exception:  # noqa: BLE001  no people to read: carry on
        pass
    want = _topic_words(topic)
    if not want:
        return None
    registry = getattr(context, "assistant_actions", None)
    actions = getattr(registry, "_actions", {}) if registry is not None else {}
    scored = []
    for action in actions.values():
        if getattr(action, "domain", "") == "system":
            continue
        name_words = _topic_words(action.name.replace("_", " "))
        text_words = _topic_words(action.description or "")
        if not want <= (name_words | text_words):
            continue  # every word of the topic, never one of them
        line = _for_him(action.description or "")
        if line:
            scored.append((len(want & name_words), action.name, line))
    if not scored:
        return None
    scored.sort(key=lambda x: (-x[0], x[1]))
    lines = [f"- {line}." for _hit, _name, line in scored[:5]]
    return f"About {topic}, here's what I answer from my own tables and records:\n" + "\n".join(lines) + \
        "\nAsk me any of it in your own words."


def can_i(context, thing: str) -> str:
    """Plain words: whether MIA can do `thing`: the app and tools that
    match it best (by their own names and descriptions), with limits; or
    that nothing matches, never a guess."""
    want = _words(thing)
    if not want:
        return overview(context)
    registry = getattr(context, "assistant_actions", None)
    actions = getattr(registry, "_actions", {}) if registry is not None else {}
    scored = []
    for a in capability_map(context):
        if a["where"] == "retired":
            continue
        # The app's own name counts most, then what it's for, then its example and tools.
        tools_text = " ".join([a["ask"]] + [actions[t].description for t in a["look_up"] + a["change"] if t in actions])
        hit = 3 * len(want & _words(a["name"] + " " + a["id"])) + 2 * len(want & _words(a["what"])) +             len(want & _words(tools_text))
        if hit:
            scored.append((hit, a))
    if not scored:
        return (f"I can't find anything of mine that does \"{thing.strip()}\". That's something I don't have yet, "
                "as far as my own app list shows.")
    scored.sort(key=lambda x: -x[0])
    best = [a for hit, a in scored if hit == scored[0][0]][:2]
    parts = []
    for a in best:
        how = []
        if a["change"]:
            how.append("I can change things there when you ask")
        if a["look_up"]:
            how.append("look things up")
        where = {"web": "on the web and the phone", "web and desktop": "on the web, the phone and the desktop",
                 "desktop": "on the desktop only for now"}[a["where"]]
        sentence = f"{a['name']} ({where}): {a['what'].rstrip('.')}."
        if how:
            sentence += " " + " and ".join(how).capitalize() + "."
        if not a["open_to_you"]:
            sentence += " It isn't one of your apps (ask a parent)."
        if a["limits"]:
            sentence += f" Limit: {a['limits']}"
        if a["ask"]:
            sentence += f" Try: \"{a['ask']}\""
        parts.append(sentence)
    return "The closest thing I have: " + " ".join(parts)


def find_app(context, app_id: str) -> Optional[dict]:
    """One app's entry in the capability map, by id, or None."""
    return next((a for a in capability_map(context) if a["id"] == app_id), None)


# ------------------------------------------------------------------ a status per capability (DEC-0057)

STATUSES = ("implemented", "partial", "planned", "unavailable here", "malfunctioning")
DEVICES = ("pc", "phone", "glasses", "voice")


def _parity_gaps() -> dict:
    """The decided parity gaps (work/parity.json, DEC-0125): "app:device" -> {status, why}; {} when it can't be read."""
    import json
    from pathlib import Path

    try:
        raw = json.loads(work_path("parity.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in (raw.get("gaps") or {}).items() if isinstance(v, dict)}


def _broken(context, days: int = 7) -> dict:
    """How often each page or app broke in the last `days` (the Fix-It Log's page errors): name -> count."""
    log = getattr(context, "failures", None)
    counts: dict = {}
    try:
        for e in (log.events(days=days) if log is not None else []):
            if e.get("kind") == "page_error" and e.get("page"):
                counts[e["page"]] = counts.get(e["page"], 0) + 1
    except Exception:  # noqa: BLE001 - a log that won't read just reports nothing broken
        return {}
    return counts


def _missing_yet(limit: str) -> bool:
    """Pure logic. Whether an app's limit names something not built *yet* (a real gap), rather than a boundary by
    design ("she never files, pays or signs"), which isn't a shortfall."""
    return bool(re.search(r"\byet\b", limit or "", re.I))


def _way(mode: str) -> str:
    """Pure logic. A way of using an app in words: "by voice", "on the glasses", "on the phone"."""
    return "by voice" if mode == "voice" else f"on the {mode}"


def capability_status(context=None, here: str = "pc") -> list[dict]:
    """A status for every capability (DEC-0057), never claiming a planned one: each app as implemented, partial (its
    limits, or a device it isn't on yet), unavailable here (a PC app on the phone, or one decided against on this
    device), or malfunctioning (it broke this week); and each decided-but-unbuilt piece (a parity gap to do) as
    planned. A limit that's a boundary by design ("she never files your taxes") isn't partial: it's kept as `limit`.
    Every row is {id, name, status, evidence, why, limit}: evidence is "verified" (from the code and the decided
    records) or "inferred" (from what broke). `here` is "pc", "phone", "glasses" or "voice"; a way an app isn't
    usable yet is said in words (`_way`: "by voice", "on the glasses")."""
    from core.web_surfaces import APPS

    pages = {a.module_id: a.page or "" for a in APPS}
    gaps = _parity_gaps()
    broken = _broken(context)
    names = {}
    out = []
    for row in capability_map(context):
        if row["where"] == "retired":
            continue
        app_id = row["id"]
        names[app_id] = row["name"]
        times = broken.get(app_id, 0) + (broken.get(pages.get(app_id, ""), 0) if pages.get(app_id) else 0)
        todo = [k.split(":", 1)[1] for k, v in gaps.items() if k.split(":", 1)[0] == app_id and v.get("status") == "todo"]
        not_here = gaps.get(f"{app_id}:{here}", {}).get("status") == "none"
        if times:
            status, evidence, why = "malfunctioning", "inferred", f"it broke {times} time{'s' if times != 1 else ''} this week"
        elif not_here or (here in ("phone", "glasses") and row["where"] == "desktop"):
            status, evidence = "unavailable here", "verified"
            why = gaps.get(f"{app_id}:{here}", {}).get("why") or "it runs on the PC: open it there"
        elif todo or _missing_yet(row["limits"]):
            status, evidence = "partial", "verified"
            why = row["limits"] if _missing_yet(row["limits"]) else f"not {', '.join(_way(t) for t in todo)} yet"
        else:
            status, evidence, why = "implemented", "verified", "built and working"
        out.append({"id": app_id, "name": row["name"], "status": status, "evidence": evidence, "why": why,
                    "limit": row["limits"]})  # a boundary by design ("never files taxes") is said, not counted against
    for key, gap in sorted(gaps.items()):
        app_id, device = key.split(":", 1)
        if gap.get("status") == "todo" and app_id in names:
            out.append({"id": key, "name": f"{names[app_id]} {_way(device)}", "status": "planned", "evidence": "verified",
                        "why": str(gap.get("why") or "decided, not built yet")})
    return out


def status_summary(context=None, here: str = "pc") -> str:
    """Plain words for "what isn't working?": counts by status, what broke (inferred, said as such), and what's partial
    or only planned, so a planned capability is never said as working."""
    rows = capability_status(context, here)
    if not rows:
        return "I can't read my own capabilities right now."
    count = {s: sum(r["status"] == s for r in rows) for s in STATUSES}
    lines = [f"{count['implemented']} of my apps are fully working"
             + (f", {count['partial']} partly" if count["partial"] else "")
             + (f", {count['unavailable here']} not available here" if count["unavailable here"] else "") + "."]
    broke = [r for r in rows if r["status"] == "malfunctioning"]
    if broke:
        lines.append("From what broke this week, these look unwell: "
                     + "; ".join(f"{r['name']} ({r['why']})" for r in broke) + ".")
    else:
        lines.append("Nothing broke this week.")
    planned = [r["name"] for r in rows if r["status"] == "planned"]
    if planned:
        lines.append("Planned, not built yet: " + ", ".join(planned) + ".")
    return " ".join(lines)
