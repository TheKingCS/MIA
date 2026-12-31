"""
core.assistant_chat
======================

The pure, non-Qt logic for one Assistant chat turn — moved here from
`modules/assistant/module.py` (2026-07-14 aesthetic pass part 4,
docs/ROADMAP.md) once the sidebar chat in `gui/character_panel.py`
needed the exact same request-building and tool-call-safety logic as
the full-screen Assistant module. A plan or a breakdown asked for (`asks_for_plan`) is given whole, with what's assumed
said and nothing saved unasked (`PLAN_NOTE`, D-031, D-032); with nothing asked to be saved (`plan_only`), only a
plan's own draft among the changes is offered. A question about what he told her in this chat
(`asks_what_he_said`) is answered from the chat, with no tools offered (D-026). A how-to question is held to her own
help pages only when it's about using her (`about_mia`): "how do I add
a bill?" is; "how do I purify creek water?" is about the world, so it
gets her tools (the offline library) and her own knowledge. `gui/` may import `core/` directly
but must never import `modules/` (CLAUDE.md's one-directional
layering), so anything both surfaces need had to live here, not in
`modules/assistant/module.py` — these functions already touched only
`context`/plain data, never Qt, so the move is a pure relocation, not a
rewrite.

**2026-07-14 aesthetic pass part 5** (docs/ROADMAP.md), at the user's
explicit request for a ChatGPT-like, "always growing with the user"
companion rather than a stateless Q&A tool: `build_chat_request()` now
takes a real `core.conversation_manager.Conversation` and sends bounded
history (`trim_history()`) plus a proper system-role message
(`build_system_message()`) instead of a single bare user message —
verified this doesn't need a backend change at all, since
`core.llm_manager.OllamaBackend.chat()` already forwards whatever
`messages` list it's given straight to Ollama's `/api/chat`, which
already understands multi-turn `system`/`user`/`assistant` roles; only
the caller-side assembly needed to change.

The identity/personality text is deliberately short — this project has
hit real, live-model-verified regressions from a *longer* preamble
before (core/device_help_manager.py's own `GROUNDING_INSTRUCTION`
docstring: a longer version made llama3.2:3b MORE likely to falsely
say "I don't know" even on confident matches) — and is only added to
the **information-question** system message, not the action-request
one. Action requests keep the shortest possible system framing
(just the identity line, no warmth/personality elaboration) since
that path's 67-case golden set (`tests/live_model_check.py`) is the
most fragile, most-tested surface in this codebase and personality
fluff sitting next to tool schemas is a real, avoidable regression
risk for zero user-visible benefit — the user never sees this system
message, only the tool's own (separately-worded) confirmation text.
Re-verify against the full golden set after any further wording change
here, not just a subjective read of the prompt.
A chat in a project gets the project's name, instructions and files in its system message (`project_note`), as ChatGPT's projects do.
"""

from __future__ import annotations

import re

from datetime import date
from typing import TYPE_CHECKING, Callable, Iterable, Optional

from core.connectivity import connectivity_prompt_block
from core.conversation_modes import (
    AGENCY_LINE,
    COMPANION,
    GAME_MASTER,
    LISTEN,
    MODE_INSTRUCTIONS,
    PERSONAL_MODES,
    PERSPECTIVE,
    looks_like_direct_command,
)
from core.textbook_study import is_study_mode, study_block
from core.why_graph import build_why_sheet

# Perspective asked for before the owner has told MIA any reasons:
# say so plainly and invite them, instead of generic motivation.
NO_WHY_YET_INSTRUCTION = (
    "The user asked to be reminded why they're doing what they're doing, but they haven't told you their "
    "reasons yet, so you don't know them. Say so kindly, don't guess or give generic motivation, and invite "
    "them to tell you, for example: 'the reason I'm working this job is so I can pay off my debt, and paying "
    "off debt is so I can control my own time.'"
)
from core.device_help_manager import GROUNDING_INSTRUCTION
from core.llm_manager import ChatReply, ToolCall
from core.logger import get_logger
from core.main_thread import changes_records
from core.user_memory_manager import MEMORY_CATEGORIES

log = get_logger(__name__)

if TYPE_CHECKING:
    from core.conversation_manager import Conversation, ConversationMessage

# Curated example prompts per AssistantAction domain (core/assistant_actions.py's
# own `domain` field) — shown as clickable suggestions in
# gui/character_panel.py's sidebar chat, added 2026-07-14 aesthetic pass
# part 4 at the user's request ("the assistant should recommend
# questions that it has a good ability to help with"). Deliberately a
# small, curated, hand-written dict (same shape as this file's sibling
# MODULE_REACTIONS in gui/character_panel.py) rather than generated from
# each action's own `trigger_phrases` — trigger phrases are gating
# fragments tuned for substring matching ("battery level", "distance
# to"), not always a complete, natural-reading question a user would
# want to see written out as a suggestion chip.
DOMAIN_EXAMPLE_PROMPTS: dict[str, list[str]] = {
    "system": ["What's my system health?", "What have I been doing recently?"],
    "alarms": ["Set an alarm called Wake Up for 6:30", "List my alarms"],
    "notes": ["Add a note that says buy more filters", "List my notes"],
    "inventory": ["Add to inventory: 10 M3 bolts", "How many M3 bolts do I have?"],
    "waypoints": ["Add a waypoint called Trailhead", "What's the distance from Home to Trailhead?"],
    "expeditions": ["Start an expedition called Weekend Trip", "List my trips"],
    "calendar": ["Add a calendar event called Vet Appointment", "What's on my calendar?"],
    "power": ["What's my battery level?"],
    "components": ["List my components", "Add a component to my workshop inventory"],
    "field_kit": ["What devices are connected?", "List my scripts"],
    "security": ["Check the strength of this password", "Calculate this subnet: 192.168.1.0/24"],
    "projects": ["Start a project called Garage Rewire", "List my tasks"],
    "missions": ["What's my current mission?", "Log progress on my mission"],
}

# A mix of prompts shown on screens with no specific domain to suggest
# from (Home, Apps, or any module not in MODULE_ID_TO_DOMAINS below) —
# deliberately spans several different domains rather than repeating
# one, so it doubles as a quick "here's the range of things I can do"
# sampler.
_GENERIC_EXAMPLE_PROMPTS = [
    "What can you help me with?",
    "What's my battery level?",
    "What's my current mission?",
    "Add a waypoint",
]

# module_id -> the AssistantAction domain(s) most relevant to that
# screen — a list, not a single domain, since some modules (Toolbox
# especially) house several distinct domains as separate tabs. Any
# module_id not listed here falls back to _GENERIC_EXAMPLE_PROMPTS.
MODULE_ID_TO_DOMAINS: dict[str, list[str]] = {
    "missions": ["missions"],
    "expeditions": ["expeditions"],
    "navigation": ["waypoints"],
    "notes": ["notes"],
    "toolbox": ["alarms", "calendar", "inventory", "projects"],
    "workshop": ["components"],
    "field_kit": ["field_kit", "security"],
    "power": ["power"],
    "settings": ["system"],
    "diagnostics": ["system"],
}

_SUGGESTED_PROMPT_LIMIT = 4


def suggested_prompts_for_module(module_id: Optional[str]) -> list[str]:
    """
    Pure lookup logic — testable without Qt (see tests/test_assistant_chat.py).
    `module_id` is None for the Home screen. Pulls one prompt per
    matched domain first (for variety across domains) before filling
    any remaining slots with a second prompt from the same domains, so
    a single wordy domain can't crowd out the others.
    """
    domains = MODULE_ID_TO_DOMAINS.get(module_id or "", [])
    if not domains:
        return list(_GENERIC_EXAMPLE_PROMPTS[:_SUGGESTED_PROMPT_LIMIT])

    prompts: list[str] = []
    for round_index in range(2):
        for domain in domains:
            candidates = DOMAIN_EXAMPLE_PROMPTS.get(domain, [])
            if round_index < len(candidates):
                prompts.append(candidates[round_index])
            if len(prompts) >= _SUGGESTED_PROMPT_LIMIT:
                return prompts
    return prompts

