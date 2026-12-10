"""
tests.test_salvage_dryer_path
===============================

Build a solar food dryer (core/salvage_dryer_path.py, DEC-0310's staged walkthroughs for the smaller builds): the
staged build is whole and his words find it; each stage is finished by evidence (the box's temperature counted, the
rest said) before the next; its food-safety lines (food-safe trays only, meat never dried raw, screened vents, damp
nights, insects' eggs, tempered glass, HT pallets, old lead paint) are in its lessons; its sizes and days agree with
core/solar_dryer.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_solar_dryer_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_dryer_path, self_reliance

    assert paths.problems(salvage_dryer_path.PROGRAM) == []
    for words in ("I want to build a solar dryer", "teach me a solar food dehydrator", "dry food with the sun"):
        assert paths.find_program(None, words).id == "salvage_dryer", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_dryer" in area.programs


def test_the_solar_dryers_safety_lines_are_written_into_the_lessons():
    from core import salvage_dryer_path

    said = " ".join(s for stage in salvage_dryer_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("food-safe trays", "Never window screen", "never dried raw", "160°F", "cheesecloth",
                   "thrown out, never cut around", "48 hours in a freezer", "Tempered glass", "HT stamp, never MB",
                   "lead paint", "cure and air out"):
        assert safety in said, safety


def test_the_solar_dryers_lessons_agree_with_its_sums():
    from core import salvage_dryer_path, solar_dryer

    said = " ".join(s for stage in salvage_dryer_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert solar_dryer.LB_A_SQFT == 1.5 and "About 1.5 lb of fresh slices a square foot" in said
    assert round(solar_dryer.tray_sqft(12)) == 8 and "four 2 by 1 ft trays hold about 12 lb" in said
    assert round(solar_dryer.sunny_days(solar_dryer.water_out(12, 0.84, True)[0], 8)) == 3


def test_each_solar_dryer_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_dryer_path

    program = salvage_dryer_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "dryer_spot_ok", True)
    assert paths.stage_of(book, program).number == 1  # the trays still to check
    book.attempt(program, "trays_safe", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert [(c.id, c.passes_at, c.unit) for c in counted] == [("box_temp", 95, "°F")]
