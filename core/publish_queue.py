"""
core.publish_queue
====================

The approval queue for his posts (docs/future/MAKER_BUSINESS_OS_PLAN.md): a household store (`PublishQueue`, a
`data_dir`, its `publish_queue.json` written through atomic_write_text, so undoable) of draft posts, each the media for
each platform, the words for each platform, the product's link and a suggested time. Nothing goes out without his yes,
post by post.

**A post's life**: draft, then approved (his yes; "scheduled" when its time is still to come), then published, failed
or skipped. Each platform has its own state inside a post: pending, published (with Meta's id and link), failed (with
why), sent_to_you, posted (he said he put it up) or skipped.

**Who posts where** (in code: `AUTO`, `NEVER_AUTO`): his Facebook Page and Instagram professional account are published
by MIA after his approval, through core/meta_api.py, when their time comes (`due`). TikTok, Facebook Marketplace, Etsy
and Reddit are NEVER published by MIA (Reddit has no connection at all): approving a post with them makes a "ready for
you to post" package (`package`: the files copied into `publish_ready/<post>/<platform>/` with the words in `post.txt`,
and for Reddit a short `note.txt` about the community's rules, `REDDIT_NOTE`) and marks each sent to him; he marks one
posted when he's put it up. A post is published once every platform on it is published, posted or skipped.

**When** (`due(context, now)`, for a background job): approved posts whose time has come are sent, one platform at a
time; a failure is kept with Meta's reason and said, and he can approve it again to retry. Meta's daily limits
(core/meta_api.IG_POSTS_A_DAY, FB_REELS_A_DAY, Meta's and to be checked) are respected from this queue's own record: a
post over the limit waits for the next run. `due` makes network calls, so a background job should run it on a thread
of its own, like core/etsy_api.sync_in_background (`due_in_background`).

**Telling him** (`offer(context, now)`): one Candidate for the communication gate when drafts are waiting for his yes
or packages are waiting for him to post (AMBIENT, once a day for the same set).

`draft(context, paths, record, ...)` makes a post from his photos and clips and his product's record through
core/content_studio.py, whose words come from his records only; `record_for(context, product_id, extra)` reads that
record from his products.
"""

from __future__ import annotations

import json
import shutil
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

STORE = "publish_queue.json"
READY = "publish_ready"
AUTO = ("facebook", "instagram", "pinterest")  # published by MIA after his yes (core/meta_api.py, core/pinterest_api.py)
NEVER_AUTO = ("tiktok", "marketplace", "etsy", "reddit")  # never published by MIA: a package for him to post
STATUSES = ("draft", "approved", "scheduled", "published", "failed", "skipped")
PLATFORM_STATES = ("pending", "published", "failed", "sent_to_you", "posted", "skipped")
SUGGESTED_HOUR = 18  # a starting point for the suggested time, not a measured best time: he changes it
PLATFORM_NAMES = {"facebook": "Facebook Page", "instagram": "Instagram", "tiktok": "TikTok",
                  "marketplace": "Facebook Marketplace", "etsy": "Etsy", "pinterest": "Pinterest", "reddit": "Reddit"}
# The note in a Reddit package: what to check before he posts it himself.
REDDIT_NOTE = ("The first line of post.txt is the title; the rest is the body. Post it to a community whose rules "
               "allow it: many craft subreddits welcome showing your work but keep selling or self-promotion to "
               "certain days or threads, so check that community's rules first.")
PIN_BOARD = "Handmade work"  # the Pinterest board pins go on unless modules.pinterest.board names another


@dataclass
class Post:
    """One post: its id, when it was made, the product (id, name, link), the media and words for each platform, the
    suggested time, its status, when he approved it, each platform's state ({status, id, url, error, at, package}),
    and the edit summary of its photos (what was changed, for the listing to say)."""
    post_id: str
    created: str
    product_id: str = ""
    product_name: str = ""
    link: str = ""
    media: dict = field(default_factory=dict)
    texts: dict = field(default_factory=dict)
    suggested_time: str = ""
    status: str = "draft"
    approved_at: str = ""
    platforms: dict = field(default_factory=dict)
    edits: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Post":
        """A post from its saved dict (unknown keys ignored)."""
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**known)


