"""
tests.test_measuring
======================

A check passed by his measurements (core/measuring.py; INTERACTIVE_LABS_PLAN step 4): lengths read the way he says
them, each "meant at got" pair judged in code against the check's own tolerance, the attempt kept on his path with
how many were within, and by voice through learning_check; the carpentry course's marking and cutting checks are
measured now.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import pytest

from core import carpentry, measuring, paths


def test_lengths_are_read_the_way_he_says_them():
    assert measuring.length("23 15/16") == measuring.length("23-15/16") == 23.9375
    assert measuring.length("2' 3 1/2\"") == measuring.length("2 ft 3 1/2 in") == 27.5
    assert round(measuring.length("610 mm"), 3) == 24.016 and measuring.length("about two feet") is None
    assert measuring.pairs("24 at 23 15/16, 36 at 36 1/16 and 48 -> 47 7/8") == [
        (24.0, 23.9375), (36.0, 36.0625), (48.0, 47.875)]
    assert measuring.pairs("all 24: 23 15/16, 24") == [(24.0, 23.9375), (24.0, 24.0)]
    assert measuring.tolerance("marks within 1/16 in") == 0.0625 and measuring.tolerance("square cuts") is None


def test_each_is_judged_against_the_checks_tolerance_never_the_model():
    check = paths.Check("cuts", "Cut three parts", "measured", passes_at=3, unit="parts within 1/16 in")
    got = measuring.judge(check, "24 at 23 15/16, 36 at 36 1/16, 48 at 47 7/8")
    assert (got["within"], got["total"], got["passed"]) == (2, 3, False)
    assert got["off"] == [(48.0, 47.875, "1/8 in")]
    with pytest.raises(ValueError, match="what it should be and what you measured"):
        measuring.judge(check, "they looked good")


def test_a_measured_check_is_kept_on_his_path_and_passed_by_voice(tmp_path):
    from core.assistant_path_actions import _action_check

    assert paths.problems(carpentry.PROGRAM) == []
    book = paths.PathBook(None, data_dir=tmp_path)
    context = E(paths=book)
    book.start(carpentry.PROGRAM)
    marks = ", ".join(f"{n} at {n}" for n in range(12, 22)) + ", 30 at 30 1/16"
    said = paths.verify(context, carpentry.PROGRAM, "ten_marks", {"text": "24 at 23 7/8"})
    assert not said["passed"] and said["said"].startswith("0 of 1 within 1/16 in. Off: 24 in came out 23 7/8 in (1/8 in)")
    said = _action_check(context, {"path": "carpentry", "check": "ten marks", "measurements": marks})
    assert said.startswith("11 of 11 within 1/16 in. That passes.")
    assert book.passed("carpentry", "ten_marks")
