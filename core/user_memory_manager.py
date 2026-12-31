"""
core.user_memory_manager
===========================

Persistent facts MIA has learned about the user over the course of
conversations — 2026-07-14 aesthetic pass part 5 (docs/ROADMAP.md), at
the user's explicit request: "an ability to review and delete... see
the AI's stored memories about the user and keep or delete them." Same
persisted-JSON pattern as core/mission_manager.py: data/user_memories.json,
a dataclass with to_dict/from_dict, a manager class wrapping load/save.

Memories are extracted from a conversation by the LLM itself (see
core/assistant_chat.py's `build_memory_extraction_prompt()`/
`parse_extracted_memories()`) — this manager only stores/serves them,
it never talks to the LLM directly, same separation as
core/device_help_manager.py not owning retrieval-vs-generation itself.

`add_memory()` silently no-ops (returns None) on a near-duplicate of an
existing memory — deliberately simple, case-insensitive exact-text
matching (not fuzzy/semantic dedup, which would need embeddings this
project has already decided against building for a much bigger corpus
in core/device_help_manager.py's own docstring) rather than letting the
same fact accumulate a new row every time it comes up again in
conversation.

**2026-09-10 "Memory Palace"**: categorization, not a rename — VISION.md
asks for "categorized, interconnected memory... replacing today's flat
UserMemory list," but a full rename would touch 10 real call sites
across the live GUI and headless Core conversation flows for zero
functional gain. The real substance (flat -> categorized) is delivered
by adding a real `category` field instead: `core.assistant_chat`'s
memory-extraction prompt now asks the LLM for a category per fact
(`Category: Fact` per line), and `add_memory()` stores it, falling back
to "Other" for anything unrecognized so a formatting slip never loses
a real fact.

**"Interconnected" memories, also 2026-09-10**: `related_memories()`
below — deliberately a pure, on-demand, UNPERSISTED computation, not a
new `related_memory_ids` field with LLM-inferred links written at
extraction time. That richer design was considered and set aside: it
would need a new async LLM call wired into all 4 real memory-extraction
call sites (mirroring the existing conversation-title-generation
worker) for real added latency/complexity, whereas a simple keyword-
overlap score over the already-small memory store — the exact same
"don't build a heavier retrieval stack than this corpus needs"
reasoning `core.device_help_manager`'s own docstring already applies to
doc retrieval — delivers the real substance (memories connect to each
other, discoverable in `gui/user_memory_dialog.py`) with no schema
change and no new I/O. A fuller graph/tree *visualization* is real,
separate UI scope, not attempted here.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

from core import life_events

import json
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from core.app_context import AppContext
from core.at_rest import open_text, seal_line
from core.logger import get_logger
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_USER_MEMORIES_FILE = _DATA_DIR / "user_memories.json"
_CORRECTIONS_FILE = "memory_corrections.jsonl"  # beside the memories: category and age only
CORRECTED_WITHIN = 14  # days: a memory changed this soon after she kept it was kept wrong

MEMORY_CATEGORIES = [
    "Family", "Programming", "Fitness", "Fishing", "Projects", "Travel",
    "Cooking", "Finance", "Pets", "Education", "Work",
    # 2026-09-27, Cognitive Extension slice A: what the user values, why
    # they're doing what they do, what they keep running into, and what
    # they've pulled off. The raw material "Remember Why" (slice B) and
    # everyday support draw on.
    "Values", "Goals & Reasons", "Struggles & Patterns", "Wins",
    "Other",
]


@dataclass
class UserMemory:
    """One thing MIA remembers about the person: the text, when, the conversation it came from, and its category
    (MEMORY_CATEGORIES). How it's known (DEC-0281): `source` (where it came from: "conversation:<id>", "card" for an
    approved card, "" for a memory kept before this), `how` (said, observed, inferred or computed), `confirmed_at`
    (when he said yes to it), and `holds_from` / `holds_until` (when it's true: "I used to live in…" isn't a
    contradiction).
    """
    memory_id: str
    text: str
    created_at: str = ""
    source_conversation_id: Optional[str] = None
    category: str = "Other"  # one of MEMORY_CATEGORIES — "Other" for pre-Memory-Palace records too
    source: str = ""
    how: str = "said"
    confirmed_at: str = ""
    holds_from: str = ""
    holds_until: str = ""

    def to_dict(self) -> dict:
        """The memory as saved in user_memories.json, with how it's known."""
        return {
            "memory_id": self.memory_id,
            "text": self.text,
            "created_at": self.created_at,
            "source_conversation_id": self.source_conversation_id,
            "category": self.category,
            "source": self.source,
            "how": self.how,
            "confirmed_at": self.confirmed_at,
            "holds_from": self.holds_from,
            "holds_until": self.holds_until,
        }

    @staticmethod
    def from_dict(data: dict) -> "UserMemory":
        """A memory from its saved dict; missing fields take their defaults (Other for older ones; an older memory's
        source reads as unknown and its how as said, never guessed)."""
        return UserMemory(
            memory_id=data.get("memory_id", uuid.uuid4().hex[:10]),
            text=data.get("text", ""),
            created_at=data.get("created_at", ""),
            source_conversation_id=data.get("source_conversation_id"),
            category=data.get("category", "Other"),
            source=str(data.get("source") or ""),
            how=str(data.get("how") or "said"),
            confirmed_at=str(data.get("confirmed_at") or ""),
            holds_from=str(data.get("holds_from") or ""),
            holds_until=str(data.get("holds_until") or ""),
        )


