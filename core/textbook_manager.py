"""
core.textbook_manager
========================

The textbook tutor's library (2026-09-28): "a feature where MIA gets
textbooks that can be added to her that she can reference to help
educate the user on subjects of their choice... understand it and
assist a user in understanding it."

Adding a book copies it into the textbooks folder (sibling of `data/`,
like `reference_library/`: books can be large, and `data/` is what the
backup copies wholesale), reads its text page by page
(core/document_text.py), finds its chapters, and splits it into
passages that remember their page. Questions are answered from the
passages that best match, so the tutor can always say which page it's
reading from.

**Retrieval is keyword scoring, not embeddings**, same reasoning as
core/device_help_manager.py: offline, instant on a Pi, and no model to
download. Each query word counts by how rare it is in the book (an
IDF weight), so "breaker" outweighs "the". Good enough for "what does
the book say about GFCI outlets"; a meaning-based index can come later
if real use shows keyword matching missing things.

**Chapters** are lines like "Chapter 3: Branch Circuits" (also Unit,
Lesson, Part) or Markdown "#" headings. A page with three or more such
lines is a table of contents and skipped, so the chapter list points at
real chapter pages. A book without recognizable chapters is one "Whole
book" chapter.

Scanned PDFs (images only) can't be read without OCR and are refused
with a plain message rather than added empty.
"""

from __future__ import annotations

from core.data_root import DATA_DIR, home_dir

from core import life_events

import json
import math
import re
import shutil
import uuid
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.document_text import PDF_SUFFIXES, TEXT_SUFFIXES, extract, first_heading
from core.logger import get_logger
from core.ocr import read_result, unavailable_note

log = get_logger(__name__)

_DEFAULT_ROOT = home_dir("textbooks")  # the person's MIA folder (MIA_HOME), else beside the code (D-010)
_DATA_DIR = DATA_DIR
_LIBRARY_FILE = _DATA_DIR / "textbooks.json"
_INDEX_DIR = _DATA_DIR / "textbook_index"

SUPPORTED_SUFFIXES = PDF_SUFFIXES | TEXT_SUFFIXES
_PASSAGE_CHARS = 900

_CHAPTER_LINE = re.compile(
    r"^\s*(?:chapter|unit|lesson|part|module)\s+([0-9]{1,3}|[ivxlc]{1,7})\b[\s:.\-–—]*(.{0,400})$", re.IGNORECASE,
)
_MARKDOWN_HEADING = re.compile(r"^#{1,2}\s+(.{2,80})$")
_WORD = re.compile(r"[a-z0-9][a-z0-9'\-]*")
_STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "your", "with", "this", "that", "from", "have", "has",
    "was", "were", "what", "when", "where", "which", "who", "how", "why", "does", "did", "can", "about",
    "into", "than", "then", "them", "they", "their", "there", "these", "those", "its", "our", "out", "all",
    "any", "may", "will", "would", "should", "could", "also", "each", "such", "more", "most", "some",
    "book", "say", "says", "tell", "explain", "mean", "means", "chapter", "page", "me", "is", "it", "of", "to",
}


def tokenize(text: str) -> list[str]:
    """Pure logic: lowercase content words, lightly stemmed."""
    words = []
    for word in _WORD.findall(text.lower()):
        word = word.strip("'-")
        if len(word) < 3 or word in _STOPWORDS:
            continue
        for suffix in ("ies", "es", "s"):
            if word.endswith(suffix) and len(word) - len(suffix) >= 3:
                word = word[: -len(suffix)] + ("y" if suffix == "ies" else "")
                break
        words.append(word)
    return words


@dataclass
class Chapter:
    """A chapter of a textbook: its title and the page it starts on (from 1)."""
    title: str
    page: int  # 1-based


@dataclass
class Passage:
    """A piece of a textbook's text, with the page it's on and its chapter, so an answer can say where it read it."""
    page: int  # 1-based
    chapter: int  # index into Textbook.chapters
    text: str


