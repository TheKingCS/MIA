"""
tools.compare_answers
=======================

MIA's answers to a list of test questions, written to one file to set beside ChatGPT's (2026-12-16: Zac runs the
same questions through both and has ChatGPT compare them, so it can write a style instruction that brings her replies
closer to the feel he likes).

Each question goes through a whole turn (core/assistant_turn.run_assistant_turn) with the real model, on the live
check's throwaway data (tests/live_model_check: never his data, under a throwaway `MIA_HOME`), each in a new
conversation. A line starting "> " is a follow-up in the conversation before it. Each answer is marked by who wrote its
words:
- **her code**: fixed words in code (an answer looked up and worded there), so a style instruction can't change it;
  its wording is changed in the code;
- **the model**: phrased by the model, which a style instruction does change.

The file opens with the instructions to paste into ChatGPT, then each question with MIA's answer and an empty place
for ChatGPT's.

Run on the PC, with Ollama running:

    .venv\\Scripts\\python -m tools.compare_answers work\\compare\\questions.txt --out mia_answers.md
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# The model's calls that write words; embed, is_available and the rest never do.
_WRITES = ("chat", "chat_with_tools", "generate", "see")

CHATGPT_BRIEF = """Paste this into ChatGPT first, then this whole file, then your own answers to the same questions.

> Below are test questions with the answers from MIA, my local assistant (a 14B model running offline, with many
> answers worded in her own code). I'll give you your own answers to the same questions. For each question, compare
> the two for feel only: warmth, length, how it opens, how direct it is, whether it asks a follow-up, formatting and
> tone. Not facts: MIA's facts come from my own records and her code. Then:
> 1. Write one style instruction of at most 200 words that a 14B local model can follow, to bring the answers marked
>    "the model" closer to your feel. Plain sentences, no examples longer than a line, nothing about facts or tools.
> 2. For the answers marked "her code" (a style instruction can't change those), list the ones whose wording you'd
>    change, with your suggested wording.
> 3. Name the three biggest differences in feel, most important first.
"""


class ModelNotRunning(Exception):
    """The model isn't there to ask (Ollama isn't running)."""


class CountingModel:
    """The real model, counting the calls that write words, so an answer can be marked as the model's or her code's."""

    def __init__(self, llm):
        """Wraps `llm` (the context's model manager)."""
        self._llm = llm
        self.writes = 0

    def __getattr__(self, name):
        """The model's own attribute; a call that writes words is counted first."""
        real = getattr(self._llm, name)
        if name in _WRITES and callable(real):
            def counted(*args, **kwargs):
                """Counts the call, then makes it."""
                self.writes += 1
                return real(*args, **kwargs)
            return counted
        return real


def read_questions(path: Path) -> list[str]:
    """Pure logic. The file's questions, one a line; blank lines and lines starting # are skipped."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]


def ask_all(questions: list[str]) -> list[dict]:
    """Each question through a whole turn with the real model on throwaway data: its answer, who wrote it ("her code"
    or "the model") and how long it took. A question starting "> " follows on in the conversation before it. Raises
    `ModelNotRunning` when the model isn't there, since every answer would then be code's or none."""
    from core import assistant_turn
    from tests import live_model_check

    context = live_model_check._build_context()
    if not context.llm.is_available():
        raise ModelNotRunning()
    live_model_check._seed_fixtures(context)
    counter = CountingModel(context.llm)
    context.llm = counter
    rows, conversation = [], None
    for said in questions:
        if said.startswith("> ") and conversation is not None:
            said = said[2:].strip()
        else:
            conversation = context.conversations.start_new_active_conversation()
        before, start = counter.writes, time.monotonic()
        try:
            turn = assistant_turn.run_assistant_turn(context, conversation, said)
            reply = "\n\n".join(str(r) for r in (getattr(turn, "replies", None) or [])).strip()
        except Exception as error:  # noqa: BLE001 - one failed question never stops the rest
            reply = f"(no answer: {error})"
        rows.append({"question": said, "answer": reply or "(no answer)",
                     "by": "the model" if counter.writes > before else "her code",
                     "seconds": round(time.monotonic() - start, 1)})
    return rows


def as_markdown(rows: list[dict], on: date) -> str:
    """Pure logic. The file to give ChatGPT: the brief, a count of who wrote what, then each question with MIA's
    answer and an empty place for ChatGPT's."""
    by_code = sum(1 for r in rows if r["by"] == "her code")
    out = [f"# MIA's answers, {on.isoformat()}", "", CHATGPT_BRIEF,
           f"{len(rows)} questions: {len(rows) - by_code} phrased by the model, {by_code} worded in her code.", ""]
    for n, row in enumerate(rows, 1):
        out += [f"## {n}. {row['question']}", "",
                f"**MIA** ({row['by']}, {row['seconds']} s):", "", row["answer"], "",
                "**ChatGPT:**", "", "", ""]
    return "\n".join(out)


def main(argv=None) -> int:
    """Reads the questions, asks MIA each one, and writes the comparison file."""
    parser = argparse.ArgumentParser(description="MIA's answers to test questions, to compare with ChatGPT's.")
    parser.add_argument("questions", type=Path, help="one question a line; # starts a comment; '> ' a follow-up")
    parser.add_argument("--out", type=Path, default=Path("mia_answers.md"), help="where to write the file")
    args = parser.parse_args(argv)
    logging.disable(logging.CRITICAL)
    # a throwaway home before anything of MIA's loads, so no real data folder is ever read or written
    os.environ["MIA_HOME"] = tempfile.mkdtemp(prefix="mia_compare_")
    try:
        rows = ask_all(read_questions(args.questions))
    except ModelNotRunning:
        print("The model isn't running: start Ollama first.")
        return 1
    args.out.write_text(as_markdown(rows, date.today()), encoding="utf-8")
    print(f"Wrote {len(rows)} answers to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
