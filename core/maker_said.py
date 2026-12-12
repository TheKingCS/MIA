"""
core.maker_said
=================

The maker business's everyday sentences answered by their own tools, in code (a day test on sample data, Zac
2026-12-12: "fix the business tool problems yourself", docs/HANDOFFS/H-0105). Of 42 sentences from a maker's day only
six reached her code; with about forty business tools beside the rest, the model had to pick the right one each time.

`said(context, words)` matches his words against `ROUTES` (each anchored to the whole sentence, so a word in passing
never sets one off), then the records he keeps by saying them (core/maker_spoken: a cure, drying wood, consignment,
a class, a debrief, a tree, an experiment, his brand), and runs the first whose tool is registered, with the arguments that tool takes: his words as
its question or words, nothing, or the parts read out of them (a piece and its buyer for a hold, the piece for a
post; a Reddit or TikTok post is the same draft, handed to him as a package, never posted by MIA). It returns the tool's reply, or None for the model. A tool that changes something still puts up its card for
his yes (holds, syncing, posts, sales); only the tools' own records-only steps (a listing he took down, hours logged,
a request noted) run at once, undoable, as they do from the screen. Pure routing: nothing here decides an answer.
"""

from __future__ import annotations

import re
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

_START = r"^\s*(?:hey mia,? |mia,? |ok(?:ay)?,? |so,? )?"
_END = r"\s*[?.!]*\s*$"
_DAY = r"(?:yesterday|today|this morning|last night|on (?:mon|tues|wednes|thurs|fri|satur|sun)day|at the market)"
_HOLIDAY = (r"(?:the )?(?:holidays?|christmas|halloween|thanksgiving|valentine'?s(?: day)?|mother'?s day|father'?s day|"
            r"easter|the season|this season|spring|summer|fall|autumn|winter)")


def _question(said: str, _found) -> dict:
    """His words as the tool's question."""
    return {"question": said}


def _words(said: str, _found) -> dict:
    """His words as the tool's words."""
    return {"words": said}


def _nothing(_said: str, _found) -> dict:
    """A tool that takes nothing."""
    return {}


def _hold(_said: str, found) -> dict:
    """A hold: the piece, the buyer, and until when if said."""
    out = {"product": found.group("product").strip(), "buyer": found.group("buyer").strip()}
    if found.group("until"):
        out["until"] = found.group("until").strip()
    return out


def _product(_said: str, found) -> dict:
    """The piece his words name."""
    return {"product": found.group("product").strip()}


def _route(pattern: str) -> re.Pattern:
    """One whole sentence, any hey-MIA before it and any stop after it."""
    return re.compile(_START + r"(?:" + pattern + r")" + _END, re.I)


