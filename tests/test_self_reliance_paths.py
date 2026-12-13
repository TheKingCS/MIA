"""
tests.test_self_reliance_paths
================================

The self-reliance courses (2026-11-29): Greenhouse growing, Backyard chickens, Food preservation and Homestead crafts
(its selling check from the ledger; soap scum or wax on the car no craft lesson) are registered
on core/paths.py's method with their stages, skills and checks; their recorded checks read his own records since a
date (eggs in the flock book, harvests weighed, jars on the canning shelf); their how-tos are answered from their
lessons, never pickleball, a house's heat, a dryer vent or beer. The Fable review's: every canning question reaches
a lesson with its safety steps (pickled eggs refrigerator-only, no Instant Pot, never taste a doubtful jar), and an
owl's nest box, a marathon run or a power cycle are no course's.
"""

from types import SimpleNamespace

import pytest

from core import lesson_answer, life_milestones, paths


@pytest.mark.parametrize("program_id, skill, stages", [
    ("greenhouse", "greenhouse_management", 5), ("chickens", "animal_care", 4), ("preserving", "preserving", 4)])
def test_the_courses_are_registered_with_their_skills_and_stages(program_id, skill, stages):
    program = paths.program_of(None, program_id)
    assert program is not None and program.skill == skill and len(program.stages) == stages
    assert paths.problems(program) == []
    recorded = [c for s in program.stages for c in s.checks if c.how == "recorded"]
    assert recorded and {c.source for c in recorded} <= set(paths.SOURCES)


def test_the_egg_check_reads_the_flock_book_since_a_date(tmp_path):
    from core.flock import FlockBook

    context = SimpleNamespace()
    context.flock = book = FlockBook(context, data_dir=tmp_path)
    hens = book.add_flock("Hens")
    book.log(hens.flock_id, "eggs", on="2026-10-01", count=40)
    book.log(hens.flock_id, "eggs", on="2026-11-20", count=12)
    book.log(hens.flock_id, "feed", on="2026-11-21", pounds=50, cost=20)
    assert paths.SOURCES["eggs"].read(context, "2026-11-01") == 12
    assert life_milestones.eggs_collected(context) == 52
    assert paths.SOURCES["eggs"].read(SimpleNamespace(), "2026-11-01") is None  # no flock book: not kept here


def test_the_harvest_check_counts_weighed_harvests_since_a_date(monkeypatch):
    from core import life_events

    monkeypatch.setattr(life_events, "events_for", lambda context, **kw: [])
    batch = SimpleNamespace(harvests=[{"date": "2026-10-01", "amount": 8, "unit": "lb"},
                                      {"date": "2026-11-05", "amount": 32, "unit": "oz"},
                                      {"date": "2026-11-06", "amount": 3, "unit": "heads"}])
    context = SimpleNamespace(grow_lab=SimpleNamespace(batches=[batch]))
    assert paths.SOURCES["harvest_lb"].read(context, "2026-11-01") == 2
    assert life_milestones.produce_pounds(context) == 10


def test_the_jar_check_counts_canned_events_since_a_date(monkeypatch):
    from core import life_events

    events = [life_events.LifeEvent(event_id=i, at=at, type="canned", summary="", payload={"jars": jars})
              for i, at, jars in (("a", "2026-08-01T10:00:00", 7), ("b", "2026-11-10T10:00:00", 5))]
    monkeypatch.setattr(life_events, "events_for", lambda context, **kw: events)
    assert paths.SOURCES["jars"].read(SimpleNamespace(), "2026-11-01") == 5
    assert life_milestones.jars_canned(SimpleNamespace()) == 12


@pytest.mark.parametrize("words, lesson", [
    ("how do I can green beans", ("preserving", "canner")), ("how do I pressure can venison?", ("preserving", "canner")),
    ("how do I can tomatoes", ("preserving", "acid")), ("how do I make sauerkraut", ("preserving", "ferment")),
    ("how do I pickle cucumbers", ("preserving", "pickle")), ("how do I blanch vegetables", ("preserving", "freeze_dry")),
    ("how big should a chicken coop be", ("chickens", "space")), ("how many nest boxes do I need", ("chickens", "space")),
    ("how do I keep raccoons out of the coop", ("chickens", "predators")),
    ("how warm should a brooder be", ("chickens", "brooder")),
    ("how do I add new chickens to my flock", ("chickens", "biosecurity")),
    ("how do I vent a greenhouse", ("greenhouse", "heat_vent")),
    ("how do I keep my greenhouse warm in winter", ("greenhouse", "heat_safe")),
    ("how do I hand pollinate squash", ("greenhouse", "pollinate")),
    ("how do I cycle an aquaponics system", ("greenhouse", "cycle")),
    ("how do I get rid of aphids in the greenhouse", ("greenhouse", "ipm")),
])
def test_their_how_tos_are_answered_from_their_lessons(words, lesson):
    assert lesson_answer.find(words) == lesson, words


@pytest.mark.parametrize("words", [
    "how do I play pickleball", "how big should my garden be", "how warm should my house be", "how do I heat my house",
    "how do I warm up the car", "how do I ferment beer", "how do I vent my dryer", "how big is a fox",
])
def test_what_their_words_also_mean_is_left_alone(words):
    found = lesson_answer.find(words)
    assert found is None or found[0] not in ("greenhouse", "chickens", "preserving"), words


