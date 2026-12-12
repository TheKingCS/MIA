"""Debriefs after a market day (core/event_debrief.py): his words kept with the day's numbers (money per booth hour,
sold out, didn't move), lessons offered from his words and kept only when he says, and said again the day before
the next time at that place."""

from datetime import datetime

import pytest

from core import event_debrief as ed
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_lessons_are_read_from_his_words():
    words = "Great day. Next time bring more wands! Should have brought the tent; the music was nice."
    assert ed.lessons_in(words) == ["Next time bring more wands", "Should have brought the tent"]
    assert ed.lessons_in("Sold a lot. Nice people.") == []


def test_a_debrief_keeps_the_days_numbers_and_the_lessons_he_keeps(maker):  # noqa: F811
    w = maker
    wand = w.craft_recipes.add_recipe("Wand", price=30)
    spoon = w.craft_recipes.add_recipe("Spoon", price=20)
    job = w.jobs.add_job("Wands", status="Complete")
    w.jobs.update_job(job.job_id, recipe_id=wand.recipe_id)
    m = w.business.start_market("Hillsdale Faire", "2026-12-05", {wand.recipe_id: 3, spoon.recipe_id: 2})
    w.ledger.add_revenue(90, "Sold Wand", date="2026-12-05", job_id=job.job_id, quantity_sold=3,
                         notes=f"market:{m.market_id}")
    w.business.update_market(m.market_id, status="closed")
    [ask] = ed.offer(w, datetime(2026, 12, 6, 9))
    assert ask.topic == "event_debrief"
    with pytest.raises(ActionError):
        do(w, "debrief.add", words="")
    p = do(w, "debrief.add", words="Next time bring more wands. Should have brought the tent.", booth_hours=6,
           weather="cold and windy", photo="C:/photos/booth.jpg")
    assert p.status == "executed" and "$15.00 a booth hour" in p.result and "sold out: Wand" in p.result
    assert "didn't move: Spoon" in p.result and "1. Next time bring more wands" in p.result
    d = ed.book(w).items("debriefs")[0]
    assert d["weather"] == "cold and windy" and d["photo"] == "C:/photos/booth.jpg"
    assert ed.offer(w, datetime(2026, 12, 6, 9)) == []  # debriefed: no more asking
    do(w, "lesson.keep", debrief_id=d["id"], index=1)
    do(w, "lesson.keep", text="Get there by 7", place="Hillsdale Faire")
    assert ed.lessons_for(w, "hillsdale faire") == ["Next time bring more wands", "Get there by 7"]
    assert "Next time bring more wands" in ed.say(w, "what did I learn at the Hillsdale Faire?")
    w.business.start_market("Hillsdale Faire", "2027-01-09", {})
    [tip] = ed.offer(w, datetime(2027, 1, 8, 9))
    assert tip.topic == "event_lessons" and "Get there by 7" in tip.message