def suggested(now: datetime) -> str:
    """Pure logic. A suggested time: today at `SUGGESTED_HOUR` when that's still ahead, else tomorrow's."""
    at = now.replace(hour=SUGGESTED_HOUR, minute=0, second=0, microsecond=0)
    return (at if at > now else at + timedelta(days=1)).isoformat(timespec="minutes")


def settle(post: Post) -> str:
    """Pure logic. A post's status from its platforms' states once approved: skipped when every one is; published when
    every one is published, posted or skipped; failed when one failed and none is still to go; else as it was."""
    states = [p.get("status") for p in post.platforms.values()]
    if not states or post.status in ("draft", "skipped"):
        return post.status
    if all(s == "skipped" for s in states):
        return "skipped"
    if all(s in ("published", "posted", "skipped") for s in states):
        return "published"
    if "failed" in states and "pending" not in states:
        return "failed"
    return post.status


class PublishQueue:
    """The household's approval queue, kept in `<data_dir>/publish_queue.json`."""

    def __init__(self, data_dir) -> None:
        """The queue in this folder (nothing read until asked)."""
        self.data_dir = Path(data_dir)
        self.path = self.data_dir / STORE

    def _load(self) -> list[Post]:
        """Every post, oldest first ([] for none, or a file that won't open)."""
        try:
            got = json.loads(open_text(self.path)) if self.path.exists() else []
        except (ValueError, OSError):
            log.exception("Couldn't read the publish queue")
            return []
        return [Post.from_dict(p) for p in got if isinstance(p, dict) and p.get("post_id")] \
            if isinstance(got, list) else []

    def _save(self, posts: list[Post]) -> None:
        """Every post written back (through atomic_write_text: undoable)."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps([asdict(p) for p in posts], indent=1))

    def all(self) -> list[Post]:
        """Every post, newest first."""
        return sorted(self._load(), key=lambda p: p.created, reverse=True)

    def get(self, post_id: str) -> Optional[Post]:
        """One post by id, or None."""
        return next((p for p in self._load() if p.post_id == str(post_id)), None)

    def need(self, post_id: str) -> Post:
        """One post by id; ValueError when it isn't in the queue."""
        found = self.get(post_id)
        if found is None:
            raise ValueError("That post isn't in the queue anymore.")
        return found

    def _change(self, post_id: str, change) -> Post:
        """One post read fresh, changed by `change(post)`, and written back; the post as it is now."""
        posts = self._load()
        post = next((p for p in posts if p.post_id == str(post_id)), None)
        if post is None:
            raise ValueError("That post isn't in the queue anymore.")
        change(post)
        self._save(posts)
        return post

    def add(self, media: dict, texts: dict, product_id: str = "", product_name: str = "", link: str = "",
            when: str = "", edits: str = "", now: Optional[datetime] = None) -> Post:
        """A new draft: the media and words for each platform (a platform with neither is left out). ValueError with
        nothing to post anywhere."""
        now = now or datetime.now()
        platforms = [p for p in PLATFORM_NAMES if (media.get(p) or texts.get(p))]
        if not platforms:
            raise ValueError("There's nothing to post on any platform.")
        post = Post(post_id=uuid.uuid4().hex[:10], created=now.isoformat(timespec="seconds"),
                    product_id=str(product_id or ""), product_name=str(product_name or ""), link=str(link or ""),
                    media={p: [str(f) for f in media.get(p) or []] for p in platforms},
                    texts={p: str(texts.get(p) or "") for p in platforms},
                    suggested_time=_when(when) or suggested(now), status="draft",
                    platforms={p: {"status": "pending"} for p in platforms}, edits=str(edits or ""))
        posts = self._load()
        posts.append(post)
        self._save(posts)
        return post

    def change_text(self, post_id: str, platform: str, text: str) -> Post:
        """His own words for one platform of a draft (or one waiting or failed). ValueError for a post already out, a
        platform not on it, or no words."""
        text = str(text or "").strip()
        if not text:
            raise ValueError("A post needs some words.")

        def change(post: Post) -> None:
            """The words replaced, while the post can still change."""
            if post.status in ("published", "skipped"):
                raise ValueError("That post has gone out already.")
            if platform not in post.texts:
                raise ValueError(f"That post isn't for {PLATFORM_NAMES.get(platform, platform)}.")
            if post.platforms.get(platform, {}).get("status") in ("published", "posted"):
                raise ValueError(f"It's already on {PLATFORM_NAMES.get(platform, platform)}.")
            post.texts[platform] = text
        return self._change(post_id, change)

    def change_time(self, post_id: str, when: str) -> Post:
        """A new time for a post that hasn't gone out. ValueError for a time that can't be read."""
        at = _when(when)
        if not at:
            raise ValueError("I couldn't read that time.")

        def change(post: Post) -> None:
            """The time moved, and an approved post scheduled or approved by it."""
            if post.status in ("published", "skipped"):
                raise ValueError("That post has gone out already.")
            post.suggested_time = at
            if post.status in ("approved", "scheduled"):
                post.status = "scheduled" if at > datetime.now().isoformat(timespec="minutes") else "approved"
        return self._change(post_id, change)

    def approve(self, post_id: str, now: Optional[datetime] = None, when: str = "") -> tuple[Post, list[str]]:
        """His yes to a draft (or a failed post, to try again): approved, or scheduled when its time is still to
        come; each TikTok, Marketplace, Etsy or Reddit part made into a package for him to post and marked sent to him.
        Returns (the post, the packages' folders). ValueError for a post already out or skipped."""
        now = now or datetime.now()
        at = _when(when)
        made: list[str] = []

        def change(post: Post) -> None:
            """The approval, the packages, and the failed platforms put back to pending."""
            if post.status not in ("draft", "failed", "approved", "scheduled"):
                raise ValueError("That post has gone out already." if post.status == "published" else
                                 "That post was skipped.")
            if at:
                post.suggested_time = at
            post.approved_at = now.isoformat(timespec="seconds")
            for platform, state in post.platforms.items():
                if state.get("status") == "failed":
                    state.update({"status": "pending", "error": ""})
                if platform in NEVER_AUTO and state.get("status") == "pending":
                    folder = package(self.data_dir, post, platform)
                    state.update({"status": "sent_to_you", "package": folder,
                                  "at": now.isoformat(timespec="seconds")})
                    made.append(folder)
            post.status = "scheduled" if post.suggested_time > now.isoformat(timespec="minutes") else "approved"
            post.status = settle(post)
        return self._change(post_id, change), made

    def skip(self, post_id: str) -> Post:
        """A post he doesn't want: skipped, with every platform not yet out. ValueError for one already out."""
        def change(post: Post) -> None:
            """Skipped, unless it's out."""
            if post.status == "published":
                raise ValueError("That post has gone out already.")
            post.status = "skipped"
            for state in post.platforms.values():
                if state.get("status") not in ("published", "posted"):
                    state["status"] = "skipped"
        return self._change(post_id, change)

    def mark_posted(self, post_id: str, platform: str, url: str = "", now: Optional[datetime] = None) -> Post:
        """He put a package up himself (TikTok, Marketplace, Etsy, Reddit): that platform marked posted, with its link
        if he gives one. ValueError for a platform MIA publishes, or one not sent to him."""
        now = now or datetime.now()

        def change(post: Post) -> None:
            """The platform posted; the post settled."""
            state = post.platforms.get(platform)
            if state is None:
                raise ValueError(f"That post isn't for {PLATFORM_NAMES.get(platform, platform)}.")
            if platform in AUTO:
                raise ValueError(f"MIA publishes {PLATFORM_NAMES[platform]} posts herself after your yes.")
            if state.get("status") != "sent_to_you":
                raise ValueError("Approve the post first: then it's yours to put up.")
            state.update({"status": "posted", "url": str(url or ""), "at": now.isoformat(timespec="seconds")})
            post.status = settle(post)
        return self._change(post_id, change)

    def record(self, post_id: str, platform: str, result: Optional[dict] = None, error: str = "",
               now: Optional[datetime] = None) -> Post:
        """What publishing one platform did: published with Meta's {id, url}, or failed with why; the post settled."""
        now = now or datetime.now()

        def change(post: Post) -> None:
            """The platform's state, then the post's."""
            state = post.platforms.setdefault(platform, {})
            if error:
                state.update({"status": "failed", "error": str(error)[:300], "at": now.isoformat(timespec="seconds")})
            else:
                state.update({"status": "published", "id": str((result or {}).get("id") or ""),
                              "url": str((result or {}).get("url") or ""), "error": "",
                              "at": now.isoformat(timespec="seconds")})
            post.status = settle(post)
        return self._change(post_id, change)

    def waiting(self) -> list[Post]:
        """Drafts waiting for his yes, newest first."""
        return [p for p in self.all() if p.status == "draft"]

    def handed_over(self) -> list[tuple[Post, str]]:
        """(post, platform) for each package sent to him and not yet marked posted or skipped."""
        return [(p, name) for p in self.all() for name, s in p.platforms.items()
                if s.get("status") == "sent_to_you" and p.status != "skipped"]

    def published_since(self, platform: str, since: datetime, video: Optional[bool] = None) -> int:
        """How many posts this queue published to a platform since then (Reels only, or photos only, by `video`)."""
        count = 0
        for post in self._load():
            state = post.platforms.get(platform) or {}
            if state.get("status") != "published" or str(state.get("at") or "") < since.isoformat(timespec="seconds"):
                continue
            is_video = any(str(f).lower().endswith(".mp4") for f in post.media.get(platform) or [])
            if video is None or video == is_video:
                count += 1
        return count


