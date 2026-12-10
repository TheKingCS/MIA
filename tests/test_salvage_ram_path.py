"""
tests.test_salvage_ram_path
=============================

Build a ram pump (core/salvage_ram_path.py, DEC-0310's staged walkthroughs): the staged build is whole and his words
find it and start it; each stage is finished by evidence (the fall to the ram and the gallons a minute delivered
counted, the rest said) before the next; its safety lines (the water's rights and fish, working in a creek, the
hammer's pressure, frost, disinfecting creek water) are in its lessons; its figures agree with
core/water_sums.ram_pump; the question it tells him to ask reaches the water tool; and it's a course of the Water and
power area.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import paths


def test_the_ram_pump_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_ram_path, self_reliance

    assert paths.problems(salvage_ram_path.PROGRAM) == []
    for words in ("I want to build a ram pump", "teach me a hydraulic ram", "how to pump water uphill without power"):
        assert paths.find_program(None, words).id == "salvage_ram", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_ram" in area.programs


def test_the_ram_pumps_safety_lines_are_written_into_the_lessons():
    from core import salvage_ram_path

    said = " ".join(s for stage in salvage_ram_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("water-rights office", "fish stay out", "never alone, never in fast or high water",
                   "Rated for the pressure", "hands clear of the waste valve", "below frost", "boil it a full minute"):
        assert safety in said, safety


def test_the_ram_pumps_lessons_agree_with_its_sums_and_its_question_reaches_the_water_tool():
    import tools.cloud_tests as ct

    ct.stub_missing()
    from core import assistant_turn, improvise, salvage_ram_path, water_sums

    said = " ".join(s for stage in salvage_ram_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert water_sums.ram_pump(10, 5, 30) == 1.0 and "about 1 gallon a minute up 30 ft" in said
    assert "about 1,440 gallons a day" in said
    ask = ("could I use a ram pump on my creek, it falls 5 ft and runs 10 gallons a minute, the tank is 30 ft up")
    assert ask in said
    assert assistant_turn._own_tool_for(SimpleNamespace(), ask)[0] == "rig_water"
    assert improvise.rig_water(ask)


def test_each_ram_pump_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_ram_path

    program = salvage_ram_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "ram_fall", True, value=5)
    assert paths.stage_of(book, program).number == 1  # the water's rights still to ask
    book.attempt(program, "ram_rights_asked", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"ram_fall", "ram_delivered"}
