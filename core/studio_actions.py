"""
core.studio_actions
=====================

The photo studio's and the publish queue's actions (docs/future/MAKER_BUSINESS_OS_PLAN.md), on the action contract in
core/actions.py: proposed in plain words made here in code, approved, run.

- `photo.studio`: a product photo made into honest stock photos (core/photo_studio.process): square, 4:5, a cutout
  when background removal is installed, a before/after preview and the edit log.
- `publish.draft`: a draft post from his photos and clips and a product's record (core/publish_queue.draft), in the
  queue for his yes; nothing is sent.
- `publish.approve`: his yes to a post: his Facebook Page and Instagram get it at its time (core/meta_api.py, through
  the queue's `due`); TikTok, Marketplace, Etsy and Reddit get a package for him to post himself. Always his yes each
  time.
- `publish.change_text`: his own words for one platform of a post.
- `publish.time`: a post's time moved.
- `publish.skip`: a post he doesn't want.
- `publish.posted`: he put a package up himself (TikTok, Marketplace, Etsy, Reddit).
- `meta.disconnect`: MIA signed out of Facebook and Instagram, his Meta app's keys forgotten.

Connecting Meta (the keys and the sign-in) is never an action: keys go in on the Business page, and the sign-in is
Facebook's own page (core/meta_api.py). `register()` puts the kinds on ACTION_TYPES; it runs when this module is
imported (core/actions.py's import list is where it's wired).
"""

from __future__ import annotations

from pathlib import Path

KINDS = ("photo.studio", "publish.draft", "publish.approve", "publish.change_text", "publish.time", "publish.skip",
         "publish.posted", "meta.disconnect")


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        """`do` with the params, its ValueError said as an ActionError."""
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _paths(raw) -> list[str]:
    """Pure logic. The files named in a param: a list, or text with one a line (or separated by "|")."""
    if isinstance(raw, (list, tuple)):
        items = raw
    else:
        items = str(raw or "").replace("|", "\n").splitlines()
    return [str(p).strip().strip('"') for p in items if str(p).strip()]


def _files(raw) -> list[str]:
    """The files named, each one that's there; ValueError when none is."""
    found = [p for p in _paths(raw) if Path(p).is_file()]
    if not found:
        raise ValueError("I can't find those files: send the photos or clips again.")
    return found


def _platforms(raw) -> list[str]:
    """The platforms asked for (when none is named, all of them but those only made when asked: Reddit), each one
    MIA knows."""
    from core.content_studio import ON_ASK, PLATFORMS

    asked = [p.strip().lower() for p in (raw if isinstance(raw, (list, tuple)) else str(raw or "").split(","))
             if str(p).strip()]
    return [p for p in asked if p in PLATFORMS] or [p for p in PLATFORMS if p not in ON_ASK]


def _studio_folder(context) -> Path:
    """Where the studio keeps what it makes: beside the household's queue."""
    from core.publish_queue import queue_for

    return queue_for(context).data_dir


# ------------------------------------------------------------------ photo.studio


def _describe_photo(context, params) -> str:
    """The approval sentence for photo.studio."""
    path = Path(_files(params.get("path"))[0])
    background = str(params.get("background") or "white")
    return (f"Make stock photos from {path.name} (square, 4:5 and a before/after preview; background "
            f"{'kept' if background == 'keep' else background}), with only the bounded, logged fixes: light "
            "balance, exposure, mild sharpening")


def _do_photo(context, params) -> str:
    """Runs photo.studio."""
    from core import photo_studio

    path = _files(params.get("path"))[0]
    options = {"background": params.get("background") or "white"}
    if params.get("watermark"):
        options["watermark"] = str(params["watermark"])
    done = photo_studio.process(path, _studio_folder(context), options)
    return f"{done['said']} Preview: {done['files']['preview']}"


# ------------------------------------------------------------------ publish.draft


