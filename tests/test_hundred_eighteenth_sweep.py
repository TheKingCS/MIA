"""
tests.test_hundred_eighteenth_sweep
=====================================

His work and its upkeep through a whole turn (a sweep, 2026-12-03): "what's left to do on the barn?" and "how many
hours did I work on the barn?" went to the model, "how much do I charge for mowing?" did too, and "when should I
change the oil in my truck?" was never the upkeep's. Now core/assistant_turn.left_on says a project's open tasks,
"work" counts as hours asked, "mowing" alone is a lawn's going rate (core/service_rates), and "when should I..." is
the upkeep interval's, with his own task's next time (core/maintenance_said._when_next).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, maintenance_said, project_time, service_rates


def _project(monkeypatch, tasks, hours=0.0):
    """A context with one project, the Barn, its tasks, and its logged hours."""
    monkeypatch.setattr(project_time, "total", lambda project, *a: hours)
    return E(tasks=E(tasks_for_project=lambda pid: tasks)), E(name="Barn", project_id="b", status="Active")


def test_whats_left_on_a_project(monkeypatch):
    """Its open tasks, soonest due first, with how many are done and his hours."""
    context, barn = _project(monkeypatch, [E(title="Frame walls", done=True, due_date=""),
                                          E(title="Doors", done=False, due_date=""),
                                          E(title="Roof", done=False, due_date="2026-12-20")], hours=6)
    assert assistant_turn.left_on(context, barn) == (
        "2 left on Barn: Roof (due 2026-12-20); Doors. 1 done. 6 hours logged on it so far.")


def test_a_project_with_nothing_open_or_no_tasks(monkeypatch):
    """All done said so; none at all said with how to add one."""
    context, barn = _project(monkeypatch, [E(title="Roof", done=True, due_date="")])
    assert assistant_turn.left_on(context, barn) == "Nothing left open on Barn: all 1 task done."
    context, barn = _project(monkeypatch, [])
    assert assistant_turn.left_on(context, barn).startswith("No tasks on Barn yet (Active).")


def test_the_left_question_names_the_project():
    """The project's words are read out of each way of asking; "work" is an hours question too."""
    for said in ("what's left to do on the barn?", "what do I still have to do on the barn",
                 "what's next on the barn project?", "what's left on the barn"):
        assert assistant_turn._LEFT_ASK.match(said).group("p") == "barn", said
    assert assistant_turn._HOURS_ASK.match("how many hours did I work on the barn?").group("p") == "the barn"


def test_mowing_alone_is_a_lawns_rate():
    """"mowing" with nothing after it is a lawn's; a field's stays brush hogging."""
    assert service_rates.rate(None, "how much do I charge for mowing?").startswith("For mowing a lawn")
    assert service_rates.rate(None, "how much do I charge for mowing a field?").startswith("For brush hogging")


def test_when_should_i_is_the_upkeeps_route():
    """"when should I change the oil?" reaches the upkeep interval's route; "my mind" is never upkeep."""
    route = next(rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "maintenance_how_often")
    assert route.search("when should I change the oil in my truck?")
    assert route.search("when should I clean the chimney?")


def test_when_next_from_his_meter(monkeypatch):
    """His meter task's miles to go, or due now."""
    from core import maintenance_manager as mm

    task = E(task_id="t", meter_interval=5000, meter_unit="miles")
    monkeypatch.setattr(mm, "next_occurrence_date", lambda *a: None)
    context = E(maintenance=E(readings_for_task=lambda tid: []))
    monkeypatch.setattr(mm, "meter_used_since_last", lambda t, r: 3200.0)
    assert maintenance_said._when_next(context, task, date(2026, 12, 3)) == " Right now about 1,800 miles to go."
    monkeypatch.setattr(mm, "meter_used_since_last", lambda t, r: 5100.0)
    assert maintenance_said._when_next(context, task, date(2026, 12, 3)) == (
        " Right now it's due now (5,100 miles since it was last done).")
    monkeypatch.setattr(mm, "meter_used_since_last", lambda t, r: None)
    assert maintenance_said._when_next(context, task, date(2026, 12, 3)) == ""