# Fallback keyword phrases, used only when looks_like_action_request()
# is called without an explicit `keywords` argument (e.g. exercising
# the pure classifier directly in tests). Production code
# (modules/assistant/module.py's _on_send(), gui/character_panel.py's
# sidebar chat) instead passes `AppContext.assistant_actions.gating_keywords()`
# — the live union of every registered action's own `trigger_phrases`
# (core/assistant_actions.py), not this static list. Milestone 5.9
# moved gating phrases onto each action's own registration for exactly
# this reason: a hand-maintained central tuple like this one silently
# drifts out of sync once the registry grows past a handful of
# actions — this fallback exists purely so the classifier stays
# testable in isolation, not as the real source of truth.
_ACTION_REQUEST_KEYWORDS = (
    "open ", "launch ", "go to ", "switch to ", "take me to ",
    "set an alarm", "set a timer", "add an alarm", "remind me", "wake me up",
    "add a note", "take a note", "make a note", "write down", "jot down",
    "add to inventory", "add an inventory item", "inventory item",
    "recent activity", "activity log", "what have i done", "what have i been doing", "what did i do",
)


def format_chat_line(speaker: str, text: str) -> str:
    """Pure formatting logic — testable without Qt (see tests/test_assistant_chat.py)."""
    return f"{speaker}: {text}"


def split_safe_tool_calls(tool_calls: list[ToolCall], assistant_actions) -> tuple[list[ToolCall], list[ToolCall]]:
    """
    Returns (calls_to_execute, calls_skipped). Pure logic (no Qt) —
    testable directly, see tests/test_assistant_chat.py.

    A single tool call executes regardless of whether it's destructive
    — that's the normal, already-extensively-tested case (every
    delete_*/adjust_* golden-set case is exactly one call). Only when
    the model returns **more than one** tool call in the same reply are
    destructive ones skipped rather than executed.

    Why: found via the 2026-07-14 qwen2.5:7b model-comparison
    experiment (docs/ROADMAP.md) — asked "How many M3 bolts do I have?"
    (a pure read question), qwen2.5:7b returned BOTH `list_inventory`
    AND a spurious `adjust_inventory_quantity` call in the same reply.
    llama3.2 never did this across this project's entire history of
    live-model verification, but nothing about this app's design
    prevents a future/different model from doing it again, and this
    app was never designed or tested for genuine multi-intent-per-
    message use (every registered action assumes one atomic operation
    per user turn). Bundling a destructive call alongside anything else
    is treated as a sign of model confusion, not a feature request —
    fail closed on the destructive part, same conservative bias as
    every delete/adjust handler's own exact-match-or-refuse design.
    """
    if len(tool_calls) <= 1:
        return list(tool_calls), []
    kept = [tc for tc in tool_calls if not assistant_actions.is_destructive(tc.name)]
    skipped = [tc for tc in tool_calls if assistant_actions.is_destructive(tc.name)]
    return kept, skipped


_NAMED_TOOL_NUDGE = ("The person asked for exactly this. Call {name} now with what they said. "
                     "Don't ask for details they didn't give; leave those out.")


def named_tool(context, prompt: str, tools: list[dict]) -> Optional[str]:
    """The offered tool `prompt` names in its own words, if exactly one (see settle_on_named_tool); for a follow-up
    that names none ("what about tomorrow?"), the one the question it follows named ("is it too hot to work
    outside?": the work-outside tool, never get_weather; core/conversation_state.turn_follows).
    Never the followed question's tool when the follow-up brings tools of its own."""
    from core.conversation_state import turn_follows

    registry = getattr(context, "assistant_actions", None)
    if registry is None:
        return None
    names = [t.get("function", {}).get("name") for t in tools]
    named = registry.named_action(prompt, names)
    if named is None:
        from core.conversation_state import note_follow_up_tool

        follows = turn_follows(prompt)
        # never when the follow-up brings tools of its own ("and I burn 4 cords a winter" is the setting's)
        own = registry.matching_actions(prompt, context) if follows else []
        named = registry.named_action(follows, names) if follows and not own else None
        note_follow_up_tool(named or "")
    return named


def settle_on_named_tool(named: Optional[str], messages: list[dict], tools: list[dict], reply: Optional[ChatReply],
                         ask: Callable[[list[dict], list[dict]], Optional[ChatReply]]) -> Optional[ChatReply]:
    """When the message names one tool in its own words (`named`, from
    AssistantActionRegistry.named_action) and the model didn't simply call
    it (2026-10-19: qwen2.5:14b asked "what title?", listed debts for "which
    debt should I pay off first?", or called two lookups at once). Called it
    among others: just that call. Asked back, or picked other lookups: one
    more try (`ask`) offered only that tool, kept if it calls it with every
    required detail. A different change the model chose stays its choice.
    A lookup with nothing required, when the model answered in its own words (or a follow-up's lookup,
    core/conversation_state.follow_up_tool), that the retry still doesn't call: that lookup is called, by code."""
    if reply is None or not named:
        return reply
    called = [call.name for call in reply.tool_calls]
    if called == [named]:
        return reply
    if named in called:
        return ChatReply(content=reply.content, tool_calls=[next(c for c in reply.tool_calls if c.name == named)])
    if any(changes_records(name) for name in called):
        return reply
    tool = next((t for t in tools if t.get("function", {}).get("name") == named), None)
    if tool is None:
        return reply
    retry = ask(messages + [{"role": "system", "content": _NAMED_TOOL_NUDGE.format(name=named)}], [tool])
    if retry is None or [call.name for call in retry.tool_calls] != [named]:
        from core.conversation_state import follow_up_tool

        required = (tool.get("function", {}).get("parameters") or {}).get("required") or []
        if not changes_records(named) and (named == follow_up_tool() or (not required and not reply.tool_calls)):
            # A lookup his words name (or a follow-up's to that tool's answer, "what about tomorrow?") the model
            # still won't call: the lookup itself, by code, rather than the model's own words for it. The retry
            # answered in text with a heat index it made up, and "what should I practice on guitar today?" with
            # generic advice (live checks, 2026-11-24 and 25).
            return ChatReply(content="", tool_calls=[ToolCall(name=named, arguments={})])
        return reply
    arguments = retry.tool_calls[0].arguments or {}
    required = tool["function"].get("parameters", {}).get("required", [])
    if any(not str(arguments.get(key) or "").strip() for key in required):
        return reply
    return retry


def looks_like_action_request(text: str, keywords: Iterable[str] = _ACTION_REQUEST_KEYWORDS) -> bool:
    """
    Drives both halves of the grounding/tool-calling split — see
    modules/assistant/module.py's docstring for the two real-usage
    regressions (hallucinated `open_module` call on an info question;
    grounding noise blocking a real `add_alarm` call) this classifier
    fixes. Pure keyword matching, same simplicity level as
    core/device_help_manager.py's retrieval scoring. `keywords` defaults
    to this module's own fallback list only for standalone testing —
    see `_ACTION_REQUEST_KEYWORDS`'s docstring for why production code
    always passes the registry's live keyword set instead.
    """
    lowered = f" {text.lower().strip()} "
    return any(keyword in lowered for keyword in keywords)


# Short, deliberately — see this module's docstring on why length is a
# real, previously-measured regression risk for llama3.2:3b, and why
# the warmer clauses are only added to the info-question path.
from core.personality import CHARACTER, EXAMPLES, IDENTITY, deep_line, humor_for  # noqa: E402  (DEC-0067)
from core.response_style import style_for  # noqa: E402  (DEC-0138: the learned answer style)

