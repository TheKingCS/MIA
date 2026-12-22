"""
tests/test_mixed_day_sweep_three_hundred_and_fourteen.py — mixed day sweep 314, a mixed morning.

What it is: the fixes from putting a morning's everyday sentences through whole turns. What it does: checks that
"what's my day look like" and "what's the most important thing today" reach get_today, and that "add pull wire to the
garage rewire" (no "project" said) adds a task under that project of his, while a list that isn't a project of his
("the grocery list") is left alone. How: the route list, and _project_task with stand-in projects and actions.
"""

from types import SimpleNamespace

from core import assistant_turn


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_the_days_questions_reach_get_today():
    for said in ("what's my day look like", "how's my day looking today", "what's the most important thing today",
                 "what's my top priority"):
        assert _reaches("get_today", said), said


def test_a_task_added_to_a_project_named_without_project():
    calls = []
    context = SimpleNamespace(
        projects=SimpleNamespace(all_projects=lambda: [SimpleNamespace(name="Quillbarn Rewire")]), tasks=object(),
        assistant_actions=SimpleNamespace(execute=lambda c, n, a: calls.append((n, a)) or "added"))
    assert assistant_turn._project_task(context, "add pull wire for the outlets to the quillbarn rewire") == "added"
    assert assistant_turn._project_task(context, "add milk to the grocery list") is None
    assert calls == [("add_task", {"project_name": "Quillbarn Rewire", "title": "Pull wire for the outlets"})]