# (tool, his whole sentence, the tool's arguments from it); the first match whose tool is registered answers
ROUTES: tuple[tuple[str, re.Pattern, Callable], ...] = (
    ("business_morning", _route(r"(?:good morning,? )?(?:what does (?:the|my|our) business need(?: from me)?(?: today)?"
                                r"|how(?:'s| is) (?:the|my|our) business (?:doing )?(?:this morning|today)"
                                r"|(?:the |my )?business morning(?: report)?)"), _nothing),
    ("day_sales_report", _route(r"what (?:sold|did (?:i|we) sell) " + _DAY + r"|how did (?:the|my|our) market(?: day)? (?:do|go)"
                                r"(?: " + _DAY + r")?|how (?:was|did) (?:the|my|our) (?:market|craft fair|fair|show)"
                                r"(?: day)?(?: go| do)?(?: " + _DAY + r")?|(?:what was|give me) (?:the |my )?(?:market )?"
                                r"day(?:'s)? (?:sales )?report"), _question),
    ("sales_insights", _route(r"did anything sell(?: on etsy| online| this week| this month)?|(?:what|anything) sold on "
                              r"etsy|any (?:etsy|online) sales(?: this week| this month)?"), _question),
    ("list_products", _route(r"what(?:'s| is) (?:left )?in stock|what do (?:i|we) have (?:left )?in stock|what(?:'s| is) "
                             r"left to sell|what have (?:i|we) got in stock"), _nothing),
    ("listings_to_update", _route(r"which listings do (?:i|we) need to update|what listings need (?:updating|to be "
                                  r"updated)|(?:are )?(?:any|my) listings out of (?:step|sync|date)"), _nothing),
    ("hold_piece", _route(r"(?:please )?(?:put (?:a )?hold on|hold) (?:the |my |a |one )?(?P<product>[^?]+?) for "
                          r"(?P<buyer>[\w'. ]+?)(?: (?:until|till|through) (?P<until>[^?]+?))?"), _hold),
    ("release_hold", _route(r"(?:release|cancel|drop|take off) the hold on (?:the |my )?(?P<product>[^?]+?)"
                            r"|let the hold on (?:the |my )?(?P<product2>[^?]+?) go"),
     lambda s, f: {"product": (f.group("product") or f.group("product2")).strip()}),
    ("listing_done", _route(r"(?:i|we) (?:took|have taken|took down|removed|have removed) (?:the |my |our )?"
                            r"(?:facebook )?(?:marketplace|instagram|shop) listings?(?: down)?|(?:i|we) marked it sold "
                            r"on (?:facebook )?(?:marketplace|instagram)|the (?:marketplace|instagram) listing(?:'s| is) "
                            r"(?:down|gone)"), _nothing),
    ("sync_listings", _route(r"sync (?:my|all (?:my )?|the|our) listings|bring (?:my |all my |our )?listings (?:in line|"
                             r"up to date)|update all (?:my|our) listings"), _nothing),
    ("make_stock_photos", _route(r"(?:make|turn) (?:some |the )?(?:stock|product) photos(?: (?:from|of|out of) (?:the |my )?"
                                 r"(?:pictures|photos)(?: (?:i|we) just (?:shared|sent|took))?)?|(?:make|turn) (?:the |my )?"
                                 r"(?:pictures|photos) (?:i|we) just (?:shared|sent) into (?:stock|product) photos"), _nothing),
    ("draft_post", _route(r"(?:draft|write|make) (?:a |me a )?(?:social media |facebook |instagram |pinterest |reddit |"
                          r"tiktok )?post "
                          r"(?:about|for|of|on) (?:the |my |our )?(?:new )?(?P<product>[^?]+?)"), _product),
    ("posts_to_approve", _route(r"what posts are waiting(?: for (?:my|your) (?:approval|yes|ok))?|(?:any |which )?posts "
                                r"(?:are )?(?:waiting|to approve)(?: for (?:my )?approval)?|what(?:'s| is) waiting for my "
                                r"approval"), _nothing),
    ("post_results", _route(r"how did my (?:last |latest |new )?posts? do|how are my posts doing|how(?:'s| is) my (?:last "
                            r"|latest |new )?post doing"), _question),
    ("content_folders", _route(r"what(?:'s| is) in my content library|what content do (?:i|we) have(?: for [^?]+)?|show me "
                               r"my content library"), _question),
    ("video_recipe", _route(r"(?:turn|make) (?:this|that|the) video into a recipe|what does it take to make (?:what's in )?"
                            r"(?:this|that) video"), _words),
    ("brand_check", _route(r"does (?:this|that|my) post (?:match|fit) (?:my|our) brand|check (?:this|that|my) post against "
                           r"(?:my|our) brand"), _question),
    ("log_request", _route(r"(?:someone|a customer|a lady|a woman|a man|a guy|two people|a few people|people) (?:asked|"
                           r"wanted|was asking|were asking)(?: me)?(?: for| about)? [^?]+?,? (?:log|note|save|write down) "
                           r"(?:that|it)(?: request| down)?|log (?:a )?request for [^?]+"), _words),
    ("customer_requests", _route(r"what have (?:customers|people) been asking (?:for|about)|what do (?:customers|people) "
                                 r"keep asking for|what(?:'s| are) (?:customers|people) asking for"), _question),
    ("event_going", _route(r"(?:i'?m|we'?re|i am|we are) (?:going|headed|heading|selling|vending|setting up) (?:to|at) "
                           r"(?:the )?[^?]*?\b(?:fair|market|festival|show|bazaar|expo|faire)\b[^?]*"), _words),
    ("find_festivals", _route(r"find (?:me )?(?:some )?(?:craft fairs|festivals|markets|vendor events|events to sell at)"
                              r"(?: near (?:me|here))?|(?:any|what) craft fairs (?:near me|coming up)"), _question),
    ("event_lessons", _route(r"what did (?:i|we) learn (?:from|at) (?:the )?(?:last|that) (?:event|market|fair|show)"
                             r"|(?:my )?lessons from (?:the )?last (?:event|market|fair|show)"), _question),
    ("channel_profit", _route(r"which channel makes (?:me |us )?the most (?:money|profit)|(?:what(?:'s| is)|show me) (?:my )?"
                              r"(?:true )?profit by channel|where do (?:i|we) make the most money"), _question),
    ("business_hours", _route(r"how many hours did (?:i|we) work on (?:the|my|our) business(?: this week| last week)?"
                              r"|am i working too much|how many business hours(?: this week)?"), _question),
    ("log_business_hours", _route(r"(?:log|add|put down) \d+(?:\.\d+)? (?:hours?|hrs?)(?: on| for| to)(?: the| my| our)? "
                                  r"business[^?]*|i worked \d+(?:\.\d+)? hours? on (?:the|my|our) business[^?]*"), _words),
    ("cure_dry_status", _route(r"what(?:'s| is) (?:curing|drying|curing or drying)(?: right now)?"), _question),
    ("consignment_status", _route(r"what(?:'s| is) (?:out )?on consignment|what do (?:the )?(?:shops|galleries) owe me"),
     _question),
    ("season_trends", _route(r"what(?:'s| is) trending(?: this season| now)?|what (?:should|could|can) (?:i|we) make (?:for|"
                             r"before) " + _HOLIDAY + r"|what are my best bets for " + _HOLIDAY), _question),
    ("experiments_status", _route(r"how are my experiments (?:going|doing)|how(?:'s| is) my (?:small[- ]batch |test )?"
                                  r"experiment (?:going|doing)"), _question),
    ("wood_story", _route(r"tell me the story of (?:the |my |that )?[^?]*\b(?:wood|log|tree)\b"), _question),
    ("classes_status", _route(r"how(?:'s| are| is) my class(?:es)? (?:signups?|sign-ups?|filling|doing)|how many (?:people )?"
                              r"(?:have )?signed up for my class(?:es)?"), _question),
)