def is_duplicate_memory(text: str, existing_texts: list[str]) -> bool:
    """Pure logic — testable without touching the filesystem. Case/whitespace-insensitive exact match."""
    normalized = text.strip().lower()
    return any(normalized == existing.strip().lower() for existing in existing_texts)


# 2026-09-10 "Memory Palace" cross-linking. Word-overlap scoring, same
# shape as core.device_help_manager.score_chunk() but independently
# owned — a different domain, not something this module should import
# from (same "modules never share private logic" precedent
# modules/garage/module.py and modules/property/module.py already
# follow for their own independently-owned task_needs_attention()).
_WORD_RE = re.compile(r"[a-zA-Z0-9]+")

# The standard short stopword list PLUS "user"/"users" — a real,
# corpus-specific quirk, not general-English noise: core.assistant_chat's
# own memory-extraction prompt explicitly instructs the LLM to always
# say "the user" instead of he/she/his/her, so that word is a universal
# false-positive overlap across EVERY memory in this specific corpus.
_RELATED_MEMORY_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "has", "have", "had",
    "to", "of", "in", "on", "and", "or", "for", "with", "about", "at", "as", "user", "users",
}


def _related_memory_words(text: str) -> set[str]:
    """Lowercase, stopword-stripped words — the "does this overlap at
    all" half of the score."""
    return {w.lower() for w in _WORD_RE.findall(text)} - _RELATED_MEMORY_STOPWORDS


def _related_memory_proper_nouns(text: str) -> set[str]:
    """Words that were capitalized in the ORIGINAL text — a cheap, real
    proxy for "shared proper noun" (a person's name, a place), not
    "shared generic word." Lowercased for comparison since two mentions
    of the same name could differ in surrounding case."""
    return {w.lower() for w in _WORD_RE.findall(text) if w[:1].isupper()} - _RELATED_MEMORY_STOPWORDS


def _related_memory_score(a: "UserMemory", b: "UserMemory") -> int:
    """Shared generic words count once each; shared proper nouns count
    double — the same "give the stronger signal extra weight" idea
    core.device_help_manager.score_chunk()'s heading-match doubling
    already establishes, adapted to this corpus's own real signal
    (names) rather than doc headings."""
    shared_words = _related_memory_words(a.text) & _related_memory_words(b.text)
    shared_proper_nouns = _related_memory_proper_nouns(a.text) & _related_memory_proper_nouns(b.text)
    return len(shared_words) + 2 * len(shared_proper_nouns)


# A single shared generic word (score 1) is too weak to call "related" —
# real MIA memories are short, single-sentence facts, so one incidental
# shared word (e.g. both happen to say "named") isn't a meaningful
# connection. A single shared proper noun alone (score 2) already
# clears this — the threshold is what lets proper-noun overlaps qualify
# without needing to hand-blacklist individual generic words.
_RELATED_MEMORY_MIN_SCORE = 2


def related_memories(target: "UserMemory", all_memories: list["UserMemory"], limit: int = 3) -> list["UserMemory"]:
    """Pure logic — testable without touching the filesystem. Other
    memories that share enough real signal (see _related_memory_score())
    with `target`, highest-scoring first, `target` itself excluded."""
    scored = [
        (_related_memory_score(target, other), other)
        for other in all_memories
        if other.memory_id != target.memory_id
    ]
    scored = [(score, other) for score, other in scored if score >= _RELATED_MEMORY_MIN_SCORE]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [other for _, other in scored[:limit]]


