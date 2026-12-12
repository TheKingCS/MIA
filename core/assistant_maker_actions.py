"""
core.assistant_maker_actions
==============================

The maker business's assistant tools (docs/future/MAKER_BUSINESS_OS_PLAN.md; Zac, 2026-12-09: "Lets build all of
this out"): his listings across channels (core/listing_sync.py), the end of a selling day (core/square_sales.py), a
how-to video into a recipe (core/video_recipe.py), an event he's going to (core/event_intake.py), stock photos and
post drafts from what he shared (core/photo_studio.py, core/publish_queue.py), by voice as on the Maker Desk
(DEC-0125). Shared photos and clips are found as the newest in his Inbox (`latest_inbox_media`). A day's typed
sales are read with or without a colon (`typed_sales`, a day-test finding, docs/HANDOFFS/H-0105).

How: the read tools answer from their modules' `say`. A change that only touches his records (a Marketplace listing
marked taken down) runs through `_run` like the screen's press. A change that reaches outside MIA (an Etsy listing
updated, a hold that updates them, a day's sales brought in and synced) is proposed as a card held for his yes
(`_card`, DEC-0293), never run from what was said alone. Registered beside the business tools
(core/assistant_business_view_actions.py).
"""

from __future__ import annotations

import re

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.logger import get_logger

log = get_logger(__name__)


def _card(context, kind: str, params: dict) -> str:
    """Proposes an action kind as a card held for his yes, and says what it would do (one full stop, even when the
    summary ends with its own); or why it can't."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "That isn't available on this MIA."
    try:
        card = actions.propose(context, kind, params, proposed_by="mia", hold=True)
    except ActionError as problem:
        return str(problem)
    summary = card.summary.rstrip()
    stop = "" if summary.endswith((".", "!", "?")) else "."  # a summary ending its own sentence (the sync's lines)
    return f"{summary}{stop} It's waiting for your yes: press Approve, or say \"approve it\"."


def _product_id(context, said: str):
    """The product whose name he said, as (id, None), or (None, the question to ask)."""
    from core.assistant_correction_actions import _one

    products = getattr(context, "products", None)
    if products is None:
        return None, "There are no products on this MIA."
    found = _one(products.all_products(), said, lambda p: p.name, "product")
    return (None, found) if isinstance(found, str) else (found.product_id, None)


def _listings_to_update(context, arguments: dict) -> str:
    """Tool listings_to_update: listings out of step, Marketplace reminders and holds (core/listing_sync.say)."""
    from core import listing_sync

    return listing_sync.say(context)


def _sync_listings(context, arguments: dict) -> str:
    """Tool sync_listings: every other listing of a product (or of all) brought into step with its stock, as a card."""
    params = {}
    if str(arguments.get("product") or "").strip():
        pid, ask = _product_id(context, arguments["product"])
        if ask:
            return ask
        params["product_id"] = pid
    return _card(context, "listing.sync", params)


def _listing_done(context, arguments: dict) -> str:
    """Tool listing_done: a Marketplace or shop listing he took down, closing its reminders (records only)."""
    from core.assistant_correction_actions import _run

    return _run(context, "listing.removed", {"all": "yes"})


def _hold_piece(context, arguments: dict) -> str:
    """Tool hold_piece: a piece held for a buyer until a day (reserved everywhere, not sold), as a card."""
    from core.assistant_correction_actions import day_of

    pid, ask = _product_id(context, str(arguments.get("product") or ""))
    if ask:
        return ask
    until = day_of(str(arguments.get("until") or ""))
    if until is None:
        return "Hold it until when?"
    return _card(context, "listing.hold", {"product_id": pid, "quantity": arguments.get("quantity") or 1,
                                           "buyer": str(arguments.get("buyer") or ""), "until": until})


def _release_hold(context, arguments: dict) -> str:
    """Tool release_hold: a hold let go, as a card (it can put listings back in step)."""
    pid, ask = _product_id(context, str(arguments.get("product") or ""))
    if ask:
        return ask
    return _card(context, "listing.release", {"product_id": pid})


_SOLD_LEAD = re.compile(r"^\s*(?:(?:today|yesterday),?\s+)?(?:(?:i|we)\s+)?sold(?:\s+today|\s+at the market)?\s*,?\s*",
                       re.I)


def typed_sales(said: str) -> str:
    """Pure logic. The sale lines in what he typed or said, one a line, for square.import_day: the part after a colon
    when there is one; otherwise the words themselves when they hold a sale ("2 cherry spoon 50 cash"; a day-test
    finding, docs/HANDOFFS/H-0105: the model passes the list without a colon); "" when they hold none, so the card
    reads the newest Square export. " / " and ";" separate sales like new lines."""
    from datetime import date

    from core import square_sales

    said = str(said or "")
    if ":" in said:
        listed = said.split(":", 1)[1]
    else:
        listed = _SOLD_LEAD.sub("", said)
    listed = re.sub(r"\s+/\s+|\s*;\s*", "\n", listed).strip()
    if ":" in said:
        return listed
    return listed if square_sales.read_text(listed, date.today().isoformat())["rows"] else ""


def _import_square_day(context, arguments: dict) -> str:
    """Tool import_square_day: the day's sales brought in (his typed or said list, with or without a colon:
    `typed_sales`; else the newest Square export in Downloads), as a card."""
    return _card(context, "square.import_day", {"text": typed_sales(str(arguments.get("sales") or ""))})


def _day_sales_report(context, arguments: dict) -> str:
    """Tool day_sales_report: a selling day's report (core/square_sales.say)."""
    from core import square_sales

    return square_sales.say(context, str(arguments.get("question") or ""))


