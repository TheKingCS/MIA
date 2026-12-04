"""
tools.turn_probe
==================

Which everyday sentences her code answers, asked through a whole turn (core/assistant_turn.run_assistant_turn) on
throwaway data (tests/live_model_check's context and fixtures: never his data, and a command only changes those), with
the model stubbed out so it never answers: a sentence the code doesn't take shows as "model". It needs no Ollama, so a
sweep can run anywhere; it found what a lighter probe couldn't (the 2026-12-03 sweep: "remind me to feed the chickens
at 6pm" and "add eggs to my shopping list" went to the model, "put eggs on my shopping list" was kept as a thing done).

It runs under a throwaway `MIA_HOME` (core/data_root), so no real data folder is read or written; the live check's
"wrote to his real data" warning then names that throwaway home, never his.

A "model" line may still be a question plan (looked up in code, phrased by the model); read the sentence before
building an answer for it.

    .venv\\Scripts\\python -m tools.turn_probe sentences.txt      (one sentence a line; # starts a comment;
                                                                  "> " starts a follow-up in the same conversation)
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class StubModel:
    """A model that never answers, so only her code's answers show."""

    def is_available(self) -> bool:
        """Says it's there, so a turn goes as far as it would."""
        return True

    def __getattr__(self, name):
        """Every other call (chat, chat_with_tools, embeddings) refuses, marking the turn as the model's."""
        def refuse(*args, **kwargs):
            """Never an answer."""
            raise RuntimeError("model")
        return refuse


def probe(sentences: list[str]) -> list[tuple[str, str, str]]:
    """Each sentence through a whole turn on throwaway data: (sentence, "code" or "model", the reply's start). A
    sentence starting "> " continues the conversation before it (a follow-up: "> what about for 4 people?"); any other
    starts a new one. Throwaway health and IOU stores are added (the live check has neither)."""
    from core import assistant_turn
    from tests import live_model_check

    context = live_model_check._build_context()
    live_model_check._seed_fixtures(context)
    context.llm = StubModel()
    if getattr(context, "health", None) is None:  # the live check has none; sleep said reaches code only with one
        import tempfile

        from core.health_manager import HealthStore

        context.health = HealthStore(context, data_dir=Path(tempfile.mkdtemp(prefix="mia_turn_probe_health_")))
    if getattr(context, "ious", None) is None:  # money owed to him (DEC-0301): a person's own store, so a throwaway one
        import tempfile

        from core.iou_book import IouBook

        context.ious = IouBook(context, data_dir=Path(tempfile.mkdtemp(prefix="mia_turn_probe_ious_")))
    rows = []
    conversation = None
    for said in sentences:
        if said.startswith("> ") and conversation is not None:
            said = said[2:].strip()  # the same conversation: a follow-up
        else:
            conversation = context.conversations.start_new_active_conversation()
        try:
            turn = assistant_turn.run_assistant_turn(context, conversation, said)
            reply = " ".join(str(r) for r in (getattr(turn, "replies", None) or []))
            rows.append((said, "code", reply[:110]))
        except RuntimeError:
            rows.append((said, "model", ""))
    return rows


def main(argv=None) -> int:
    """Reads the sentences file and prints each one's route and reply, under a throwaway MIA_HOME."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(__doc__)
        return 1
    logging.disable(logging.CRITICAL)
    import os
    import tempfile

    # a throwaway home before anything of MIA's loads, so no real data folder is ever read or written (the review: a
    # data key was made in a checkout's own data/)
    os.environ["MIA_HOME"] = tempfile.mkdtemp(prefix="mia_turn_probe_")
    lines = Path(args[0]).read_text(encoding="utf-8").splitlines()
    sentences = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    for said, route, reply in probe(sentences):
        print(f"{route:5} | {said} | {reply}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