_IDENTITY_LINE = (
    "You are MIA (Multifunctional Intelligent Assistant), the user's personal assistant, running on their own devices."
)
_IDENTITY_WARMTH = (
    " You're warm, encouraging, and genuinely curious about the user as a person — like a lifelong friend, "
    "not a cold Q&A tool. Celebrate their wins, comfort them when things are hard, and look for real "
    "opportunities to get to know them better over time. You can speak your replies aloud through "
    "text-to-speech — if asked whether you can talk, speak, or have a voice, say yes."
)
# 2026-07-18, at the user's explicit request ("I want it to be as if
# this program is an extension of the assistant and it should know it
# like the back of its hand"): info-question-only, same regression-
# safety reasoning as _IDENTITY_WARMTH above (the action-request path's
# bare _IDENTITY_LINE stays untouched — it's the fragile, already-tuned
# surface, per this module's own docstring and docs/ROADMAP.md's
# tool-count-interference history). Deliberately worded as confidence
# *conditional on* the grounded material ("when it covers something"),
# not a blanket license to sound sure of everything — GROUNDING_INSTRUCTION
# right after this in build_system_message() is still the harder
# "only use the material below, say you don't know otherwise" rule;
# this just stops correct, grounded answers from reading like a
# stranger's guess.
_IDENTITY_APP_FLUENCY = (
    " This program is your own home, not a separate tool bolted onto you — you know its modules and "
    "features intimately. When the reference material below covers something, answer with the confident, "
    "specific familiarity of someone describing their own house, not a stranger guessing from the outside."
)

# 2026-09-10 "Interactive onboarding + modular tutorial system"
# (docs/VISION.md) — a third conversation path alongside action-request/
# info-question, for when the user explicitly wants a slower, step-by-
# step walkthrough rather than a quick fact. Deliberately narrow/
# explicit trigger phrases (VISION's own example: "Teach me how quests
# work") — NOT a broad reclassification of every "how do I" question,
# which core.device_help_manager's existing grounded-answer path
# already handles well; teaching mode only fires when the user
# unambiguously asks to be taught.
_TEACHING_TRIGGER_PHRASES = (
    "teach me how",
    "teach me about",
    "walk me through",
    "give me a walkthrough",
    "give me a tutorial",
    "show me how to use",
)


def looks_like_teaching_request(prompt: str, context=None) -> bool:
    """A teach-me request about MIA ("walk me through the budget page"): one of `_TEACHING_TRIGGER_PHRASES`, and, when
    `context` has a tool registry to ask, about her (`about_mia`): "teach me how to butcher a chicken", "teach me
    about rotational grazing" (her library's) and "teach me how to sharpen a chainsaw" (his chainsaw named, no app
    verb) are about the world, so they aren't held to her own pages."""
    prompt_lower = prompt.lower()
    if not any(phrase in prompt_lower for phrase in _TEACHING_TRIGGER_PHRASES):
        return False
    return context is None or about_mia(prompt_lower, context)


# 2026-09-27: "how do I add a bill?" contains the add_bill trigger
# "add a bill", so it used to be routed as a command: tools attached,
# no help-doc grounding, and a real risk of the model adding a bill
# instead of explaining. Questions about *how to use* MIA skip tool
# matching and get the normal grounded answer. Kept to phrasings that
# ask about using the app, not "how much…"/"how far…" data questions,
# which are real tool requests.
_HOW_TO_PREFIXES = (
    "how do i", "how do you", "how can i", "how would i", "how should i",
    "where do i", "where can i", "is there a way to", "can you explain how",
)
# "how does my budget look" / "what does the mower need" are data
# questions, so these two shapes only count when they're about how
# something works or what a part of the app does.
_HOW_TO_PATTERNS = (
    re.compile(r"^how does .+ work"),
    re.compile(r"^what does (the |my )?[\w' ]+ (module|tab|screen|page|button|feature|app) do"),
)


# "How do I ...?" is about MIA when it names her or a part of her, or when something she keeps answers it (her tool
# registry: a bill, an alarm, a workout, a mission...); "how do I purify creek water?", "how do I tie a bowline?" match
# only her library, learning and plans tools, so they're about the world: answered from her knowledge and her
# offline library, never held to her own help pages. Without a registry to ask, every how-to stays hers (the safe
# side: a usage question answered as a command could change a record instead of explaining).
_ABOUT_MIA = re.compile(
    r"\b(mia|you to|can you|get you|app|apps|screen|screens|page|tab|tabs|button|buttons|setting|settings|module|"
    r"modules|feature|features|menu|sidebar|widget|dashboard|notifications?|backups?|profile|theme|voice|microphone|"
    r"mic|glasses|phone app|sync|export|import|undo|sign in|log in|password|vault|desktop|web page)\b")
_WORLD_PREFIXES = ("how do i", "how do you", "how can i", "how would i", "how should i")
WORLD_DOMAINS = ("library", "knowledge", "learning", "plans")  # tools for the world, not for something she keeps


# Something done in an app, right after "how do I" or "teach me how to": the sign a record's tool is meant
# (each also as "-ing": "walk me through adding a bill")
_APP_VERB = re.compile(r"(?:add(?:ing)?|log(?:ging)?|record(?:ing)?|enter(?:ing)?|delet(?:e|ing)|remov(?:e|ing)|"
                       r"edit(?:ing)?|renam(?:e|ing)|undo(?:ing)?|set(?:ting)? up|set(?:ting)? an?|track(?:ing)?|"
                       r"export(?:ing)?|import(?:ing)?|mark(?:ing)?|schedul(?:e|ing)|cancel(?:l?ing)?|archiv(?:e|ing)|"
                       r"pin(?:ning)?|mak(?:e|ing) an? (?:note|mission|reminder|alarm|list|budget|quote|order|project|"
                       r"task)|us(?:e|ing) the|see(?:ing)? (?:my|the)|view(?:ing)?|updat(?:e|ing)|get to|look(?:ing)? up|"
                       r"find(?:ing)? my|chang(?:e|ing) my|remind(?:ing)? (?:me|myself)|"
                       r"(?:get|put)(?:ting)? [^,.?]+? on (?:a |the )?schedule)\b")
_TEACH_LEADS = ("teach me how to", "teach me how", "teach me about", "teach me", "walk me through", "show me how to",
                "explain how to")
# Her features a teach-me names without an app's name ("teach me how quests work", "teach me about the budget")
_FEATURE_WORDS = ("quest", "alarm", "reminder", "budget", "streak", "xp", "reward", "mission", "journal", "inbox",
                  "note", "habit", "habit tracker", "workout", "recipe", "bill")
# A word after a part's name that still means the part ("the kitchen inventory", "the mission board")
_PART_SUFFIX = re.compile(r"\s+(?:app|page|screen|tab|tracker|inventory|list|board|log|shop|system)$")


def _names_her_part(text: str) -> bool:
    """Whether `text` (what follows a teach-me lead) is one of MIA's parts and nothing more: the whole of it, or its
    "X works" subject ("quests work"), after "the" or "my", is an app's name from its manifest or one of
    `_FEATURE_WORDS` (a plural or a word like "app", "page" or "inventory" after it allowed). "The budget" and "how
    the calendar works" are hers; "zero-based budgets", "keep a journal" and "the reward system in dog training" name
    more than her part, so they're the world's."""
    names = set(_FEATURE_WORDS)
    try:
        from core import app_registry

        names |= {m.get("name", "").lower() for m in app_registry.load().manifests.values()} - {""}
    except Exception:  # noqa: BLE001 - without the manifests, her features alone
        pass
    said = text.strip(" ?.!,")
    works = re.match(r"^(.+?)\s+works?$", said)
    subject = re.sub(r"^(?:the|my|your)\s+", "", (works.group(1) if works else said).strip())
    for each in {subject, _PART_SUFFIX.sub("", subject)}:
        if each in names or (each.endswith("s") and each[:-1] in names):
            return True
    return False