# What I Used (DEC-0029, ALICE pick 1, 2026-10-17): a turn gets the
# memories that matter to what was asked, not simply the newest ones.
# The same word-overlap signal as related_memories(), against the
# person's message: the question words people ask with are dropped, a
# plural matches its singular, and a capitalized word in the memory (a
# name, a place) counts double, since people rarely capitalize when they
# type a question.
_QUESTION_STOPWORDS = _RELATED_MEMORY_STOPWORDS | {
    "what", "whats", "when", "where", "who", "why", "how", "which", "do", "does", "did", "can", "could",
    "would", "should", "will", "i", "im", "me", "my", "mine", "you", "your", "it", "its", "this", "that",
    "there", "these", "those", "we", "our", "us", "they", "them", "their", "he", "she", "him", "her", "his",
    "hers", "not", "no", "yes", "so", "but", "if", "then", "just", "get", "got", "know", "tell", "please",
    "mia", "hey", "hi", "hello", "thanks", "thank", "s", "t", "up", "out", "from", "by", "any", "some",
}


def _stem(word: str) -> str:
    """A word without a plural s (not "ss", not short words), for matching questions to memories."""
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def _question_words(text: str) -> set[str]:
    """The meaningful words in a question, stemmed, stopwords left out."""
    return {_stem(w.lower()) for w in _WORD_RE.findall(text)} - _QUESTION_STOPWORDS


def memory_relevance(prompt: str, memory: "UserMemory") -> int:
    """Pure logic. How much a memory has to do with what was asked."""
    asked = _question_words(prompt)
    if not asked:
        return 0
    words = _question_words(memory.text)
    names = {_stem(w) for w in _related_memory_proper_nouns(memory.text)} - _QUESTION_STOPWORDS
    return len(asked & words) + len(asked & names)


def relevant_memories(prompt: str, memories: list["UserMemory"], limit: int = 8) -> list["UserMemory"]:
    """Pure logic. The memories that match what was asked, best first
    (newest first on a tie); empty when nothing matches."""
    scored = [(memory_relevance(prompt, m), m.created_at, m) for m in memories]
    scored = [t for t in scored if t[0] > 0]
    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    return [m for _s, _c, m in scored[:limit]]


# ------------------------------------------------------------------
# Memory Palace: graph/tree visualization (2026-09-14)
# ------------------------------------------------------------------
#
# docs/VISION.md flagged this as the one piece of "interconnected
# memory" deliberately NOT attempted in the 2026-09-10 pass —
# related_memories() proved the underlying relation was worth having
# (a "Related:" line in gui/user_memory_dialog.py), but never grouped
# memories into a real visual structure. This reuses related_memories()
# unchanged (unlimited, not its own display-oriented default limit=3)
# rather than inventing a second relation computation.
#
# No QTreeWidget anywhere in this codebase (checked before adding
# one) — every existing hierarchical screen (e.g.
# modules/classroom/module.py's Subjects->Courses->Lessons) is a
# QStackedWidget drill-down or a flat QListWidget, so the render side
# (gui/memory_connections_dialog.py) draws this tree as nested,
# indented cards instead of reaching for an unprecedented widget type.
# The DATA shape here is still a real tree (MemoryTreeNode.children),
# not a flat list dressed up with indentation — the UI just renders it
# recursively rather than via a dedicated tree control.


@dataclass
class MemoryTreeNode:
    """A memory with the memories that grew from it, for the Memory Palace's tree."""
    memory: "UserMemory"
    children: list["MemoryTreeNode"]


def _tree_size(node: "MemoryTreeNode") -> int:
    """How many memories a tree node holds, itself included."""
    return 1 + sum(_tree_size(child) for child in node.children)


def _build_tree_node(
    root_id: str, adjacency: dict[str, set[str]], id_to_memory: dict[str, "UserMemory"]
) -> "MemoryTreeNode":
    """Breadth-first walk of `adjacency` from `root_id`, turning a
    symmetric/undirected relation graph into a real rooted tree — each
    memory appears exactly once, as a child of whichever
    already-placed node reaches it first in BFS order."""
    placed = {root_id}
    root = MemoryTreeNode(memory=id_to_memory[root_id], children=[])
    queue = [root]
    while queue:
        node = queue.pop(0)
        for neighbor_id in adjacency[node.memory.memory_id]:
            if neighbor_id in placed:
                continue
            placed.add(neighbor_id)
            child = MemoryTreeNode(memory=id_to_memory[neighbor_id], children=[])
            node.children.append(child)
            queue.append(child)
    return root


