"""
core.post_results
===================

How his posts did (docs/future/MAKER_BUSINESS_OS_PLAN.md): for each post that went out (core/publish_queue.py: the
ones MIA published to his Page and Instagram after his yes, a Pinterest Pin when the queue has one, and the packages
he marked posted himself), its numbers per platform as the platform gives them, kept over time, beside the sales of
its product that came after. And what his own numbers say about when and what to post.

**The numbers** (`refresh`): Facebook's and Instagram's from core/meta_api.insights, a Pin's from
core/pinterest_api.pin_analytics when that module is there (imported lazily; skipped when absent). TikTok, Facebook
Marketplace, Etsy and Reddit give MIA no post numbers (no API for it), so those are named as having none, never
guessed.
Each read is a snapshot ({at, numbers}) kept in the household's `post_results.json` (`PostResults`, a `data_dir`,
written through atomic_write_text, so undoable), beside the queue's file. A post is read at most once a day, and only
while it's younger than `FRESH_DAYS`; a read that fails is kept with Meta's or Pinterest's reason and tried the next
day. Every platform's own names are turned into the same few (`normal`): reach, likes, comments, shares, saves,
clicks, views, impressions.

**The sales after** (`sales_around`): the post's product's sales in the `AFTER_DAYS` days from the day it went out,
against the same span before, from the workshop ledger (core/sales_insights.rows, matched by the product's name).
Said as "after", never "because": a post and a sale in the same week are not cause and effect.

**What his numbers say** (each only from `MIN_POSTS` posts or more with numbers, and saying how many it's from):
- `best_time(context, platform)`: the weekday and the three-hour block whose posts reached the most people on that
  platform (each needing `MIN_GROUP` posts), for the queue to suggest times from later; None before there's enough;
- `by_kind`: photo, carousel or reel (from the post's files), and the product's category (its craft recipe's
  category, else its name), by average reach, saves and clicks;
- `products_followed_by_sales`: products whose posts (two or more with the full window past) were followed by more
  sales than the span before.

`say(context, words)` answers "how are my posts doing?", "which posts sell?", "when should I post?";
`refresh_in_background(context)` runs `refresh` on a thread of its own (the network is slow), one run at a time, for
a periodic job, like core/publish_queue.due_in_background. Reads only; nothing is posted or changed on any platform.
"""

from __future__ import annotations

import calendar
import json
import threading
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

STORE = "post_results.json"
FRESH_DAYS = 30  # a post's numbers are read until it's this old
AFTER_DAYS = 7  # the sales window after a post, against the same span before
MIN_POSTS = 5  # posts with numbers before any pattern is said
MIN_GROUP = 2  # posts in one weekday, hour block, kind or category before it's compared
HOUR_BLOCK = 3  # hours are compared in blocks this wide (18 means 18:00 to 21:00)
KEEP_SNAPSHOTS = 40  # snapshots kept per post and platform
REFRESH_EVERY = 3600  # seconds between runs of the periodic job; each post is still read once a day at most
READ = ("facebook", "instagram", "pinterest")  # platforms that give MIA a post's numbers
NO_NUMBERS = ("tiktok", "marketplace", "etsy", "reddit")  # no API for a post's numbers
NAMES = {"facebook": "Facebook Page", "instagram": "Instagram", "pinterest": "Pinterest", "tiktok": "TikTok",
         "marketplace": "Facebook Marketplace", "etsy": "Etsy", "reddit": "Reddit"}
METRICS = ("reach", "likes", "comments", "shares", "saves", "clicks", "views", "impressions")