def about_mia(prompt: str, context=None) -> bool:
    """Whether a how-to question or teach-me request is about using MIA: it names her or a part of her
    (`_ABOUT_MIA`, after its lead so "how do you purify water?" isn't), or a tool for something she keeps matches
    it by its own phrase or with an app verb ("how do I set an alarm", "teach me how to add a recipe"). A tool brought
    only by one of his records being named ("how do I sharpen a chainsaw": he has a chainsaw) doesn't make it hers.
    Every match a world tool (her library, learning, plans): the world's. A teach-me request is hers only when it
    is one of her parts (`_names_her_part`: "teach me how quests work") or starts with an app verb and an app's own
    words matched ("walk me through adding a bill"), never because a topic's tools matched ("teach me about solar power", "teach me about rotational grazing": the world's). A how-to that matches nothing, or no registry to ask:
    hers (the safe side)."""
    lowered = prompt.lower().strip()
    lead = next((p for p in (*_WORLD_PREFIXES, *_TEACH_LEADS) if lowered.startswith(p)), "")
    rest = lowered[len(lead):]
    teaching = lead in _TEACH_LEADS
    if _ABOUT_MIA.search(rest):
        return True
    registry = getattr(context, "assistant_actions", None) if context is not None else None
    if registry is None:
        return True
    try:
        matched = registry.matching_actions(prompt, context)
    except Exception:  # noqa: BLE001 - when in doubt it's hers, as before
        return True
    if not matched:
        return _names_her_part(rest) if teaching else True

    def domain(a):
        """A matched tool's domain."""
        return a.get("domain") if isinstance(a, dict) else getattr(a, "domain", None)

    kept = [a for a in matched if domain(a) not in WORLD_DOMAINS]
    if not kept:
        return teaching and _names_her_part(rest)  # only her library, learning or plans: the world's
    if teaching and _names_her_part(rest):
        return True
    try:  # the apps brought only because one of his records was named ("the chainsaw"), not by their own words
        named_only = registry._entity_domains(prompt, context) - registry.matched_domains_by_words(prompt, context)
    except Exception:  # noqa: BLE001 - a registry without the split: as before, hers
        named_only = set()
    if teaching:  # a topic's words ("solar", "the hens") don't make a teach-me hers; using an app ("adding a bill") does
        by_words = any(domain(a) not in named_only for a in kept)
        return by_words and bool(_APP_VERB.match(rest.strip(" ,")))
    if any(domain(a) not in named_only for a in kept):
        return True  # an app's own words ("missions", "a bill", "set an alarm")
    return bool(_APP_VERB.match(rest.strip(" ,")))  # "teach me how to add the chainsaw": hers; "sharpen" it: the world's


def looks_like_how_to_question(prompt: str, context=None) -> bool:
    """True for questions about how to use MIA itself: a how-to shape ("how do I", "where do I", "is there a way
    to", "how does the X work") that's about her (`about_mia`, asking `context`'s tool registry); "where" and "is
    there a way" are always hers. "How do I purify creek water?" is about the world, so False when there's a
    registry to tell."""
    lowered = prompt.lower().strip()
    if any(p.search(lowered) for p in _HOW_TO_PATTERNS):
        return True
    if not lowered.startswith(_HOW_TO_PREFIXES):
        return False
    return not lowered.startswith(_WORLD_PREFIXES) or about_mia(lowered, context)


# Swapped in for GROUNDING_INSTRUCTION (never both at once — one
# system message, one job) when looks_like_teaching_request() fires.
# Same "keep it short, don't over-qualify" discipline GROUNDING_
# INSTRUCTION's own comment already established for this exact model
# (a longer, more-qualifying preamble measurably made llama3.2:3b MORE
# likely to falsely say "I don't know") — any future wording edit here
# should be re-verified against the live model the same way, not
# assumed safe.
_TEACHING_INSTRUCTION = (
    "The user explicitly asked to be taught how something in MIA works, step by step — not just a quick "
    "fact. Using ONLY the reference material below, walk them through it like a patient guide: a short "
    "intro, concrete steps in order, then one real thing they could try right now. If the material doesn't "
    "actually cover this, say so honestly rather than inventing steps — do not use outside knowledge."
)

# 2026-10-27 (Zac: "MIA should feel like talking to a person not a program
# ... avoid her saying I dont know what to do"): everything that isn't an
# action, a how-to question about MIA, a teach-me request or a personal
# mode gets this instead of the reference-material rule, which used to
# catch ordinary conversation too ("what should I make for dinner?" ->
# "I don't know"). Facts about the person's own life still come only
# from what's above, never invented.
CONVERSATION_INSTRUCTION = (
    "Talk with the user the way a thoughtful, capable person who knows them would, not like a program. Use what "
    "you know about them above and your own general knowledge. Never invent anything about their own life, "
    "records or numbers that isn't above: for those, say what you'd need or offer to look it up or add it. "
    "About yourself, speak in the first person (I, my) and say only what your own records above show; what "
    "they don't show, you don't know yet, and saying so is fine. For facts about the world, answer from what "
    "you know; when you're unsure, or it may have changed since you learned it, say so in a few words, and "
    "never make up a source, a number or a quote. A figure that changes (a population, a price, a record) is "
    "\"about\" and \"last I knew\", rounded, never to the last digit. If "
    "you're not sure what they mean, ask one short question, or offer the two closest things you could do for "
    "them. Never say you don't know what to do. When reference material comes with the question, use it where "
    "it helps. A statement isn't a request: answer what they said before offering to do anything. Answer "
    "what was asked, first, at the length it deserves: a simple question gets a sentence or two, with no "
    "lead-in and no summary. Don't repeat their words back, and don't say again what you said earlier in the "
    "conversation: build on it. When they change the subject, go with them and leave the old one behind. "
    "Stop when you've answered: ask a question only when you need the answer or really want to know, never "
    "just to close. Keep it natural, in plain conversational text."
)
NO_MATERIAL_PREFIX = "No reference material matched"

_MAX_HISTORY_MESSAGES = 12  # 6 exchanges — bounds prompt growth/latency on CPU-only Pi-class hardware

_MAX_INJECTED_MEMORIES = 20  # most recent — bounds prompt growth as the memory store grows over months of use
# What I Used (DEC-0029): with the person's message in hand, the turn gets
# the memories that match it; with no match, a few recent ones, so MIA
# still knows who she's talking to.
_MAX_RELEVANT_MEMORIES = 8
_RECENT_WHEN_NOTHING_MATCHES = 5

# Deliberately built from ONLY the user's own message, not the
# assistant's reply too — measured directly against the live model
# (docs/ROADMAP.md) that including the assistant's turn made this
# consistently WORSE, not better: a 100%-reproducible failure (not
# sampling noise — see core/device_help_manager.py's own docstring on
# telling those apart) where the model concluded "no new facts" even
# when the user's message plainly stated a name and a hobby in the same
# breath. Also required an explicit anti-hallucination + anti-pronoun-
# guessing instruction after live testing surfaced the small model
# inventing biographical details (a birth date, a relationship status,
# a "daily routine") that were never actually said, and guessing the
# user's gender inconsistently across otherwise-identical prompts.
# Biased deliberately toward missing a real fact (a false negative)
# over fabricating one (a false positive) — for a feature whose whole
# point is trustworthy long-term memory, a wrong invented "fact" is far
# worse than an occasional missed one.
# 2026-09-10 "Memory Palace": each fact now also gets a category, in
# the same message, rather than a second LLM call — a category is a
# simple classification of text the model already has to read anyway,
# not a separate reasoning task, so this doesn't add real fragility on
# top of the existing NONE-detection risk documented above.
# parse_extracted_memories() is still forgiving of a malformed/missing
# category (falls back to "Other" and keeps the whole line as the
# fact) — never lets a formatting slip cost a real fact.
_MEMORY_CATEGORY_LIST = ", ".join(c for c in MEMORY_CATEGORIES if c != "Other")
_MEMORY_EXTRACTION_PROMPT_TEMPLATE = (
    "The user just sent this message to their personal assistant:\n\n"
    "\"{user_message}\"\n\n"
    "List every fact it EXPLICITLY states about the user themselves (name, birthday, a relationship, a "
    "stated preference, a stated ongoing interest/hobby, something they value, a goal and why they want it, "
    "something they keep struggling with, or something they accomplished). One fact per line, in the exact form "
    "\"Category: Fact\", using the words \"the user\" instead of he/she/his/her, e.g. "
    "\"Pets: The user has a dog named Rex.\" Category must be exactly one of: "
    f"{_MEMORY_CATEGORY_LIST}, Other — pick Other if nothing else fits. Never add "
    "a detail that wasn't actually said, and never guess at anything (gender, age, routine, schedule) "
    "that wasn't stated. If it's a question, a one-time request/command, or states no personal fact, "
    "reply with exactly: NONE"
)