def _video_recipe(context, arguments: dict) -> str:
    """Tool video_recipe: what it takes to make what's in a shared video (core/video_recipe.say)."""
    from core import video_recipe

    return video_recipe.say(context, str(arguments.get("video") or ""), str(arguments.get("words") or ""))


_LINK = re.compile(r"https?://\S+")


def _event_going(context, arguments: dict) -> str:
    """Tool event_going: an event he's going to or selling at, from a shared link (core/event_intake.say)."""
    from core import event_intake

    words = str(arguments.get("words") or "")
    link = str(arguments.get("link") or "") or next(iter(_LINK.findall(words)), "")
    return event_intake.say(context, link, words)


IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".heic")
VIDEO_SUFFIXES = (".mp4", ".mov", ".m4v", ".webm")


def latest_inbox_media(context, suffixes: tuple, limit: int = 10) -> list:
    """The newest files of these kinds waiting in his Inbox (the phone's Share lands there), newest item first: the
    files of the newest item that has any, at most `limit`; [] with none."""
    from pathlib import Path

    inbox = getattr(context, "inbox", None)
    if inbox is None:
        return []
    try:
        items = sorted(inbox.pending(), key=lambda i: str(getattr(i, "received_at", "")), reverse=True)
    except Exception:  # noqa: BLE001 - an unreadable Inbox is said as nothing waiting
        log.exception("Maker tools: couldn't read the Inbox")
        return []
    for item in items:
        found = [Path(inbox.item_folder(item.item_id)) / n for n in getattr(item, "files", []) or []
                 if Path(n).suffix.lower() in suffixes]
        found = [f for f in found if f.is_file()]
        if found:
            return found[:limit]
    return []


def _stock_photos(context, arguments: dict) -> str:
    """Tool make_stock_photos: his newest shared product photos made into honest stock photos (core/photo_studio)."""
    from core.actions import run_as_tool

    photos = latest_inbox_media(context, IMAGE_SUFFIXES)
    if not photos:
        return ("I don't see a photo waiting. Share it to MIA from your phone, or drop it in the Maker Desk's Photo "
                "studio, then ask again.")
    background = str(arguments.get("background") or "white").lower()
    return " ".join(run_as_tool(context, "photo.studio", {"path": str(p), "background": background}) for p in photos)


def _draft_post(context, arguments: dict) -> str:
    """Tool draft_post: a post drafted from his newest shared photos or clips and a product, kept for his yes."""
    from core.actions import run_as_tool

    media = latest_inbox_media(context, IMAGE_SUFFIXES + VIDEO_SUFFIXES)
    if not media:
        return ("I don't see photos or clips waiting. Share them to MIA from your phone, or drop them in the Maker "
                "Desk's Content tab, then ask again.")
    params = {"paths": "\n".join(str(p) for p in media)}
    if str(arguments.get("product") or "").strip():
        pid, ask = _product_id(context, arguments["product"])
        if ask:
            return ask
        params["product_id"] = pid
    return run_as_tool(context, "publish.draft", params)


