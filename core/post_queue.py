"""
core.post_queue
=================

Posts drafted (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md step 7): his finished builds and products as short
posts for him to share, kept in a queue for his yes. Nothing is posted by MIA: he copies one and posts it himself,
then marks it posted, or skips it.

How the queue is made (`queue`): worked out from his records each time it's read, never written by MIA herself:
- a build he finished (core/job_manager.Job.finished_at) in the last `POST_DAYS`, one post each, except that a build
  of a recipe counts once for that recipe (its first finished build; so a print for stock run twenty times is one
  post, not twenty), and a printed recipe's post is core/print_shop.post's (its price and shop link too);
- less each one he marked posted or skipped (the household's `posts.json`: {"posted": {source: date}, "skipped":
  {source: date}}; ids and dates only).

A post's text is from his records only (the build's name and what it is, the recipe's description and size), never a
claim made up. On the Business page's Portfolio (Copy, Mark Posted, Skip: the actions `post.done` and `post.skip`) and
by voice ("any posts ready?", "skip the bench post").
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

POST_DAYS = 30


def _path(context) -> Path:
    """The household's `posts.json`, beside its business book."""
    book = getattr(context, "business", None)
    folder = Path(getattr(book, "data_dir", None) or getattr(context, "home_dir", None) or ".")
    return folder / "posts.json"


def _kept(context) -> dict:
    """{"posted": {source: date}, "skipped": {source: date}}."""
    path = _path(context)
    try:
        got = json.loads(open_text(path)) if path.exists() else {}
    except Exception:  # noqa: BLE001 - a record that can't be read starts again
        log.exception("Couldn't read the post queue's record")
        got = {}
    got = got if isinstance(got, dict) else {}
    return {k: dict(got.get(k) or {}) for k in ("posted", "skipped")}


def _keep(context, kept: dict) -> None:
    """Keeps the record (through atomic_write_text: undoable)."""
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(kept, indent=1))


def _recipes(context) -> dict:
    """Recipe id to recipe, from his craft recipes ({} without them)."""
    store = getattr(context, "craft_recipes", None)
    try:
        return {r.recipe_id: r for r in store.all_recipes()} if store is not None else {}
    except Exception:  # noqa: BLE001
        return {}


def _text(context, job, recipe) -> str:
    """A post's words, from his records: a printed recipe's shop post, else the build's own."""
    if recipe is not None and getattr(recipe, "print_file", ""):
        try:
            from core import print_shop

            return print_shop.post(context, recipe.recipe_id)
        except Exception:  # noqa: BLE001 - its own words below
            log.exception("Couldn't draft the shop post for %s", recipe.name)
    name = recipe.name if recipe is not None else job.name
    about = (getattr(recipe, "description", "") or job.description or "").strip()
    size = (getattr(recipe, "dimensions", "") or "").strip()
    lines = [f"Just finished: {name}."]
    if about:
        lines.append(about.split("\n")[0])
    if size:
        lines.append(f"Size: {size}.")
    lines.append("Made by hand in my shop. Message me if you'd like one.")
    return "\n".join(lines)


def queue(context, today: Optional[date] = None) -> list[dict]:
    """The posts waiting for him, newest first: each {source, name, finished, text}."""
    jobs = getattr(context, "jobs", None)
    if jobs is None:
        return []
    today = today or date.today()
    since = (today - timedelta(days=POST_DAYS)).isoformat()
    kept = _kept(context)
    recipes = _recipes(context)
    first: dict = {}
    for job in sorted(jobs.all_jobs(), key=lambda j: j.finished_at or ""):
        if not job.finished_at:
            continue
        source = f"recipe:{job.recipe_id}" if job.recipe_id else f"build:{job.job_id}"
        first.setdefault(source, job)
    out = []
    for source, job in first.items():
        if job.finished_at[:10] < since or source in kept["posted"] or source in kept["skipped"]:
            continue
        recipe = recipes.get(job.recipe_id) if job.recipe_id else None
        out.append({"source": source, "name": recipe.name if recipe is not None else job.name,
                    "finished": job.finished_at[:10], "text": _text(context, job, recipe)})
    return sorted(out, key=lambda p: p["finished"], reverse=True)


def mark(context, source: str, how: str, today: Optional[date] = None) -> str:
    """Notes a post as posted or skipped (`how`), his press. ValueError for one not in the queue."""
    found = next((p for p in queue(context, today) if p["source"] == source), None)
    if found is None:
        raise ValueError("That post isn't waiting in the queue.")
    kept = _kept(context)
    kept["posted" if how == "posted" else "skipped"][source] = (today or date.today()).isoformat()
    _keep(context, kept)
    return f"Marked the post about {found['name']} as posted." if how == "posted" else \
        f"Skipped the post about {found['name']}."


def say(context) -> str:
    """For "any posts ready?": each post waiting, in full, or that none is."""
    posts = queue(context)
    if not posts:
        return "No posts waiting: when you finish a build, one shows here for you to share."
    head = f"{len(posts)} post{'s' if len(posts) != 1 else ''} ready to share (copy them from the Business page's " \
           "Portfolio):"
    return head + " " + " ".join(f"About {p['name']}: \"{p['text']}\"" for p in posts[:3])


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _describe(how: str):
    """The approval sentence for post.done or post.skip."""
    def describe(context, params) -> str:
        source = str(params.get("source") or "")
        found = next((p for p in queue(context) if p["source"] == source), None)
        if found is None:
            raise ValueError("That post isn't waiting in the queue.")
        return f"Mark the post about {found['name']} as posted" if how == "posted" else \
            f"Skip the post about {found['name']}"
    return describe


def _register() -> None:
    """Puts post.done and post.skip on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["post.done"] = ActionType("post.done", "Mark Posted", {"source": "the post's source"},
                                           _wrap(_describe("posted")),
                                           _wrap(lambda c, p: mark(c, str(p.get("source") or ""), "posted")))
    ACTION_TYPES["post.skip"] = ActionType("post.skip", "Skip", {"source": "the post's source"},
                                           _wrap(_describe("skipped")),
                                           _wrap(lambda c, p: mark(c, str(p.get("source") or ""), "skipped")))


_register()
