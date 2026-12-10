"""
tests.test_salvage_solar_heat_path
====================================

Build a solar water heater (core/salvage_solar_heat_path.py, DEC-0310's staged walkthroughs for the smaller builds):
the staged build is whole and his words find it; each stage is finished by evidence (the day's rise in °F counted,
the rest said) before the next; its safety lines (a relief valve and never a sealed tank, a mixing valve against
scalding, the weight, frost, tempered glass, a mask) are in its lessons; its figures agree with core/solar_heat.py's;
and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_solar_heater_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_solar_heat_path, self_reliance

    assert paths.problems(salvage_solar_heat_path.PROGRAM) == []
    for words in ("I want to build a solar water heater", "teach me a batch heater", "a solar shower"):
        assert paths.find_program(None, words).id == "salvage_solar_heat", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_solar_heat" in area.programs


def test_the_solar_heaters_safety_lines_are_written_into_the_lessons():
    from core import salvage_solar_heat_path

    said = " ".join(s for stage in salvage_solar_heat_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("temperature-and-pressure relief valve", "never seal a tank", "mixing (tempering) valve",
                   "above 120°F it burns", "never on a roof", "drain it before a hard frost",
                   "Only tempered glass", "dust mask"):
        assert safety in said, safety


def test_the_solar_heaters_lessons_agree_with_its_sums():
    from core import salvage_solar_heat_path, solar_heat

    said = " ".join(s for stage in salvage_solar_heat_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert round(solar_heat.rise_f(40, solar_heat.BATCH_GLASS_SQFT), -1) == 40
    assert round(solar_heat.rise_f(40, solar_heat.BATCH_GLASS_SQFT, "winter"), -1) == 20
    assert "rises about 40°F on a clear summer day and about 20°F" in said
    assert solar_heat.SCALD_F == 120 and 40 * solar_heat.LB_A_GALLON > 330 and "over 330 lb" in said


def test_each_solar_heater_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_solar_heat_path

    program = salvage_solar_heat_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "heater_spot", True)
    assert paths.stage_of(book, program).number == 2
    book.attempt(program, "tank_holds", True)
    book.attempt(program, "glazed", True)
    book.attempt(program, "water_rise", True, value=30)
    assert paths.stage_of(book, program).number == 4  # the valves still to fit
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert [c.id for c in counted] == ["water_rise"]