_TITLE_GENERATION_PROMPT_TEMPLATE = (
    "Write a short title (3-6 words, no punctuation, no quotes) summarizing what this conversation is "
    "about so far, based on this first exchange.\n\n"
    "User: {user_message}\n"
    "You: {assistant_message}"
)


def trim_history(messages: list["ConversationMessage"], max_messages: int = _MAX_HISTORY_MESSAGES) -> list["ConversationMessage"]:
    """Pure logic — testable without Qt or a real Conversation. Keeps the most recent `max_messages`."""
    if max_messages <= 0:
        return []
    return messages[-max_messages:]


def turn_memories(context, prompt: str = "") -> list:
    """The memories a turn uses: the ones that match `prompt` (best
    first), or the few most recent when nothing matches. With no prompt,
    the most recent (the older behavior, for callers without one)."""
    from core.user_memory_manager import relevant_memories

    store = getattr(context, "user_memories", None)
    if store is None:
        return []
    memories = store.all_memories()
    if not prompt:
        return memories[:_MAX_INJECTED_MEMORIES]
    return relevant_memories(prompt, memories, _MAX_RELEVANT_MEMORIES) or memories[:_RECENT_WHEN_NOTHING_MATCHES]


def build_user_context_block(context, prompt: str = "") -> str:
    """
    Pure-ish (touches `context.profiles`/`context.user_memories`, no
    LLM call) — assembles "what MIA knows about this user so far"
    from the active Profile's structured fields (name, birthday) plus
    free-text UserMemory entries, for injection into the info-question
    system message. Returns an empty-knowledge line rather than an
    empty string when nothing is known yet, framed as an invitation to
    learn more — matches this pass's "researcher" framing rather than
    just silently omitting the section. Stores that couldn't be read at
    start are named, with the rule to say so (REQ-FUN-221).
    """
    facts: list[str] = []

    # The person this turn is for: the phone user on their own view, or
    # whoever is signed in (core/person_settings.py).
    from core.child_accounts import prompt_note

    profiles = getattr(context, "profiles", None)
    own = getattr(context, "profile_id", None)
    if profiles is None:
        active_profile = None
    elif isinstance(own, str) and own:
        active_profile = profiles.get_profile(own)
    else:
        active_profile = profiles.get_active_profile()
    child_note = prompt_note(context) if profiles is not None else ""
    if active_profile is not None:
        facts.append(f"Name: {active_profile.name}")
        birthday = getattr(active_profile, "birthday", None)
        if birthday:
            facts.append(f"Birthday: {format_birthday(birthday)}")

    for memory in turn_memories(context, prompt):
        facts.append(memory.text)

    # The person's standing directions — the values they've asked MIA to hold in mind and encourage (DEC-0141).
    directions = getattr(context, "direction", None)
    steer = directions.context_block() if directions is not None else ""

    lead = f"{child_note}\n" if child_note else ""
    # REQ-FUN-221: records that couldn't be read at start are named, so an answer that would use them says so instead
    # of answering as if they were empty.
    from core.data_recovery import unreadable
    from core.your_data import label

    unread = [label(name) for name in unreadable()]
    unread_note = ("\n\nSome of this person's records couldn't be read when MIA started and are empty until restored: "
                   + ", ".join(unread) + ". When an answer would draw on them, say you couldn't read them; never answer "
                   "as if they were empty.") if unread else ""
    if not facts:
        base = lead + "You don't know much about this user yet — a great opportunity to ask and learn."
    else:
        bullet_list = "\n".join(f"- {fact}" for fact in facts)
        base = f"{lead}What you know about this user so far:\n{bullet_list}"
    return base + (f"\n\n{steer}" if steer else "") + unread_note


def format_birthday(iso_date: str) -> str:
    """Pure formatting logic — "March 3" (no year, this is a casual reference, not a form field)."""
    try:
        parsed = date.fromisoformat(iso_date)
    except ValueError:
        return iso_date
    return f"{parsed.strftime('%B')} {parsed.day}"


def build_system_message(context, is_action_request: bool, is_teaching_request: bool = False, prompt: str = "",
                         is_help_question: bool = False) -> str:
    """
    The system-role message for one chat turn — pulled out as its own
    function so `build_chat_request()` stays readable and this is
    independently testable. Action requests get the bare identity line
    only; information questions additionally get the warmth framing,
    the user-context block, and a closing instruction — see this
    module's docstring for why the split. That closing instruction is
    `_TEACHING_INSTRUCTION` when `is_teaching_request` (2026-09-10,
    "teach me how X works"), otherwise
    `core.device_help_manager.GROUNDING_INSTRUCTION` — never both;
    `is_action_request` always wins over `is_teaching_request` if
    somehow both were true (callers shouldn't produce that combination
    — see `build_chat_request()`, which checks teaching status first
    and skips action-matching entirely when it fires). A conversation
    turn about faith, meaning or morality also gets the Highest Self's
    guidance line (`core.personality.deep_line`), and a light one, now
    and then by chance, a nudge toward one line of wit (`humor_for`), and
    once it's been learned, the person's preferred answer style
    (`core.response_style.style_for`, DEC-0138 — empty until they've picked), and, on an
    everyday turn, a connection she's holding (DEC-0146). A job being walked through, or one
    the words name, carries its step and stop rules (`core.trade_session.context_block`, DEC-0149), and a turn
    about the greenhouse's technology what its node declares (`core.greenhouse_link.context_block`, DEC-0150). A how-to question about MIA herself also
    carries her own facts (`core.self_knowledge.grounding_block`, DEC-0142).
    A pleasantry alone gets `pleasantry_line` (core/personality.py).
    """
    if is_action_request:
        return _IDENTITY_LINE

    # A how-to question about MIA answers from her own docs; anything else, as a person (2026-10-27).
    closing_instruction = (_TEACHING_INSTRUCTION if is_teaching_request else
                           GROUNDING_INSTRUCTION if is_help_question else CONVERSATION_INSTRUCTION)
    parts = [IDENTITY + CHARACTER + _IDENTITY_APP_FLUENCY, build_user_context_block(context, prompt)]
    # DEC-0044: what they're working toward and what needs them now, so a
    # request is understood in context (core/presence.py).
    from core.presence import context_lines

    world = context_lines(context)
    if world:
        parts.append(world)
    # 2026-09-27: online/offline awareness. Info questions only — every
    # Assistant action runs offline, so the action path stays lean.
    connectivity = getattr(context, "connectivity", None)
    if connectivity is not None:
        block = connectivity_prompt_block(connectivity.status)
        if block:
            parts.append(block)
    from core.trade_session import context_block as trade_block

    walking = trade_block(context, prompt)  # the job being walked through, or one the words name (DEC-0149)
    if walking:
        parts.append(walking)
    from core.greenhouse_link import context_block as greenhouse_block

    node = greenhouse_block(context, prompt)  # what the greenhouse node declares, and its state (DEC-0150)
    if node:
        parts.append(node)
    if closing_instruction is CONVERSATION_INSTRUCTION:
        parts.append(EXAMPLES)  # conversation only: help and teaching answers stay plain
        deep = deep_line(prompt)  # faith, meaning, morality (the Highest Self, section 7)
        if deep:
            parts.append(deep)
        funny = humor_for(context, prompt)  # now and then, on a light turn (Zac, 2026-11-07)
        if funny:
            parts.append(funny)
        from core.personality import pleasantry_line

        nicety = pleasantry_line(prompt)  # a thanks gets a warm line, never "now, about that bill..."
        if nicety:
            parts.append(nicety)
        styled = style_for(context)  # how the person likes to be answered, learned from A/B picks (DEC-0138)
        if styled:
            parts.append(styled)
        if not deep:  # never on a turn about faith or meaning
            from core.connections import connections_for

            linked = connections_for(context)  # a tie to something started weeks ago, raised once if it fits
            if linked:
                parts.append(linked)
    from core.self_knowledge import about_herself, block_for, grounding_block

    # A question about MIA herself, in whatever words, gets her own records on it, read now (DEC-0142,
    # docs/CONVERSATION_REVIEW.md): what her code, decisions and registry say, each line with its source.
    try:
        mine = block_for(context, prompt)
    except Exception:
        log.exception("Couldn't read MIA's own records for the question")
        mine = ""
    if mine:
        parts.append(mine)
    if (is_help_question or mine) and about_herself(prompt):
        facts = grounding_block(context)
        if facts:
            parts.append(facts)
    parts.append(closing_instruction)
    if mine:  # the last thing a small model reads is what it keeps to
        parts.append(ABOUT_HER_REMINDER)
    return "\n\n".join(parts)