def _stamp(text: str) -> Optional[datetime]:
    """Pure logic. A saved ISO time as a naive datetime, or None."""
    try:
        return datetime.fromisoformat(str(text or "").replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def _number(value) -> float:
    """Pure logic. A metric's value as a number: a dict of parts (Facebook's reactions by type) summed; 0 for none."""
    if isinstance(value, dict):
        return float(sum(_number(v) for v in value.values()))
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def normal(platform: str, raw: dict) -> dict:
    """Pure logic. A platform's own metric names turned into MIA's (`METRICS`); a metric it didn't give is left out,
    never guessed."""
    names = {"facebook": {"post_impressions_unique": "reach", "post_reactions_by_type_total": "likes",
                          "post_clicks": "clicks"},
             "instagram": {"reach": "reach", "likes": "likes", "comments": "comments", "shares": "shares",
                           "saved": "saves", "views": "views"},
             "pinterest": {"impressions": "impressions", "saves": "saves", "outbound_clicks": "clicks"}}.get(platform,
                                                                                                          {})
    return {names[k]: _number(v) for k, v in (raw or {}).items() if k in names}


def reach_of(numbers: dict) -> Optional[float]:
    """Pure logic. How many people a post reached: reach, else impressions, else views; None when none was given."""
    for key in ("reach", "impressions", "views"):
        if key in (numbers or {}):
            return float(numbers[key])
    return None


def kind_of(files: list) -> str:
    """Pure logic. What a post was, from its files: a reel (a video), a carousel (several photos) or a photo."""
    files = [str(f).lower() for f in files or []]
    if any(f.endswith((".mp4", ".mov", ".m4v")) for f in files):
        return "reel"
    return "carousel" if len(files) > 1 else "photo"


class PostResults:
    """The household's post numbers over time, in `<data_dir>/post_results.json`: {"snapshots": {"<post>:<platform>":
    [{at, numbers}]}, "tried": {"<post>:<platform>": {"day", "error"}}}."""

    def __init__(self, data_dir) -> None:
        """The record in this folder (nothing read until asked)."""
        self.data_dir = Path(data_dir)
        self.path = self.data_dir / STORE

    def _load(self) -> dict:
        """What's kept ({"snapshots": {}, "tried": {}} for nothing, or a file that won't open)."""
        try:
            got = json.loads(open_text(self.path)) if self.path.exists() else {}
        except (ValueError, OSError):
            log.exception("Couldn't read the post results")
            got = {}
        got = got if isinstance(got, dict) else {}
        return {"snapshots": dict(got.get("snapshots") or {}), "tried": dict(got.get("tried") or {})}

    def _save(self, kept: dict) -> None:
        """Writes the record back (through atomic_write_text: undoable)."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps(kept, indent=1))

    def all_snapshots(self) -> dict:
        """Every post's reads, by "post_id:platform" ({} for none, or a file that won't open)."""
        return dict(self._load().get("snapshots") or {})

    def snapshots(self, post_id: str, platform: str) -> list[dict]:
        """Every read of one post on one platform, oldest first."""
        return list(self._load()["snapshots"].get(f"{post_id}:{platform}") or [])

    def latest(self, post_id: str, platform: str) -> dict:
        """The newest numbers for one post on one platform ({} before any read)."""
        found = self.snapshots(post_id, platform)
        return dict(found[-1].get("numbers") or {}) if found else {}

    def tried(self, post_id: str, platform: str) -> dict:
        """When it was last tried and what went wrong ({} before any try)."""
        return dict(self._load()["tried"].get(f"{post_id}:{platform}") or {})

    def keep(self, post_id: str, platform: str, numbers: dict, now: datetime) -> None:
        """A new snapshot kept (the newest `KEEP_SNAPSHOTS`), and today marked tried."""
        kept = self._load()
        key = f"{post_id}:{platform}"
        rows = list(kept["snapshots"].get(key) or [])
        rows.append({"at": now.isoformat(timespec="seconds"), "numbers": dict(numbers)})
        kept["snapshots"][key] = rows[-KEEP_SNAPSHOTS:]
        kept["tried"][key] = {"day": now.date().isoformat(), "error": ""}
        self._save(kept)

    def failed(self, post_id: str, platform: str, error: str, now: datetime) -> None:
        """A read that failed: today marked tried, with why (tried again tomorrow)."""
        kept = self._load()
        kept["tried"][f"{post_id}:{platform}"] = {"day": now.date().isoformat(), "error": str(error)[:300]}
        self._save(kept)


def store_for(context) -> PostResults:
    """The household's record: the context's own when it has one, else beside the publish queue's file."""
    found = getattr(context, "post_results", None)
    if found is not None:
        return found
    from core.publish_queue import queue_for

    return PostResults(queue_for(context).data_dir)


@dataclass
class Out:
    """One post on one platform that went out: the post's id, the platform, its id there ("" when he posted it
    himself), its link, when it went out, the product's id and name, what kind it was, and whether MIA published it
    (else he marked it posted)."""
    post_id: str
    platform: str
    remote_id: str
    url: str
    at: datetime
    product_id: str
    product_name: str
    kind: str
    by_mia: bool