# a question, never a record he keeps by saying it (a workshop sweep, 2026-12-12: "how do I soundproof my workshop?"
# read as "I sound..." and put up a card to set his brand's voice)
_ASKING = re.compile(_START + r"(?:how|what|why|when|where|which|who|should|can|could|would|do|does|is|are|will)\b"
                     r"|.*\?\s*$", re.I | re.S)


def _kept():
    """The records he keeps by saying them (core/maker_spoken's readers), each with its tool: the sentence is the
    tool's when its reader reads it."""
    from core import maker_spoken as spoken

    return (("start_curing", spoken.cure_params), ("start_drying", spoken.dry_params),
            ("leave_on_consignment", spoken.consign_params), ("add_class", spoken.class_params),
            ("keep_debrief", spoken.debrief_params), ("log_wood", spoken.wood_params),
            ("start_experiment", spoken.experiment_params), ("set_brand", spoken.brand_params))


def route_for(words: str) -> Optional[tuple[str, dict]]:
    """Pure logic. The first route his whole sentence matches: (tool, its arguments), or None. After `ROUTES`, a
    record he keeps by saying it ("the walnut bowl cures for 30 days": `_kept`) goes to its tool with his words;
    a question (`_ASKING`) never does."""
    said = str(words or "").strip()
    for tool, pattern, arguments in ROUTES:
        found = pattern.match(said)
        if found:
            return tool, arguments(said, found)
    if _ASKING.match(said):  # a question is never a record he keeps ("how do I soundproof my shop?", a sweep)
        return None
    for tool, reader in _kept():
        if reader(said):
            return tool, {"words": said}
    return None


def said(context, words: str) -> Optional[str]:
    """The tool's reply for one of the maker's everyday sentences (`ROUTES`), or None for the model: no match, the
    tool not registered here, or the tool failing."""
    found = route_for(words)
    actions = getattr(context, "assistant_actions", None)
    if found is None or actions is None or found[0] not in getattr(actions, "_actions", {}):
        return None
    tool, arguments = found
    try:
        return actions.execute(context, tool, arguments)
    except Exception:  # noqa: BLE001 - the model answers instead
        log.exception("Couldn't run %s", tool)
        return None