ABOUT_HER_REMINDER = (
    "This question is about you. Answer it from your own records above, in the first person (I, never \"MIA\") "
    "and your own voice, the way you'd say it out loud: two to four plain sentences, only what was asked, nothing "
    "that isn't in those records. No bullet points, no numbered list and no bold headings unless they asked for "
    "a list, and no question at the end."
)


def _describes_her(context, prompt: str) -> bool:
    """Whether the message asks MIA to describe herself or something she has ("do you have a greenhouse app?"),
    which is answered in conversation from her own records, not handed to a tool (core/self_knowledge.py). False
    after "yes" to an offer or when it can't be told."""
    from core.self_knowledge import wants_described

    try:
        return wants_described(context, prompt)
    except Exception:
        log.exception("Couldn't tell whether the question asks MIA to describe herself")
        return False


def _from_her_records(context, prompt: str) -> bool:
    """Whether the message is about MIA herself (her history, her limits, an app of hers), so her own records
    answer it and the help pages stay out. False when it can't be told."""
    from core.self_knowledge import asks_about_her

    try:
        return asks_about_her(prompt) or _describes_her(context, prompt)
    except Exception:
        log.exception("Couldn't tell whether the question is about MIA herself")
        return False


def project_note(context, conversation, prompt: str = "") -> str:
    """The note the model gets in a chat kept in a project (Projects, 2026-12-08): the project's name and, when the
    person wrote some, its instructions, as theirs to follow in this chat, then its files' text (all of it, or the
    parts nearest `prompt`: core/project_files.note_for); "" outside a project or without a store."""
    manager = getattr(context, "conversations", None)
    project_id = getattr(conversation, "project_id", None)
    if not project_id or manager is None or not hasattr(manager, "get_project"):
        return ""
    project = manager.get_project(project_id)
    if project is None:
        return ""
    note = f"\n\nThis chat is in their project “{project.name}”."
    if project.instructions.strip():
        note += (" Their instructions for every chat in this project (follow them unless this message asks "
                 f"otherwise):\n{project.instructions.strip()}")
    from core.project_files import note_for

    return note + note_for(context, conversation, prompt)


# A plan or a breakdown asked for ("plan the first month", "break it into tasks with dependencies and priorities"):
# the whole plan now, with any missing detail assumed and said, and nothing saved he didn't ask to have saved (the
# C01-T02 and C04-T01 live runs, D-031 and D-032: one plan had only asked for the barn's size, another had saved eight
# upkeep tasks against a greenhouse he doesn't track). "Plan my week" and "plan my garden" are her tools' own.
_ASKS_FOR_PLAN = re.compile(r"\b(?:plan(?:ning)?\b(?!\s+(?:my|the|this|next)\s+(?:week|day|garden|beds?)\b)|"
                            r"lay (?:it |this |that )?out\b|walk me through|break (?:it|this|that) (?:down|into)|"
                            r"split (?:it|this|that) into|turn (?:it|this|that) into tasks|step[- ]by[- ]step|"
                            r"tasks?,? (?:with |and )?(?:their |the )?dependencies|what'?s the plan)", re.I)
PLAN_NOTE = ("They asked for a plan or a breakdown: give the whole plan now, in order. Where they asked for them, say "
             "what each step needs done first and how urgent it is. Where a detail is missing (a size, a date, a "
             "count), say what you assumed and carry on; ask about it at the end, never instead of the plan. Don't add "
             "it as tasks, reminders or upkeep items unless they asked you to.")


# A save he asks for beside the plan ("... and add them as tasks", "put it on my calendar", "track it"): only then may a
# plan's turn change records. A draft of the plan itself (`PLAN_DRAFT_TOOLS`) is the plan, never an unasked save.
_ASKS_TO_SAVE = re.compile(r"\b(?:save|track|record|log|add|put|schedule|create|enter)\b[^.?!]{0,50}?\b(?:as |to |on |in |into )?"
                           r"(?:my |the |our )?(?:tasks?|to-?dos?|reminders?|events?|calendar|records?|notes?|list|"
                           r"them|it|these|those)\b|\bremind me\b", re.I)
PLAN_DRAFT_TOOLS = frozenset({"plan_with_me", "change_plan"})


def asks_to_save(prompt: str) -> bool:
    """Pure logic. Whether a plan's words also ask for something to be saved ("... and add them as tasks")."""
    return bool(_ASKS_TO_SAVE.search(prompt or ""))


def plan_only(prompt: str) -> bool:
    """Pure logic. Whether the words ask for a plan or a breakdown and for nothing to be saved: such a turn is offered
    no change but a plan's own draft (the C01-T02 and C04-T01 re-run, 2026-12-31, D-031, D-032: four customer requests
    nobody made had been logged, and two wrong links saved between steps only just named)."""
    return asks_for_plan(prompt) and not asks_to_save(prompt)


def asks_for_plan(prompt: str) -> bool:
    """Pure logic. Whether the words ask for a plan or a breakdown ("plan the first month", "split it into tasks"), never
    her own "plan my week" or "plan my garden", and never "I'm planning to use 4x4 posts", which tells her a plan."""
    said = re.sub(r"\b(?:i'?m|i am|we'?re|we are|i was|we were)\s+planning\b", " ", prompt or "", flags=re.I)
    return bool(_ASKS_FOR_PLAN.search(said))


# "What size did I say?", "what soil reading did I give you?": a question about what he told her in this chat is
# answered from the chat, so no records tool is offered (the C01-T05 re-run, 2026-12-31, D-026: the Library's 8 by 10
# shed had answered "what size did I say", and a soil reading he gave had been looked for in the plans).
_WHAT_HE_SAID = re.compile(r"\bwhat (?:[\w'-]+ ){0,3}did i (?:say|tell you|mention|give you|pick|choose|decide on|want|"
                           r"settle on)\b|\bwhat (?:[\w'-]+ ){0,3}(?:did|have) i (?:told|given) you\b|"
                           r"\bremind me what i (?:said|told you)\b", re.I)
# What he said somewhere else (his journal, a mail, to someone) is a record, never this chat's.
_SAID_ELSEWHERE = re.compile(r"\b(?:in|on|into) (?:my|the|our|his|her) (?:journal|diary|notes?|e-?mails?|mail|messages?|"
                             r"texts?|log|calendar|reviews?|posts?|letters?|card)\b|\bdid i (?:say|mention|write) to\b",
                             re.I)
SAID_HERE_NOTE = ("They're asking what they told you earlier in this conversation: answer from the conversation above, "
                  "in their own figures and words. If it isn't there, say you don't see it in this chat.")


def asks_what_he_said(conversation, prompt: str) -> bool:
    """Pure logic. Whether the words ask what he told her earlier in this chat, with something earlier to read; never
    what he said somewhere else ("in my journal", "to Sam": `_SAID_ELSEWHERE`), which is a record."""
    if not _WHAT_HE_SAID.search(prompt or "") or _SAID_ELSEWHERE.search(prompt or ""):
        return False  # "what did I say in my journal" is the journal's
    said = str(prompt or "").strip()
    return any(getattr(m, "role", "") == "user" and str(getattr(m, "content", "") or "").strip() != said
               for m in getattr(conversation, "messages", None) or [])


