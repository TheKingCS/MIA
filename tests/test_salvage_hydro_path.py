"""
tests.test_salvage_hydro_path
===============================

Build a creek generator (core/salvage_hydro_path.py, DEC-0310's staged walkthroughs for the smaller builds): the
staged build is whole and his words find it; each stage is finished by evidence (the creek's fall and flow and the
first amps counted, the rest said) before the next; its safety lines (the water's rights and fish, working in a
creek, the pipe's pressure, a dump load, wire near water) are in its lessons; its figures agree with
core/hydro_power.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_creek_generator_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_hydro_path, self_reliance

    assert paths.problems(salvage_hydro_path.PROGRAM) == []
    for words in ("I want to build a water wheel", "teach me micro hydro", "a creek generator"):
        assert paths.find_program(None, words).id == "salvage_hydro", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_hydro" in area.programs


def test_the_creek_generators_safety_lines_are_written_into_the_lessons():
    from core import salvage_hydro_path

    said = " ".join(s for stage in salvage_hydro_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("water-rights office", "fish stay out", "never alone, never in fast or high water",
                   "Pressure-rated pipe", "nobody in front of the jet", "Never let it run with nothing connected",
                   "GFCI"):
        assert safety in said, safety


def test_the_creek_generators_lessons_agree_with_its_sums():
    from core import hydro_power, salvage_hydro_path, water_sums

    said = " ".join(s for stage in salvage_hydro_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    made = hydro_power.watts(10, 20)
    assert round(made) == 19 and "about 19 W" in said
    assert round(hydro_power.kwh_a_day(made), 2) == 0.45 and "about 0.45 kWh a day" in said
    assert water_sums.FT_PER_PSI == 2.31 and "2.31 ft" in said
    assert hydro_power.SHARE == 0.5 and hydro_power.MAX_LOSS == 0.10 and "a tenth of the fall" in said


def test_each_creek_generator_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_hydro_path

    program = salvage_hydro_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "creek_fall", True, value=20)
    book.attempt(program, "creek_flow", True, value=20)
    assert paths.stage_of(book, program).number == 1  # the water's rights still to ask
    book.attempt(program, "rights_asked", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"creek_fall", "creek_flow", "hydro_amps"}
