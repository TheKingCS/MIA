"""
tests.test_salvage_water_path
===============================

Rig water from salvage (core/salvage_water_path.py, DEC-0310 S2): the staged build is whole and his words find it;
each stage is finished by evidence (the depth he measured and the flow he timed are counted, the rest said) before the
next; its safety lines are in its lessons, not left to the model; and it's a course of the Water and power area on My
Homestead.
"""

from __future__ import annotations

from core import paths


def test_the_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_water_path, self_reliance

    assert paths.problems(salvage_water_path.PROGRAM) == []
    for words in ("I want to rig up a well pump", "rig water from salvage", "help me with a junkyard pump"):
        assert paths.find_program(None, words).id == "salvage_water", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_water" in area.programs


def test_its_safety_lines_are_written_into_the_lessons():
    from core import salvage_water_path

    said = " ".join(s for stage in salvage_water_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("Never climb down into a well", "GFCI", "guard them before the first turn", "carbon monoxide",
                   "8 drops of plain unscented 6% bleach", "for bacteria"):
        assert safety in said, safety


def test_each_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_water_path

    program = salvage_water_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    assert paths.stage_of(book, program).number == 1
    book.attempt(program, "depth_measured", True, value=18)
    assert paths.stage_of(book, program).number == 1  # the water's safety still to decide
    book.attempt(program, "water_tested", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"depth_measured", "bench_flow", "delivered_flow"}
    assert all(c.passes_at > 0 and c.unit for c in counted)