@dataclass
class Textbook:
    """A book in the library: title, its file, page count, chapters, the Classroom course made from it, when it was
    added, and, for a scanned book, whether OCR is still reading it or why that failed.
    """
    book_id: str
    title: str
    filename: str
    page_count: int
    chapters: list[Chapter] = field(default_factory=list)
    course_id: str = ""  # set once a Classroom course is made from it
    added_at: str = ""
    reading: bool = False  # a scanned book whose pages OCR is still reading (core/ocr.py)
    reading_error: str = ""  # why reading it failed, if it did

    @staticmethod
    def from_dict(data: dict) -> "Textbook":
        """A book from textbooks.json; missing fields take their defaults."""
        return Textbook(
            book_id=data["book_id"], title=data.get("title", ""), filename=data.get("filename", ""),
            page_count=int(data.get("page_count", 0)),
            chapters=[Chapter(**c) for c in data.get("chapters", [])],
            course_id=data.get("course_id", ""), added_at=data.get("added_at", ""),
            reading=bool(data.get("reading", False)), reading_error=data.get("reading_error", ""),
        )


@dataclass
class SearchHit:
    """One passage found for a question, with its book and how well it matched."""
    book: Textbook
    passage: Passage
    score: float

    @property
    def chapter_title(self) -> str:
        """The title of the chapter the passage is in ("" if unknown)."""
        chapters = self.book.chapters
        return chapters[self.passage.chapter].title if 0 <= self.passage.chapter < len(chapters) else ""


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


def _heading_part(label: str) -> str:
    """Pure logic. Some PDFs (Windows' reader, two-column layouts) run a
    heading into its first sentence: "Grounding The grounding conductor
    gives...". Headings are short; keep the words before the capitalised
    word that starts the sentence (the last one before a lowercase word)."""
    if len(label) <= 80:
        return label
    words = label.split()
    first_lower = next((i for i, w in enumerate(words) if w[:1].islower()), None)
    if first_lower is None or first_lower < 2:
        return ""
    heading = " ".join(words[:first_lower - 1]).strip(" .:-–—")
    return heading if len(heading) <= 80 else ""


def find_chapters(pages: list[str]) -> list[Chapter]:
    """Pure logic. Chapter starts, skipping table-of-contents pages."""
    chapters: list[Chapter] = []
    seen_numbers: set[str] = set()
    for number, page in enumerate(pages, start=1):
        matches = []
        for line in page.splitlines():
            line = line.strip()
            m = _CHAPTER_LINE.match(line)
            if m:
                label = _heading_part(m.group(2).strip(" .:-–—"))
                if not label and m.group(2).strip():
                    continue  # a long sentence that only starts like a heading
                # A dotted leader or trailing page number is a TOC entry, not a heading.
                if re.search(r"\.{3,}|\s\d{1,4}$", label):
                    matches.append(None)
                    continue
                matches.append((m.group(1).lower(), line if not label else f"{line.split()[0].title()} {m.group(1)}: {label}"))
                continue
            m = _MARKDOWN_HEADING.match(line)
            if m:
                matches.append((m.group(1).lower(), m.group(1).strip()))
        if len(matches) >= 3:
            continue  # a contents page
        for match in matches:
            if match is None or match[0] in seen_numbers:
                continue
            seen_numbers.add(match[0])
            chapters.append(Chapter(title=match[1], page=number))
    return chapters or [Chapter(title="Whole book", page=1)]


def chapter_for_page(chapters: list[Chapter], page: int) -> int:
    """Pure logic. Which chapter a page is in: the last one starting on or before it."""
    index = 0
    for i, chapter in enumerate(chapters):
        if chapter.page <= page:
            index = i
    return index