def _when(text: str) -> str:
    """Pure logic. A time as "YYYY-MM-DDTHH:MM" ("" for none or one that can't be read)."""
    text = str(text or "").strip()
    if not text:
        return ""
    try:
        return datetime.fromisoformat(text.replace(" ", "T")).replace(tzinfo=None).isoformat(timespec="minutes")
    except ValueError:
        return ""


def package(data_dir, post: Post, platform: str) -> str:
    """A "ready for you to post" folder for one platform of a post: its files copied in, in order (01-..., 02-...),
    and its words in `post.txt` (with the product's link); a Reddit one also gets `note.txt` (`REDDIT_NOTE`: check the
    community's rules). Returns the folder."""
    here = Path(data_dir) / READY / post.post_id / platform
    here.mkdir(parents=True, exist_ok=True)
    for i, source in enumerate(post.media.get(platform) or [], 1):
        src = Path(source)
        if src.is_file():
            shutil.copy2(src, here / f"{i:02d}-{src.name}")
    words = post.texts.get(platform, "")
    if post.link and post.link not in words:
        words += f"\n\n{post.link}"
    atomic_write_text(here / "post.txt", words.strip() + "\n")
    if platform == "reddit":
        atomic_write_text(here / "note.txt", REDDIT_NOTE + "\n")
    return str(here)