def _record(context, params) -> dict:
    """The post's record: his product's (when named) with what he added; ValueError without a name."""
    from core.publish_queue import record_for

    extra = {k: params.get(k) for k in ("name", "wood", "material", "size", "finish", "story", "category", "price",
                                         "link")}
    record = record_for(context, str(params.get("product_id") or ""), extra)
    if not str(record.get("name") or "").strip():
        raise ValueError("Which product is it? A post needs its name from your records.")
    return record


def _describe_draft(context, params) -> str:
    """The approval sentence for publish.draft."""
    files = _files(params.get("paths"))
    record = _record(context, params)
    platforms = _platforms(params.get("platforms"))
    return (f"Draft a post about {record['name']} from {len(files)} file{'s' if len(files) != 1 else ''} for "
            f"{', '.join(platforms)}, kept in the queue for your yes (nothing is sent)")


def _do_draft(context, params) -> str:
    """Runs publish.draft."""
    from core.publish_queue import draft

    post, made = draft(context, _files(params.get("paths")), _record(context, params),
                       _platforms(params.get("platforms")), when=str(params.get("when") or ""),
                       product_id=str(params.get("product_id") or ""))
    extra = (" " + " ".join(made["missing"])) if made.get("missing") else ""
    return (f"Drafted the post about {post.product_name} for {', '.join(post.platforms)}, suggested for "
            f"{post.suggested_time.replace('T', ' ')}. It waits for your yes.{extra}")


# ------------------------------------------------------------------ the queue's own changes


def _post(context, params):
    """The post the params name; ValueError when it isn't in the queue."""
    from core.publish_queue import queue_for

    return queue_for(context).need(str(params.get("post_id") or ""))


def _describe_approve(context, params) -> str:
    """The approval sentence for publish.approve: where MIA publishes it and when, and what's handed to him."""
    from core.publish_queue import AUTO, PLATFORM_NAMES, _when

    post = _post(context, params)
    if post.status in ("published", "skipped"):
        raise ValueError("That post has gone out already." if post.status == "published" else "That post was skipped.")
    when = (_when(str(params.get("when") or "")) or post.suggested_time).replace("T", " ")
    auto = [PLATFORM_NAMES[p] for p in post.platforms if p in AUTO]
    manual = [PLATFORM_NAMES[p] for p in post.platforms if p not in AUTO]
    parts = []
    if auto:
        parts.append(f"publish the post about {post.product_name or 'your work'} to {' and '.join(auto)} at {when}")
    if manual:
        parts.append(f"make it ready for you to post on {', '.join(manual)}")
    sentence = "; ".join(parts)
    return sentence[0].upper() + sentence[1:]


def _do_approve(context, params) -> str:
    """Runs publish.approve."""
    from core.publish_queue import queue_for

    post, packages = queue_for(context).approve(str(params.get("post_id") or ""), when=str(params.get("when") or ""))
    said = f"Approved. It goes out at {post.suggested_time.replace('T', ' ')}." if any(
        p in ("facebook", "instagram") for p in post.platforms) else "Approved."
    if packages:
        said += " Ready for you to post: " + "; ".join(packages) + " (the files and the words in post.txt)."
    return said


def _describe_text(context, params) -> str:
    """The approval sentence for publish.change_text."""
    from core.publish_queue import PLATFORM_NAMES

    post = _post(context, params)
    platform = str(params.get("platform") or "")
    if platform not in post.texts:
        raise ValueError(f"That post isn't for {PLATFORM_NAMES.get(platform, platform or 'that platform')}.")
    text = str(params.get("text") or "").strip()
    if not text:
        raise ValueError("A post needs some words.")
    return f"Change the {PLATFORM_NAMES[platform]} words of the post about {post.product_name or 'your work'} to: {text}"


def _describe_time(context, params) -> str:
    """The approval sentence for publish.time."""
    from core.publish_queue import _when

    post = _post(context, params)
    at = _when(str(params.get("when") or ""))
    if not at:
        raise ValueError("I couldn't read that time.")
    return f"Move the post about {post.product_name or 'your work'} to {at.replace('T', ' ')}"