def split_passages(pages: list[str], chapters: list[Chapter], max_chars: int = _PASSAGE_CHARS) -> list[Passage]:
    """Pure logic. Paragraph-sized passages that never cross a page."""
    passages: list[Passage] = []
    for number, page in enumerate(pages, start=1):
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", page) if p.strip()]
        if len(paragraphs) <= 1:
            paragraphs = [p.strip() for p in page.splitlines() if p.strip()]
        current = ""
        for paragraph in paragraphs:
            if current and len(current) + len(paragraph) > max_chars:
                passages.append(Passage(number, chapter_for_page(chapters, number), current))
                current = ""
            current = f"{current}\n{paragraph}" if current else paragraph
            while len(current) > max_chars * 1.5:
                passages.append(Passage(number, chapter_for_page(chapters, number), current[:max_chars]))
                current = current[max_chars:]
        if current:
            passages.append(Passage(number, chapter_for_page(chapters, number), current))
    return passages


# ---------------------------------------------------------------------------
# The library
# ---------------------------------------------------------------------------


class TextbookManager:
    """The textbook library: textbooks.json (the books) and textbook_index/ (each book's passages) in the household's
    folder, the books' files themselves in the textbooks folder beside data/ (books are big; data/ is what backups
    copy). Passages load per book only when needed.
    """
    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        # Whose data: a household's own folder (core/personal_data.py), or data/ by default.
        """Points at the household's files (data/ by default) and loads the list of books."""
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._library_file = self.data_dir / "textbooks.json" if data_dir is not None else _LIBRARY_FILE
        self._index_dir = self.data_dir / "textbook_index" if data_dir is not None else _INDEX_DIR
        self.context = context
        self._books: list[Textbook] = []
        self._passages: dict[str, list[Passage]] = {}  # loaded lazily per book
        self._load()

    @property
    def root(self) -> Path:
        """Where the book files are kept: textbooks.root_path when configured, else the default folder."""
        configured = self.context.config.get("textbooks.root_path", "") if self.context.config else ""
        return Path(configured) if configured else _DEFAULT_ROOT

    def _load(self) -> None:
        """Reads the list of books; an unreadable file is logged, reported and starts empty. Sealed at rest: read through open_text (WP-04)."""
        if not self._library_file.exists():
            return
        try:
            self._books = [Textbook.from_dict(d) for d in json.loads(open_text(self._library_file))]  # sealed at rest (WP-04)
        except (ValueError, OSError, KeyError, TypeError):
            log.exception("textbooks.json unreadable — starting with an empty library.")
            notify_data_corruption(self.context, "textbooks.json")
            self._books = []

    def _save(self) -> None:
        """Writes the list of books atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._library_file, json.dumps([asdict(b) for b in self._books], indent=2))

    def all_books(self) -> list[Textbook]:
        """Every book."""
        return list(self._books)

    def get_book(self, book_id: str) -> Optional[Textbook]:
        """The book with this id, or None."""
        return next((b for b in self._books if b.book_id == book_id), None)

    @life_events.on_change("book_added", "a book", "textbook")
    def add_book(self, source: Path, title: str = "") -> Textbook:
        """Copy, read and index a book. Raises ValueError with a plain
        message for an unsupported or unreadable file. A scanned PDF is
        added right away with `reading` set, and indexed by
        finish_reading() once OCR has read its pages in the background."""
        source = Path(source)
        if source.suffix.lower() not in SUPPORTED_SUFFIXES:
            raise ValueError(f"MIA can read PDF and text books; '{source.suffix}' isn't supported yet.")
        document = extract(source)
        scanned = document.needs_ocr
        if scanned:
            ocr = getattr(self.context, "ocr", None)
            if ocr is None or not ocr.available:
                raise ValueError(unavailable_note("scan"))
        elif not document.readable or not any(p.strip() for p in document.pages):
            raise ValueError(document.note or "There's no readable text in that file.")
        book_id = uuid.uuid4().hex[:10]
        self.root.mkdir(parents=True, exist_ok=True)
        stored = self.root / f"{book_id}{source.suffix.lower()}"
        shutil.copy2(source, stored)
        book = Textbook(
            book_id=book_id, title=title.strip() or document.title or source.stem.replace("_", " "), filename=stored.name,
            page_count=len(document.pages), added_at=datetime.now().isoformat(timespec="seconds"),
        )
        self._books.append(book)
        if scanned:
            book.reading = True
            self.context.ocr.submit(self._ocr_key(book_id), stored, self._ocr_output(book_id))
            self._save()
            log.info("Textbook added: '%s', a %d-page scan; reading it in the background.", book.title, book.page_count)
            return book
        pages = document.pages
        if source.suffix.lower() in TEXT_SUFFIXES:
            pages = self._split_text_pages(pages[0])
        self._index(book, pages, keep_title=bool(title.strip() or document.title))
        return book

    def _index(self, book: Textbook, pages: list[str], keep_title: bool) -> None:
        """Indexes a book's pages: finds its chapters, splits it into passages (saved to its index file), takes its title
        from its first heading unless one was given, and saves.
        """
        chapters = find_chapters(pages)
        passages = split_passages(pages, chapters)
        if not keep_title:
            book.title = first_heading(pages[0]) or book.title
        book.page_count, book.chapters = len(pages), chapters
        self._index_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._index_dir / f"{book.book_id}.json", json.dumps([asdict(p) for p in passages]))
        self._passages[book.book_id] = passages
        self._save()
        log.info("Textbook indexed: '%s' (%d pages, %d chapters, %d passages)", book.title, len(pages), len(chapters), len(passages))

    # -- scanned books (OCR) ----------------------------------------------

    @staticmethod
    def _ocr_key(book_id: str) -> str:
        """The OCR queue's key for a book."""
        return f"textbook:{book_id}"

    def _ocr_output(self, book_id: str) -> Path:
        """Where OCR writes a scanned book's pages."""
        return self._index_dir / f"{book_id}.ocr.json"

    def reading_progress(self, book_id: str) -> Optional[tuple[int, int]]:
        """(pages read, total) while a scanned book is being read."""
        ocr = getattr(self.context, "ocr", None)
        return ocr.progress(self._ocr_key(book_id)) if ocr is not None else None

    @life_events.on_change("book_finished", "a book", "textbook")
    def finish_reading(self) -> bool:
        """Index scanned books whose OCR has finished (GUI thread; called
        by the app's regular check). After a restart, a book still being
        read is queued again and resumes where it stopped. True when a
        book changed."""
        changed = False
        ocr = getattr(self.context, "ocr", None)
        for book in [b for b in self._books if b.reading]:
            result = read_result(self._ocr_output(book.book_id))
            if result is None:
                if ocr is None or not ocr.submit(self._ocr_key(book.book_id), self.root / book.filename,
                                                 self._ocr_output(book.book_id)):
                    book.reading, book.reading_error = False, unavailable_note("scan")
                    self._save()
                    changed = True
                continue
            book.reading = False
            if result.error or not result.text.strip():
                book.reading_error = result.error or "No text could be found on its pages."
                self._save()
            else:
                book.reading_error = ""
                self._index(book, result.pages, keep_title=True)
            self._ocr_output(book.book_id).unlink(missing_ok=True)
            changed = True
        return changed

    @staticmethod
    def _split_text_pages(text: str, lines_per_page: int = 60) -> list[str]:
        """A plain-text book has no pages; make page-sized ones so
        answers can still point somewhere."""
        lines = text.splitlines()
        return ["\n".join(lines[i:i + lines_per_page]) for i in range(0, max(len(lines), 1), lines_per_page)]

    @life_events.on_change("book_removed", "a book", "textbook")
    def remove_book(self, book_id: str) -> bool:
        """Removes a book: cancels any OCR still reading it and deletes its file, index and OCR output. False when it
        wasn't there.
        """
        book = self.get_book(book_id)
        if book is None:
            return False
        self._books = [b for b in self._books if b.book_id != book_id]
        self._passages.pop(book_id, None)
        if getattr(self.context, "ocr", None) is not None:
            self.context.ocr.cancel(self._ocr_key(book_id))
        output = self._ocr_output(book_id)
        for path in (self.root / book.filename, self._index_dir / f"{book_id}.json", output,
                     output.with_name(output.stem + ".partial.json")):
            try:
                path.unlink()
            except OSError:
                pass
        self._save()
        return True

    def passages(self, book_id: str) -> list[Passage]:
        """A book's passages, read from its index the first time (none while it's still being read, or if reading
        failed).
        """
        if book_id not in self._passages and not (self._index_dir / f"{book_id}.json").exists():
            return []  # still being read, or reading failed
        if book_id not in self._passages:
            try:
                raw = json.loads((self._index_dir / f"{book_id}.json").read_text(encoding="utf-8"))
                self._passages[book_id] = [Passage(**p) for p in raw]
            except (OSError, json.JSONDecodeError, TypeError):
                log.exception("Textbook index for %s unreadable.", book_id)
                self._passages[book_id] = []
        return self._passages[book_id]

    def search(self, query: str, book_id: Optional[str] = None, chapter: Optional[int] = None, limit: int = 4) -> list[SearchHit]:
        """Best-matching passages, across one book or all."""
        terms = tokenize(query)
        if not terms:
            return []
        hits: list[SearchHit] = []
        for book in self._books:
            if book_id and book.book_id != book_id:
                continue
            passages = self.passages(book.book_id)
            if chapter is not None:
                passages = [p for p in passages if p.chapter == chapter]
            if not passages:
                continue
            counts = [Counter(tokenize(p.text)) for p in passages]
            document_frequency = Counter(term for c in counts for term in set(c))
            n = len(passages)
            for passage, count in zip(passages, counts):
                score = 0.0
                for term in set(terms):
                    if count[term]:
                        idf = math.log(1 + n / document_frequency[term])
                        score += idf * (1 + math.log(count[term]))
                if score > 0:
                    hits.append(SearchHit(book, passage, round(score, 4)))
        hits.sort(key=lambda h: -h.score)
        return hits[:limit]

    def find_book(self, words: str) -> Optional[Textbook]:
        """The book whose title best overlaps `words`, if any overlap at all."""
        wanted = set(tokenize(words))
        best, best_overlap = None, 0
        for book in self._books:
            overlap = len(wanted & set(tokenize(book.title)))
            if overlap > best_overlap:
                best, best_overlap = book, overlap
        return best

    def find_chapter(self, book: Textbook, words: str) -> Optional[int]:
        """'chapter 3' or words from a chapter title -> chapter index."""
        m = re.search(r"\b(?:chapter|unit|lesson|part)\s+([0-9]{1,3}|[ivxlc]{1,7})\b", words.lower())
        if m:
            for i, chapter in enumerate(book.chapters):
                if re.search(rf"\b{re.escape(m.group(1))}\b", chapter.title.lower()):
                    return i
        wanted = set(tokenize(words))
        scored = [(len(wanted & set(tokenize(c.title))), i) for i, c in enumerate(book.chapters)]
        best = max(scored, default=(0, None))
        return best[1] if best[0] else None

    def make_course(self, book_id: str) -> Optional[str]:
        """A Classroom course from the book: one lesson per chapter. Returns the course id."""
        book = self.get_book(book_id)
        classroom = getattr(self.context, "classroom", None)
        if book is None or classroom is None:
            return None
        if book.course_id and classroom.get_course(book.course_id) is not None:
            return book.course_id
        subject = next((s for s in classroom.all_subjects() if s.name == "Textbooks"), None)
        if subject is None:
            subject = classroom.add_subject("Textbooks", category="Study", description="Courses made from your textbooks.")
        course = classroom.add_course(subject.subject_id, book.title, description=f"From your textbook ({book.page_count} pages).")
        for chapter in book.chapters:
            classroom.add_lesson(course.course_id, chapter.title, notes=f"Starts on page {chapter.page}.")
        book.course_id = course.course_id
        self._save()
        return course.course_id
