"""
core.tool_loop
================

The tool loop (DEC-0052 step 2b; docs/REASONING_PLAN.md section 3b;
docs/TOOL_CALLING_RESEARCH.md R4). Before: a turn was one round; the
model picked lookups, MIA said each result as it was, and nothing was
combined or followed up. Now, when the model asks only to *look things
up*:

1. the lookups run and their results go back to the model, short
   (a long result is cut to its first `RESULT_CHARS` characters);
2. it may look up more, up to `MAX_STEPS` rounds, inside the time
   budget (`assistant.answer_budget_seconds`, 60 by Zac's call), never
   the same lookup twice;
3. it writes one answer from the results, and an answer that states a
   number the results don't hold is asked again once without it, then
   replaced by the results themselves (`core.question_plans.invented_numbers`).
   Her offline library's results (`LIBRARY_TOOLS`) are cut much longer and
   held to their figures strictly, small ones included; said plainly, a
   library result is its first passage and where it's from. A trim that took
   the answer's first sentence isn't kept (`kept_its_opening`), and when the
   library had nothing (`GENERAL_GUIDANCE`) no figure is held to it. A question only
   the library's look-up was offered for, answered without it, is read from
   the library first (`_read_first`). A safety lookup whose answer is worded in code (`SAID_AS_IS`: canning
   times, a meat cure, bleach for water, heat and wind chill, solar sizing, taxes, the outage clock), or one of his
   records' answers in whole sentences (spending against his usual, what to make next, who owes him, his songbook,
   what's biting, the hens, the year's harvest, a high bill, when to fish), is said as it is, never re-worded.

While a round of lookups runs and the model reads what they found, her orb says what it's for, from the tools'
domains (`DOING`, `round_doing`, through core/orb_state.doing: "Thinking · Reading your library"), so the wait is never
a blank (brainstorm 1.1); each lookup itself shows as working.

The sources a library lookup names are kept for the person (core/show_source.py), so "show me where it says that"
opens the very article.

A question about his record answered with a figure no lookup and no message holds (`unsourced_record_figure`: "pH of
6.5" for a soil test never logged) gets `NO_RECORD` instead (the C06-T03 re-run, D-027).

A change (anything that writes records) is never run inside the loop:
the reply goes back to the caller as before, through the usual path.
A change asked for in the same round as a lookup waits: that round runs
the lookups alone, and the model asks for the change again with their
answers in front of it (`lookups_first`; the C03-T03 live run, D-028).
Two checks (2026-11-10): a lookup the model names that wasn't offered
this turn isn't run; and when a lookup brought in outside text (a web
page or search framed by `untrusted()`, or the inbox's mail), a change
the model then asks for is not handed on: MIA says what she would do
and the person says it again (`held_after_outside_text`), so words on
a page can't steer her into acting. Browser steps keep their own gate. The
loop runs only against this computer's Ollama (the phone's small model
keeps one round). Pure orchestration: `run()` calls the model and the
lookups it's given; the desktop runs it on its ChatWorker thread, the
web and voice inside `run_assistant_turn`.
A last line that promises a lookup still to come (`promises_lookup`: "Next, I'll fetch the plan file") is asked for
again like a tool's name, and a plan asked for that the first round wrote beside its lookups stays the answer
(`PLAN_KEPT`, D-031).
When every lookup found nothing of his (`found_nothing`: "There's no plan open"), the answer's figures aren't held to
records that aren't there, so a plan's general figures stand; an answer that names one of her tools ("I'll run
side_business_start again", `names_a_tool`) is asked for once more with no tools (`SAY_IT_NOW`; D-031).
A SAID_AS_IS answer drops a failed lookup to the usual path, a repeat, and a sibling's refusal (NOT_AN_ANSWER), and
keeps the model's words for a two-part question's other part (`two_part`).
A tool whose one detail is his question (its `prompt_arg`) is given his own words, never the model's (`his_words`).
"""

from __future__ import annotations

import re
import time
from typing import Optional

from core.llm_manager import ChatReply, ToolCall
from core.logger import get_logger

log = get_logger(__name__)

MAX_STEPS = 3
RESULT_CHARS = 1500
# Her offline library's reading (core/reference_reader.py): several passages and how to talk about them, which a
# 1,500-character cut would lose; and their figures are held to the text exactly, small ones too (2 drops, 4 cups).
LIBRARY_TOOLS = {"look_up_offline": 7000, "read_reference": 7000}
# Lookups whose answer is safety numbers worked out and worded in code: said as they are, never re-worded by the
# model, which squeezed "the wind chill gets down to about 18°F around 7 am..." into "18°F, 7 am, 3 pm." and could
# drop a pressure, a nitrite level or a warning (live check through run_assistant_turn, 2026-11-24).
# And his records' answers, already whole sentences: re-worded, "am I spending more than usual?" became "check the
# Money app", his songbook "I learned Yesterday", and once "$X ... $Y" (the same live check).
SAID_AS_IS = frozenset({"canning_time", "meat_cure", "bleach_for_water", "work_outside_wind_chill_heat_index",
                        "size_solar", "tax_set_aside", "power_outage",
                        "spending_vs_usual", "what_to_make_next", "who_owes_me", "songs_i_can_play", "whats_biting",
                        "why_hens_not_laying", "harvest_this_year", "why_bill_high", "best_time_to_fish",
                        "practice_today",
                        # the calculators: their figures are worked out in code (live sweep 2026-11-25: the model
                        # wrapped 62 bags in "The user is looking for...")
                        "calculate_concrete", "calculate_board_feet", "material_list", "cut_list", "feed_mix",
                        "water_to_store", "generator_runtime", "hens_for_eggs", "meat_animals",
                        "hay_needed", "when_to_butcher", "feed_cost", "heat_cost",
                        "fruit_trees", "hives_for_honey", "compost_needed", "fish_pond",
                        "plants_for_canning", "generator_size", "battery_size", "cords_a_winter", "propane_tank",
                        "winter_eggs", "pig_cost", "well_cost", "chickens_an_acre",
                        "garden_water", "load_cost", "customers_this_month", "money_leaks"})

