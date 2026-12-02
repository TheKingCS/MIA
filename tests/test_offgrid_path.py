"""
tests.test_offgrid_path
=========================

Off-grid water and power (core/offgrid_path.py): the course is whole and his words find it; its tank check passes
from the tank levels he's logged (the data logger's water: series), never his say-so; its safety lines are in its
lessons; and it's the Water and power area's course on My Homestead.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import paths


def test_the_course_is_whole_found_by_his_words_and_on_my_homestead():
    paths._builtins()
    from core import offgrid_path, self_reliance

    assert paths.problems(offgrid_path.PROGRAM) == []
    assert paths.find_program(None, "I want to learn about off grid solar power").id == "offgrid"
    assert paths.find_program(None, "teach me rain catchment").id == "offgrid"
    area = next(a for a in self_reliance.AREAS if a.id == "power")
    assert "offgrid" in area.programs
    steps = " ".join(s for stage in offgrid_path.STAGES for lesson in stage.lessons for s in lesson.steps)
    for safety in ("at least 20 feet from the house", "transfer switch", "fuse or breaker right at the battery",
                   "licensed electrician", "CO alarm"):
        assert safety in steps


def test_storing_water_passes_from_the_tank_levels_he_logged(tmp_path):
    """Four tank levels since the stage began pass it, only the water: series counted; dated today, as the stage
    starts today."""
    paths._builtins()
    from datetime import date

    from core import offgrid_path

    today = date.today().isoformat()  # the stage starts today, and only readings since then count (it had been
    # dated 2026-12-01 and failed the next day)
    logged = {"water:cistern": [E(timestamp=f"{today}T09:00:00")] * 3, "garden soil": [E(timestamp=today)]}
    book = paths.PathBook(None, data_dir=tmp_path)
    context = E(paths=book, data_logger=E(list_series=lambda: list(logged), readings_for=lambda s: logged[s]))
    book.start(offgrid_path.PROGRAM)
    _stage, check = offgrid_path.PROGRAM.check("tank_levels")
    assert paths.SOURCES["water_levels"].read(context, "2026-11-01") == 3.0  # only the water: series
    assert not paths.check_records(context, offgrid_path.PROGRAM, check)["passed"]
    logged["water:rain barrel"] = [E(timestamp=f"{today}T10:00:00")]
    assert paths.check_records(context, offgrid_path.PROGRAM, check)["passed"]
    assert paths.SOURCES["water_levels"].read(E(), "2026-11-01") is None  # no data logger: not kept here
