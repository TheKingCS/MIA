"""
tests.test_gardening_path
===========================

The gardening course's evidence (core/gardening_path.py; INTERACTIVE_LABS_PLAN step 4, gardening by his own logged
readings): its shape is whole; a seed packet's germination test passes at 8 of 10 sprouted; the first harvest is
passed from the weights in his harvest log, never from his say-so; his plain words ("learn to garden") find it.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import gardening_path, paths


def test_the_course_is_whole_and_the_germination_test_passes_at_eight_of_ten(tmp_path):
    assert paths.problems(gardening_path.PROGRAM) == []
    book = paths.PathBook(None, data_dir=tmp_path)
    context = E(paths=book)
    book.start(gardening_path.PROGRAM)
    _stage, check = gardening_path.PROGRAM.check("germination_test")
    assert not paths.record_plain(context, gardening_path.PROGRAM, check, 7)["passed"]
    assert paths.record_plain(context, gardening_path.PROGRAM, check, 9)["passed"]


def test_the_first_harvest_is_passed_from_his_harvest_log(tmp_path, monkeypatch):
    book = paths.PathBook(None, data_dir=tmp_path)
    context = E(paths=book)
    book.start(gardening_path.PROGRAM)
    _stage, check = gardening_path.PROGRAM.check("first_harvest")
    assert check.how == paths.RECORDED and check.source == "harvest_lb"
    weighed = {"lb": 0.0}
    monkeypatch.setitem(paths.SOURCES, "harvest_lb",
                        paths.Source("pounds of harvest you've weighed", "lb", lambda c, since: weighed["lb"]))
    assert not paths.check_records(context, gardening_path.PROGRAM, check)["passed"]  # nothing weighed yet
    weighed["lb"] = 2.5
    assert paths.check_records(context, gardening_path.PROGRAM, check)["passed"]


def test_his_plain_words_for_gardening_find_the_course():
    for words in ("learn to garden", "how to garden in raised beds", "start a garden this spring"):
        assert paths.find_program(None, words).id == "gardening", words