# What her orb says while a lookup runs (brainstorm 1.1), by the tool's domain; the rest say "Looking it up".
DOING = {"library": "Reading your library", "budget": "Checking your money", "debts": "Checking your money",
         "ledger": "Checking your money", "today": "Checking your day", "calendar": "Checking your calendar",
         "missions": "Checking your missions", "maintenance": "Checking your upkeep", "kitchen": "Checking the kitchen",
         "groceries": "Checking the groceries", "flock": "Checking the flock", "health": "Checking your health log",
         "memory": "Remembering", "browser": "Looking online", "maps": "Checking the map", "music": "Checking music",
         "inventory": "Checking what's on hand", "materials": "Checking materials", "jobs": "Checking jobs",
         "learning": "Checking your learning", "journal": "Reading your journal"}


def _remember_sources(context, text: str) -> None:
    """Keeps the sources a library lookup named, for "show me where it says that" (core/show_source.py)."""
    from core import show_source
    from core.person_settings import person_id

    try:
        show_source.remember(person_id(context), show_source.sources_in(text))
    except Exception:  # noqa: BLE001 - remembering never breaks a turn
        log.exception("Couldn't keep the library's sources")


def round_doing(registry, names: list) -> str:
    """Pure logic. What a round of lookups is for, in her orb's few words: the library's when it reads the library,
    else the first lookup's (`doing_words`)."""
    if any(n in LIBRARY_TOOLS for n in names):
        return DOING["library"]
    return doing_words(registry, names[0]) if names else "Looking it up"


def doing_words(registry, name: str) -> str:
    """Pure logic. The few words her orb shows while this tool runs: by its domain (`DOING`), else "Looking it up"."""
    action = getattr(registry, "_actions", {}).get(name)
    return DOING.get(getattr(action, "domain", ""), "Looking it up")
DEFAULT_BUDGET = 60.0

FOLLOW_UP = (
    "Those are the results of the lookups. If one more lookup would answer the person's question better, call it, "
    "with what the results found in its details (the product, the person's name), never the request's own words or "
    "an empty search. "
    "If they asked you to add or change something, make that change now with what the results say; if a result "
    "says the thing wasn't found, don't make it: say what wasn't found. "
    "Otherwise answer the question now, from these results: the answer first, in a few short sentences; only numbers "
    "and names the results contain; say what's missing if something needed isn't there; one next step only if it "
    "follows from the results. Talk like a person, not a report, in plain text: no headings, bold or symbols."
)
LAST_WORD = ("That's all the looking up there's time for. Answer the person's question now from the results above, "
             "the answer first; say plainly what you couldn't check.")


def loop_ok(context) -> bool:
    """Only against this computer's Ollama (the phone keeps one round)."""
    from core.llm_manager import OllamaBackend

    llm = getattr(context, "llm", None)
    return isinstance(getattr(llm, "_backend", None), OllamaBackend) and getattr(llm, "home", None) is None


def _lookups_only(context, calls: list[ToolCall]) -> bool:
    """Whether every tool call in a reply only reads (a lookup), so the results can be answered from directly."""
    from core.assistant_actions import changes_records

    registry = getattr(context, "assistant_actions", None)
    known = getattr(registry, "_actions", {}) if registry is not None else {}
    return bool(calls) and all(c.name in known and not changes_records(c.name) for c in calls)


def lookups_first(context, reply: Optional[ChatReply]) -> Optional[ChatReply]:
    """A reply that calls lookups and changes in one round keeps only its lookups for this round: a change that needs
    a lookup's answer ("find Rosa's number, then add a call to my calendar") is then asked for again once that answer
    is there, never made with a guess at it (the C03-T03 live run, 2026-12-30, D-028: all four three-step chains ran
    in one round, and a note and an event were written without the number). Any other reply as it is."""
    if reply is None or not reply.tool_calls:
        return reply
    reads = [c for c in reply.tool_calls if _lookups_only(context, [c])]
    if not reads or len(reads) == len(reply.tool_calls):
        return reply
    return ChatReply(content=reply.content, tool_calls=reads)


# Lookups whose results carry outside text, and what that text is (WP-03): mail senders and subjects, World
# Intelligence's finds (titles as feeds and search results gave them), a receipt's lines as read from a scan, and a
# team's workspace (notes written from what they read). Their results are framed before the model sees them.
OUTSIDE_WHAT = {"list_inbox": "Mail and letters in the inbox", "world_finds": "Finds from feeds and searches",
                "get_receipt": "A receipt read from a scan", "whats_in_the_workspace": "A project's workspace notes",
                "find_on_youtube": "Song titles and channels from YouTube"}