# ------------------------------------------------------------------ with a context (actions, jobs, voice)


def queue_for(context) -> PublishQueue:
    """The household's queue: the context's own when it has one, else beside its business book (as posts.json is)."""
    found = getattr(context, "publish_queue", None)
    if found is not None:
        return found
    book = getattr(context, "business", None)
    return PublishQueue(Path(getattr(book, "data_dir", None) or getattr(context, "home_dir", None) or "."))


def record_for(context, product_id: str = "", extra: Optional[dict] = None) -> dict:
    """The record a post's words come from: his product's name, description (as its story), price and Etsy link, from
    his products, with what he adds (`extra`: wood, size, finish, story, category...) over it. Only what's there."""
    record: dict = {}
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None and product_id else None
    if product is not None:
        record.update({"name": product.name, "story": product.description, "price": product.base_price or None})
        link = next((str(lst.url) for lst in getattr(product, "listings", []) or [] if getattr(lst, "url", "")), "")
        if link:
            record["link"] = link
    record.update({k: v for k, v in (extra or {}).items() if v not in (None, "")})
    return record


def draft(context, paths: list, record: dict, platforms=None, when: str = "", product_id: str = "",
          options: Optional[dict] = None, now: Optional[datetime] = None) -> tuple[Post, dict]:
    """A draft post from his photos and clips and his product's record (core/content_studio.prepare), put in the
    queue for his yes; with no platforms named, every one but Reddit (`content_studio.ON_ASK`). Returns (the post, what was made). ValueError when nothing could be made."""
    from core import content_studio

    q = queue_for(context)
    if not platforms:  # every platform but those only when asked (Reddit), and Pinterest once he's connected it
        platforms = [p for p in content_studio.PLATFORMS if p not in content_studio.ON_ASK
                     and (p != "pinterest" or _pinterest_on(context))]
    made = content_studio.prepare(paths, q.data_dir, record, platforms, options)
    edits = "; ".join(sorted({m.get("summary", "") for m in made["made"] if m.get("summary")}))
    post = q.add(made["media"], made["texts"], product_id=product_id, product_name=record.get("name", ""),
                 link=record.get("link", ""), when=when, edits=edits, now=now)
    return post, made