def went_out(context) -> list[Out]:
    """Every post on every platform that went out, newest first: published by MIA (with the platform's id) or marked
    posted by him."""
    from core.publish_queue import queue_for

    out = []
    for post in queue_for(context).all():
        for platform, state in (post.platforms or {}).items():
            status = state.get("status")
            if status not in ("published", "posted"):
                continue
            at = _stamp(state.get("at")) or _stamp(post.approved_at) or _stamp(post.created)
            if at is None:
                continue
            out.append(Out(post.post_id, platform, str(state.get("id") or state.get("remote_id") or ""),
                           str(state.get("url") or ""), at, post.product_id, post.product_name,
                           kind_of(post.media.get(platform) or []), status == "published"))
    return sorted(out, key=lambda o: o.at, reverse=True)


def category_of(context, product_id: str, product_name: str) -> str:
    """A post's product category: its craft recipe's category (the product's last build's recipe), else the product's
    name, else "no product"."""
    products, jobs, recipes = (getattr(context, n, None) for n in ("products", "jobs", "craft_recipes"))
    try:
        product = products.get_product(product_id) if products is not None and product_id else None
        if product is not None and product.job_id and jobs is not None and recipes is not None:
            job = jobs.get_job(product.job_id)
            recipe = recipes.get_recipe(job.recipe_id) if job is not None and job.recipe_id else None
            if recipe is not None and getattr(recipe, "category", ""):
                return str(recipe.category).strip().lower()
    except Exception:  # noqa: BLE001 - a record that can't be read falls back to the name
        log.exception("Post results: a product's category couldn't be read")
    return (product_name or "").strip().lower() or "no product"


# ------------------------------------------------------------------ reading the numbers (network)


def _pinterest():
    """core/pinterest_api when it's there, else None (it's optional)."""
    try:
        from core import pinterest_api
    except ImportError:
        return None
    return pinterest_api


def read_numbers(context, platform: str, remote_id: str, today: date) -> dict:
    """One post's numbers from its platform, in MIA's names (`normal`). ValueError when the platform gives none or
    can't be read."""
    if platform in ("facebook", "instagram"):
        from core import meta_api

        return normal(platform, meta_api.insights(context, platform, remote_id))
    if platform == "pinterest":
        pinterest = _pinterest()
        if pinterest is None or not hasattr(pinterest, "pin_analytics"):
            raise ValueError("Pinterest isn't set up on this MIA.")
        return normal(platform, pinterest.pin_analytics(context, remote_id, days=FRESH_DAYS + 1, today=today))
    raise ValueError(f"{NAMES.get(platform, platform)} gives MIA no numbers for a post.")


def due(context, now: datetime) -> list[Out]:
    """The posts to read now: published by MIA on a platform that gives numbers, with its id, younger than
    `FRESH_DAYS`, and not tried yet today."""
    store = store_for(context)
    today = now.date().isoformat()
    return [o for o in went_out(context)
            if o.platform in READ and o.remote_id and now - o.at <= timedelta(days=FRESH_DAYS)
            and store.tried(o.post_id, o.platform).get("day") != today]


def refresh(context, now: Optional[datetime] = None) -> dict:
    """Reads the numbers of every post due (`due`), each kept as a snapshot or its failure kept with why. Makes
    network calls: a periodic job runs it through `refresh_in_background`. Returns {read, failed: [reasons]}."""
    now = now or datetime.now()
    store = store_for(context)
    read, failed = 0, []
    for o in due(context, now):
        try:
            numbers = read_numbers(context, o.platform, o.remote_id, now.date())
        except ValueError as problem:
            store.failed(o.post_id, o.platform, str(problem), now)
            failed.append(f"{NAMES.get(o.platform, o.platform)}: {problem}")
            continue
        except Exception:  # noqa: BLE001 - one post's failure never stops the rest
            log.exception("Reading %s on %s failed", o.post_id, o.platform)
            store.failed(o.post_id, o.platform, "something went wrong on MIA's side", now)
            failed.append(f"{NAMES.get(o.platform, o.platform)}: something went wrong on MIA's side")
            continue
        store.keep(o.post_id, o.platform, numbers, now)
        read += 1
    return {"read": read, "failed": failed}


_reading = threading.Lock()


def refresh_in_background(context, now: Optional[datetime] = None) -> bool:
    """For the periodic job: `refresh` on a thread of its own, one run at a time (False when one is already
    running). Nothing is said unprompted: the numbers wait until he asks."""
    if not _reading.acquire(blocking=False):
        return False

    def run() -> None:
        """One run of `refresh`, the lock let go."""
        try:
            refresh(context, now)
        except Exception:  # noqa: BLE001 - a run that fails tries again next time
            log.exception("The post results run failed")
        finally:
            _reading.release()

    threading.Thread(target=run, name="post-results", daemon=True).start()
    return True


