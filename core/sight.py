"""
core.sight
============

Sight (build plan step 15): a photo the person takes, with the glasses'
camera, the phone or the PC, and a question about it, answered by a local
vision model on this PC (Ollama, `sight.model`, Qwen2.5-VL 7B by default).
Nothing leaves the PC.

**Three ways to look** (`kind_of()`, from the question, in code):

- **what**: "what is this?", "what am I looking at?";
- **read**: "read this label", "what does this say?": Tesseract first
  (core/ocr.py: its words are exactly what's printed), the model only when
  Tesseract isn't installed or finds nothing;
- **inspect**: "inspect this part", "is this worn?", "what's wrong with this?":
  condition, wear, damage, what the part likely is, and what to check by hand.

**Within inspection's permission levels** (core/inspection.py): looking is
*authorized*, by the person, one photo at a time, never a camera left
running. **It never identifies a person** ("who is this?" is refused in code,
and the model is told not to), and the photo isn't kept: it's read and let go,
unless the person sends it on to the Inbox.

**A part from a photo** (2026-11-25): an electronics module's model number is read where it's printed, and when it's
one MIA has a spec for (core/part_specs.py), its pins and limits follow, said as "if it's", to check before wiring
(`_part_note`).

**Honest about what it is**: a vision model's answer is a judgment from a
picture, so it's said as one ("from the photo, it looks like..."), never as a
fact; text Tesseract read is said as read. Each look is noted in the person's
own folder (kind, how long, whether it answered: never the photo or the
answer) for the `sight.failed` loop.

**Asked out loud** (DEC-0125, 2026-11-07): "look at this", "what am I looking
at?", "read this label", "inspect this part" in Talk open Look with that
question and the camera (`wants_look()`, core/assistant_turn.py), since no tool
can take the photo itself; the photo and the answer go on from there.
"""

from __future__ import annotations

import base64
import json
import re
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from core.at_rest import open_text, seal_line
from core.logger import get_logger

log = get_logger(__name__)

MODEL = "qwen2.5vl:7b"
MAX_BYTES = 15 * 1024 * 1024
WHAT, READ, INSPECT = "what", "read", "inspect"
_READ = re.compile(r"\b(read|what does (it|this|that) say|what('s| is) (written|printed)|the (label|text|sign|words)|"
                   r"ingredients|serial|model number|part number|instructions)\b", re.IGNORECASE)
_INSPECT = re.compile(r"\b(inspect|worn|wear|damage\w*|broken|crack\w*|rust\w*|leak\w*|wrong with|condition|"
                      r"replace|safe to|good shape|failing|what part|which part|identify (this|the) part)\b",
                      re.IGNORECASE)
_WHO = re.compile(r"\b(who (is|are|'s) (this|that|these|they|he|she|in)|whose face|recogni[sz]e (him|her|them|this "
                  r"person)|what('s| is) (his|her|their) name|identify (him|her|them|this person|the person))\b",
                  re.IGNORECASE)
NO_FACES = ("I don't identify people from their faces. I can describe what's in the picture, or read what's written, "
            "if that helps.")

PROMPTS = {
    WHAT: "Say what this photo shows, in two or three plain sentences, starting with the main thing. If you aren't "
          "sure, say what it most likely is and what else it could be. If it's an electronics module, sensor or board, "
          "read any model number printed on it (like HC-SR04 or DHT22). Never identify a person or guess who anyone "
          "is.",
    READ: "Read the text in this photo exactly as printed, line by line. Don't add anything that isn't written. "
          "If part of it can't be read, say so. Never identify a person.",
    INSPECT: "This is a photo of a part or a thing to inspect. Say what it most likely is (for an electronics module "
             "or board, read any model number printed on it), then its condition: wear, "
             "cracks, rust, leaks, damage, anything missing. Then one or two things to check by hand that a photo "
             "can't show. Be plain and say how sure you are. Never identify a person.",
}


class SightError(ValueError):
    """A look that can't be done; the message says why."""


_LOOK = re.compile(r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:can you\s+|please\s+)?"
                   r"(look at this|take a look at this|what am i looking at|what is this thing|what's this thing|"
                   r"read this label(?: for me)?|read this(?: for me)?|inspect this(?: part)?|is this (?:worn|broken))"
                   r"\s*(?:for me)?\s*[?.!]*\s*$", re.IGNORECASE)
LOOK_REPLY = "Show me: the camera's opening. Take the photo and I'll tell you what I see."


def wants_look(prompt: str) -> Optional[str]:
    """Pure logic. The question to look with when the person asked MIA to look at something out loud ("look at this"
    is "What is this?"), else None."""
    found = _LOOK.match(prompt or "")
    if found is None:
        return None
    said = found.group(1).lower()
    if said.startswith("read"):
        return "Read this label"
    if said.startswith(("inspect", "is this")):
        return "Inspect this part"
    return "What is this?"


def kind_of(question: str) -> str:
    """Pure logic. What kind of looking a question asks for."""
    if _INSPECT.search(question or ""):
        return INSPECT
    if _READ.search(question or ""):
        return READ
    return WHAT


def refuses(question: str) -> bool:
    """Pure logic. A question that asks who someone is."""
    return bool(_WHO.search(question or ""))


def _ollama(model: str, prompt: str, image: bytes, url: str = "") -> str:
    """Asks the local vision model about one photo through the model backend (`see`, LS-08), at the configured
    server's address unless one is given; returns its answer."""
    from core.llm_manager import OllamaBackend, local_server_url

    return OllamaBackend(url or local_server_url(), model, "5m").see(model, prompt, image, 300)