OUTSIDE_TOOLS = frozenset(OUTSIDE_WHAT)


def _brought_outside_text(results: list[tuple[str, str]]) -> bool:
    """Whether any lookup this turn returned outside text: framed by untrusted(), or from an OUTSIDE_TOOLS lookup."""
    from core.browser_safety import carries_outside_text

    return any(name in OUTSIDE_TOOLS or carries_outside_text(text) for name, text in results)


def _told_outside_text(messages: list[dict]) -> bool:
    """Whether the model was handed outside text before the person's message this turn: a project's file in the
    system message (core/project_files.py frames it with OUTSIDE_MARK). Only system messages count, so his own
    words, and an earlier answer that quoted a page, never hold a change."""
    from core.browser_safety import carries_outside_text

    return any(m.get("role") == "system" and carries_outside_text(m.get("content")) for m in messages or [])


def held_after_outside_text(context, reply: ChatReply) -> ChatReply:
    """The reply to give instead of a change asked for right after outside text: what MIA would do, to be said again.
    Browser steps (their own gate, DEC-0117) are never held here."""
    registry = getattr(context, "assistant_actions", None)
    known = getattr(registry, "_actions", {}) if registry is not None else {}
    from core.assistant_browser_actions import DOMAIN as BROWSER

    if all(getattr(known.get(c.name), "domain", "") == BROWSER for c in reply.tool_calls):
        return reply
    names = ", ".join(c.name.replace("_", " ") for c in reply.tool_calls)
    log.info("Tool loop: held a change after outside text (%s).", names)
    return ChatReply(content=(f"I just read something from outside MIA, so I won't act on it in the same breath. "
                              f"I'd {names}. Say so and I'll do it."), tool_calls=[])


LOOK_FIRST = ("The person asked about their own records. Don't answer from memory: call the lookup that holds the "
              "answer first.")


# A question about a record of his ("what did my soil test say", "what was my last reading"): a figure in an answer
# that looked nothing up, and that no message in the chat holds, is made up (the C06-T03 re-run, 2026-12-31, D-027:
# "pH of 6.5" for a soil test that was never logged).
_HIS_RECORD = re.compile(r"\bwhat (?:did|does|do|was|is|were) (?:my|our) (?:[\w'-]+ ){0,4}?(?:say|said|show|showed|read|"
                         r"come back|measure|measured|give)\b|\bwhat (?:was|is|were) (?:my|our) (?:last |latest |most "
                         r"recent )?(?:[\w'-]+ ){0,3}(?:reading|readings|result|results|score|level|count|weight|ph)\b|"
                         r"\bwhat did i (?:log|record|write down|note down|enter)\b", re.I)
NO_RECORD = "I don't have a record of that, so I can't say what it showed. If you tell me, I'll keep it."


def unsourced_record_figure(messages: list[dict], prompt: str, said: str) -> bool:
    """Pure logic. Whether an answer to a question about his record (`_HIS_RECORD`) states a figure that neither his
    question nor any message before it holds."""
    if not _HIS_RECORD.search(prompt or ""):
        return False
    figures = set(re.findall(r"\d+(?:\.\d+)?", said or ""))
    if not figures:
        return False
    known = " ".join(str(m.get("content") or "") for m in messages or []) + " " + (prompt or "")
    return bool(figures - set(re.findall(r"\d+(?:\.\d+)?", known)))


def _look_first(context, llm, messages: list[dict], tools: list[dict], prompt: str, reply: ChatReply) -> ChatReply:
    """A question about their records answered without looking anything up
    (2026-10-30, live: "no overdue maintenance" when there was some): one
    more try, told to look first. Kept only if it does look something up."""
    from core.assistant_actions import changes_records, looks_like_question

    lookups = [t for t in tools if not changes_records(t.get("function", {}).get("name", ""))]
    if not lookups or not looks_like_question(prompt):
        return reply
    retry = llm.chat_with_tools(messages + [{"role": "system", "content": LOOK_FIRST}], lookups)
    if retry is not None and _lookups_only(context, retry.tool_calls):
        log.info("Tool loop: answered without looking; looked first on a second try.")
        return retry
    return reply


def _read_first(context, tools: list[dict], prompt: str, reply: ChatReply) -> ChatReply:
    """A how-to or factual question her offline library can answer, answered from memory (2026-11-22, live:
    qwen2.5:14b gave bleach figures of its own, or said "let me look that up" without looking): when the library's
    look-up is the only lookup offered and the message is a question (or asked the way a how-to is, without a
    question mark: ASKING) with something to look up, the look-up runs in code, so the answer is read from the
    library (facts found in code, the model only phrases them)."""
    from core.assistant_actions import changes_records, looks_like_question

    from core.assistant_library_actions import ASKING
    from core.reference_reader import terms

    names = [t.get("function", {}).get("name", "") for t in tools]
    lookups = [n for n in names if not changes_records(n)]
    library = getattr(context, "reference_library", None)
    lowered = f" {prompt.lower()} "
    asked = looks_like_question(prompt) or any(re.search(rf"(?<![a-z]){re.escape(a)}(?![a-z])", lowered) for a in ASKING)
    if ("look_up_offline" not in lookups or any(n not in LIBRARY_TOOLS for n in lookups) or not asked
            or len(terms(prompt)) < 2 or library is None or not library.list_packs()):
        return reply  # spoken how-tos count ("how do I purify water"); "tell me more?" has nothing to look up
    log.info("Tool loop: a question for the library answered without reading it; reading it first.")
    return ChatReply(content="", tool_calls=[ToolCall(name="look_up_offline", arguments={"question": prompt})])