def _pinterest_on(context) -> bool:
    """Whether his Pinterest account is connected (core/pinterest_api.py); False when it can't be told."""
    try:
        from core import pinterest_api

        return bool(pinterest_api.connected(context))
    except Exception:  # noqa: BLE001 - no Pinterest is not connected
        return False


def _send(context, post: Post, platform: str) -> dict:
    """One platform's publish: Pinterest through core/pinterest_api (a Pin on his board), the others through
    core/meta_api. Returns {id, url}; ValueError when the platform refused it."""
    if platform == "pinterest":
        from core import pinterest_api

        config = getattr(context, "config", None)
        board = (config.get("modules.pinterest.board", PIN_BOARD) if config is not None else PIN_BOARD) or PIN_BOARD
        got = pinterest_api.publish(context, {"media_paths": post.media.get(platform) or [],
                                              "text": post.texts.get(platform, ""), "link": post.link, "board": board,
                                              "title": post.product_name})
        if not got.get("ok"):
            raise ValueError(got.get("error") or "Pinterest didn't take it.")
        return {"id": got.get("remote_id", ""), "url": got.get("url", "")}
    from core import meta_api

    return meta_api.publish(context, platform, post.media.get(platform) or [], post.texts.get(platform, ""))


def _over_limit(q: PublishQueue, post: Post, platform: str, now: datetime) -> bool:
    """Whether publishing this would pass Meta's daily limit (core/meta_api's, to be checked), from this queue's own
    record of the last 24 hours. Pinterest has no such limit here."""
    from core import meta_api

    if platform == "pinterest":
        return False
    since = now - timedelta(hours=24)
    if platform == "instagram":
        return q.published_since("instagram", since) >= meta_api.IG_POSTS_A_DAY
    is_video = any(str(f).lower().endswith(".mp4") for f in post.media.get(platform) or [])
    return is_video and q.published_since("facebook", since, video=True) >= meta_api.FB_REELS_A_DAY


def due(context, now: Optional[datetime] = None) -> list[str]:
    """Publishes the approved posts whose time has come (his Page, Instagram and Pinterest only, through `_send`),
    one platform at a time; each outcome kept on the post. Returns what to say ([] with nothing due). Only posts he
    approved are ever sent: each approval is his yes for that post."""
    from core import meta_api

    now = now or datetime.now()
    q = queue_for(context)
    said: list[str] = []
    stamp = now.isoformat(timespec="minutes")
    for post in q._load():
        if post.status not in ("approved", "scheduled") or (post.suggested_time or "") > stamp:
            continue
        for platform, state in post.platforms.items():
            if platform not in AUTO or state.get("status") != "pending":
                continue
            if _over_limit(q, post, platform, now):
                said.append(f"The post about {post.product_name or 'your work'} waits: {PLATFORM_NAMES[platform]}'s "
                            "daily limit is reached. It goes on the next run.")
                continue
            name = PLATFORM_NAMES[platform]
            try:
                result = _send(context, post, platform)
            except ValueError as problem:
                q.record(post.post_id, platform, error=str(problem), now=now)
                said.append(f"The post about {post.product_name or 'your work'} didn't go to {name}: {problem} "
                            "Approve it again to retry.")
                continue
            except Exception:  # noqa: BLE001 - one post's failure never stops the rest
                log.exception("Publishing %s to %s failed", post.post_id, platform)
                q.record(post.post_id, platform, error="something went wrong on MIA's side", now=now)
                said.append(f"The post about {post.product_name or 'your work'} didn't go to {name}.")
                continue
            q.record(post.post_id, platform, result=result, now=now)
            said.append(f"Posted {post.product_name or 'your post'} to {name}" +
                        (f": {result['url']}" if result.get("url") else "."))
    if said:
        try:
            meta_api.note(context, said[-1])
        except Exception:  # noqa: BLE001 - the page's note never stops the run
            log.exception("Couldn't keep the last publish's note")
    return said