def _tesseract(context, image: bytes) -> str:
    """The words Tesseract reads in a photo, cleaned; empty when Tesseract isn't set up or can't read it (logged)."""
    from core import ocr

    config = getattr(context, "config", None)
    exe = ocr.tesseract_path(config) if config is not None else None
    if not exe:
        return ""
    with tempfile.TemporaryDirectory(prefix="mia_sight_") as tmp:
        path = Path(tmp) / "look.jpg"
        path.write_bytes(image)
        try:
            return ocr.clean_text(ocr.ocr_image(exe, path))
        except Exception:
            log.exception("Sight: Tesseract couldn't read the photo")
            return ""


def look(context, image: bytes, question: str = "what is this?", ask: Optional[Callable] = None,
         read_text: Optional[Callable] = None, prompt: Optional[str] = None) -> dict:
    """One look: {"kind", "said", "how", "seconds"}. Raises SightError for what it won't or can't do.
    An electronics part the answer names is tied to its spec, or to how to get one (`_part_note`).
    `prompt` replaces the photo prompts for a picture that isn't a photo (his screen: core/desktop_look.py)."""
    if not image:
        raise SightError("No photo came through.")
    if len(image) > MAX_BYTES:
        raise SightError("That photo is over 15 MB.")
    if refuses(question):
        return {"kind": "refused", "said": NO_FACES, "how": "refused", "seconds": 0.0}
    kind = kind_of(question)
    config = getattr(context, "config", None)
    model = (config.get("sight.model", MODEL) if config is not None else MODEL) or MODEL
    started = time.monotonic()
    said, how = "", ""
    if kind == READ:
        text = (read_text or (lambda img: _tesseract(context, img)))(image)
        if text.strip():
            said, how = f"It says:\n{text.strip()}", "read"
    if not said:
        try:
            answer = (ask or _ollama)(model, (prompt or PROMPTS[kind]) + f"\n\nThe person asked: {question}", image)
        except Exception as problem:
            _note(context, kind, False, time.monotonic() - started)
            raise SightError(f"My eyes ({model}) aren't answering on this PC: {problem}") from problem
        if not answer:
            _note(context, kind, False, time.monotonic() - started)
            raise SightError("I couldn't make anything out in that photo.")
        said = answer if kind == READ or prompt else "From the photo: " + answer
        how = "vision model"
    seconds = round(time.monotonic() - started, 1)
    _note(context, kind, True, seconds)
    part = _part_note(context, said, question)
    return {"kind": kind, "said": said + (f"\n\n{part}" if part else ""), "how": how, "seconds": seconds}


_PART_ASKED = re.compile(r"\b(?:part|module|board|sensor|chip|component|breakout)\b", re.IGNORECASE)


def _part_note(context, said: str, question: str) -> str:
    """An electronics part the photo shows, tied to what MIA knows (brainstorm round 13: "a part from a photo"): when
    the answer names a part she has a spec for (core/part_specs.named_spec), its pins and limits, said as "if it's"
    (a photo can be wrong); when he asked about a part she has no spec for, how to have its specs looked up. "" when
    it isn't about a part.
    Only a model number counts there (`models_only`): a push mower is no push button."""
    from core import part_specs

    try:
        spec = part_specs.named_spec(context, said, models_only=True)
    except Exception:
        log.exception("Sight: couldn't match the part to a spec")
        spec = None
    if spec is not None:
        return (f"If it's the {spec.name}, I know its spec: {part_specs.summary(spec)}. Check the markings match before "
                "you wire it; you can try it on My Bench.")
    if _PART_ASKED.search(question or ""):
        return ("I don't have a spec for it yet: if you can read its model on it, say \"look up the specs for\" and "
                "the model, and I'll draft one for you to check.")
    return ""


# ------------------------------------------------------------------ the record (never the photo or the answer)

def _folder(context) -> Optional[Path]:
    """The person's folder looks are noted in (the failure log's, else the traces'), or None."""
    for name in ("failures", "traces"):
        found = getattr(getattr(context, name, None), "data_dir", None)
        if found is not None:
            return Path(found)
    return None


def _note(context, kind: str, answered: bool, seconds: float) -> None:
    """Notes one look (sight_log.jsonl): its kind, whether it was answered and how long it took; never the photo or
    the question. Each line is sealed as it's written (seal_line, WP-04).
    """
    folder = _folder(context)
    if folder is None:
        return
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "sight_log.jsonl", "a", encoding="utf-8") as out:
            out.write(seal_line(out.name, json.dumps({"at": datetime.now().isoformat(timespec="seconds"), "kind": kind,
                                                     "answered": answered, "seconds": round(seconds, 1)})) + "\n")
    except OSError:
        log.exception("Sight: couldn't note a look")


def looks(context, days: int = 30) -> list[dict]:
    """The looks of the last `days` days (30); a bad line is skipped. Its sealed lines open through open_text (WP-04)."""
    folder = _folder(context)
    if folder is None:
        return []
    since = (datetime.now().timestamp() - days * 86400)
    out = []
    try:
        lines = open_text(folder / "sight_log.jsonl").splitlines()
    except OSError:
        return []
    for line in lines:
        try:
            found = json.loads(line)
        except ValueError:
            continue
        try:
            if datetime.fromisoformat(found["at"]).timestamp() >= since:
                out.append(found)
        except (KeyError, ValueError):
            continue
    return out
