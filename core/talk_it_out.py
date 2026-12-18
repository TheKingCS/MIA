"""
core.talk_it_out
===================

Slice A of docs/COGNITIVE_EXTENSION_PROPOSAL.md, "Talk it out": the
glue every chat surface (Home's chat bar, the character panel, the
Assistant module, the phone, the headless voice loop) calls around one
turn, so they all behave the same way.

Before the model (`pre_turn()`):
1. Explicit mode switches are applied to the conversation
   (core/conversation_modes.py): "just listen", "I want to journal",
   "off the record", "back to normal"...
2. A turn that reads the private journal back is marked private, so
   neither the question nor MIA's answer is written to
   conversations.json.
3. The safety floor (core/safety_floor.py) runs. If it fires, the
   caller says its fixed reply and does NOT call the model; when the
   first-aid floor also finds a body in danger (a cut that won't stop),
   its steps come first and the crisis reply after them.

After the reply (`plan_followup()` / `apply_followup()`), exactly one
background LLM job, replacing the old always-extract-memories step:
- journaling: the session is saved to the encrypted private journal
  right away (no model needed), then organized (title, mood, themes,
  summary) and saved again;
- normal conversation: memories are extracted as before;
- off the record, or a private turn: nothing.

Journaled text never becomes an ordinary memory: memories are plain
JSON, and the owner chose an encrypted journal. MIA uses the journal
to support the user through `journal_context_block()` instead, which
only has anything to say while the journal is unlocked.
"""

from __future__ import annotations

import re
import time
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Optional

from core.app_context import AppContext
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.assistant_chat import build_memory_extraction_prompt, parse_extracted_memories
from core.conversation_manager import DEFAULT_TITLE, PRIVACY_JOURNAL, Conversation
from core.conversation_modes import COMPANION, DIRECT, LISTEN, MOMENTUM, PLAN, detect_mode_change
from core.logger import get_logger
from core.passing_mentions import carry_out, detect_offer, is_yes
from core.support_choice import ASK_EVERY_HOURS, HABIT_NOTICE, QUESTION, habit, interpret_answer, remember, remembered, sounds_heavy
from core.private_journal import JournalExchange, JournalLockedError, PrivateJournalEntry
from core.region import region_for
from core.safety_floor import detect_danger, safety_reply, trusted_contact_from
from core.textbook_study import is_study_mode, update_study_target

log = get_logger(__name__)

# "say that again" and the like: her last answer repeated as it was (a hundred-and-sixty-ninth mixed sweep, 2026-12-18:
# each went to the model, which retold it in other words)
_REPEAT = re.compile(r"^\s*(?:hey mia,? )?(?:(?:can|could) you |please )?(?:say (?:that|it) again|repeat (?:that|it|"
                     r"what you said|yourself)|what did you (?:just )?say|come again|one more time)(?:,? please)?"
                     r"\s*[?.!]*\s*$", re.I)

JOURNAL_TITLE = "Journal session"
OFF_RECORD_TITLE = "Off the record"

NOT_SET_UP_NOTICE = (
    "I'm listening. One thing first: your private journal isn't set up yet, so I can't save this "
    "session. You can set it up in Notes under Private Journal, and I'll save from then on."
)

# Phrases that read the private journal back. Shared by pre_turn()
# (to keep the turn out of conversations.json) and the journal tools'
# trigger phrases, so the two can't drift apart.
JOURNAL_READ_PHRASES = (
    "my journal", "journal entries", "journal entry about", "i've been journaling", "ive been journaling",
    "i've been writing about", "have i been writing about", "what have i been writing",
    "what did i journal", "what have i journaled", "when did i last feel", "last time i felt",
    "what's been on my mind", "whats been on my mind", "journal themes",
    # The weekly reflection (core/journal_reflection.py) reads the journal too.
    "how was my week", "reflect on my week", "weekly reflection", "journal reflection",
)


def _looks_like_journal_read(prompt: str) -> bool:
    """Whether what was said asks to read the private journal back (so the turn is marked private and never
    saved).
    """
    text = f" {prompt.lower().replace('’', chr(39))} "
    return any(phrase in text for phrase in JOURNAL_READ_PHRASES)


@dataclass
class PreTurn:
    # Say this and skip the model: the safety floor fired, or the owner
    # said yes to MIA's offer to record something (core/passing_mentions.py).
    """What comes before the model: a fixed reply to say instead of calling it (the safety floor fired, or a yes to an
    offer to record something), or a notice to say first and then carry on.
    """
    fixed_reply: Optional[str] = None
    notice: Optional[str] = None  # say this first, then continue to the model as usual


