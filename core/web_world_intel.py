"""
core.web_world_intel
======================

The World page (DEC-0170, W1): what World Intelligence found, the watches, and the sources it reads, assembled here
so the web only draws (DEC-0017) and the voice tools say the same thing (DEC-0125).

`world_page(context)`: whether it's on; each unfinished project's needs (`needs`, Procurement P1); each source with its last 30 days (finds, saved, set aside), whether it's
muted and whether muting it is suggested; the finds, best first (new ones, then saved), each with its source named,
its link, when it was found and published (an old one marked out of date, `dated`), which watches found it, why, and
which of the person's records it fits
(`fits`, `refs`: core/relevance.py); the watches with their words, areas,
how often, last run, what they found and any source waiting for the person; and the areas a watch can read. Changes
are actions in core/world_intel_actions.py.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SHOWN = 60  # at most this many finds on the page


def _find(d, names: dict, now: datetime) -> dict:
    """One find as the page shows it, always with its source, and which of the person's records it fits; an old one
    marked out of date with its date (`dated`, D-018)."""
    from core.web_changes import when_words  # here: core.web_changes imports the action contract, which loads pages
    from core.world_intel import dated

    return {"id": d.discovery_id, "title": d.title, "link": d.link, "summary": d.summary,
            "source": d.source_name + (f" ({d.site})" if d.site else ""), "status": d.status,
            "found": when_words(d.found_at, now), "published": d.published[:10],
            "watches": [names.get(w, "") for w in d.watch_ids if names.get(w)], "why": list(d.why),
            "fits": d.fits, "refs": list(d.refs), "dated": dated(d.published, d.found_at)}


def _watch(w, now: datetime) -> dict:
    """One watch as the page shows it."""
    from core import world_sources
    from core.web_changes import when_words

    return {"id": w.watch_id, "name": w.name, "words": w.words, "made_by": w.made_by, "reason": w.reason,
            "areas": [world_sources.AREA_NAMES.get(a, a) for a in w.areas] or ["every source"],
            "search": w.search, "every_hours": w.every_hours, "max_price": w.max_price, "paused": w.paused,
            "last_run": when_words(w.last_run, now) if w.last_run else "not yet", "found": w.found,
            "refused": [getattr(world_sources.source(s), "name", s) for s in w.refused]}


def needs(context) -> list[dict]:
    """Each project that isn't finished, with its needs (core/requirements.py, DEC-0172): every line with its quantity,
    what's on hand, status, ceiling, where it came from and its best prices seen (P2), and the project's progress."""
    from core.requirements import progress

    book, projects = getattr(context, "requirements", None), getattr(context, "projects", None)
    prices = getattr(context, "prices", None)
    if book is None or projects is None:
        return []
    out = []
    for p in projects.all_projects():
        if str(getattr(p, "status", "")).lower() in ("complete", "completed", "cancelled"):
            continue
        lines = book.for_project(p.project_id)
        out.append({"id": p.project_id, "name": p.name, "progress": progress(lines),
                    "lines": [{"id": r.requirement_id, "item": r.item, "quantity": r.quantity, "unit": r.unit,
                               "have": r.have, "status": r.status, "max_price": r.max_price, "specs": r.specs,
                               "condition": r.condition, "priority": r.priority, "needed_by": r.needed_by,
                               "from": "the plan" if r.origin.startswith("plan") else "you",
                               "prices": _prices_for(prices, r)} for r in lines]})
    return out


def _prices_for(prices, line) -> list[dict]:
    """A need's latest price at each store seen (core/price_book.py), cheapest first, each with its fit to the need's
    specs (core/product_specs.verdict) and how it compares with that product's own history."""
    if prices is None:
        return []
    from core import product_specs
    from core.price_book import judge

    out = []
    for o in prices.best(line.item, line.specs)[:3]:
        earlier = [x for x in prices.for_product(o.product_key) if x.observation_id != o.observation_id]
        out.append({"store": o.store, "price": round(o.unit_price(), 2), "unit": o.unit, "link": o.link,
                    "fit": product_specs.verdict(f"{line.item} {line.specs}", o.item)["verdict"],
                    "compared": judge(earlier, o.unit_price(), datetime.now())["said"], "seen": o.at[:10]})
    return out


def _opportunities(context, now: datetime) -> list[dict]:
    """Finds that meet a project's need, scored with a recommendation (core/opportunity.py, Procurement P3); [] when
    they can't be worked out, so the page still shows."""
    from core import opportunity

    try:
        return opportunity.opportunities(context, now)
    except Exception:  # noqa: BLE001
        log.exception("The World page couldn't work out opportunities")
        return []


def world_page(context, now: Optional[datetime] = None) -> dict:
    """The World page's data (see the module's opening), with each source's last 30 days and mute state, and the
    finds that meet a project's need as opportunities (core/opportunity.py)."""
    from core import world_sources
    from core.world_intel import is_on

    now = now or datetime.now()
    book = getattr(context, "world_intel", None)
    if book is None:
        return {"available": False}
    names = {w.watch_id: w.name for w in book.watches}
    order = {"new": 0, "saved": 1}
    finds = sorted((d for d in book.discoveries if d.status in order),
                   key=lambda d: (order[d.status], -d.score, d.found_at), reverse=False)
    from core.world_intel import mute_suggestions, source_stats

    stats = source_stats(book.discoveries, now)
    suggested = set(mute_suggestions(stats, book.muted))
    return {"available": True, "on": is_on(context),
            "finds": [_find(d, names, now) for d in finds[:SHOWN]],
            "counts": {s: sum(1 for d in book.discoveries if d.status == s) for s in ("new", "saved", "not_for_me")},
            "watches": [_watch(w, now) for w in book.watches],
            "areas": [{"id": a, "name": world_sources.AREA_NAMES[a],
                       "sources": [s.name for s in world_sources.for_areas([a])]} for a in world_sources.AREAS],
            "needs": needs(context),
            "opportunities": _opportunities(context, now),
            "sources": [{"id": s.source_id, "name": s.name, "muted": s.source_id in book.muted,
                         "suggest_mute": s.source_id in suggested, **{k: stats.get(s.source_id, {}).get(k, 0)
                                                                      for k in ("finds", "saved", "not_for_me")}}
                        for s in world_sources.CATALOG]}


def found_sentence(page: dict, limit: int = 3) -> str:
    """What MIA says for "what have you found?": the best new finds, each with its source and the record it fits when
    it fits one, an old one said out of date with its date first, or why there are none."""
    if not page.get("available"):
        return "World Intelligence isn't on this MIA."
    new = [f for f in page["finds"] if f["status"] == "new"]
    if not page["watches"]:
        return "I'm not watching for anything yet. Tell me what to watch for."
    if not new:
        return ("Nothing new from your watches." if page["on"]
                else "World Intelligence is off, so I'm not looking. Say \"turn on world intelligence\".")
    said = "; ".join(f"{f['title']} (" + (f"{f['dated'].lower()}, " if f.get("dated") else "") + f"from {f['source']}"
                     + (", " + next((w for w in f["why"] if w.startswith("fits ")), "") if f.get("fits") else "") + ")"
                     for f in new[:limit])
    more = f" And {len(new) - limit} more on the World page." if len(new) > limit else ""
    return f"{len(new)} new: {said}.{more}"
