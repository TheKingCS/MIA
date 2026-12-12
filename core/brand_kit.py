"""
core.brand_kit
================

His brand, kept in one place (docs/future/MAKER_BUSINESS_OS_PLAN.md sections 5 and 6, "Brand kit", "A brand check on
every post", "His own lore"): the name, logo file, colours, fonts, his voice words, his maker's mark, and the words he
never wants in a post; and his lore for the fantasy line (woods' meanings, totem animals), in his own words.

**What it does.**
- `brand.set`: any of name, logo (a file path), colours, fonts, voice (his words for how he sounds), banned (words he
  never wants), mark (his maker's mark, as it goes on a certificate). Lists are given comma-separated.
- `check(context, text, platform, media_log)`: the brand check for a post, before he approves it: the text's length
  against the platform's cap (`LIMITS`, the platforms' published caps as of late 2026), any banned word, and whether
  his logo is on the media, read from the studio's log of what it did (core/content_studio.py and
  core/photo_studio.py write "logo"/"watermark" in it); it never rewrites the post.
- `lore.add`: a lore entry (title, his words, its kind), with whether MIA may reuse it in drafts (`reuse`); one with
  the same title is replaced. `lore_for_use(context, words)` hands only the entries he cleared for reuse; anything
  else is his alone and stays out of drafts.

**How.** The household's `brand_kit.json` (core/maker_store.py, undoable): the kit in its settings, `lore` its list.
Nothing here is invented: an unset part is said as not set. `say(context, words)` answers "what's my brand kit?" and
"check this post for Instagram: ...".
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, store_for

log = get_logger(__name__)

# Caption caps per platform (characters), as the platforms publish them (late 2026; check if one is refused).
LIMITS = {"instagram": 2200, "facebook": 63206, "tiktok": 2200, "pinterest": 500, "etsy_title": 140,
          "etsy": 140, "x": 280, "threads": 500, "reddit_title": 300, "reddit": 40000}
KIT_KEYS = ("name", "logo", "colours", "fonts", "voice", "banned", "mark")
LIST_KEYS = ("colours", "fonts", "voice", "banned")


class BrandKit(MakerStore):
    """His brand kit (`brand_kit.json`): the kit in `settings` (KIT_KEYS) and `lore`, each {id, title, text, kind,
    reuse (bool), added}."""

    FILE = "brand_kit.json"
    ATTR = "brand_kit"
    LISTS = ("lore",)


def kit_book(context) -> BrandKit:
    """The household's BrandKit, kept on the context."""
    return store_for(context, BrandKit)


def kit(context) -> dict:
    """The brand kit as set ({} parts unset)."""
    return dict(kit_book(context).settings)


def _list(raw) -> list:
    """Pure logic. A comma-separated string (or a list) as a clean list."""
    items = raw if isinstance(raw, (list, tuple)) else str(raw or "").split(",")
    return [str(i).strip() for i in items if str(i).strip()]


def set_kit(context, **values) -> dict:
    """Saves the parts of the kit given (a blank one is left as it was); ValueError when nothing is given."""
    changes = {}
    for key in KIT_KEYS:
        raw = values.get(key)
        if raw in (None, ""):
            continue
        changes[key] = _list(raw) if key in LIST_KEYS else str(raw).strip()
    if not changes:
        raise ValueError("Nothing to set: give a name, logo, colours, fonts, voice words, banned words or a mark.")
    return kit_book(context).set_settings(**changes)


def logo_on(media_log) -> Optional[bool]:
    """Pure logic. Whether the studio's log says it put his logo on the media: True, False, or None with no log."""
    if not media_log:
        return None
    text = media_log if isinstance(media_log, str) else " ".join(str(x) for x in media_log)
    return bool(re.search(r"\b(logo|watermark)", text, re.I))