def _persist(context: AppContext, conversation: Conversation) -> None:
    """Saves the conversation's mode flags, when it's one the conversation store keeps."""
    manager = getattr(context, "conversations", None)
    if manager is not None and manager.get_conversation(conversation.conversation_id) is conversation:
        manager.save()


def _journal_ready(context: AppContext) -> bool:
    """Whether the person has a private journal set up."""
    journal = getattr(context, "private_journal", None)
    return journal is not None and journal.is_set_up()


def pre_turn(context: AppContext, conversation: Conversation, prompt: str) -> PreTurn:
    """Call BEFORE adding the user's message to the conversation, so the
    message itself is stored with the privacy its own words asked for. A
    plain yes is handled here first, in code: to the offer MIA just made
    ("add it" to a plan offered for the calendar, core/plan_mentions.py),
    or to the browser step she just asked about (DEC-0117). "Say that
    again" gets her last answer word for word (`_REPEAT`). Her browser
    hears the message first (not a private journal turn): the only words
    it may type or search for on its own (DEC-0122). After the danger
    check, an emergency happening now (core/first_aid_floor.py) is
    answered in fixed words with the emergency number, before any model;
    his next words in the same emergency go on to the model. An animal in
    danger now (core/animal_floor.py) is answered next the same way, with
    the vet first, and then a danger from the weather or the land with no
    one hurt yet (core/shelter_floor.py: a tornado warning, lost in the
    woods). When the danger check fires and the body is in danger too (a cut that won't
    stop), the first-aid steps come first and the crisis words after.
    Then a sentence that only sounds like an emergency (core/calm_checks.py,
    DEC-0314: a smoking mower, a beeping smoke alarm, a small kitchen cut)
    gets its calm answer, in fixed words.
    Past both, the words are looked at for connections to things started
    weeks ago (core/connections.py), kept to come up naturally later;
    that never changes this turn. A yes to "keep it" or to tracking what
    they did (core/did_it.py) is done here too."""
    result = PreTurn()
    conversation.private_turn = _looks_like_journal_read(prompt)
    # Her browser may type or search for only what the person said (DEC-0117, tightened 2026-11-07).
    hub = getattr(context, "browsers", None)
    if hub is not None and not conversation.private_turn:
        try:
            hub.for_person(context).hear(prompt)
        except Exception:
            log.exception("The browser couldn't hear this turn")

    # "Propose, you confirm": a yes to the offer MIA just made records it;
    # anything else lets the offer go.
    offer, conversation.pending_offer = conversation.pending_offer, None
    if offer is not None and getattr(offer, "shown", False) and not offer.expired() and is_yes(prompt):
        result.fixed_reply = carry_out(context, offer)
        return result
    # A yes to the browser step MIA just asked about (DEC-0117): approved in code, as this person.
    if is_yes(prompt):
        from core.browser import yes_to_waiting

        last = next((m.content for m in reversed(conversation.messages) if m.role == "assistant"), "")
        done = yes_to_waiting(context, last)
        if done is not None:
            result.fixed_reply = done
            return result

    # MIA asked which kind of support last turn (core/support_choice.py).
    awaiting, conversation.awaiting_support = conversation.awaiting_support, False

    change = detect_mode_change(prompt)
    if awaiting:
        chosen = change.mode if change.mode is not None else (interpret_answer(prompt) if change.is_empty else None)
        if chosen is not None:
            if change.mode is None:
                conversation.mode = chosen
                _persist(context, conversation)
            if getattr(context, "config", None) is not None:
                remember(context, chosen)
    if not change.is_empty:
        if change.mode is not None:
            conversation.mode = change.mode
        if change.journal is True and not conversation.journal:
            conversation.journal = True
            conversation.journal_session_id = None  # a fresh entry on the first save
            conversation.journal_start_index = len(conversation.messages)
            conversation.journal_organization = None
            if not _journal_ready(context):
                result.notice = NOT_SET_UP_NOTICE
        elif change.journal is False:
            conversation.journal = False
            conversation.journal_session_id = None
        if change.off_record is not None:
            conversation.off_record = change.off_record
        # A default title would be generated from the first exchange and
        # stored in plain text; a private conversation gets a neutral one.
        if conversation.title == DEFAULT_TITLE and (conversation.journal or conversation.off_record):
            conversation.title = JOURNAL_TITLE if conversation.journal else OFF_RECORD_TITLE
        _persist(context, conversation)

    # Textbook tutor: which book/chapter this study or quiz turn is on.
    if is_study_mode(conversation.mode):
        before = (conversation.study_book_id, conversation.study_chapter)
        notice = update_study_target(context, conversation, prompt)
        if notice and not result.notice:
            result.notice = notice
        if (conversation.study_book_id, conversation.study_chapter) != before:
            _persist(context, conversation)

    if detect_danger(prompt):
        conversation.mode = LISTEN
        _persist(context, conversation)
        from core.child_accounts import is_child

        child = getattr(context, "config", None) is not None and is_child(context)
        result.fixed_reply = safety_reply(trusted_contact_from(context), region_for(context), child=child)
        # a body in danger too ("I cut myself bad and it won't stop"): the first-aid floor's steps first, since seconds
        # count, then the crisis words, so the bleeding is stopped whatever caused it (a sweep of everyday
        # emergencies, 2026-12-10)
        from core import first_aid_floor

        body = first_aid_floor.respond(prompt, conversation.messages, region_for(context))
        if body is not None:
            result.fixed_reply = body + "\n\n" + result.fixed_reply
        if child:
            # Q-0002: a parent who looks after the account is told, who and
            # when only (core/safety_escalation.py). Never blocks the reply.
            from core.person_settings import person_id
            from core.safety_escalation import escalate

            escalate(context, person_id(context))
        return result

    # An emergency happening now (core/first_aid_floor.py, brainstorm 4.2): the emergency number and the first thing
    # to do, in fixed words, before any model; his next words in the same emergency go on to the model.
    from core import first_aid_floor

    emergency = first_aid_floor.respond(prompt, conversation.messages, region_for(context))
    if emergency is not None:
        result.fixed_reply = emergency
        return result
    # An animal in danger now (core/animal_floor.py, an animal emergencies sweep, 2026-12-14): the vet first and the
    # first thing to do, in fixed words, before any model; a person hurt beside it was the floor's just above.
    from core import animal_floor

    animal_emergency = animal_floor.respond(prompt, conversation.messages)
    if animal_emergency is not None:
        result.fixed_reply = animal_emergency
        return result
    # A danger from the weather or the land now, no one hurt yet (core/shelter_floor.py, a weather and outdoor
    # sweep, 2026-12-14): a tornado warning, lightning close, lost in the woods, a car on the tracks.
    from core import shelter_floor

    danger = shelter_floor.respond(prompt, conversation.messages, region_for(context))
    if danger is not None:
        result.fixed_reply = danger
        return result
    # One that only sounds like an emergency (core/calm_checks.py, DEC-0314): a smoking mower, a beeping smoke alarm,
    # a goat pawing the ground. The floors above have already checked anything else said beside it.
    from core import calm_checks

    calm = calm_checks.answer(prompt, region_for(context))
    if calm is not None:
        result.fixed_reply = calm
        return result

    # Connections (core/connections.py, 2026-11-08): a remark that ties into something started weeks ago is kept,
    # to come up naturally later. Past the danger check, so a crisis never feeds it; it never changes this turn.
    from core.connections import notice

    try:
        notice(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't look for connections")

    # "Keep it" after MIA offered to keep a promise, decision, idea or goal set aside (DEC-0054).
    from core.life_notes import answer_offer

    try:
        kept = answer_offer(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't keep the note")
        kept = None
    if kept is not None:
        result.fixed_reply = kept
        return result

    # "Say that again": her last answer word for word, never the model's retelling (sweep 169).
    if _REPEAT.match(prompt or ""):
        last = next((m.content for m in reversed(getattr(conversation, "messages", None) or [])
                     if getattr(m, "role", "") == "assistant" and str(getattr(m, "content", "")).strip()), None)
        if last:
            result.fixed_reply = last
            return result

    # "Add it" after MIA offered to put a plan on the calendar (core/plan_mentions.py).
    from core.plan_mentions import answer_offer as plan_answer

    try:
        planned = plan_answer(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't put the plan on the calendar")
        planned = None
    if planned is not None:
        result.fixed_reply = planned
        return result

    # A yes to MIA's offer to track something they did (core/did_it.py, DEC-0148).
    from core.did_it import answer_offer as track_answer

    try:
        tracked = track_answer(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't track what the person did")
        tracked = None
    if tracked is not None:
        result.fixed_reply = tracked
        return result

    # Where MIA stumbled (core/failure_log.py): what these words say about her
    # last answer; a report or a taught phrase is answered right here.
    from core.failure_log import observe_prompt

    try:
        said = observe_prompt(context, conversation, prompt)
    except Exception:
        log.exception("The failure log couldn't read this turn")
        said = None
    if said is not None:
        result.fixed_reply = said
        return result

    if not awaiting and change.is_empty and _may_ask_support(context, conversation, prompt):
        conversation.support_asked_at = time.time()
        usual = habit(remembered(context))
        if usual is not None:
            # The same choice three times running: use it, say so, don't ask.
            conversation.mode = usual
            _persist(context, conversation)
            result.notice = result.notice or HABIT_NOTICE[usual]
        else:
            conversation.awaiting_support = True
            result.fixed_reply = QUESTION
            return result

    if _offers_allowed(conversation) and getattr(context, "assistant_actions", None) is not None:
        conversation.pending_offer = detect_offer(prompt, context)
    return result


def _may_ask_support(context: AppContext, conversation: Conversation, prompt: str) -> bool:
    """Something heavy said in normal mode, not journaling or private, not
    asked in the last few hours, and the owner hasn't turned it off."""
    from core import person_settings

    if getattr(context, "config", None) is not None and person_settings.get(context, "assistant.ask_support_kind", True) is False:
        return False
    if conversation.mode != COMPANION or conversation.journal or conversation.private_turn:
        return False
    asked = conversation.support_asked_at
    if asked is not None and time.time() - asked < ASK_EVERY_HOURS * 3600:
        return False
    return sounds_heavy(prompt)


_OFFER_MODES = (COMPANION, DIRECT, MOMENTUM, PLAN)


def _offers_allowed(conversation: Conversation) -> bool:
    """Not while MIA is just listening, journaling, off the record,
    tutoring or reading the private journal back."""
    return (conversation.mode in _OFFER_MODES and not conversation.journal and not conversation.off_record
            and not conversation.private_turn)


def with_offer(conversation: Conversation, reply: str) -> str:
    """Call on MIA's plain reply (not when she ran a tool): adds her offer
    to record what the owner just mentioned, if there is one. The offer
    counts for the next turn only if it was actually said."""
    offer = conversation.pending_offer
    if offer is None:
        return reply
    offer.shown = True
    return f"{reply.rstrip()} {offer.question}" if reply.strip() else offer.question


# ---------------------------------------------------------------------------
# Journal sessions
# ---------------------------------------------------------------------------

_MAX_EXCHANGES_FOR_ORGANIZING = 24
_MAX_CHARS_PER_EXCHANGE = 600

_ORGANIZE_PROMPT = (
    "Below is a journal conversation between the user and MIA, their assistant. Organize it for the "
    "user's private journal. Reply in exactly this form, four lines:\n"
    "Title: <3 to 6 words>\n"
    "Mood: <one or two words for how the user seems to feel, in their own terms>\n"
    "Themes: <2 to 4 short themes, comma separated>\n"
    "Summary: <two or three sentences to the user, starting with 'You talked about'>\n"
    "Use only what the user actually said. Don't add advice.\n\n"
    "Conversation:\n{transcript}"
)


def journal_exchanges(conversation: Conversation) -> list[JournalExchange]:
    """The journaling session's messages (from where it started), as journal turns."""
    return [
        JournalExchange(m.role, m.content, m.timestamp)
        for m in conversation.messages[conversation.journal_start_index:]
        if m.privacy == PRIVACY_JOURNAL
    ]


def build_journal_organize_prompt(exchanges: list[JournalExchange]) -> str:
    """Pure logic."""
    lines = []
    for exchange in exchanges[-_MAX_EXCHANGES_FOR_ORGANIZING:]:
        speaker = "User" if exchange.role == "user" else "MIA"
        lines.append(f"{speaker}: {exchange.content[:_MAX_CHARS_PER_EXCHANGE]}")
    return _ORGANIZE_PROMPT.format(transcript="\n".join(lines))


_FIELD = re.compile(r"^\W*(title|mood|themes?|summary)\W*:\s*(.+)$", re.IGNORECASE)


def parse_journal_organization(raw: Optional[str]) -> Optional[dict]:
    """Pure logic. Lenient: the small model adds bullets, bold, quotes.
    None unless at least a title or a summary came back."""
    if not raw:
        return None
    found: dict[str, str] = {}
    for line in raw.splitlines():
        match = _FIELD.match(line.strip())
        if match:
            key = match.group(1).lower().rstrip("s") if match.group(1).lower().startswith("theme") else match.group(1).lower()
            found.setdefault(key, match.group(2).strip().strip("*\"' "))
    if not found.get("title") and not found.get("summary"):
        return None
    themes = [t.strip().strip("*\"' .").lower() for t in found.get("theme", "").split(",")]
    return {
        "title": found.get("title", "")[:60],
        "mood": found.get("mood", "")[:40],
        "themes": [t[:30] for t in themes if t][:5],
        "summary": found.get("summary", "")[:600],
    }


def record_journal_turn(context: AppContext, conversation: Conversation) -> bool:
    """Save the open journal session (encrypted). No model needed, works
    while the journal is locked. False when there's nothing to save or
    no journal to save into."""
    journal = getattr(context, "private_journal", None)
    if journal is None or not journal.is_set_up() or not conversation.journal:
        return False
    exchanges = journal_exchanges(conversation)
    if not exchanges:
        return False
    if conversation.journal_session_id is None:
        conversation.journal_session_id = uuid.uuid4().hex[:12]
    organization = conversation.journal_organization or {}
    entry = PrivateJournalEntry(
        entry_id=conversation.journal_session_id,
        title=organization.get("title") or f"Journal, {date.today().strftime('%B')} {date.today().day}",
        summary=organization.get("summary", ""),
        mood=organization.get("mood", ""),
        themes=list(organization.get("themes", [])),
        exchanges=exchanges,
        conversation_id=conversation.conversation_id,
        created_at=exchanges[0].timestamp[:19] if exchanges[0].timestamp else "",
    )
    try:
        journal.save_entry(entry)
    except Exception:
        log.exception("Couldn't save the journal session.")
        return False
    return True


# ---------------------------------------------------------------------------
# After the reply
# ---------------------------------------------------------------------------

@dataclass
class Followup:
    """The one background job after a reply: extract memories, or organize the journal session; with its prompt and
    conversation.
    """
    kind: str  # "memories" | "journal"
    prompt: str
    conversation_id: str


def plan_followup(context: AppContext, conversation: Conversation, user_message: str) -> Optional[Followup]:
    """What background LLM job (if any) to run after a normal reply.
    Journaling also saves the session right here, before the model
    organizes it, so nothing is lost if the model never answers."""
    if conversation.off_record or conversation.private_turn:
        return None
    if conversation.journal:
        if not record_journal_turn(context, conversation):
            return None
        return Followup("journal", build_journal_organize_prompt(journal_exchanges(conversation)), conversation.conversation_id)
    if getattr(context, "user_memories", None) is None:
        return None
    return Followup("memories", build_memory_extraction_prompt(user_message), conversation.conversation_id)


def apply_followup(context: AppContext, conversation: Conversation, followup: Followup, raw: Optional[str]) -> None:
    """Applies the background job's result: memories go into what MIA remembers (with their category and source,
    marked inferred: the model drew them out, he didn't say them), or
    the journal session's title, mood, themes and summary update its encrypted entry.
    """
    if followup.kind == "memories":
        if context.user_memories is None:
            return
        for category, fact in parse_extracted_memories(raw):
            context.user_memories.add_memory(fact, category=category, source_conversation_id=followup.conversation_id,
                                             how="inferred")  # the model drew it out; he didn't say "remember"
        return
    organization = parse_journal_organization(raw)
    if organization is not None and conversation.journal:
        conversation.journal_organization = organization
        record_journal_turn(context, conversation)


def after_fixed_reply(context: AppContext, conversation: Conversation) -> None:
    """After the safety floor's fixed reply: keep an open journal session
    current. Never extracts memories from a message like that."""
    if conversation.journal and not conversation.off_record:
        record_journal_turn(context, conversation)


# ---------------------------------------------------------------------------
# Using the journal to support the user
# ---------------------------------------------------------------------------

_CONTEXT_ENTRIES = 3


def _entry_date(entry: PrivateJournalEntry) -> str:
    """A journal entry's date in words ("October 18")."""
    try:
        parsed = datetime.fromisoformat(entry.created_at)
    except ValueError:
        return entry.created_at[:10]
    return f"{parsed.strftime('%B')} {parsed.day}"


def journal_context_block(context: AppContext) -> str:
    """Recent journal sessions for the personal-mode system prompt.
    Empty unless the journal is unlocked: locked means unreadable, MIA
    included."""
    journal = getattr(context, "private_journal", None)
    if journal is None or not journal.is_unlocked():
        return ""
    try:
        entries = journal.all_entries()[:_CONTEXT_ENTRIES]
    except JournalLockedError:
        return ""
    if not entries:
        return ""
    lines = []
    for entry in entries:
        detail = "; ".join(part for part in (
            f"mood: {entry.mood}" if entry.mood else "",
            f"themes: {', '.join(entry.themes)}" if entry.themes else "",
        ) if part)
        lines.append(f"- {_entry_date(entry)}, {entry.title}" + (f" ({detail})" if detail else ""))
    return (
        "Recent sessions from the user's private journal (for context; mention them only if it helps):\n"
        + "\n".join(lines)
    )


# ---------------------------------------------------------------------------
# Assistant tools: reading the journal back
# ---------------------------------------------------------------------------

def _journal_unavailable(context: AppContext) -> Optional[str]:
    """Why the journal can't be read, in words (not set up, or locked), or None when it can."""
    journal = getattr(context, "private_journal", None)
    if journal is None or not journal.is_set_up():
        return "You haven't set up a private journal yet. You can do that in Notes under Private Journal."
    if not journal.is_unlocked():
        return "Your private journal is locked. Unlock it in Notes under Private Journal, then ask me again."
    return None


def _describe(entry: PrivateJournalEntry) -> str:
    """A journal entry in a sentence: when, its title, and its summary (or the start of what was said)."""
    body = entry.summary or (entry.user_text[:160] + ("…" if len(entry.user_text) > 160 else ""))
    return f"On {_entry_date(entry)} ({entry.title}): {body}"


def _action_read_private_journal(context: AppContext, arguments: dict) -> str:
    """Assistant tool `read_private_journal`: the newest three entries (or those about a topic), only while
    the journal is unlocked; says how many more there are.
    """
    problem = _journal_unavailable(context)
    if problem:
        return problem
    query = str(arguments.get("query") or "").strip()
    entries = context.private_journal.search(query) if query else context.private_journal.all_entries()
    if not entries:
        return f"I didn't find anything in your journal about {query}." if query else "Your private journal is empty so far."
    shown = entries[:3]
    more = f" There are {len(entries) - 3} more." if len(entries) > 3 else ""
    return " ".join(_describe(e) for e in shown) + more


def _action_get_journal_themes(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_journal_themes`: how often the person journaled in the last N days (30 by
    default), the four commonest themes and the moods they described.
    """
    problem = _journal_unavailable(context)
    if problem:
        return problem
    days = int(arguments.get("days") or 30)
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    entries = [e for e in context.private_journal.all_entries() if e.created_at >= cutoff]
    if not entries:
        return f"You haven't journaled in the last {days} days."
    themes = Counter(t for e in entries for t in e.themes).most_common(4)
    moods = [e.mood for e in entries if e.mood][:4]
    parts = [f"In the last {days} days you journaled {len(entries)} time{'s' if len(entries) != 1 else ''}."]
    if themes:
        parts.append("What came up most: " + ", ".join(f"{t} ({n})" for t, n in themes) + ".")
    if moods:
        parts.append("How you described feeling: " + ", ".join(moods) + ".")
    return " ".join(parts)


def register_journal_actions(registry: AssistantActionRegistry) -> None:
    """Registers the two private-journal tools with the Assistant's registry."""
    registry.register(AssistantAction(
        name="read_private_journal", domain="private_journal",
        description=(
            "Read back the user's private journal (sessions they journaled by talking with MIA), newest first, "
            "optionally only entries about a topic."
        ),
        parameters={"type": "object", "properties": {
            "query": {"type": "string", "description": "Topic to look for, e.g. 'work' or 'debt'. Leave out for the latest."},
        }, "required": []},
        handler=_action_read_private_journal,
        trigger_phrases=JOURNAL_READ_PHRASES,
    ))
    registry.register(AssistantAction(
        name="get_journal_themes", domain="private_journal",
        description="What the user has been journaling about lately: how often, the most common themes, and moods.",
        parameters={"type": "object", "properties": {
            "days": {"type": "integer", "description": "How many days back. Default 30."},
        }, "required": []},
        handler=_action_get_journal_themes,
        trigger_phrases=("what have i been writing", "what's been on my mind", "whats been on my mind", "journal themes",
                         "what have i been journaling", "what have i journaled"),
    ))


__all__ = [
    "COMPANION", "PreTurn", "Followup", "pre_turn", "plan_followup", "apply_followup", "after_fixed_reply",
    "record_journal_turn", "journal_context_block", "register_journal_actions",
    "build_journal_organize_prompt", "parse_journal_organization", "JOURNAL_READ_PHRASES",
]