_REQUEST_STARTS = ("can you", "could you", "would you", "will you", "can u", "please", "i want you to",
                   "i need you to", "go ahead", "let's", "lets")
ANSWER_ONLY = ("They asked a question, not for a change: answer it, using lookups if you need them. Don't add, "
               "change or delete anything; if a change would help, offer it in one short question at the end.")


def asks_not_tells(prompt: str) -> bool:
    """Pure logic. A question that isn't a request ("What lessons have I
    learned?", not "can you add milk?" or "add milk")."""
    from core.assistant_actions import looks_like_question
    from core.question_plans import CHANGE_VERBS

    said = (prompt or "").strip().lower()
    first = said.split(" ", 1)[0].strip(",.!?") if said else ""
    return looks_like_question(prompt) and not said.startswith(_REQUEST_STARTS) and first not in CHANGE_VERBS


_TROUBLE = re.compile(r"\b(?:mak(?:ing|es) (?:a |an |this |that )?(?:\w+ )?(?:noise|sound)|squeal\w*|grind\w*|rattl\w*|"
                      r"clunk\w*|knock\w*|leak\w*|smok(?:ing|es)|stall\w*|won'?t (?:start|turn on|run|crank|stop)|"
                      r"(?:feels?|sounds?|smells?|looks?) (?:off|weird|funny|soft|wrong|bad)|keeps? (?:dying|beeping))\b", re.I)
_DONE_IT = re.compile(r"\b(?:i|we) (?:just )?(?:changed|replaced|fixed|did|finished|swapped|put in|installed|"
                      r"sharpened|cleaned|serviced|rotated|flushed|topped)\b", re.I)


def tells_trouble(prompt: str, reply: ChatReply) -> bool:
    """Pure logic. He describes a problem ("my truck makes a squealing noise when I brake") and the model reached to
    mark a job done (complete_maintenance_task, mark_task_done): a question to answer, never a job done (the live
    sweep, 2026-11-26: "I don't have a maintenance task called 'it'"). Never when he asks for it ("mark the leaky
    faucet job done", "it's fixed")."""
    done_calls = [c for c in reply.tool_calls if c.name in ("complete_maintenance_task", "mark_task_done")]
    asked = re.search(r"\b(?:mark|check (?:it )?off|complete|done|fixed|sorted|finished|paid)\b", prompt or "", re.I)
    return bool(done_calls) and bool(_TROUBLE.search(prompt or "")) and not _DONE_IT.search(prompt or "") and not asked


def _wants_change(context, reply: ChatReply) -> bool:
    """Whether a reply asks for any tool call that changes a record (core/main_thread.call_changes: material_list
    without keep only works a size out)."""
    from core.main_thread import call_changes

    return any(call_changes(c.name, c.arguments) for c in reply.tool_calls)


def _answer_instead(context, llm, messages: list[dict], tools: list[dict], reply: ChatReply) -> ChatReply:
    """A change nobody asked for (2026-10-30, the benchmark: "What lessons
    have I learned?" reached for add_course, "make to order or keep
    inventory?" for add_inventory_item): one more try, lookups only, told
    to answer. Its answer (or its lookups) replaces the change; never the
    change itself."""
    from core.assistant_actions import changes_records

    lookups = [t for t in tools if not changes_records(t.get("function", {}).get("name", ""))]
    retry = llm.chat_with_tools(messages + [{"role": "system", "content": ANSWER_ONLY}], lookups)
    log.info("Tool loop: a question reached for a change (%s); answered instead.",
             ", ".join(c.name for c in reply.tool_calls))
    if retry is not None and not _wants_change(context, retry) and (retry.content.strip() or retry.tool_calls):
        return retry
    return ChatReply(content="I can answer that, but I'd need to change something to do it. What would you like me to do?",
                     tool_calls=[])


# The calculators whose one detail is his question, which the model has sent its own description for
HIS_WORDS_TOOLS = frozenset({"canning_time", "feed_mix", "bleach_for_water", "meat_cure",
                             "list_calendar_events",  # called with {} by the model, it lost "tomorrow" (7th review)
                             # their guards read his words (the Fable review, 2026-11-25: without these they never ran)
                             "add_grocery_item", "set_power_load", "list_past_conversations", "add_pantry_item",
                             # better given his whole question (the Fable review of the general fill)
                             "get_mia_docs", "ask_specialist", "generator_runtime", "hens_for_eggs", "water_to_store",
                             "get_capability",
                             # "tell me when..." is read from his own words in code (core/condition_watch.parse)
                             "watch_condition", "stop_condition_watch",
                             # "every Sunday tell me ..." is read from his own words in code (core/standing_reports)
                             "keep_standing_report", "stop_standing_report"})