def check_text(text: str, platform: str, banned: list, media_log=None, want_logo: bool = False) -> list:
    """Pure logic. The brand check's problems for a post (empty when it passes): over the platform's cap, a banned
    word, no logo on the media when he has one."""
    problems = []
    cap = LIMITS.get(str(platform or "").lower().replace(" ", "_"))
    if cap and len(text or "") > cap:
        problems.append(f"{len(text)} characters, over {platform}'s {cap}")
    lowered = str(text or "").lower()
    hits = [w for w in banned if re.search(r"\b" + re.escape(w.lower()) + r"\b", lowered)]
    if hits:
        problems.append("words you don't use: " + ", ".join(hits))
    if want_logo and logo_on(media_log) is False:
        problems.append("no logo on the media")
    return problems


def check(context, text: str, platform: str = "", media_log=None) -> dict:
    """The brand check for a post: {ok, problems, notes}. Notes say what couldn't be checked (no platform cap known,
    no studio log for the logo)."""
    k = kit(context)
    want_logo = bool(k.get("logo"))
    problems = check_text(text, platform, k.get("banned") or [], media_log, want_logo)
    notes = []
    if platform and str(platform).lower().replace(" ", "_") not in LIMITS:
        notes.append(f"I don't know {platform}'s length cap")
    if want_logo and logo_on(media_log) is None:
        notes.append("no studio log to check the logo against")
    return {"ok": not problems, "problems": problems, "notes": notes}


def add_lore(context, title: str, text: str, kind: str = "", reuse=False) -> dict:
    """A lore entry in his words (one with the same title is replaced); `reuse` yes lets drafts use it."""
    title, text = str(title or "").strip(), str(text or "").strip()
    if not title or not text:
        raise ValueError("A lore entry needs its name and your words.")
    ok = reuse is True or str(reuse).strip().lower() in ("yes", "y", "true", "1", "ok")
    store = kit_book(context)
    same = next((r for r in store.items("lore") if r["title"].lower() == title.lower()), None)
    if same is not None:
        return store.update("lore", same["id"], text=text, kind=kind or same.get("kind", ""), reuse=ok)
    return store.add("lore", {"title": title, "text": text, "kind": str(kind or "").strip(), "reuse": ok,
                              "added": date.today().isoformat()})


def lore_for_use(context, words: str = "") -> list:
    """The lore he cleared for reuse, the ones whose title is in `words` when given."""
    cleared = [r for r in kit_book(context).items("lore") if r.get("reuse")]
    said = str(words or "").lower()
    return [r for r in cleared if r["title"].lower() in said] if said else cleared


def say(context, words: str = "") -> str:
    """His brand kit and lore count; or the brand check of a post when his words give one ("check this for
    instagram: ...")."""
    text = str(words or "")
    post = re.search(r"check (?:this|my|the)?\s*(?:post|caption)?\s*(?:for (\w+))?\s*:\s*(.+)", text, re.I | re.S)
    if post:
        found = check(context, post.group(2).strip(), post.group(1) or "")
        said = "Passes the brand check." if found["ok"] else "Brand check: " + "; ".join(found["problems"]) + "."
        return said + (" (" + "; ".join(found["notes"]) + ".)" if found["notes"] else "")
    k = kit(context)
    if not k:
        return ("No brand kit yet. Tell me your business name, logo file, colours, fonts and a few words for how you "
                "sound, and any words you never want in a post.")
    parts = []
    for key, label in (("name", "Name"), ("mark", "Maker's mark"), ("logo", "Logo")):
        if k.get(key):
            parts.append(f"{label}: {k[key]}")
    for key, label in (("colours", "Colours"), ("fonts", "Fonts"), ("voice", "Voice"), ("banned", "Never")):
        if k.get(key):
            parts.append(f"{label}: " + ", ".join(k[key]))
    lore = kit_book(context).items("lore")
    if lore:
        parts.append(f"{len(lore)} lore entr{'ies' if len(lore) != 1 else 'y'}, "
                     f"{sum(1 for r in lore if r.get('reuse'))} cleared for drafts")
    return ". ".join(parts) + "."