def _posts_to_approve(context, arguments: dict) -> str:
    """Tool posts_to_approve: drafts waiting for his yes and packages ready for him to post (core/publish_queue)."""
    from core import publish_queue

    return publish_queue.say(context)


def _content_folders(context, arguments: dict) -> str:
    """Tool content_folders: his content by craft, or one craft's folder (core/content_library.say)."""
    from core import content_library

    return content_library.say(context, str(arguments.get("question") or ""))


def _add_to_library(context, arguments: dict) -> str:
    """Tool add_to_library: what he last shared to the Inbox put in a craft's folder (content.from_inbox)."""
    from core.assistant_correction_actions import _run

    inbox = getattr(context, "inbox", None)
    if inbox is None:
        return "The Inbox isn't available on this MIA."
    newest = None
    for item in sorted(inbox.pending(), key=lambda i: str(getattr(i, "received_at", "")), reverse=True):
        if any(n.lower().endswith(IMAGE_SUFFIXES + VIDEO_SUFFIXES) for n in getattr(item, "files", []) or []):
            newest = item
            break
    if newest is None:
        return "I don't see photos or clips waiting. Share them to MIA from your phone first."
    params = {"inbox_item_id": newest.item_id}
    if str(arguments.get("product") or "").strip():
        pid, ask = _product_id(context, arguments["product"])
        if ask:
            return ask
        params["product_id"] = pid
    return _run(context, "content.from_inbox", params)


def _find_festivals(context, arguments: dict) -> str:
    """Tools find_festivals and vendor_deadlines: selling events near him, or deadlines coming (core/festival_finder)."""
    from core import festival_finder

    return festival_finder.say(context, str(arguments.get("question") or ""))


def _festival_finder_on(context, arguments: dict) -> str:
    """Tool festival_finder_on: the festival finder switched on or off, as a card (it reads the web once a day)."""
    on = str(arguments.get("on") if arguments.get("on") is not None else "yes").lower() not in ("no", "off", "false")
    return _card(context, "festival.switch", {"on": "yes" if on else "no"})


def _post_results(context, arguments: dict) -> str:
    """Tool post_results: how his posts are doing, which are followed by sales, when to post (core/post_results)."""
    from core import post_results

    return post_results.say(context, str(arguments.get("question") or ""))


def _customer_messages(context, arguments: dict) -> str:
    """Tool customer_messages: what customers are saying and where (core/engagement)."""
    from core import engagement

    return engagement.say(context, str(arguments.get("question") or ""))


def _oldest_waiting(context) -> str:
    """The id of the customer message that has waited longest for an answer, or ""."""
    from core import engagement

    waiting = engagement.waiting(engagement.store_for(context).all())
    return waiting[0]["id"] if waiting else ""


def _draft_customer_reply(context, arguments: dict) -> str:
    """Tool draft_customer_reply: a draft answer to the customer waiting longest (nothing sent or posted)."""
    from core.assistant_correction_actions import _run

    wanted = str(arguments.get("item_id") or "") or _oldest_waiting(context)
    if not wanted:
        return "No customer is waiting on an answer."
    return _run(context, "engagement.draft_reply", {"item_id": wanted})


def _customer_handled(context, arguments: dict) -> str:
    """Tool mark_customer_message_handled: the longest-waiting customer message marked answered or not needed."""
    from core.assistant_correction_actions import _run

    wanted = str(arguments.get("item_id") or "") or _oldest_waiting(context)
    if not wanted:
        return "No customer is waiting on an answer."
    how = "not_needed" if "not" in str(arguments.get("how") or "").lower() else "answered"
    return _run(context, "engagement.handled", {"item_id": wanted, "how": how})


