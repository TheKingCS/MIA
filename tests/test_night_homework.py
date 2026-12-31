"""MIA's homework (DEC-0320, core/night_homework.py): a failed exercise comes back with a diagnosis, a worked example
and a drill, is done again, and counts as learned only on a later check with no help; and a night does it first."""

import json
from datetime import date, datetime, timedelta

from core import night_homework as hw
from core import night_school as ns
from tests.test_night_school import FakeLab, exercise, school  # noqa: F401  (the fixture)

DAY = date(2026, 12, 30)
TAUGHT = {"note": "List every requirement.", "gap": "missed", "example": "Given three names, tick off each.",
          "drill": exercise(title="Just one name", test_name="tests/test_night_one_name.py")}


def later(days):
    """A date this many days after the first."""
    return DAY + timedelta(days=days)


def test_the_way_back_from_a_failure(tmp_path):
    item = hw.assign(tmp_path, exercise(real=True), TAUGHT, "+wrong()", DAY, drill_ok=True)
    assert hw.due(tmp_path, DAY) == [] and [i["id"] for i in hw.due(tmp_path, later(1))] == ["HW-0001"]
    assert hw.exercise_of(item)["title"] == "Just one name" and item["drill"]["real"] is False
    assert "+wrong()" not in hw.guide(item)  # the drill is its own exercise
    item = hw.record(tmp_path, "HW-0001", "pass", later(1))
    assert item["step"] == "redo" and hw.exercise_of(item)["title"] == "Count the stuck tasks"
    help_ = hw.guide(item)
    assert "List every requirement." in help_ and "tick off each" in help_ and "+wrong()" in help_
    item = hw.record(tmp_path, "HW-0001", "pass", later(2))
    assert item["step"] == "check" and hw.checks_due(tmp_path, later(8)) == []
    assert "\"review_of\": \"HW-0001\"" in hw.for_teacher(tmp_path, later(9))
    assert hw.learned(tmp_path, "HW-0001", later(9))["step"] == "learned"
    assert hw.learned(tmp_path, "HW-0001", later(9)) is None and hw.for_teacher(tmp_path, later(30)).startswith("Her usual")


def test_a_failed_check_starts_new_homework(tmp_path):
    hw.assign(tmp_path, exercise(), TAUGHT, "", DAY)
    hw.record(tmp_path, "HW-0001", "pass", later(1))
    new = hw.assign(tmp_path, exercise(review_of="HW-0001", test_name="tests/test_night_again.py"), TAUGHT, "", later(8))
    assert new["id"] == "HW-0002" and hw.get(tmp_path, "HW-0001")["step"] == "closed"


def test_what_stays_too_hard_is_parked_and_her_teacher_told(tmp_path):
    hw.assign(tmp_path, exercise(), TAUGHT, "", DAY)
    assert hw.assign(tmp_path, exercise(), TAUGHT, "", DAY)["id"] == "HW-0001"  # one at a time for an exercise
    for n in range(hw.TRIES):
        item = hw.record(tmp_path, "HW-0001", "fail", later(n + 1), {"note": f"Another way {n}."}, f"+try{n}")
    assert item["step"] == "parked" and item["note"] == "Another way 2." and item["example"] == TAUGHT["example"]
    assert hw.due(tmp_path, later(30)) == [] and "Too hard for her so far" in hw.for_teacher(tmp_path, later(30))
    assert hw.habits(tmp_path) == [("missed", 1)] and "list every one" in hw.checklist(tmp_path)


def test_unreadable_homework_is_none_not_a_crash(tmp_path):
    (tmp_path / "homework.json").write_text("{not json")
    assert hw.items(tmp_path) == [] and hw.summary(tmp_path)["open"] == []


def teacher(prompts, review=""):
    """A teacher who sets one exercise a night (a check when told) and diagnoses a failure."""
    def ask(_provider, prompt):
        prompts.append(prompt)
        if "set her exercises" in prompt:
            extra = {"review_of": review} if review else {}
            return json.dumps({"pick_agrees": True, "exercises": [exercise(**extra)]})
        return json.dumps(TAUGHT if "She just failed" in prompt else {"note": "Good."})
    return ask


def a_night(school, day, prompts, passes, review=""):
    """One night of school on a day, her work passing or not."""
    at = datetime(2026, 12, 30, 1, 30) + timedelta(days=day)
    fake = FakeLab(school.tmp, passes=passes)
    night = ns.night(at, ask=teacher(prompts, review), lab=fake, one_test=lambda w, n: False,
                     shadow=lambda tid: {"outcome": "pass"}, clock=lambda: at, config=dict(ns.DEFAULTS),
                     store=school.store, tasks_dir=school.tasks, log=school.log)
    return night, fake


def test_a_night_does_homework_first_and_sets_it_for_what_she_fails(school):
    prompts = []
    first, _ = a_night(school, 0, prompts, passes=False)
    assert first["homework"] == [] and first["lessons"][0]["homework"] == "HW-0001"
    second, fake = a_night(school, 1, prompts, passes=True)
    assert [(h["step"], h["outcome"], h["next"]) for h in second["homework"]] == [("drill", "pass", "redo")]
    third, fake = a_night(school, 2, prompts, passes=True)
    assert third["homework"][0]["next"] == "check"
    assert "1 of 1 homework" in school.log.read_text(encoding="utf-8")
    assert "Homework HW-0001, redo [pass]" in ns.describe(third)
    assert ns.report_card(school.store)["engine changes"]["lessons"] == 3  # homework, done with help, isn't in her marks
    prompts.clear()
    last, _ = a_night(school, 9, prompts, passes=True, review="HW-0001")
    assert "\"review_of\": \"HW-0001\"" in prompts[0] and last["lessons"][0]["learned"] == "HW-0001"


def test_an_exercise_whose_test_cant_even_load_is_the_teachers_mistake(tmp_path, monkeypatch):
    """Its import of the new file is at the top, so the old code gives an error with no test's name: no proof."""
    said = "ERROR tests/test_night_stuck_count.py\n== 1 error in 0.2s =="
    monkeypatch.setattr(ns, "_test_run", lambda w, n: (False, said))
    done = ns.lesson(exercise(), lab=FakeLab(tmp_path))
    assert done["outcome"] == "invalid" and "can't be loaded" in done["summary"]
    assert ns._fails_by_name("FAILED tests/test_a.py::test_it - assert 0\n== 1 failed in 0.2s ==")


def test_the_help_reaches_her_with_the_test_to_run(tmp_path):
    fake = FakeLab(tmp_path)
    ns.lesson(exercise(), lab=fake, one_test=lambda w, n: False, guide="What went wrong: this.", checklist="- tick off")
    assert "run_tests" in fake.plan and "tests/test_night_stuck_count.py" in fake.plan
    assert "What went wrong: this." in fake.plan and "Your usual mistakes" in fake.plan and "- tick off" in fake.plan
