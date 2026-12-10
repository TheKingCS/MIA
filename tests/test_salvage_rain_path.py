"""
tests.test_salvage_rain_path
==============================

Build a rainwater system to drink from (core/salvage_rain_path.py, DEC-0310's staged walkthroughs): the staged build
is whole and his words find it (a drinking question here, plain "rainwater" still the Off-grid course); each stage is
finished by evidence (the roof's square feet and the first rain's gallons counted, the rest said) before the next;
its safety lines (roof materials, food-grade and opaque, screens, the pad's weight, a tank as a confined space, roof
work, the lab test and disinfecting until it passes) are in its lessons; its figures agree with
`first_flush_gallons` and rain_catchment's `gallons`; the question it tells him to ask reaches the rain tool; and it's
a course of the Water and power area.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import paths


def test_the_rainwater_build_is_whole_found_by_drinking_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_rain_path, self_reliance

    assert paths.problems(salvage_rain_path.PROGRAM) == []
    for words in ("teach me how to make rainwater safe to drink", "I want to build a first flush diverter",
                  "is rain water safe to drink", "I want a rainwater system"):
        assert paths.find_program(None, words).id == "salvage_rain", words
    assert paths.find_program(None, "teach me about rainwater").id == "offgrid"
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_rain" in area.programs


def test_the_rainwater_builds_safety_lines_are_written_into_the_lessons():
    from core import salvage_rain_path

    said = " ".join(s for stage in salvage_rain_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("wood shakes, asbestos, lead flashing or lead paint", "food-grade", "never a drum that held",
                   "Opaque", "screened against mosquitoes", "8.3 lb a gallon", "confined space", "never alone",
                   "power line", "coliform bacteria", "boil it a full minute", "8 drops of plain 6% bleach"):
        assert safety in said, safety


def test_the_rainwater_figures_agree_with_their_sums_and_its_question_reaches_the_rain_tool():
    import tools.cloud_tests as ct

    ct.stub_missing()
    from core import assistant_turn, rain_catchment, salvage_rain_path

    said = " ".join(s for stage in salvage_rain_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert round(rain_catchment.gallons(400, 1)) == 199 and "about 199 gallons an inch" in said
    assert salvage_rain_path.first_flush_gallons(400) == 4 and "about 4 gallons" in said
    assert salvage_rain_path.first_flush_gallons(50) == 2  # never less than 2
    ask = "how much rain could I catch off a 400 square foot roof?"
    assert ask in said
    assert assistant_turn._own_tool_for(SimpleNamespace(), ask)[0] == "rain_catchment"


def test_each_rainwater_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_rain_path

    program = salvage_rain_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    assert paths.stage_of(book, program).number == 1
    book.attempt(program, "rain_roof_measured", True, value=400)
    assert paths.stage_of(book, program).number == 2
    book.attempt(program, "rain_flush_built", True)
    book.attempt(program, "rain_tank_set", True)
    assert paths.stage_of(book, program).number == 3  # the first rain's gallons still to count
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"rain_roof_measured", "rain_caught"}
