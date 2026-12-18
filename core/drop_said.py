"""
core.drop_said
==============

What it is: "delete the mission mow the lawn", "remove the task dig the pit", "cancel the greenhouse project" and
"I'm not doing the greenhouse anymore" answered in code (sweep 194: each went to the model).
What it does: finds the mission, task or project the words name in his own records and deletes it through its tool
(delete_mission, delete_task, delete_project: undoable); a project said given up ("cancel", "I'm not doing",
"forget about") is never deleted on its own, she asks whether to delete or pause it, since deleting it loses where
it stood. A name that isn't one of his says so, with what he has.
How: `reply(context, prompt)` returns the words, or None when the prompt isn't one of these (the model then has it).
"""

import re

_LEAD = r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?"
_THE = r"(?:the\s+|my\s+|our\s+|that\s+)?"
_MISSION = re.compile(_LEAD + r"(?:delete|remove|drop|cancel)\s+" + _THE
                      + r"(?:mission|quest)\s+(?:called\s+|named\s+)?[\"']?(?P<name>[^\"'?]+?)[\"']?\s*[.!]?\s*$", re.I)
_TASK = re.compile(_LEAD + r"(?:delete|remove|drop|cancel)\s+" + _THE
                   + r"task\s+(?:called\s+|named\s+)?[\"']?(?P<name>[^\"'?]+?)[\"']?\s*[.!]?\s*$", re.I)
_PROJECT_DELETE = re.compile(_LEAD + r"(?:delete|remove)\s+" + _THE + r"(?:project\s+(?P<a>[^?]+?)|(?P<b>[^?]+?)\s+"
                             r"project)\s*[.!]?\s*$", re.I)
_PROJECT_DROP = re.compile(_LEAD + r"(?:(?:cancel|drop|scrap)\s+" + _THE + r"(?:project\s+(?P<a>[^?]+?)|(?P<b>[^?]+?)"
                           r"\s+project)|(?:i'?m|we'?re|i am|we are)\s+not\s+doing\s+" + _THE
                           + r"(?P<c>[^?]+?)(?:\s+project)?\s+any\s?more|forget\s+(?:about\s+)?" + _THE
                           + r"(?P<d>[^?]+?)\s+project)\s*[.!]?\s*$", re.I)


def _project(context, name: str):
    """His project the name is ("the greenhouse project" is Greenhouse), or None."""
    projects = getattr(context, "projects", None)
    wanted = re.sub(r"^(?:the|my|our)\s+|\s+project$", "", " ".join(str(name or "").lower().split()))
    if projects is None or not wanted:
        return None
    return next((p for p in projects.all_projects() if p.name.lower() == wanted), None)


def reply(context, prompt: str):
    """The answer to deleting a mission, a task or a project by name, or to giving up on a project (asked: delete
    or pause); None when the prompt is none of those, or (giving up) names none of his projects."""
    from core.core_runtime import _mission_named

    said = str(prompt or "").replace("’", "'").strip()
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    found = _MISSION.match(said)
    if found and getattr(context, "missions", None) is not None:
        mission = _mission_named(context, found.group("name"))
        if mission is None:
            active = [m.name for m in context.missions.all_missions() if m.status == "active"]
            return (f"I don't have a mission called '{found.group('name')}'."
                    + (f" Your missions: {', '.join(active[:8])}." if active else ""))
        return actions.execute(context, "delete_mission", {"name": mission.name})
    found = _TASK.match(said)
    if found and getattr(context, "tasks", None) is not None:
        return actions.execute(context, "delete_task", {"title": found.group("name").strip()})
    found = _PROJECT_DELETE.match(said)
    if found:
        project = _project(context, found.group("a") or found.group("b"))
        if project is not None:
            return actions.execute(context, "delete_project", {"name": project.name})
        return None
    found = _PROJECT_DROP.match(said)
    if found:
        project = _project(context, next(g for g in found.groups() if g))
        if project is None:
            return None
        return (f"Should I delete {project.name}, or pause it so it's there if you come back to it? Say "
                f"\"delete the {project.name.lower()} project\" or \"pause the {project.name.lower()} project\".")
    return None
