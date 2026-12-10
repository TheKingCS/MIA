"""
tests.test_salvage_wind_path
==============================

Build a windmill from salvage (core/salvage_wind_path.py, DEC-0310 S3): the staged build is whole and his words find
it; each stage is finished by evidence (his average wind, the generator's volts spun at a known speed and the first
charge's amps are counted, the rest said) before the next; its safety lines are in its lessons, not left to the
model; and it's a course of the Water and power area on My Homestead.
"""

from __future__ import annotations

from core import paths


def test_the_windmill_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_wind_path, self_reliance

    assert paths.problems(salvage_wind_path.PROGRAM) == []
    for words in ("I want to build a windmill", "teach me a homemade wind turbine", "a junkyard windmill"):
        assert paths.find_program(None, words).id == "salvage_wind", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_wind" in area.programs


def test_the_windmills_safety_lines_are_written_into_the_lessons():
    from core import salvage_wind_path

    said = " ".join(s for stage in salvage_wind_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("Never climb it while the rotor can turn", "one and a half times its height", "brake switch",
                   "dump load", "thrown blade", "within a foot of the battery", "hydrogen", "furling"):
        assert safety in said, safety


def test_each_windmill_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_wind_path

    program = salvage_wind_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    assert paths.stage_of(book, program).number == 1
    book.attempt(program, "average_wind", True, value=9)
    assert paths.stage_of(book, program).number == 1  # the tower's spot still to choose
    book.attempt(program, "spot_chosen", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"average_wind", "spin_volts", "first_charge"}
    assert all(c.passes_at > 0 and c.unit for c in counted)