# ------------------------------------------------------------------ sales after a post


def sales_around(sales: list[dict], product_name: str, day: date, days: int = AFTER_DAYS,
                 today: Optional[date] = None) -> Optional[dict]:
    """Pure logic. A product's sales in the `days` from `day` against the same span before: {before, after (pieces),
    before_money, after_money, complete (the window after is past)}; None without a product name."""
    name = (product_name or "").strip().lower()
    if not name:
        return None
    today = today or date.today()
    before, after, before_money, after_money = 0.0, 0.0, 0.0, 0.0
    for s in sales:
        if str(s.get("item") or "").strip().lower() != name:
            continue
        when = s["date"]
        if day - timedelta(days=days) <= when < day:
            before += s["pieces"]
            before_money += s["amount"]
        elif day <= when < day + timedelta(days=days):
            after += s["pieces"]
            after_money += s["amount"]
    return {"before": before, "after": after, "before_money": round(before_money, 2),
            "after_money": round(after_money, 2), "complete": today >= day + timedelta(days=days)}


def _sales(context, posts: list[Out], today: date) -> list[dict]:
    """The ledger's sales far enough back to cover the window before the oldest post (at most two years)."""
    from core import sales_insights

    if not posts:
        return []
    oldest = min(o.at.date() for o in posts)
    days = min(730, max(AFTER_DAYS * 2, (today - oldest).days + AFTER_DAYS + 1))
    try:
        return sales_insights.rows(context, today, days=days)
    except Exception:  # noqa: BLE001 - sales that can't be read leave the numbers alone
        log.exception("Post results: the sales couldn't be read")
        return []


# ------------------------------------------------------------------ what his numbers say


def rows(context, today: Optional[date] = None) -> list[dict]:
    """Every post that went out, with what's known: {post_id, platform, product, kind, category, at, by_mia, url,
    numbers (the newest, {} for none), reads (how many snapshots), error (the last read's), sales (`sales_around`)}."""
    today = today or date.today()
    store = store_for(context)
    posts = went_out(context)
    sales = _sales(context, posts, today)
    out = []
    for o in posts:
        snaps = store.snapshots(o.post_id, o.platform)
        out.append({"post_id": o.post_id, "platform": o.platform, "product": o.product_name, "kind": o.kind,
                    "category": category_of(context, o.product_id, o.product_name), "at": o.at, "by_mia": o.by_mia,
                    "url": o.url, "numbers": dict(snaps[-1].get("numbers") or {}) if snaps else {},
                    "reads": len(snaps), "error": store.tried(o.post_id, o.platform).get("error", ""),
                    "sales": sales_around(sales, o.product_name, o.at.date(), today=today)})
    return out


def _average(values: list[float]) -> float:
    """Pure logic. The mean of some numbers (0 for none)."""
    return sum(values) / len(values) if values else 0.0


