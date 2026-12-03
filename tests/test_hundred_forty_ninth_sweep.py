"""
tests.test_hundred_forty_ninth_sweep
======================================

What to do with his time, through a whole turn (a sweep, 2026-12-03): "I have two hours, what should I work on?", "what
should I do this afternoon?" and "what needs my attention?" had no plan and went to the model, and "what's the next
step on the shed?" too. The first three are now the today plan's (core/question_plans: what matters today, across
his apps); a project's next step is its first open task (core/project_manager.next_step), only for a project of his.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, question_plans
from core.project_manager import next_step


def test_his_free_time_is_the_today_plan():
    """Free hours, this afternoon and what needs him are today's; a battery's hours, the afternoon's weather, what he
    did this morning and hours of battery left never."""
    for said in ("I have two hours, what should I work on?", "what should I do this afternoon?",
                 "what needs my attention?", "I have a few hours, what should I do?"):
        found = question_plans.match(E(), said)
        assert found and found.name == "today", said
    for said in ("how long does a battery last for two hours?", "what's the weather this afternoon?",
                 "what did I do this morning?", "I have a few hours of battery left, is that enough?"):
        found = question_plans.match(E(), said)
        assert not found or found.name != "today", said


def _context():
    """A shed project with two open steps and one done, and a coop with none."""
    shed, coop = E(project_id="p1", name="Garden Shed"), E(project_id="p2", name="Chicken Coop")
    steps = {"p1": [E(title="Pour the footings", done=True, due_date="", created_at="1"),
                    E(title="Frame the walls", done=False, due_date="2026-12-20", created_at="2"),
                    E(title="Order the siding", done=False, due_date="", created_at="3")], "p2": []}
    return E(projects=E(all_projects=lambda: [shed, coop]), tasks=E(tasks_for_project=lambda pid: steps[pid]),
             assistant_actions=E(_actions={}))


def test_a_projects_next_step():
    """The first open task, soonest due first, and how many are left; none open asked; no project of his, None."""
    assert next_step(_context(), "garden shed") == "Next on Garden Shed: Frame the walls, due 2026-12-20. Then 1 more."
    assert next_step(_context(), "chicken coop").startswith("Chicken Coop has no open steps.")
    assert next_step(_context(), "barn") is None
    found = assistant_turn._PROJECT_NEXT.match("what's the next step on the garden shed?")
    assert found and found.group("what") == "garden shed"
    assert assistant_turn._own_tool_reply(_context(), "what's left on the chicken coop?").startswith("Chicken Coop has")