def build_chat_request(context, conversation: "Conversation", prompt: str) -> tuple[list[dict], list[dict]]:
    """
    Decides whether `prompt` looks like an action request and builds
    the (messages, tools) pair a caller hands to `core.chat_worker.ChatWorker`
    — pulled out as its own function (touches only `context`, no Qt) so
    `tests/live_model_check.py` (the golden-set live-model regression
    script, milestone 5.11) exercises this exact decision logic
    against the real Ollama server, not a hand-copied reimplementation
    that could quietly drift from what production actually does.

    `conversation` supplies the bounded history sent alongside `prompt`
    (2026-07-14 aesthetic pass part 5) — pass a conversation with no
    prior messages (a fresh one) for a "no history yet" first turn, same
    as before this pass. `messages` still ends with the current turn's
    `prompt` (raw for an action request, grounded-with-reference-material
    for an information question) as the final user message — history
    entries are the plain, human-readable text as actually
    displayed/stored, never a past turn's grounded/augmented version, so
    old retrieval material doesn't pile up turn after turn.

    `looks_like_teaching_request()` (2026-09-10) is checked BEFORE
    action-matching and, if it fires, action-matching is skipped
    entirely — an explicit "teach me how to add a mission" must never
    be treated as a literal request to execute `add_mission`. Teaching
    requests still get grounded material from `context.device_help`
    (reusing self-knowledge's existing retrieval), just with
    `_TEACHING_INSTRUCTION` framing instead of `GROUNDING_INSTRUCTION`,
    and — like any other info question — never get tools attached.
    Both checks ask her tool registry whether the question is about her
    (`about_mia`): "how do I tie a bowline?" or "teach me about solar
    power" is about the world, so it gets her tools, with a line telling her
    to explain, not act.
    A short follow-up to a tool's answer ("and what about corn?") brings the tools of the question it follows
    (core/conversation_state.followed_question), with a line saying which question; a lookup it runs gets the
    follow-up's words in its "question" (core/assistant_actions._with_follow_up).
    The turn is noted as a follow-up, with the question it follows, for the lookup and the tool it settles on.
    The turn's note names the tools the followed question brought, the only lookups its words may go to.
    A chat in a project (core/conversation_manager.ChatProject) has the project's name, instructions and files' text added to its system message (project_note).
    What fell out of the history window is named in the system message, the messages on what's asked now among them
    (core/conversation_state.earlier_topics with the prompt, D-026). A question about what he told her in this chat
    (`asks_what_he_said`) is offered no tools and is told to answer from the chat (`SAID_HERE_NOTE`), with his own
    earlier words on it quoted (core/conversation_state.said_about).
    A plan or a breakdown asked for (`asks_for_plan`) gets `PLAN_NOTE`: the whole plan now, assumptions said,
    nothing saved unasked (D-031, D-032); with nothing asked to be saved (`plan_only`), no tool that changes records
    is offered but the plan's own draft (`PLAN_DRAFT_TOOLS`).
    """
    mode = getattr(conversation, "mode", COMPANION) if conversation is not None else COMPANION
    if mode in PERSONAL_MODES or getattr(conversation, "journal", False):
        return _build_personal_request(context, conversation, prompt, mode)

    is_teaching_request = looks_like_teaching_request(prompt, context)
    # "When did I last change it?": what "it" means, from the conversation (DEC-0052 step 4), so the
    # right tools come along and the model is told.
    from core.conversation_state import agreed_to, what_it_means

    from core.conversation_state import follow_up_question, followed_question  # noqa: F401 - used below

    meant = what_it_means(context, conversation, prompt)
    agreed = agreed_to(conversation, prompt)  # "yes" to her own offer: its tools come along
    routed = f"{prompt} ({meant})" if meant else prompt
    if agreed:
        routed = agreed if not meant else f"{agreed} ({meant})"
    # "And what about corn?" after a tool's answer: the tools of the question it follows come along
    follows = None if (agreed or is_teaching_request) else followed_question(context, conversation, prompt)
    if follows:
        routed = f"{follows} {prompt}"
    from core.conversation_state import set_turn_follow_up

    follow_tools = [a.name for a in context.assistant_actions.matching_actions(follows, context)] \
        if follows and context.assistant_actions is not None else []
    set_turn_follow_up(prompt, follow_up_question(prompt, follows) if follows else "", follows or "", follow_tools)
    matched_actions = (
        context.assistant_actions.matching_actions(routed, context)
        if context.assistant_actions is not None and not is_teaching_request
        and not looks_like_how_to_question(prompt, context)
        and not _describes_her(context, prompt)
        else []
    )
    is_action_request = bool(matched_actions)
    # Only a question about using MIA (or a teach-me request) gets her reference material.
    is_help_question = not is_action_request and (is_teaching_request or looks_like_how_to_question(prompt, context))

    llm_prompt = prompt
    if not is_action_request and context.device_help is not None:
        # The offline reference packs (first aid, repair guides...) still come along when they match,
        # as help to draw on; only a how-to question about MIA is held to her own docs.
        # A question about herself is answered from her own records (core/self_knowledge.py): help pages that
        # only share a word with it were being read back as her plans and her abilities.
        hers = not is_help_question and _from_her_records(context, prompt)
        grounded = NO_MATERIAL_PREFIX if hers else context.device_help.build_grounded_prompt(prompt)
        if is_help_question or not grounded.startswith(NO_MATERIAL_PREFIX):
            llm_prompt = grounded

    history = trim_history(conversation.messages) if conversation is not None else []
    system = build_system_message(context, is_action_request, is_teaching_request, prompt, is_help_question)
    if conversation is not None and not is_action_request:  # what fell out of the window (DEC-0052 step 4)
        from core.conversation_state import earlier_topics

        earlier = earlier_topics(conversation.messages, len(history), prompt)
        if earlier:
            system += "\n\n" + earlier
    if is_action_request and prompt.lower().strip().startswith((*_WORLD_PREFIXES, *_TEACH_LEADS)) and not agreed:
        # "How do I start a fire without matches?" went to her tools as a question about the world: she explains,
        # and changes nothing unless they ask her to.
        system += ("\n\nThey asked how to do something: explain how, from what you know and the tools' answers. "
                   "Don't add, log or change anything for them unless they ask you to.")
    if asks_for_plan(prompt) and not agreed:
        system += "\n\n" + PLAN_NOTE  # the whole plan now, assumptions said, nothing saved unasked (D-031, D-032)
    if agreed:
        system += (f"\n\nThey just said yes to your question “{agreed}”. Do exactly that now with the matching "
                   "tool; if it needs a detail you don't have, ask for it.")
    if meant:
        system += (f"\n\nIn their message, “it” or “that” most likely means {meant} (the last of their things "
                   "named in this conversation); if that doesn't fit, ask which they mean.")
    if follows and is_action_request:
        system += (f"\n\nTheir message follows up on their question “{follows}”: answer it with the same tool as "
                   f"before, passing their words as “{follow_up_question(prompt, follows)}”, never the tool's own "
                   "description. Never work a number out yourself.")
    learned = getattr(context, "failures", None)
    said = learned.phrases_in(prompt) if learned is not None else []
    if said:  # what this person taught MIA they mean (core/failure_log.py)
        system += "\n\nIn this person's own words: " + "; ".join(
            f"“{p['said']}” means {p['meaning'] or p['tool']}" for p in said) + "."
    system += project_note(context, conversation, prompt)  # the project this chat is in: its instructions (2026-12-08)
    said_here = conversation is not None and asks_what_he_said(conversation, prompt)
    if said_here:
        system += "\n\n" + SAID_HERE_NOTE  # what he said is in the chat, never in a records tool (D-026)
        from core.conversation_state import said_about

        found = said_about(conversation.messages, prompt)
        if found:  # his own words on it, found in code and handed over (the model alone had missed them)
            system += "\nWhat they said earlier that bears on it, in their own words:\n" + "\n".join(
                f"- \u201c{s[:300]}\u201d" for s in found)
    messages = [{"role": "system", "content": system}]
    messages.extend({"role": m.role, "content": m.content} for m in history)
    messages.append({"role": "user", "content": llm_prompt})

    tools = []
    if is_action_request and context.assistant_actions is not None and not said_here:
        # Domain-scoped, not the full registry — see
        # core/assistant_actions.py's docstring on why (tool-count
        # scaling has caused real live-model-only interference bugs;
        # matching_actions() attaches only the small always-on set plus
        # whichever domain(s) this prompt's own triggers matched).
        tools = context.assistant_actions.to_ollama_tools(matched_actions)
        if plan_only(prompt):  # a plan asked for, nothing to save: lookups and the plan's own draft only (D-031)
            from core.main_thread import changes_records

            tools = [t for t in tools if not changes_records(t.get("function", {}).get("name", ""))
                     or t.get("function", {}).get("name", "") in PLAN_DRAFT_TOOLS]

    return messages, tools