def memory_relationship_trees(all_memories: list["UserMemory"]) -> list["MemoryTreeNode"]:
    """Pure logic — testable without touching the filesystem or Qt.
    Builds the full relation graph via related_memories() (symmetric —
    see _related_memory_score()'s own set-intersection math), splits
    it into connected clusters, and roots each cluster as a real tree
    (BFS from the cluster's own highest-degree memory, ties broken by
    original list order — deterministic, not re-sorted by score).
    Isolated memories (no real relation to anything) are excluded —
    there's nothing to visualize a connection for; they still show in
    the existing flat list. Returned largest-tree-first."""
    adjacency: dict[str, set[str]] = {m.memory_id: set() for m in all_memories}
    id_to_memory: dict[str, "UserMemory"] = {m.memory_id: m for m in all_memories}
    for memory in all_memories:
        for other in related_memories(memory, all_memories, limit=len(all_memories)):
            adjacency[memory.memory_id].add(other.memory_id)
            adjacency[other.memory_id].add(memory.memory_id)

    order = {m.memory_id: i for i, m in enumerate(all_memories)}
    visited: set[str] = set()
    trees: list[MemoryTreeNode] = []
    for memory in all_memories:
        if memory.memory_id in visited or not adjacency[memory.memory_id]:
            continue

        component_ids: set[str] = set()
        queue = [memory.memory_id]
        while queue:
            current = queue.pop(0)
            if current in component_ids:
                continue
            component_ids.add(current)
            queue.extend(adjacency[current] - component_ids)
        visited |= component_ids

        root_id = max(component_ids, key=lambda mid: (len(adjacency[mid]), -order[mid]))
        trees.append(_build_tree_node(root_id, adjacency, id_to_memory))

    trees.sort(key=_tree_size, reverse=True)
    return trees


HOW = ("said", "observed", "inferred", "computed")  # how a belief is known (DEC-0173, DEC-0281)