_publishing = threading.Lock()


def due_in_background(context, now: Optional[datetime] = None) -> None:
    """For the background job: `due` on a thread of its own (Meta is slow; a Reel's processing is polled), one run at
    a time, what happened said through the communication gate."""
    if not _publishing.acquire(blocking=False):
        return

    def run() -> None:
        """One run of `due`, its words offered, the lock let go."""
        try:
            said = due(context, now)
            if said:
                _say(context, " ".join(said))
        except Exception:  # noqa: BLE001 - a run that fails tries again next time
            log.exception("The publish run failed")
        finally:
            _publishing.release()

    threading.Thread(target=run, name="publish-queue", daemon=True).start()


def _say(context, message: str) -> None:
    """What a publish run did, through the communication gate (an unprompted message)."""
    from core.communication_gate import TIMELY, Candidate

    gate = getattr(context, "communication", None)
    if gate is None:
        return
    try:
        gate.offer(Candidate(topic="publish_done", title="Your posts", message=message, urgency=TIMELY,
                             source="system"))
    except Exception:  # noqa: BLE001 - a message that can't be offered never stops the run
        log.exception("Couldn't offer the publish run's message")


def offer(context, now: datetime) -> list:
    """The daily check's message: drafts waiting for his yes, and packages waiting for him to post (AMBIENT, once a
    day for the same set). [] with nothing waiting."""
    from core.communication_gate import AMBIENT, Candidate

    try:
        q = queue_for(context)
        drafts, handed = q.waiting(), q.handed_over()
    except Exception:  # noqa: BLE001 - a queue that can't be read never breaks the check
        log.exception("The publish queue couldn't be read")
        return []
    if not drafts and not handed:
        return []
    parts = []
    if drafts:
        names = ", ".join(sorted({p.product_name or "a post" for p in drafts})[:4])
        parts.append(f"{len(drafts)} post{'s' if len(drafts) != 1 else ''} waiting for your yes ({names}).")
    if handed:
        where = ", ".join(sorted({PLATFORM_NAMES[name] for _, name in handed}))
        parts.append(f"{len(handed)} ready for you to post yourself ({where}).")
    ids = ",".join(sorted(p.post_id for p in drafts) + sorted(f"{p.post_id}:{n}" for p, n in handed))
    return [Candidate(topic="publish_drafts", title="Posts waiting", message=" ".join(parts), urgency=AMBIENT,
                      source="system", fingerprint=f"publish-{now.date().isoformat()}-{ids}")]


def say(context) -> str:
    """For "any posts waiting to approve?": the drafts and packages, in a line each."""
    q = queue_for(context)
    lines = []
    for p in q.waiting()[:5]:
        lines.append(f"Draft about {p.product_name or 'a post'} for {', '.join(PLATFORM_NAMES[n] for n in p.platforms)}"
                     f", suggested {p.suggested_time.replace('T', ' ')}.")
    for p, name in q.handed_over()[:5]:
        lines.append(f"Ready for you to post on {PLATFORM_NAMES[name]}: {p.product_name or 'a post'} "
                     f"({p.platforms[name].get('package', '')}).")
    return " ".join(lines) or "No posts waiting: send me photos or a clip of something you made and I'll draft one."