def test_the_older_lessons_keep_their_questions():
    """The older lessons keep what they teach (curing onions for storage); storing onions and potatoes in the kitchen
    went to their own tables (2026-12-02, 2026-12-13)."""
    assert lesson_answer.find("how do I cure onions for storage") == ("gardening", "dry_store")
    # storing onions in the kitchen is core/kitchen_making's STORAGE now (a food storage sweep, 2026-12-13)
    assert lesson_answer.find("how do I store onions") is None
    # one crop's keeping, potatoes', is core/land_rules' own now (a sweep, 2026-12-02)
    assert lesson_answer.find("how do I store potatoes") is None
    assert lesson_answer.find("how do I check chickens for mites") == ("gardening", "flock_care")
    said = lesson_answer.reply(None, "how do I can green beans")
    assert said.startswith('From the Food preservation course, "The pressure canner"') and "240" in said


def test_homestead_crafts_is_a_course_and_its_selling_check_reads_the_ledger(tmp_path):
    from core.ledger_manager import LedgerManager

    program = paths.program_of(None, "crafts")
    assert program is not None and program.skill == "crafting" and paths.problems(program) == []
    context = SimpleNamespace()
    context.ledger = ledger = LedgerManager(context, data_dir=tmp_path)
    ledger.add_revenue(12, "soap", date="2026-11-02")
    ledger.add_revenue(30, "candle", date="2026-10-01")
    ledger.add_revenue(0, "a gift", date="2026-11-03")
    assert paths.SOURCES["sales"].read(context, "2026-11-01") == 1
    assert paths.SOURCES["sales"].read(SimpleNamespace(), "2026-11-01") is None


@pytest.mark.parametrize("words, lesson", [
    ("how do I make soap", ("crafts", "lye_safe")), ("how do I handle lye safely", ("crafts", "lye_safe")),
    ("how do I make candles", ("crafts", "melt_pour")), ("what size wick for a mason jar", ("crafts", "wick")),
    ("how do I saddle stitch", ("crafts", "cut_stitch")), ("how do I burnish leather edges", ("crafts", "cut_stitch")),
])
def test_the_crafts_how_tos_are_answered_from_its_lessons(words, lesson):
    assert lesson_answer.find(words) == lesson, words


@pytest.mark.parametrize("words", [
    "how do I make soap scum go away", "how do I melt wax off my car", "how do I unclog a drain with lye",
    "how do I fix my leather couch", "how do I clean candle wax off carpet", "how do I make soup",
])
def test_soap_scum_or_wax_on_the_car_are_no_craft_lessons(words):
    found = lesson_answer.find(words)
    assert found is None or found[0] != "crafts", words


@pytest.mark.parametrize("words, lesson", [
    ("how do I can peppers", ("preserving", "canner")), ("how do I can pumpkin", ("preserving", "canner")),
    ("how do I can tuna", ("preserving", "canner")), ("how do I can in an instant pot", ("preserving", "canner")),
    # a water bath asked of green beans is core/canning_times' plain no since the ninety-sixth sweep
    # (tests/test_ninety_sixth_sweep.py), never the canner's lesson
    # a jar's safety is core/kitchen_making's own answer since the preservation sweep (tests/test_preserving_sweep.py)
    ("how do I pickle eggs", ("preserving", "pickle")), ("how do I make pickles", ("preserving", "pickle")),
    ("how much space do chickens need", ("chickens", "space")),
    ("how many chickens in a 4x8 coop", ("chickens", "space")), ("how do I vent a coop", ("chickens", "space")),
    ("what temperature do chicks need", ("chickens", "brooder")), ("how do I wash eggs", ("chickens", "eggs")),
    ("how warm should my greenhouse be", ("greenhouse", "heat_vent")),
    ("how do I cool my greenhouse", ("greenhouse", "heat_vent")),
])
def test_the_reviews_missed_questions_reach_their_lessons(words, lesson):
    assert lesson_answer.find(words) == lesson, words


@pytest.mark.parametrize("words", [
    "how do I get out of a pickle", "how big is a pickle jar", "how big of a run should I do before a marathon",
    "how big is the coop project budget", "how do I build a nest box for owls", "how do I power cycle the system",
    "how do I cycle my septic system", "how do I pollinate my apple trees", "how do I attract pollinators to my garden",
    "how do I blanch almonds", "how do I set sticky traps for mice", "rats in the attic near the run of pipes",
])
def test_the_reviews_false_hits_are_left_alone(words):
    found = lesson_answer.find(words)
    assert found is None or found[0] not in ("greenhouse", "chickens", "preserving"), words


def test_the_canning_answers_carry_the_safety_steps():
    eggs = lesson_answer.reply(None, "how do I pickle eggs")
    assert "refrigerator-only" in eggs
    pot = lesson_answer.reply(None, "how do I can in an instant pot")
    assert "not a pressure canner" in pot
    from core import kitchen_making  # a jar's safety moved there, with its signs and never tasting (2026-12-10)

    doubtful = kitchen_making.making_food(None, "how do I know if my canned food is safe")
    assert "Never taste" in doubtful and "botulism" in doubtful