class UserMemoryManager:
    """What MIA remembers about the person (user_memories.json in their folder, written through atomic_write_text so
    undo can restore it). The model suggests memories; this only keeps and serves them, and every correction the
    person makes is noted for MIA's memory-quality loop. Each memory says how it's known (`EPISTEMIC`, DEC-0281).
    """
    # How each memory is known (DEC-0173 G3, DEC-0281): its source, when, how, and when he confirmed it.
    EPISTEMIC = {"record": UserMemory, "source": "source", "at": "created_at", "how": "how", "checked": "confirmed_at"}

    def __init__(self, context: AppContext, data_dir: Optional[Path] = None) -> None:
        # Whose data: a person's own folder (core/personal_data.py), or the
        # shared data/ folder by default.
        """Points at the person's file (data/ by default) and loads it."""
        self.data_dir = Path(data_dir) if data_dir is not None else _USER_MEMORIES_FILE.parent
        self._user_memories_file = self.data_dir / _USER_MEMORIES_FILE.name if data_dir is not None else _USER_MEMORIES_FILE
        self.context = context
        self._memories: list[UserMemory] = []
        self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Reads the memories; a damaged file is logged, reported (notify_data_corruption) and starts empty. The file is sealed on disk (DEC-0126); open_text reads it sealed or plain, and one that won't open is
        copied aside first and counts as damaged (never stopping MIA from starting)."""
        if not self._user_memories_file.exists():
            self._memories = []
            return
        try:
            raw = json.loads(open_text(self._user_memories_file))
            self._memories = [UserMemory.from_dict(d) for d in raw]
        except (ValueError, OSError):  # ValueError: bad JSON, or a sealed file that won't open (copied aside)
            log.exception("Failed to load user_memories.json — starting with an empty list.")
            notify_data_corruption(self.context, "user_memories.json")
            self._memories = []

    def _save(self) -> None:
        """Writes every memory atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._user_memories_file,
            json.dumps([m.to_dict() for m in self._memories], indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def all_memories(self) -> list[UserMemory]:
        """Newest first — matches the conversation list's own ordering convention."""
        return sorted(self._memories, key=lambda m: m.created_at, reverse=True)

    @life_events.on_change("memory_added", "a memory", "memory", named=False)
    def add_memory(
        self, text: str, category: str = "Other", source_conversation_id: Optional[str] = None,
        source: str = "", how: str = "said", confirmed: bool = False,
    ) -> Optional[UserMemory]:
        """Keeps a new memory (an unknown category becomes Other); None for empty text or a near-duplicate of one already
        kept. `source` and `how` say how it's known (a conversation's memory defaults to its id); `confirmed` when he
        said yes to keeping it.
        """
        text = text.strip()
        if not text:
            return None
        if is_duplicate_memory(text, [m.text for m in self._memories]):
            return None
        memory = UserMemory(
            memory_id=uuid.uuid4().hex[:10],
            text=text,
            created_at=datetime.now().isoformat(timespec="seconds"),
            source_conversation_id=source_conversation_id,
            category=category if category in MEMORY_CATEGORIES else "Other",
            source=source or (f"conversation:{source_conversation_id}" if source_conversation_id else ""),
            how=how if how in HOW else "said",
            confirmed_at=datetime.now().isoformat(timespec="seconds") if confirmed else "",
        )
        self._memories.append(memory)
        self._save()
        log.info("User memory added: '%s'", text)
        return memory

    def get_memory(self, memory_id: str) -> Optional[UserMemory]:
        """The memory with this id, or None."""
        return next((m for m in self._memories if m.memory_id == memory_id), None)

    @life_events.on_change("memory_updated", "a memory", "memory", named=False)
    def update_memory(self, memory_id: str, text: str) -> UserMemory:
        """Corrects a memory's text (noted as a correction when it changes), now his own words and confirmed;
        ValueError when it's gone or empty."""
        memory = self.get_memory(memory_id)
        if memory is None:
            raise ValueError(f"No memory with id '{memory_id}'.")
        if not text.strip():
            raise ValueError("A memory needs some words.")
        if memory.text != text.strip():
            self._note_correction(memory, "edited")
        memory.text = text.strip()
        memory.how = "said"  # his own words now, and confirmed by fixing it (DEC-0290's page shows both)
        memory.confirmed_at = datetime.now().isoformat(timespec="seconds")
        self._save()
        return memory

    @life_events.on_change("memory_removed", "a memory", "memory", named=False)
    def delete_memory(self, memory_id: str) -> None:
        """Forgets a memory for good (noted as a correction, which keeps only its category and age). Forgetting can't
        be undone (Zac, 2026-12-30: "Erase it everywhere"; memory.forget is irreversible, core/action_effects.py): the
        save itself is kept out of the undo log, and the copies of the memories file that held this one, in "undo
        that" and in the lasting history (core/change_history.erase), go too, so no undo and no new backup brings
        its words back. Only this memory's copies: memories forgotten before are left as they are."""
        from core.undo_log import outside_undo

        memory = self.get_memory(memory_id)
        if memory is not None:
            self._note_correction(memory, "deleted")
        self._memories = [m for m in self._memories if m.memory_id != memory_id]
        with outside_undo():
            self._save()
        if memory is not None:
            self._erase_copies([memory])

    def _erase_copies(self, gone: list) -> None:
        """The copies of the memories file that held these forgotten memories go, from "undo that" and from the
        lasting history (core/change_history.erase), so no undo and no new backup brings their words back."""
        from core import change_history

        undo = getattr(self.context, "undo", None)
        for memory in gone:
            if undo is not None:
                undo.erase(self._user_memories_file, [memory.memory_id])
            change_history.erase(self.data_dir / change_history.FOLDER, self._user_memories_file, memory.memory_id,
                                 memory.text)

    # ------------------------------------------------------------------
    # Corrections (the memory.quality loop, core/loops.py)
    # ------------------------------------------------------------------

    def _note_correction(self, memory: UserMemory, how: str) -> None:
        """A memory under CORRECTED_WITHIN days old, edited or deleted: a judgment of what she kept.
        Kept beside the memories, with its category and age only, never its words. Each line is sealed as it's written (seal_line, WP-04)."""
        try:
            kept = datetime.fromisoformat(memory.created_at)
        except ValueError:
            return
        if datetime.now() - kept > timedelta(days=CORRECTED_WITHIN):
            return
        line = {"at": datetime.now().isoformat(timespec="seconds"), "how": how, "category": memory.category,
                "kept_at": memory.created_at}
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            with open(self.data_dir / _CORRECTIONS_FILE, "a", encoding="utf-8") as out:
                out.write(seal_line(out.name, json.dumps(line)) + "\n")
        except OSError:
            log.exception("Couldn't note a memory correction.")

    def corrections(self, days: int = 30) -> list[dict]:
        """Memories corrected soon after she kept them, in the last `days`. Its sealed lines open through open_text (WP-04)."""
        since = (datetime.now() - timedelta(days=days)).isoformat(timespec="seconds")
        try:
            lines = open_text(self.data_dir / _CORRECTIONS_FILE).splitlines()
        except OSError:
            return []
        out = []
        for line in lines:
            try:
                found = json.loads(line)
            except ValueError:
                continue
            if found.get("at", "") >= since:
                out.append(found)
        return out

    def clear_all(self) -> None:
        """Forgets every memory, for good like `delete_memory`: the save is kept out of the undo log and every copy
        of the memories file that held them goes (`_erase_copies`)."""
        from core.undo_log import outside_undo

        gone, self._memories = list(self._memories), []
        with outside_undo():
            self._save()
        self._erase_copies(gone)