def _describe_skip(context, params) -> str:
    """The approval sentence for publish.skip."""
    post = _post(context, params)
    if post.status == "published":
        raise ValueError("That post has gone out already.")
    return f"Skip the post about {post.product_name or 'your work'}"


def _describe_posted(context, params) -> str:
    """The approval sentence for publish.posted."""
    from core.publish_queue import PLATFORM_NAMES

    post = _post(context, params)
    platform = str(params.get("platform") or "")
    if platform not in post.platforms:
        raise ValueError(f"That post isn't for {PLATFORM_NAMES.get(platform, platform or 'that platform')}.")
    return f"Mark the post about {post.product_name or 'your work'} as posted on {PLATFORM_NAMES[platform]}"


def _do_text(context, params) -> str:
    """Runs publish.change_text."""
    from core.publish_queue import PLATFORM_NAMES, queue_for

    platform = str(params.get("platform") or "")
    queue_for(context).change_text(str(params.get("post_id") or ""), platform, str(params.get("text") or ""))
    return f"Changed the {PLATFORM_NAMES.get(platform, platform)} words."


def _do_time(context, params) -> str:
    """Runs publish.time."""
    from core.publish_queue import queue_for

    post = queue_for(context).change_time(str(params.get("post_id") or ""), str(params.get("when") or ""))
    return f"Moved it to {post.suggested_time.replace('T', ' ')}."


def _do_skip(context, params) -> str:
    """Runs publish.skip."""
    from core.publish_queue import queue_for

    post = queue_for(context).skip(str(params.get("post_id") or ""))
    return f"Skipped the post about {post.product_name or 'your work'}."


def _do_posted(context, params) -> str:
    """Runs publish.posted."""
    from core.publish_queue import PLATFORM_NAMES, queue_for

    platform = str(params.get("platform") or "")
    queue_for(context).mark_posted(str(params.get("post_id") or ""), platform, str(params.get("url") or ""))
    return f"Marked it posted on {PLATFORM_NAMES.get(platform, platform)}."


def _describe_disconnect(context, params) -> str:
    """The approval sentence for meta.disconnect."""
    return "Sign MIA out of Facebook and Instagram and forget your Meta app's keys (approved posts won't go out)"


def _do_disconnect(context, params) -> str:
    """Runs meta.disconnect."""
    from core import meta_api

    return meta_api.forget(context)


def register() -> None:
    """Puts the studio's and the queue's kinds on the action contract (a draft's platforms include Reddit, which is
    only ever packaged for him)."""
    from core.actions import ACTION_TYPES, ActionType

    post = {"post_id": "the post in the queue"}
    table = (
        ("photo.studio", "Make Stock Photos", {"path": "the photo's file", "background": "white, transparent or keep",
                                               "watermark": "his logo's file (optional)"}, _describe_photo, _do_photo),
        ("publish.draft", "Draft Post", {"paths": "the photos and clips, one a line", "product_id": "his product",
                                         "name": "the product's name", "wood": "its wood", "size": "its size",
                                         "story": "its story", "category": "its category",
                                         "platforms": "facebook, instagram, tiktok, etsy, marketplace, reddit",
                                         "when": "the suggested time"}, _describe_draft, _do_draft),
        ("publish.approve", "Approve Post", {**post, "when": "when to publish (optional)"}, _describe_approve,
         _do_approve),
        ("publish.change_text", "Change Words", {**post, "platform": "which platform's words", "text": "his words"},
         _describe_text, _do_text),
        ("publish.time", "Change Time", {**post, "when": "the new time"}, _describe_time, _do_time),
        ("publish.skip", "Skip Post", post, _describe_skip, _do_skip),
        ("publish.posted", "Mark Posted", {**post, "platform": "where he posted it", "url": "its link (optional)"},
         _describe_posted, _do_posted),
        ("meta.disconnect", "Disconnect Meta", {}, _describe_disconnect, _do_disconnect),
    )
    for kind, label, params, describe, execute in table:
        ACTION_TYPES[kind] = ActionType(kind, label, params, _wrap(describe), _wrap(execute))


register()