def his_words(registry, call: ToolCall, prompt: str) -> dict:
    """A call's arguments, with a tool's `prompt_arg` (the one detail that is his question: canning_time, feed_mix...)
    given his own words, or on a follow-up the question it makes (core/conversation_state.turn_follow_up), never the
    model's (live check, 2026-11-25: "how long do I pressure can quart jars of green beans?" reached canning_time with
    the tool's own description as the question, and was refused). Only for HIS_WORDS_TOOLS, and only when the
    model's question is empty or the tool's own description: any other question of the model's stands (the sixth
    review: describe_app's two apps, a budget, two foods in two calls had all become the whole prompt). Never any
    other tool: tried for every prompt_arg, it made a colour of "nice" and a search of a whole sentence (the Fable
    review, 2026-11-25); a tool whose guard reads his words goes in HIS_WORDS_TOOLS (K-0499)."""
    arguments = dict(call.arguments or {})
    action = getattr(registry, "_actions", {}).get(call.name)
    field = getattr(action, "prompt_arg", "") if action is not None else ""
    if not field or not str(prompt or "").strip():
        return arguments
    if call.name not in HIS_WORDS_TOOLS:
        # never every tool: a field that's a search, a name or a choice turns his whole sentence into the wrong one
        # (the Fable review, 2026-11-25: "something nice" set the colours to Ice, a recall matched its stop-words)
        return arguments
    given = " ".join(str(arguments.get(field) or "").lower().split())
    described = " ".join(str(getattr(action, "description", "") or "").lower().split())
    if given and not (given in described or described.startswith(given[:40])):
        return arguments  # the model's own question stands ("and corn?", two foods in two calls: the sixth review)
    from core.conversation_state import turn_follow_up

    follow = turn_follow_up()
    own = follow is not None and follow[1] and follow[0] == str(prompt).strip()  # this turn's follow-up, not another's
    arguments[field] = follow[1] if own else str(prompt).strip()
    return arguments


def _short(text: str, name: str = "") -> str:
    """A tool's result cut to RESULT_CHARS (1,500; LIBRARY_TOOLS their own) at a word, marked as cut short."""
    text = str(text or "").strip()
    limit = LIBRARY_TOOLS.get(name, RESULT_CHARS)
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " …(cut short)"


def _library_said(text: str) -> str:
    """Pure logic. A library result as it can be said plainly: its first passage with where it's from, without the
    frame and the note on how to talk."""
    lines = [ln for ln in str(text or "").splitlines()
             if not ln.startswith(("[From her offline library", "[End of", "ref: ", "Answer from these"))]
    body = "\n".join(lines).strip()
    first = body.split("\n\n")[0].strip()
    return (first.replace("\n", ": ", 1) if first.startswith("From ") else first) or body


def without_figures(answer: str, wrong: set[str], keep_share: float = 0.6) -> str:
    """Pure logic. A library answer with the sentences (or list lines) that state a figure the text doesn't hold taken
    out, when most of it stays; "" when too little would (then the passage itself is said)."""
    from core.question_plans import numbers_in

    text = re.sub(r"(?m)^\s*(\d{1,2}[.)]|[-*•])\s+", "", str(answer or "").strip())  # a list's own markers
    parts = [p for p in re.split(r"(?<=[.!?])\s+|\n+", text) if p.strip()]
    kept = [p for p in parts if not (numbers_in(p) & wrong)]
    if not parts or len(kept) < keep_share * len(parts) or len(kept) < 2:
        return ""
    return " ".join(p.strip() for p in kept)


GENERAL_GUIDANCE = "The offline library has no packs yet"  # core/offline_library.NO_PACKS: no text at all to hold
# figures to; a library with packs that found nothing keeps the check (the Fable review, 2026-11-26)


def kept_its_opening(answer: str, trimmed: str) -> bool:
    """Pure logic. Whether a trimmed answer still has the answer's first sentence (the live sweep, 2026-11-26: "how
    deep should I plant potatoes?" lost "Plant them about 4 inches deep" for its figure, and was left "This allows the
    plants to grow..."); without it, the library's own text is said instead."""
    first = re.split(r"(?<=[.!?])\s+", (answer or "").strip(), maxsplit=1)[0].strip()
    return bool(first) and first in (trimmed or "")


# A lookup that found nothing of his ("There's no plan open", "You have no properties tracked"): no record is there,
# so the answer's figures can't be his records' and aren't held to them (the C01-T02 live run, D-031: a feeder pig plan's
# market weights had been refused for "There's no plan open").
_FOUND_NOTHING = re.compile(r"^\W*(?:there'?s no|there (?:is|are) no|you have no|you don'?t have|i don'?t have|"
                            r"nothing (?:is |was )?(?:recorded|logged|tracked|kept|open|found)|no \w+(?: \w+)? "
                            r"(?:yet|found|open|recorded|tracked|logged)\b)", re.I)


def found_nothing(results: list[tuple[str, str]]) -> bool:
    """Pure logic. Whether every lookup came back saying there's nothing of his for it."""
    return bool(results) and all(_FOUND_NOTHING.match(text or "") for _n, text in results)


