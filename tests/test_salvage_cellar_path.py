"""
tests.test_salvage_cellar_path
================================

Build a root cellar (core/salvage_cellar_path.py, DEC-0310's staged walkthroughs for the smaller builds): the staged
build is whole and his words find it; each stage is finished by evidence (the cellar's temperature counted, the rest
said) before the next; its safety lines (811, never digging alone or deeper than the waist unshored, a freezer's
refrigerant and latch, drainage, a vent, apples apart, onions and squash never in one) are in its lessons; its
numbers agree with core/root_cellar.py's; and it's a course of the Water and power area.
"""

from __future__ import annotations

from core import paths


def test_the_root_cellar_build_is_whole_found_by_his_words_and_in_water_and_power():
    paths._builtins()
    from core import salvage_cellar_path, self_reliance

    assert paths.problems(salvage_cellar_path.PROGRAM) == []
    for words in ("I want to build a root cellar", "teach me how to build a root cellar", "underground food storage"):
        assert paths.find_program(None, words).id == "salvage_cellar", words
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "salvage_cellar" in area.programs


def test_the_root_cellars_safety_lines_are_written_into_the_lessons():
    from core import salvage_cellar_path

    said = " ".join(s for stage in salvage_cellar_path.STAGES for lesson in stage.lessons
                    for s in lesson.steps + lesson.watch)
    for safety in ("Call 811", "Never dig alone", "deeper than your waist", "certified technician",
                   "no child can ever be shut inside", "water never stands", "hardware cloth",
                   "Apples or pears in a separate container", "never go in a root cellar"):
        assert safety in said, safety


def test_the_root_cellars_lessons_agree_with_its_sums():
    from core import root_cellar, salvage_cellar_path

    assert round(root_cellar.bushels(55)) == 3 and round(root_cellar.bushels(root_cellar.FREEZER_CU_FT * 7.48)) == 6
    said = " ".join(s for stage in salvage_cellar_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    assert "12 in in the warm south, 4 ft or more in the far north" in said
    assert root_cellar.KEEPS["onion"][4] == "dry" and root_cellar.KEEPS["apple"][4] == "ethylene"


def test_each_root_cellar_stage_finishes_on_evidence_before_the_next(tmp_path):
    from core import salvage_cellar_path

    program = salvage_cellar_path.PROGRAM
    book = paths.PathBook(None, data_dir=tmp_path)
    book.start(program)
    book.attempt(program, "cellar_spot_ok", True)
    assert paths.stage_of(book, program).number == 1  # the container still to make safe
    book.attempt(program, "container_safe", True)
    assert paths.stage_of(book, program).number == 2
    counted = [c for s in program.stages for c in s.checks if c.how == "counted"]
    assert [(c.id, c.passes_at, c.unit) for c in counted] == [("cellar_temp", 40, "°F")]
