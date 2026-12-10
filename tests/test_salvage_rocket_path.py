"""
tests.test_salvage_rocket_path
================================

Build a rocket cookstove (core/salvage_rocket_path.py, DEC-0310's staged walkthroughs for the smaller builds): the
staged build is whole and his words find it; each stage is finished by evidence (the minutes a gallon takes to boil
counted, the rest said) before the next; its safety lines (outdoors only, nothing galvanized, no concrete in the
fire, a propane tank made safe, sharp edges, never unwatched) are in its lessons; its sizes and fuel agree with
core/rocket_stove.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_rocket_stove_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_rocket_path, self_reliance

    assert paths.problems(salvage_rocket_path.PROGRAM) == []
    for words in ("I want to build a rocket stove", "teach me a tin can stove", "a rocket cookstove"):
        assert paths.find_program(None, words).id == "salvage_rocket", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_rocket" in area.programs


def test_the_rocket_stoves_safety_lines_are_written_into_the_lessons():
    from core import salvage_rocket_path

    said = " ".join(s for stage in salvage_rocket_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("Outdoors only", "carbon monoxide", "Nothing galvanized", "No concrete, cinder block",
                   "filled to the brim with water", "razor sharp", "10 ft cleared", "unwatched"):
        assert safety in said, safety


def test_the_rocket_stoves_lessons_agree_with_its_sums():
    from core import rocket_stove, salvage_rocket_path

    said = " ".join(s for stage in salvage_rocket_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    four = rocket_stove.sizes(4)
    assert (four["tunnel"], four["riser"], four["gap"]) == (8, 16, 1)
    assert "(8 in for a 4 in tube)" in said and "(16 in)" in said and "(1 in for a 4 in tube)" in said
    assert round(rocket_stove.wood_for_boil(1), 1) == 0.5 and "about half a pound" in said
    assert round(rocket_stove.wood_for_boil(1, rocket_stove.OPEN_FIRE_SHARE) / rocket_stove.wood_for_boil(1)) == 3


def test_each_rocket_stove_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_rocket_path

    program = salvage_rocket_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "stove_spot_ok", True)
    assert paths.stage_of(book, program).number == 1  # the materials still to check
    book.attempt(program, "materials_safe", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert [c.id for c in counted] == ["first_boil"]