# One of her tools named in the answer ("I'll run the side_business_start function again"): the model is narrating a
# call it didn't make, never answering (the C01-T02 live run, D-031); it's asked once more, with no tools.
# A plan written beside the first round's lookups, long enough to be the answer (core/assistant_turn.OWN_ANSWER_MIN).
PLAN_KEPT = 200
SAY_IT_NOW = ("Answer the person now, in plain words, from what you know and the results above. Never name a tool or a "
              "function, and never say you'll run, call or look something up: this is your last word.")


# A last line that promises a lookup still to come ("Next, I'll fetch the University of Tennessee plan file"): the
# answer stopped short of answering (the C01-T02 re-run, 2026-12-31, D-031).
_PROMISES_LOOKUP = re.compile(r"\b(?:next,?\s+)?i(?:'ll| will) (?:now )?(?:fetch|look (?:it |that |this )?up|search|pull up|"
                              r"retrieve|run|call|open|grab)\b|\blet me (?:fetch|look (?:it |that )?up|search|pull up|"
                              r"retrieve|grab)\b", re.I)


def promises_lookup(said: str) -> bool:
    """Pure logic. Whether the answer's last lines promise a lookup still to come instead of answering."""
    return bool(_PROMISES_LOOKUP.search((said or "")[-240:]))


def names_a_tool(registry, said: str) -> bool:
    """Pure logic but for the registry. Whether the words name one of her tools (a snake_case name she has)."""
    names = {str(n).lower() for n in (getattr(registry, "_actions", None) or {})}
    return any(w.lower() in names for w in re.findall(r"\b[a-z]+(?:_[a-z]+)+\b", said or "", re.I))


def _plain(results: list[tuple[str, str]]) -> str:
    """Every tool result's text, one after another (a library result as its first passage, said plainly)."""
    return " ".join(_library_said(text) if name in LIBRARY_TOOLS else text for name, text in results)


