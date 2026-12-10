"""
tests.test_salvage_spring_path
================================

Build a spring box (core/salvage_spring_path.py, DEC-0310's staged walkthroughs): the staged build is whole and his
words find it and start it; each stage is finished by evidence (the spring's gallons a minute at the eye and at the
tank counted, the rest said) before the next; its safety lines (what's uphill, the water's rights, a trench and
shoring, the ditch and fence, the lab test and disinfecting until it passes, frost) are in its lessons; its figure
agrees with `gallons_a_day`; the question it tells him to ask reaches the water tool; and it's a course of the Water
and power area.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import paths


def test_the_spring_box_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_spring_path, self_reliance

    assert paths.problems(salvage_spring_path.PROGRAM) == []
    for words in ("I want to build a spring box", "teach me to develop a spring", "how do I get water from my spring"):
        assert paths.find_program(None, words).id == "salvage_spring", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_spring" in area.programs


def test_the_spring_boxs_safety_lines_are_written_into_the_lessons():
    from core import salvage_spring_path

    said = " ".join(s for stage in salvage_spring_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("septic field, outhouse, barnyard or fuel tank", "water-rights office", "without shoring",
                   "never dug alone", "turn surface water away", "fence animals", "coliform bacteria",
                   "boil it a full minute", "8 drops of plain 6% bleach", "below frost", "food-grade"):
        assert safety in said, safety


def test_the_spring_boxs_figure_agrees_with_its_sum_and_its_question_reaches_the_water_tool():
    import tools.cloud_tests as ct

    ct.stub_missing()
    from core import assistant_turn, salvage_spring_path

    said = " ".join(s for stage in salvage_spring_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert salvage_spring_path.gallons_a_day(5 / 2) == 3600 and "about 3,600 gallons a day" in said
    ask = "how much water does a family of 4 need a day?"
    assert ask in said
    assert assistant_turn._own_tool_for(SimpleNamespace(), ask)[0] == "water_to_store"


def test_each_spring_box_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_spring_path

    program = salvage_spring_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "spring_flow", True, value=2.5)
    assert paths.stage_of(book, program).number == 1  # what's uphill still to check
    book.attempt(program, "spring_uphill_checked", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert {c.id for c in counted} == {"spring_flow", "spring_delivered"}