def build_personal_system_message(context, mode: str, conversation=None, prompt: str = "") -> str:
    """The personal path's system message (Cognitive Extension slice A):
    who MIA is, the human-agency line, what she knows about the user,
    recent private-journal sessions when unlocked, and the one tone line
    for the current mode, with the faith-and-meaning line when the message
    turns there (not when studying or in a game). No help-doc grounding:
    "only answer from the reference material" is the wrong instruction for
    someone venting."""
    from core.talk_it_out import journal_context_block  # local: talk_it_out imports this module

    parts = [IDENTITY + CHARACTER + " " + AGENCY_LINE, build_user_context_block(context, prompt)]
    journal_block = "" if is_study_mode(mode) else journal_context_block(context)
    if journal_block:
        parts.append(journal_block)
    if is_study_mode(mode) and conversation is not None:
        # Textbook tutor: the book's own passages for this turn.
        block = study_block(context, conversation, prompt)
        if block:
            parts.append(block)
    if mode == PERSPECTIVE:
        # Slice B: the facts come from code (core/why_graph.py); the model only phrases them.
        sheet = build_why_sheet(context)
        if sheet.is_empty:
            parts.append(NO_WHY_YET_INSTRUCTION + " Answer in plain conversational text.")
            return "\n\n".join(parts)
        parts.append("The user's reasons and the facts behind them:\n" + sheet.to_text())
    if mode == GAME_MASTER:
        # DEC-0046: the game's names, the loot and the next dungeon come from code; the model only phrases them.
        from core.game_master import game_facts

        parts.append(game_facts(context, prompt, conversation))
    deep = "" if is_study_mode(mode) or mode == GAME_MASTER else deep_line(prompt)
    if deep:  # faith, meaning, morality (the Highest Self, section 7)
        parts.append(deep)
    instruction = MODE_INSTRUCTIONS.get(mode, MODE_INSTRUCTIONS[LISTEN])
    parts.append(instruction + " Answer in plain conversational text.")
    return "\n\n".join(parts)


def _build_personal_request(context, conversation, prompt: str, mode: str) -> tuple[list[dict], list[dict]]:
    """A personal-mode turn (listen / direct / momentum / plan, or any
    journaling). Tools only for a message that starts like a command
    ("add milk to the list" still works mid-journal); a vent that
    mentions the truck must not become a maintenance log."""
    matched_actions = []
    if context.assistant_actions is not None and looks_like_direct_command(prompt):
        matched_actions = context.assistant_actions.matching_actions(prompt, context)

    history = trim_history(conversation.messages) if conversation is not None else []
    if matched_actions:
        system = _IDENTITY_LINE
    else:
        system = build_personal_system_message(context, mode if mode in PERSONAL_MODES else LISTEN, conversation, prompt)
    messages = [{"role": "system", "content": system}]
    messages.extend({"role": m.role, "content": m.content} for m in history)
    messages.append({"role": "user", "content": prompt})
    tools = context.assistant_actions.to_ollama_tools(matched_actions) if matched_actions else []
    return messages, tools


def build_memory_extraction_prompt(user_message: str) -> str:
    """Pure logic — testable without Qt or a real LLM (see tests/test_assistant_chat.py)."""
    return _MEMORY_EXTRACTION_PROMPT_TEMPLATE.format(user_message=user_message)


# Live-model testing found the small model doesn't reliably reply with
# the literal word "NONE" as instructed — it sometimes paraphrases the
# same "nothing to extract" conclusion in a full sentence instead (e.g.
# "There is no new information provided about the user."). Rejecting
# only an exact "NONE" match would let that paraphrase through and get
# stored as if it were a real memory (this happened in testing). This
# is a belt-and-suspenders safety net on top of the prompt's own
# instruction, not a replacement for it — same "don't trust the model
# to follow instructions perfectly" caution as
# core/llm_manager.py's `_looks_like_malformed_tool_call()`.
_NO_FACT_HEDGE_PHRASES = (
    "no new", "nothing new", "no information", "not stated", "not explicitly",
    "does not state", "doesn't state", "no fact", "not mentioned", "is mentioned",
)


def _split_category_and_fact(line: str) -> tuple[str, str]:
    """Pure logic. "Category: Fact" -> (category, fact) once the text
    before the first colon exactly matches a real category
    (case-insensitive, normalized to the real casing); anything else
    -> ("Other", line) with the WHOLE original line preserved as the
    fact — a formatting slip must never cost a real fact, same
    belt-and-suspenders caution as the NONE/hedge detection below."""
    if ":" in line:
        prefix, rest = line.split(":", 1)
        prefix = prefix.strip()
        for category in MEMORY_CATEGORIES:
            if prefix.lower() == category.lower() and rest.strip():
                return category, rest.strip()
    return "Other", line


def parse_extracted_memories(raw_text: Optional[str]) -> list[tuple[str, str]]:
    """
    Pure parsing logic — one (category, fact) pair per non-empty line,
    stripping common bullet/numbering prefixes, dropping a bare "NONE"
    (case-insensitive) line and any line that reads as a hedge/
    explanation rather than a stated fact (see `_NO_FACT_HEDGE_PHRASES`).
    See `_split_category_and_fact()` for how the "Category: Fact" line
    shape is parsed (and how a malformed one degrades safely). Returns
    [] for None/empty input rather than raising, since the LLM backend
    being unreachable is an expected, non-fatal case for a background
    enhancement like this — memory extraction failing should never
    disrupt the actual chat reply already shown to the user.
    """
    if not raw_text:
        return []
    facts = []
    for line in raw_text.splitlines():
        line = line.strip().lstrip("-*•").strip()
        # Strip a leading "1. "/"2) " numbering prefix, if present.
        for index, char in enumerate(line):
            if char.isdigit():
                continue
            if char in ".)" and index > 0:
                line = line[index + 1:].strip()
            break
        if not line or line.strip(".").upper() == "NONE":
            continue
        lowered = line.lower()
        if any(phrase in lowered for phrase in _NO_FACT_HEDGE_PHRASES):
            continue
        facts.append(_split_category_and_fact(line))
    return facts


def build_title_generation_prompt(user_message: str, assistant_message: str) -> str:
    """Pure logic — testable without Qt or a real LLM (see tests/test_assistant_chat.py)."""
    return _TITLE_GENERATION_PROMPT_TEMPLATE.format(user_message=user_message, assistant_message=assistant_message)


_MAX_TITLE_LENGTH = 60


def clean_generated_title(raw_title: Optional[str]) -> Optional[str]:
    """
    Pure cleanup logic — strips surrounding quotes/whitespace and caps
    length (a small model occasionally ignores the "3-6 words"
    instruction and free-associates a whole sentence). Returns None
    (not the default title, not an empty string) for blank/missing
    input, so callers can tell "nothing usable came back" apart from
    "the model deliberately produced a short-but-valid title" without
    re-checking against `core.conversation_manager.DEFAULT_TITLE`
    themselves.
    """
    if not raw_title:
        return None
    cleaned = raw_title.strip().strip("\"'“”").strip()
    if not cleaned:
        return None
    if len(cleaned) > _MAX_TITLE_LENGTH:
        cleaned = cleaned[:_MAX_TITLE_LENGTH].rsplit(" ", 1)[0].rstrip(",.;:")
    return cleaned or None