def run(context, llm, messages: list[dict], tools: list[dict], prompt: str, named: Optional[str] = None,
        budget: Optional[float] = None) -> Optional[ChatReply]:
    """One turn with the loop: the model's reply when it isn't only
    lookups (unchanged, for the caller's usual path); else one answer
    built from what it looked up (the library's sources kept for "show me
    where it says that", core/show_source.py), her orb saying what each round is for
    until the model's follow-up is back (`round_doing`). A lookup that brings outside text
    (OUTSIDE_WHAT) is framed as information before the model reads it
    (WP-03). Only lookups offered in `tools` run,
    a change asked for in the same round as a lookup waits for that lookup's answer (`lookups_first`, D-028),
    and a change asked for after a lookup that brought in outside text, or in a turn whose system message carries
    outside text (a project's file, `_told_outside_text`), is held and said back (held_after_outside_text). A library answer trimmed of its own figures keeps the trim only
    when its first sentence is still there (`kept_its_opening`); else the library's text is said. When the library
    had nothing and said to answer from what she knows (GENERAL_GUIDANCE), no figure is held to it. A question, or a problem he describes reached to mark a job
    done (`tells_trouble`), is answered instead of changed (`_answer_instead`). A question only her
    library's look-up was offered for is read from it first
    (`_read_first`); a library answer's figures are held to its text
    strictly (when every result is the library's), and one still
    stating its own after the retry loses just those sentences
    (`without_figures`); every library answer passes her safety floor
    (`_finish`, core/reference_reader.floor), with what the library was
    asked beside the question (a follow-up names its food there), and
    the guide's page looked up in code when the turn's reading missed it.
    Lookups that are all SAID_AS_IS (safety numbers worded in code) are the answer as they are.
    A question about his record answered with a figure, nothing looked up and nothing in the chat holding it
    (`unsourced_record_figure`), gets `NO_RECORD` (D-027).
    SAID_AS_IS answers skip failures and repeats, and keep the model's words (never figures) for a two-part
    question's other part.
    A tool's `prompt_arg` is given his words (`his_words`).
    Lookups that all found nothing of his (`found_nothing`) hold no figures to check against; an answer naming one of
    her tools, or promising a lookup still to come (`promises_lookup`), is asked for once more, without tools
    (`names_a_tool`, D-031); a plan asked for that the first round wrote beside its lookups is the answer when the
    last round's words are much shorter (`PLAN_KEPT`)."""
    from core.assistant_chat import settle_on_named_tool
    from core.question_plans import invented_numbers

    started = time.monotonic()
    if budget is None:
        config = getattr(context, "config", None)
        budget = float(config.get("assistant.answer_budget_seconds", DEFAULT_BUDGET) if config is not None
                       else DEFAULT_BUDGET)
    reply = llm.chat_with_tools(messages, tools)
    reply = settle_on_named_tool(named, messages, tools, reply, llm.chat_with_tools)
    opened = ((reply.content if reply is not None else "") or "").strip()  # a plan written beside the first lookups
    if reply is not None and not reply.tool_calls and tools and loop_ok(context):
        reply = _read_first(context, tools, prompt, reply)
    if reply is not None and not reply.tool_calls and tools and loop_ok(context):
        reply = _look_first(context, llm, messages, tools, prompt, reply)
    if reply is not None and not reply.tool_calls and unsourced_record_figure(messages, prompt, reply.content):
        log.warning("Tool loop: a record's figure stated with nothing looked up; saying there's no record.")
        return ChatReply(content=NO_RECORD, tool_calls=[])  # a value with no source is never stated (D-027)
    if reply is not None and tools and loop_ok(context) and _wants_change(context, reply) and \
            (asks_not_tells(prompt) or tells_trouble(prompt, reply)):
        reply = _answer_instead(context, llm, messages, tools, reply)
    if reply is not None and reply.tool_calls and not _lookups_only(context, reply.tool_calls) and \
            _told_outside_text(messages):
        return held_after_outside_text(context, reply)  # a project's file in the turn never steers a change
    if tools and loop_ok(context):
        reply = lookups_first(context, reply)  # a change waits for the lookups it may need (D-028)
    if reply is None or not tools or not loop_ok(context) or not _lookups_only(context, reply.tool_calls):
        return reply

    registry = context.assistant_actions
    offered = {t.get("function", {}).get("name", "") for t in tools}
    talk = list(messages)
    results: list[tuple[str, str]] = []
    asked = ""  # what the library was asked: a follow-up names its food there
    seen: set[str] = set()
    step = 0
    while reply is not None and _lookups_only(context, reply.tool_calls):
        fresh = [c for c in reply.tool_calls if f"{c.name}:{sorted((c.arguments or {}).items())}" not in seen]
        if not fresh or step >= MAX_STEPS or (step and time.monotonic() - started > budget):
            break  # the first round always runs
        talk.append({"role": "assistant", "content": reply.content or "",
                     "tool_calls": [{"function": {"name": c.name, "arguments": c.arguments or {}}} for c in fresh]})
        from core import orb_state

        # Her orb says what this round is for (1.1) from its first lookup until the model's follow-up is back: the
        # lookups take milliseconds, the wait is the model reading what they found (review 2026-11-23).
        round_words = orb_state.doing(round_doing(registry, [c.name for c in fresh]))
        round_words.__enter__()
        try:
            for call in fresh:
                seen.add(f"{call.name}:{sorted((call.arguments or {}).items())}")
                if call.name not in offered:
                    log.warning("Tool loop: the model named %s, which wasn't offered this turn; not run.", call.name)
                    results.append((call.name, f"(The {call.name} lookup isn't available for this question.)"))
                    talk.append({"role": "tool", "content": results[-1][1], "tool_name": call.name})
                    continue
                try:
                    with orb_state.active("working"):  # the lookup itself
                        text = registry.execute(context, call.name, his_words(registry, call, prompt))
                except Exception:
                    log.exception("Lookup %s failed in the tool loop", call.name)
                    text = f"(The {call.name} lookup failed.)"
                results.append((call.name, text))
                if call.name in LIBRARY_TOOLS:
                    asked += " " + " ".join(str(v) for v in (call.arguments or {}).values())
                    _remember_sources(context, text)  # "show me where it says that" (core/show_source.py)
                shown = _short(text, call.name)
                if call.name in OUTSIDE_WHAT:  # outside text, marked as information before the model reads it (WP-03)
                    from core.browser_safety import outside

                    shown = outside(shown, OUTSIDE_WHAT[call.name])
                talk.append({"role": "tool", "content": shown, "tool_name": call.name})
            step += 1
            last = step >= MAX_STEPS or time.monotonic() - started > budget
            reply = llm.chat_with_tools(talk + [{"role": "system", "content": LAST_WORD if last else FOLLOW_UP}],
                                        [] if last else tools)
            if not last:
                reply = lookups_first(context, reply)  # the next step waits for this round's answers too
        finally:
            round_words.__exit__(None, None, None)
    log.info("Tool loop: %d round(s), %s, %.1fs", step, ", ".join(n for n, _ in results), time.monotonic() - started)
    if reply is not None and reply.tool_calls and not _lookups_only(context, reply.tool_calls):
        if _brought_outside_text(results) or _told_outside_text(messages):
            return held_after_outside_text(context, reply)  # words from a page or a mail never steer a change
        if not asks_not_tells(prompt):
            return reply  # a change they asked for: the caller's usual path (approval), after looking things up
        reply = llm.chat_with_tools(talk + [{"role": "system", "content": ANSWER_ONLY}], [])  # never unasked
    if not results:
        return reply
    if (all(name in SAID_AS_IS for name, _t in results) and not (reply is not None and reply.tool_calls)
            and not any(text.startswith("(The ") for _n, text in results)):  # a failed lookup goes the usual way
        texts = list(dict.fromkeys(t for _n, t in results))  # the same answer twice is said once
        answered = [t for t in texts if not t.startswith(NOT_AN_ANSWER)]
        text = "\n\n".join(answered or texts)  # a sibling lookup's "I can't" never stands beside an answer
        extra = ((reply.content if reply is not None else "") or "").strip()
        # the model's own words for the question's other part: never figures (those are a squeezed copy of the
        # tool's, "20 minutes, 10 lb, 1,000 ft": the live check)
        if extra and two_part(prompt) and not re.search(r"\d", extra):
            from core.plain_words import strip_markdown

            text += "\n\n" + strip_markdown(extra)  # the model's answer to the question's other part
        return _finish(context, prompt, asked, results, text)
    said = (reply.content if reply is not None else "") or ""
    from core.assistant_chat import asks_for_plan

    if asks_for_plan(prompt) and len(opened) >= PLAN_KEPT and len(said.strip()) < len(opened) / 2:
        said = opened  # the plan written in the first round, never the last round's chatter about a lookup (D-031)
    if names_a_tool(registry, said) or promises_lookup(said):  # "I'll run X again", "Next, I'll fetch...": not answers
        again = llm.chat_with_tools(talk + [{"role": "assistant", "content": said},
                                            {"role": "system", "content": SAY_IT_NOW}], [])
        again_said = (again.content if again is not None else "") or ""
        if again_said.strip() and not names_a_tool(registry, again_said):
            said = again_said
    sources = "\n".join(text for _n, text in results)
    strict = all(name in LIBRARY_TOOLS for name, _t in results)  # a reference's figures, small ones too
    general = bool(results) and all(name in LIBRARY_TOOLS and GENERAL_GUIDANCE in text for name, text in results)
    general = general or found_nothing(results)  # nothing of his found: no record for its figures to be held to
    # the library had nothing and said to answer from what she knows (no packs yet): there's no text to hold its
    # figures to, so none are "invented" (the live sweep, 2026-11-26: every potato depth was refused)
    wrong = invented_numbers(said, sources, prompt, strict) if said.strip() and not general else set()
    if wrong:
        # Often general knowledge ("every 5,000 miles"), not a misread record: one more try without those
        # numbers before falling back to the bare results (2026-10-30, live).
        where = "the library's text" if strict else "their records"
        retry = llm.chat_with_tools(talk + [{"role": "assistant", "content": said}, {"role": "system", "content": (
            f"Your answer used numbers that aren't in {where}: {', '.join(sorted(wrong))}. Write the same answer "
            f"again, keeping everything else in it: only those numbers change, to the ones {where} gives, exactly, "
            "or to words where it gives none.")}], [])
        again = (retry.content if retry is not None else "") or ""
        if strict and len(again.strip()) < 0.5 * len(said.strip()):
            again = ""  # a retry that lost most of the answer: the answer itself is trimmed instead
        if again.strip() and not invented_numbers(again, sources, prompt, strict):
            return _finish(context, prompt, asked, results, again.strip())
        trimmed = without_figures(again or said, invented_numbers(again or said, sources, prompt, strict)) \
            if strict else ""
        if trimmed and not kept_its_opening(again or said, trimmed):
            trimmed = ""  # the answer's own first sentence went: what's left ("This allows...") answers nothing
        if trimmed:  # a library answer: only the sentences with a figure of its own go (2026-11-22, live)
            log.warning("Tool loop: a library answer stated figures the text didn't; those sentences left out.")
            from core.plain_words import strip_markdown

            return _finish(context, prompt, asked, results, strip_markdown(trimmed))
        log.warning("Tool loop answer had numbers the lookups didn't (%s); saying the results instead.",
                    ", ".join(sorted(wrong)))
        failures = getattr(context, "failures", None)
        if failures is not None:  # for the answers.numbers loop: the tools, never the words
            try:
                failures.record("invented_number", tool=",".join(n for n, _t in results)[:200])
            except Exception:
                log.exception("Couldn't note the invented number.")
    if not said.strip() or wrong:
        return _finish(context, prompt, asked, results, _plain(results))
    from core.plain_words import strip_markdown

    return _finish(context, prompt, asked, results, strip_markdown(said))


