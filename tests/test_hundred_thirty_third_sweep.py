"""
tests.test_hundred_thirty_third_sweep
=======================================

The house's trouble and his own doings, through a whole turn (a sweep, 2026-12-03): "why is my outlet not working?"
and "my dryer won't start" reached core/house_fixes with no rule to say, "my dryer keeps tripping the breaker" got
nothing, and "did I feed the chickens today?" went to the model. Now a dead outlet and a dryer that won't start or
heat have their rules (power off first; a burning smell or gas is never a fix-it-yourself), a dryer tripping its
breaker is the tripping-breaker rule, and "did I ... today?" is read back from what he said he did
(core/did_it.did_ask), never a dose (his health record's). Its review: only a match is answered, a question is
never kept as done, and a sink's plug is never an outlet.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import did_it, house_fixes


def test_the_house_troubles():
    """Each trouble its rule; a cover plate stays out."""
    assert house_fixes.house_fix(None, "why is my outlet not working?").startswith("An outlet with no power")
    assert house_fixes.house_fix(None, "half my outlets stopped working").startswith("An outlet with no power")
    for said in ("my dryer won't start", "my dryer isn't heating"):
        assert house_fixes.house_fix(None, said).startswith("A dryer that won't start or won't heat"), said
    assert house_fixes.house_fix(None, "my dryer keeps tripping the breaker").startswith(
        "A breaker that keeps tripping")


def _history(monkeypatch, *events):
    """His `did` history: (when, key) pairs."""
    import core.life_events as life_events

    monkeypatch.setattr(life_events, "events_for", lambda context, since=None, types=None: [
        E(at=at, payload={"key": key}) for at, key in events])


def test_what_he_said_he_did(monkeypatch):
    """Today's (its time on a 12-hour clock, sweep 290), a day before; none at all, a dose and a feeling are never
    answered from this history."""
    today = date(2026, 12, 3)
    _history(monkeypatch, ("2026-12-03T07:44:00", "fed chicken"), ("2026-12-01T18:00:00", "watered garden"))
    assert did_it.did_ask(None, "did I feed the chickens today?", today) == (
        "Yes: you said you fed the chickens today, at 7:44 AM.")
    assert did_it.did_ask(None, "did I water the garden today?", today) == (
        "Not that you've told me today. The last time you said you watered the garden was Tuesday.")
    assert did_it.did_ask(None, "did I mow the lawn?", today) is None  # nothing he said matches: never a guess
    assert did_it.did_ask(None, "did I take my meds?", today) is None
    assert did_it.did_ask(None, "did I say something wrong?", today) is None


def test_the_fourteenth_reviews_cases(monkeypatch):
    """No match is never "not that you've told me" (pay, mail, the stove are others'); a question is never kept as
    done; a sink's or a tub's plug is never an outlet (a fresh review of dd2fb0a0)."""
    _history(monkeypatch, ("2026-12-01T18:00:00", "watered garden"))
    for said in ("did I get paid this week", "did I get any emails today", "did I leave the stove on",
                 "did I lock the door", "did I already ask you that"):
        assert did_it.did_ask(None, said, date(2026, 12, 3)) is None, said
    for said in ("did I take my meds", "did I win", "did the chickens get fed"):
        assert did_it.activities(said) == ([], False), said
    assert did_it.activities("I fed the chickens") == (["fed the chickens"], True)
    for said in ("the bathtub plug doesn't work", "my sink plug isn't working"):
        assert not (house_fixes.house_fix(None, said) or "").startswith("An outlet with no power"), said