def best_time_from(found: list[dict], platform: str) -> Optional[dict]:
    """Pure logic. The weekday and hour block whose posts on this platform reached the most, from posts with numbers:
    {platform, posts (how many it's from), weekday (0 Monday) or None, weekday_posts, weekday_reach, hour (the block's
    first hour) or None, hour_posts, hour_reach}; None before `MIN_POSTS` posts with a reach."""
    with_reach = [r for r in found if r["platform"] == platform and reach_of(r["numbers"]) is not None]
    if len(with_reach) < MIN_POSTS:
        return None
    days, hours = defaultdict(list), defaultdict(list)
    for r in with_reach:
        days[r["at"].weekday()].append(reach_of(r["numbers"]))
        hours[r["at"].hour // HOUR_BLOCK * HOUR_BLOCK].append(reach_of(r["numbers"]))
    days = {d: v for d, v in days.items() if len(v) >= MIN_GROUP}
    hours = {h: v for h, v in hours.items() if len(v) >= MIN_GROUP}
    day = max(days, key=lambda d: _average(days[d])) if len(days) >= 2 else None
    hour = max(hours, key=lambda h: _average(hours[h])) if len(hours) >= 2 else None
    if day is None and hour is None:
        return None
    return {"platform": platform, "posts": len(with_reach),
            "weekday": day, "weekday_posts": len(days[day]) if day is not None else 0,
            "weekday_reach": round(_average(days[day])) if day is not None else 0,
            "hour": hour, "hour_posts": len(hours[hour]) if hour is not None else 0,
            "hour_reach": round(_average(hours[hour])) if hour is not None else 0}


def best_time(context, platform: str, today: Optional[date] = None) -> Optional[dict]:
    """For the queue to suggest a time from: the weekday and hour block his posts on this platform reached the most
    people at (`best_time_from`), or None before there are enough posts with numbers."""
    try:
        return best_time_from(rows(context, today), platform)
    except Exception:  # noqa: BLE001 - a record that can't be read means no suggestion
        log.exception("Post results: the best time couldn't be worked out")
        return None


def by_kind(found: list[dict], key: str) -> Optional[dict]:
    """Pure logic. Posts grouped by `key` ("kind" or "category"), each group with `MIN_GROUP` posts or more: {posts
    (how many it's from), groups: [{name, posts, reach, saves, clicks}] best reach first}; None before `MIN_POSTS`
    posts with numbers or with fewer than two groups to compare."""
    numbered = [r for r in found if r["numbers"]]
    if len(numbered) < MIN_POSTS:
        return None
    groups = defaultdict(list)
    for r in numbered:
        groups[r[key]].append(r["numbers"])
    out = []
    for name, sets in groups.items():
        if len(sets) < MIN_GROUP:
            continue
        reach = [reach_of(n) for n in sets if reach_of(n) is not None]
        out.append({"name": name, "posts": len(sets), "reach": round(_average(reach)) if reach else None,
                    "saves": round(_average([n["saves"] for n in sets if "saves" in n]), 1)
                    if any("saves" in n for n in sets) else None,
                    "clicks": round(_average([n["clicks"] for n in sets if "clicks" in n]), 1)
                    if any("clicks" in n for n in sets) else None})
    if len(out) < 2:
        return None
    out.sort(key=lambda g: (-(g["reach"] or 0), g["name"]))
    return {"posts": len(numbered), "groups": out}


def products_followed_by_sales(found: list[dict]) -> Optional[dict]:
    """Pure logic. Each product with `MIN_GROUP` posts or more whose week after is past: {posts (how many it's from),
    products: [{name, posts, followed (posts followed by more sales than the span before), after, before}] most
    followed first}; None before `MIN_POSTS` such posts."""
    done = [r for r in found if r["sales"] and r["sales"]["complete"]]
    if len(done) < MIN_POSTS:
        return None
    by = defaultdict(list)
    for r in done:
        by[r["product"]].append(r["sales"])
    out = [{"name": name, "posts": len(s), "followed": sum(1 for x in s if x["after"] > x["before"]),
            "after": sum(x["after"] for x in s), "before": sum(x["before"] for x in s)}
           for name, s in by.items() if len(s) >= MIN_GROUP]
    if not out:
        return None
    out.sort(key=lambda p: (-p["followed"] / p["posts"], -p["after"], p["name"]))
    return {"posts": len(done), "products": out}


# ------------------------------------------------------------------ saying it


def _hour_text(hour: int) -> str:
    """Pure logic. An hour block in words: "18:00 to 21:00"."""
    return f"{hour:02d}:00 to {(hour + HOUR_BLOCK) % 24:02d}:00"


def _numbers_text(numbers: dict) -> str:
    """Pure logic. A post's numbers in a short phrase, in a fixed order."""
    return ", ".join(f"{numbers[m]:g} {m}" for m in METRICS if m in numbers)


def _when_words(found: list[dict]) -> str:
    """When to post, per platform with numbers, from his own numbers, or what's still needed (TikTok, Marketplace,
    Etsy and Reddit give none)."""
    parts = []
    for platform in READ:
        best = best_time_from(found, platform)
        if best is None:
            have = sum(1 for r in found if r["platform"] == platform and reach_of(r["numbers"]) is not None)
            if have:
                parts.append(f"{NAMES[platform]}: {have} post{'s' if have != 1 else ''} with numbers so far; I need "
                             f"{MIN_POSTS} to say when works best.")
            continue
        bits = []
        if best["weekday"] is not None:
            bits.append(f"{calendar.day_name[best['weekday']]}s (about {best['weekday_reach']:g} reached, from "
                        f"{best['weekday_posts']} posts)")
        if best["hour"] is not None:
            bits.append(f"{_hour_text(best['hour'])} (about {best['hour_reach']:g} reached, from "
                        f"{best['hour_posts']} posts)")
        parts.append(f"{NAMES[platform]}, from {best['posts']} posts: " + " and ".join(bits) + ".")
    if not parts:
        return (f"I can't say when to post yet: that comes from your own posts' numbers, and I need {MIN_POSTS} "
                "posts with numbers on a platform first (Facebook, Instagram or Pinterest; TikTok, Marketplace, "
                "Etsy and Reddit give MIA none).")
    return "When your posts reached the most people: " + " ".join(parts)


def _sell_words(found: list[dict]) -> str:
    """Which products' posts were followed by sales, or what's still needed."""
    got = products_followed_by_sales(found)
    if got is None:
        done = sum(1 for r in found if r["sales"] and r["sales"]["complete"])
        return (f"Not enough yet to say which posts are followed by sales: {done} post{'s' if done != 1 else ''} "
                f"with a full week after, and I need {MIN_POSTS} (and two for a product). Sales count when they're "
                "logged with the product.")
    parts = [f"{p['name']}: {p['followed']} of {p['posts']} posts followed by more sales in the week after than the "
             f"week before ({p['after']:g} after, {p['before']:g} before)" for p in got["products"][:4]]
    return (f"From {got['posts']} posts with a full week after: " + "; ".join(parts) + ". That's what came after, "
            "not proof the posts caused it.")


def _kind_words(found: list[dict]) -> str:
    """Which kinds and categories of post reached the most, or ""."""
    parts = []
    for key, label in (("kind", "kind of post"), ("category", "product category")):
        got = by_kind(found, key)
        if got is None:
            continue
        best = got["groups"][0]
        extra = "".join(f", {best[m]:g} {m}" for m in ("saves", "clicks") if best[m] is not None)
        parts.append(f"By {label}, from {got['posts']} posts: {best['name']} reached the most (about "
                     f"{best['reach'] or 0:g} a post{extra}, from {best['posts']} posts)"
                     + (f", then {got['groups'][1]['name']} ({got['groups'][1]['reach'] or 0:g})." if
                        len(got["groups"]) > 1 else "."))
    return " ".join(parts)


def _recent_words(found: list[dict], today: date) -> str:
    """The newest posts, a line each: where, the numbers, the sales after."""
    recent = [r for r in found if (today - r["at"].date()).days <= FRESH_DAYS][:6]
    if not recent:
        return ""
    lines = []
    for r in recent:
        where = NAMES.get(r["platform"], r["platform"])
        head = f"{r['product'] or 'A post'} on {where} ({r['at'].date().isoformat()})"
        if r["platform"] in NO_NUMBERS:
            nums = f"{where} gives MIA no numbers"
        elif r["numbers"]:
            nums = _numbers_text(r["numbers"])
        elif r["error"]:
            nums = f"its numbers couldn't be read ({r['error']})"
        else:
            nums = "no numbers read yet"
        s = r["sales"]
        if s is None:
            sold = ""
        elif s["complete"]:
            sold = f"; {s['after']:g} sold in the week after, {s['before']:g} the week before"
        else:
            sold = f"; {s['after']:g} sold since, {s['before']:g} in the week before"
        lines.append(f"{head}: {nums}{sold}.")
    return " ".join(lines)


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how are my posts doing?", "which posts sell?", "when should I post?": from his own posts' numbers and
    sales, each pattern saying how many posts it's from; TikTok, Marketplace, Etsy and Reddit said to give no
    numbers."""
    today = today or date.today()
    try:
        found = rows(context, today)
    except Exception:  # noqa: BLE001 - a record that can't be read is said plainly
        log.exception("Post results couldn't be read")
        return "I couldn't read your posts' results just now."
    if not found:
        return ("No posts have gone out yet, so there are no results to read. When a post goes out (or you mark one "
                "posted), I keep its numbers and the sales that follow.")
    text = (words or "").lower()
    if any(w in text for w in ("when", "time", "day to", "hour")):
        return _when_words(found)
    if any(w in text for w in ("sell", "sale", "sold", "money")):
        return _sell_words(found)
    parts = [f"{len({r['post_id'] for r in found})} posts out, on "
             + ", ".join(sorted({NAMES.get(r['platform'], r['platform']) for r in found})) + "."]
    recent = _recent_words(found, today)
    if recent:
        parts.append("The last month: " + recent)
    kinds = _kind_words(found)
    if kinds:
        parts.append(kinds)
    if any(r["platform"] in NO_NUMBERS for r in found):
        parts.append("TikTok, Marketplace, Etsy and Reddit give MIA no post numbers; their sales after still count.")
    return " ".join(parts)