# How a SAID_AS_IS lookup says it couldn't answer (asks for a detail, or has no tested figure)
NOT_AN_ANSWER = ("I only give", "How much meat", "How much water", "How much power", "I don't know your town",
                 "The forecast I have doesn't")


def two_part(prompt: str) -> bool:
    """Pure logic. Whether a question asks two things ("how long for green beans, and can I reuse the lids?"): then a
    SAID_AS_IS answer keeps the model's reply after the tool's (review 2026-11-24: the lids part was lost)."""
    said = str(prompt or "").lower()
    return said.count("?") >= 2 or bool(re.search(
        r"\b(and|also|plus)\s+(can|could|should|do|does|is|are|will|how|what|why|when|where|which)\b", said))


def _finish(context, prompt: str, asked: str, results: list, text: str) -> ChatReply:
    """The answer, with her library's safety floor under it when it was read from the library
    (core/reference_reader.floor: canning a low-acid food is never told as a water bath), what the library was asked
    beside the question (a follow-up names its food there). When the floor must replace the answer and this turn's
    reading holds no guide page to give instead (the model asked in its own words and missed it), the person's own
    question is looked up in code for it. A first-aid answer from the library ends with when to call for help
    (core/first_aid_floor.library_floor)."""
    if any(name in LIBRARY_TOOLS for name, _t in results):
        from core.reference_reader import NO_PAGE, floor

        sources = "\n\n".join(t for name, t in results if name in LIBRARY_TOOLS)
        said = floor(prompt + asked, text, sources)
        library = getattr(context, "reference_library", None)
        if said.endswith(NO_PAGE) and library is not None:
            from core.offline_library import look_up

            try:
                said = floor(prompt + asked, text, look_up(library, prompt))
            except Exception:  # noqa: BLE001 - the rule alone stands
                log.exception("The floor's own look-up failed.")
        text = said
        from core.first_aid_floor import library_floor  # a first-aid answer says when to call for help (4.2)
        from core.region import region_for

        text = library_floor(prompt, text, region_for(context))
    return ChatReply(content=text, tool_calls=[])