def register_maker_actions(registry: AssistantActionRegistry) -> None:
    """Registers the maker tools: listings_to_update, sync_listings, listing_done, hold_piece, release_hold,
    import_square_day, day_sales_report, video_recipe, event_going, make_stock_photos, draft_post, posts_to_approve,
    content_folders, add_to_library, find_festivals, vendor_deadlines, festival_finder_on, post_results,
    customer_messages, draft_customer_reply and mark_customer_message_handled
    (domain business). posts_to_approve covers the packages he posts himself (TikTok, Etsy, Marketplace, Reddit)."""
    s = {"type": "string"}

    def tool(name, description, properties, required, handler, phrases, prompt_arg=""):
        """One maker tool (`prompt_arg`: the parameter a direct lookup fills with the person's words)."""
        registry.register(AssistantAction(
            name=name, domain="business", description=description,
            parameters={"type": "object", "properties": properties, "required": required},
            handler=handler, trigger_phrases=phrases, prompt_arg=prompt_arg))

    tool("make_stock_photos", "His newest shared product photos made into honest stock photos for his shops "
         "(square, 4:5 and a cutout): background removed, light and colour balanced, every change small and logged, "
         "never making the piece look better than it is.",
         {"background": {**s, "description": "white, transparent or keep"}}, [], _stock_photos,
         ("stock photo", "product photo", "clean up this photo", "white background", "photo for etsy",
          "photos for my shop", "listing photos", "make it look nice for selling"))
    tool("draft_post", "A post drafted from his newest shared photos and clips (trimmed, vertical and wide, captions, "
         "his logo) and a product's record, per platform, waiting for his yes.",
         {"product": {**s, "description": "the product's name, if he names one"}}, [], _draft_post,
         ("make a post", "draft a post", "post this", "make a reel", "content from this clip", "turn this into a post",
          "edit this video for"))
    tool("posts_to_approve", "Post drafts waiting for his yes, and TikTok, Etsy, Marketplace and Reddit packages "
         "ready for him to post himself.", {}, [], _posts_to_approve,
         ("posts to approve", "posts waiting", "anything to approve", "ready to post", "drafts waiting",
          "what's ready for tiktok", "what's ready for reddit"))
    tool("content_folders", "His content library by craft: how many photos, clips and posts each craft's folder "
         "has, or one craft's, and what isn't tagged yet.", {"question": {**s, "description": "the person's words"}},
         [], _content_folders, ("what content do i have", "content for the", "my content library", "photos of the",
                                "content folders", "how many photos"), prompt_arg="question")
    tool("add_to_library", "What he just shared (photos, clips) put in a craft's folder in the content library.",
         {"product": {**s, "description": "the craft (product) it's of"}}, [], _add_to_library,
         ("add these to the", "put these in the", "tag these to", "file these under", "add this to the library",
          "these are of the", "save these for the"))
    tool("find_festivals", "Selling events near him (craft fairs, ren faires, holiday markets, art fairs, farmers "
         "markets): the best within his radius, with dates, distance, deadline, fee and the listing each came from.",
         {"question": {**s, "description": "the person's words"}}, [], _find_festivals,
         ("find festivals", "festivals near me", "ren faires near me", "renaissance faire", "craft fairs near me",
          "craft shows", "holiday markets", "art fairs", "farmers markets near me", "events to sell at",
          "where can i vend", "vendor events"), prompt_arg="question")
    tool("vendor_deadlines", "Vendor application deadlines coming up on events he marked interested or applied to.",
         {"question": {**s, "description": "the person's words"}}, [], _find_festivals,
         ("vendor deadlines", "application deadlines", "any deadlines coming up", "when do applications close"),
         prompt_arg="question")
    tool("festival_finder_on", "Switch the festival finder on (it reads event listings once a day, sending only event "
         "words and his town) or off. A card.", {"on": {**s, "description": "yes or no"}}, [], _festival_finder_on,
         ("turn on the festival finder", "start finding festivals", "turn off the festival finder"))
    tool("post_results", "How his posts are doing: each platform's numbers, which posts were followed by sales (after, "
         "never said as because), and his best times and kinds of post once there are enough.",
         {"question": {**s, "description": "the person's words"}}, [], _post_results,
         ("how are my posts doing", "which posts sell", "when should i post", "best time to post", "post results",
          "how did my post do"), prompt_arg="question")
    tool("customer_messages", "What customers are saying and where: Facebook and Instagram comments, Etsy reviews and "
         "the business email, grouped by where and what about, and what's waiting for his answer.",
         {"question": {**s, "description": "the person's words"}}, [], _customer_messages,
         ("what are customers saying", "any comments", "comments i need to answer", "what are people saying",
          "customer messages", "any reviews", "sum up today's comments"), prompt_arg="question")
    tool("draft_customer_reply", "A draft answer to a customer (an email draft, or words to paste under a comment); "
         "nothing is sent or posted.", {"item_id": s}, [], _draft_customer_reply,
         ("draft a reply", "help me answer", "write back to them", "answer that comment"))
    tool("mark_customer_message_handled", "A customer message marked answered, or not needing an answer.",
         {"item_id": s, "how": {**s, "description": "answered or not needed"}}, [], _customer_handled,
         ("i answered it", "i replied", "doesn't need an answer", "mark it answered"))
    tool("listings_to_update", "His listings across channels that are out of step with stock, the Marketplace and "
         "shop listings he still has to take down, and the pieces on hold.", {}, [], _listings_to_update,
         ("listings need updating", "listings to update", "need to take down", "still listed", "what's on hold",
          "pieces on hold", "marketplace listings", "take off marketplace", "out of step"))
    tool("sync_listings", "Bring every other listing of a product (or of all products) into step with its stock: "
         "Etsy updated, Marketplace and shop listings as reminders. A card for his yes.",
         {"product": {**s, "description": "the product's name, only when he names one"}}, [], _sync_listings,
         ("update my listings", "sync my listings", "sync my etsy", "update etsy", "sold the last"))
    tool("listing_done", "He took a listing down or marked it sold on Marketplace or his shop: its reminders close.",
         {}, [], _listing_done, ("took it down", "taken it down", "marked it sold", "removed the listing",
                                 "took the listing down", "done with marketplace"))
    tool("hold_piece", "Hold a piece for a buyer until a day: reserved on every channel, not sold. A card.",
         {"product": {**s, "description": "the product's name"}, "buyer": {**s, "description": "who it's for"},
          "until": {**s, "description": "until when, e.g. 'friday' or a date"}, "quantity": {"type": "number"}},
         ["product"], _hold_piece, ("hold the", "hold it for", "put a hold", "save it for", "reserve the"))
    tool("release_hold", "Let a hold go, so the piece is for sale everywhere again. A card.",
         {"product": {**s, "description": "the product's name"}}, ["product"], _release_hold,
         ("release the hold", "let the hold go", "cancel the hold", "they didn't want it"))
    tool("import_square_day", "Bring a selling day's sales in: the newest Square export in Downloads, or his list "
         "after a colon (\"end of day: 2 spoon 50 cash, walnut wand 40\"). A card.",
         {"sales": {**s, "description": "the person's words"}}, [], _import_square_day,
         ("import my square", "bring in today's sales", "bring in the sales", "end of day:", "square sales",
          "import today's sales", "log today's sales"), prompt_arg="sales")
    tool("day_sales_report", "A selling day's report: the total, each item, cash and card, the best seller, what's "
         "left and what to take off Marketplace.", {"question": {**s, "description": "the person's words"}}, [],
         _day_sales_report, ("how did today go", "how did the market go", "end of day report", "day's sales",
                             "what sold today", "what sold at the market", "sales report for"), prompt_arg="question")
    tool("video_recipe", "What it takes to make what's in a shared how-to video: a recipe drafted (materials, tools, "
         "timed steps), compared with his stock, offered to save.",
         {"video": {**s, "description": "a file path or link, if he gave one"},
          "words": {**s, "description": "the person's words"}}, [], _video_recipe,
         ("what does it take to make this", "how do i make this", "recipe from this video", "here's a video",
          "what do i need to make this", "make what's in this video"), prompt_arg="words")
    tool("event_going", "He's going to, or selling at, an event from a shared link: its days on the calendar and, "
         "if selling, the vendor checklist, a get-ready mission and the market day. A card.",
         {"link": {**s, "description": "the event's link"}, "words": {**s, "description": "the person's words"}}, [],
         _event_going, ("we're going to this", "going to this event", "we're selling at", "we got a booth",
                        "we're just going", "vending at", "we're going to the"), prompt_arg="words")
