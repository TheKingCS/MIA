"""
core.desktop_search
=====================

MIA in MIA OS's start-menu search (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D3): what she adds to Plasma's
search (KRunner, which the start menu asks) for the words typed, matched here in core so the runner (the desktop
companion, over D-Bus) only passes words in and results out.

- `matches(context, words)`: her places (the eight destinations and their subdashboards, core/web_areas), the apps
  and pages the person can open there, and their own records (core/web_search, every kind it searches, in the
  person's own view), best first, at most LIMIT; then always one "Ask MIA: <words>" line when the words are long
  enough. Each result says what it is (`subtext`) and what opens (`target`: one of her web pages, or `ask:` with
  the words, which opens Talk with them).
- `as_krunner(results)` (pure): the same as KRunner's D-Bus `Match` replies: (id, text, icon, type, relevance,
  properties), relevance 0 to 1, the ask line always last and lowest.
- `target_of(match_id)` (pure): what a chosen result opens, from its id alone (the id carries it), or None for an id
  that isn't hers.

Search never changes anything (DEC-0229): running a result only opens a page or Talk. The private journal is never
searched (core/web_search leaves it out).
"""

from __future__ import annotations

from typing import Optional

LIMIT = 8
MIN_CHARS = 2
# KRunner's match types (Plasma's QueryMatch::Type): an exact name, a likely one, a possible one
EXACT, LIKELY, POSSIBLE = 100, 70, 30
# KRunner icon names from the Breeze theme every MIA OS account has (D1), by what a result is
ICONS = {"place": "folder-favorites", "app": "applications-other", "record": "documentation", "ask": "dialog-messages"}


def _places(context) -> list[dict]:
    """Every destination, subdashboard, and app or page the person can open in them, as {name, subtext, target,
    what}, from core/web_areas (the same visibility as her sidebar)."""
    from core import web_areas

    out, seen = [], set()
    for area in web_areas.AREAS:
        where = "Destination" if not area.parent else f"In {web_areas.resolve(area.parent).name}"
        out.append({"name": area.name, "subtext": f"{where} · {area.tagline}", "target": web_areas._page(area),
                    "what": "place"})
        for entry in web_areas._entries(context, area.members):
            if entry["id"] in seen:
                continue
            seen.add(entry["id"])
            out.append({"name": entry["name"], "subtext": f"App in {area.name} · {entry['tagline']}",
                        "target": entry["page"], "what": "app"})
    return out


def matches(context, words: str, limit: int = LIMIT) -> list[dict]:
    """Her results for the words: places and apps by name, then the person's records (core/web_search), best first,
    at most `limit`, and an "Ask MIA" line last. Each is {id, text, subtext, target, what, score}. Nothing for fewer
    than MIN_CHARS letters."""
    from core import web_search

    said = " ".join(str(words or "").split())
    query = web_search.words_of(said)
    if len("".join(query)) < MIN_CHARS:
        return []
    found = []
    for place in _places(context):
        points = web_search.score(place["name"], query)
        if points:
            found.append((points + 50, place))  # a place or app by its name outranks a record of the same name
    try:
        records = web_search.search(context, said, limit=limit)["results"]
    except Exception:  # noqa: BLE001 - a store that can't be read leaves its records out, never the search
        records = []
    for r in records:
        found.append((web_search.score(r["title"], query), {"name": r["title"], "subtext": r["detail"],
                                                            "target": r["href"], "what": "record"}))
    found.sort(key=lambda f: (-f[0], f[1]["name"].lower()))
    out = [{"id": f"mia:{item['target']}", "text": item["name"], "subtext": item["subtext"],
            "target": item["target"], "what": item["what"], "score": points} for points, item in found[:limit]]
    out.append({"id": f"ask:{said}", "text": f"Ask MIA: {said}", "subtext": "Opens Talk with these words",
                "target": f"ask:{said}", "what": "ask", "score": 0})
    return out


def as_krunner(results: list[dict]) -> list[tuple]:
    """Pure logic. Results as KRunner's D-Bus Match replies (id, text, icon, type, relevance, {"subtext"}): the best
    as an exact match when its name starts with what was typed (score 300 and up), the rest likely or possible by
    score, relevance falling with rank and never above 1; the ask line last, possible, at 0.1."""
    out = []
    best = max((r["score"] for r in results), default=0) or 1
    for r in results:
        if r["what"] == "ask":
            kind, relevance = POSSIBLE, 0.1
        else:
            kind = EXACT if r["score"] >= 300 else LIKELY if r["score"] >= 40 else POSSIBLE
            relevance = round(0.2 + 0.79 * min(1.0, r["score"] / best), 3)
        out.append((r["id"], r["text"], ICONS[r["what"]], kind, relevance, {"subtext": r["subtext"]}))
    return out


def target_of(match_id: str) -> Optional[str]:
    """Pure logic. What a chosen result opens: the web page in a `mia:` id, "ask:<words>" for the ask line, None for
    an id that isn't one of hers (or a page address that leaves her pages)."""
    match_id = str(match_id or "")
    if match_id.startswith("ask:"):
        return match_id if match_id[4:].strip() else None
    if match_id.startswith("mia:"):
        page = match_id[4:]
        if not page or "://" in page or page.startswith(("/", "\\")) or ".." in page:
            return None
        return page
    return None
