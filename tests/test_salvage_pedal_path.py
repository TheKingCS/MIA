"""
tests.test_salvage_pedal_path
===============================

Build a pedal generator (core/salvage_pedal_path.py, DEC-0310's staged walkthroughs for the smaller builds): the
staged build is whole and his words find it; each stage is finished by evidence (the generator's volts for each
1,000 rpm and the charging amps counted, the rest said) before the next; its safety lines (a guard, a diode, a fuse
at the battery, never past full, a treadmill motor's voltage) are in its lessons; its figures agree with
core/pedal_power.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_pedal_generator_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_pedal_path, self_reliance

    assert paths.problems(salvage_pedal_path.PROGRAM) == []
    for words in ("I want to build a bike generator", "teach me pedal power", "a pedal generator"):
        assert paths.find_program(None, words).id == "salvage_pedal", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_pedal" in area.programs


def test_the_pedal_generators_safety_lines_are_written_into_the_lessons():
    from core import salvage_pedal_path

    said = " ".join(s for stage in salvage_pedal_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("A guard over the roller", "blocking diode", "within a foot of the battery's positive post",
                   "stops at about 14.4 V", "hydrogen", "60 V or more"):
        assert safety in said, safety


def test_the_pedal_generators_lessons_agree_with_its_sums():
    from core import pedal_power, salvage_pedal_path, wind_sums

    said = " ".join(s for stage in salvage_pedal_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert pedal_power.PEDAL_WATTS == 75 and pedal_power.hour_wh() == 45 and "about 45 Wh" in said
    phone = dict(pedal_power.USES)["a phone charge"]
    assert pedal_power.hour_wh() / phone == 3 and "about three phone charges" in said
    assert wind_sums.CHARGE_VOLTS[12] == 14.4


def test_each_pedal_generator_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_pedal_path

    program = salvage_pedal_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "pedal_volts", True, value=8)
    assert paths.stage_of(book, program).number == 2
    book.attempt(program, "pedal_guarded", True)
    assert paths.stage_of(book, program).number == 3
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"pedal_volts", "pedal_amps"}
