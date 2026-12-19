"""A two-hundred-and-ninth mixed day (2026-12-19): his medications asked.

What it is: sweep 209 found "what medications do I take" and "when do I take my next pill" going to the model, which
can't see his list unless it picks get_health.
What it does: checks those questions read his medications with their times and today's doses, and that other
questions pass by. How: core/vitals_said.answer on a context whose tools only record.
"""

from types import SimpleNamespace

from core import vitals_said


def test_his_medications_asked_are_read(monkeypatch):
    ran = []
    monkeypatch.setattr(vitals_said, "_store", lambda c: object())
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    for words in ("what medications do I take", "when do I take my next pill?", "what meds am I on",
                  "list my supplements"):
        assert vitals_said.answer(context, words) == "ok", words
        assert ran[-1] == ("get_health", {"what": "meds"}), words


def test_other_questions_pass_by():
    for words in ("what am I taking to the potluck", "what pills are safe for dogs", "when do I take the trash out"):
        assert not vitals_said._MEDS_ASK.match(words), words
