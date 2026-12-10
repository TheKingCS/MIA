"""
tests.test_salvage_filter_path
================================

Build a sand water filter (core/salvage_filter_path.py, DEC-0310's staged walkthroughs for the smaller builds): the
staged build is whole and his words find it; each stage is finished by evidence (the gallons an hour it gives and
the days it has ripened are counted, the rest said) before the next; its safety lines (disinfect every glass, no
water near fuel or chemicals, a food-grade container, never let it dry out) are in its lessons, not left to the
model; its layers and flow agree with core/water_filter.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_filter_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_filter_path, self_reliance

    assert paths.problems(salvage_filter_path.PROGRAM) == []
    for words in ("I want to build a sand filter", "teach me a homemade water filter", "a biosand filter"):
        assert paths.find_program(None, words).id == "salvage_filter", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_filter" in area.programs


def test_the_filters_safety_lines_are_written_into_the_lessons():
    from core import salvage_filter_path

    said = " ".join(s for stage in salvage_filter_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("boil what it gives a full minute", "8 drops of plain unscented 6% bleach", "fuel, farm chemicals",
                   "number 2 plastic", "never takes out everything", "Never let it dry out"):
        assert safety in said, safety


def test_the_filters_lessons_agree_with_the_filter_sums():
    from core import salvage_filter_path, water_filter

    said = " ".join(s for stage in salvage_filter_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert int(water_filter.gallons_an_hour(water_filter.DRUM_IN)) == 6 and "about 6 gallons an hour" in said
    assert water_filter.gallons_an_hour(water_filter.BUCKET_IN) < 2 and "under 2 gallons an hour" in said
    ripen = next(c for s in salvage_filter_path.STAGES for c in s.checks if c.id == "ripened")
    assert ripen.passes_at == water_filter.RIPEN_DAYS[0]


def test_each_filter_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_filter_path

    program = salvage_filter_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "source_chosen", True)
    assert paths.stage_of(book, program).number == 1  # the container still to find
    book.attempt(program, "container_ok", True)
    book.attempt(program, "layers_in", True)
    assert paths.stage_of(book, program).number == 3
    book.attempt(program, "filter_flow", True, value=5.5)
    book.attempt(program, "ripened", 7 >= program.check("ripened")[1].passes_at, value=7)
    assert paths.stage_of(book, program).number == 4  # a week isn't ripe
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"filter_flow", "ripened"}
