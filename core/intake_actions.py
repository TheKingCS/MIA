"""
core.intake_actions
=====================

What MIA was shared, kept on his yes (the owner's shop, 2026-12-09), on the action contract in core/actions.py:
proposed in plain words, approved, run, undoable (every store here writes through atomic_write_text).

- `video.recipe_save`: a recipe drafted from a how-to video (core/video_recipe.py) saved as his craft recipe, its
  notes saying it came from a video and is to be checked, and as a Workshop project too when he asked for one
  (`as_project`).
- `event.going`: an event he's going to (core/event_intake.py): its days on the calendar, and when he's selling
  there, the vendor checklist to verify, a mission to get ready and the market day (opened now only when it's today).

Both are proposed by MIA and held for a person (DEC-0293): something she read (a video, a web page) started them.
Registered into ACTION_TYPES when this module is imported (core/actions.py's import list, or the say() that
proposes one).
"""

from __future__ import annotations

import re

from core.actions import ACTION_TYPES, ActionError, ActionType, _need


# ---------------------------------------------------------------- video.recipe_save


def _hours(params) -> float:
    """The recipe's hours from the params (0 when blank); ActionError when it isn't a sane number."""
    raw = params.get("est_hours")
    if raw in (None, ""):
        return 0.0
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ActionError("Hours has to be a number.") from None
    if not 0 <= value <= 200:
        raise ActionError("Hours has to be between 0 and 200.")
    return value


def _recipe_fields(params) -> tuple[str, dict]:
    """The recipe's name and fields from the params, checked: a name, material lines that read (parse_lines), at
    least one material or step."""
    from core.craft_recipes import parse_lines

    name = " ".join(str(params.get("name") or "").split())[:80]
    if not name:
        raise ActionError("The recipe needs a name.")
    materials = str(params.get("materials") or "").strip()
    steps = str(params.get("steps") or "").strip()
    if not materials and not steps:
        raise ActionError("There's nothing in it to save: no materials or steps.")
    if materials and len(parse_lines(materials)) != len([l for l in materials.splitlines() if l.strip()]):
        raise ActionError("One of the material lines doesn't read; fix it on the card first.")
    return name, {"materials": materials, "tools": str(params.get("tools") or "").strip(), "steps": steps,
                  "est_hours": _hours(params), "notes": str(params.get("notes") or "").strip(),
                  "category": "from a video"}


def _recipe_save_describe(context, params) -> str:
    """The sentence the approval card shows for `video.recipe_save` (Propose); raises ActionError when it can't be
    done. It says it's from a video and to be checked."""
    _need(context, "craft_recipes")
    name, fields = _recipe_fields(params)
    count = len([l for l in fields["materials"].splitlines() if l.strip()])
    steps = len([s for s in fields["steps"].splitlines() if s.strip()])
    project = str(params.get("as_project") or "").lower() in ("yes", "true", "1")
    if project:
        _need(context, "projects")
    return (f"Save \"{name}\" as a recipe ({count} material{'s' if count != 1 else ''}, {steps} "
            f"step{'s' if steps != 1 else ''}), drafted from a video and marked to check"
            + (", and start it as a project" if project else ""))


def _recipe_save(context, params) -> str:
    """Does `video.recipe_save` once approved: the recipe added to his craft recipes (and a project made when asked),
    and says what happened."""
    name, fields = _recipe_fields(params)
    recipe = context.craft_recipes.add_recipe(name, **fields)
    said = f"Saved \"{recipe.name}\" in your recipes, marked as drafted from a video: check it against the video."
    if str(params.get("as_project") or "").lower() in ("yes", "true", "1"):
        steps = fields["steps"] or "See the recipe."
        context.projects.add_project(recipe.name, description=f"From the recipe drafted from a video "
                                                              f"({params.get('source') or 'shared video'}).\n{steps}")
        said += " It's a project too."
    return said


# ---------------------------------------------------------------- event.going


def _event(params):
    """The event a card carries, checked: a name and a real first day; ActionError otherwise."""
    from core.event_intake import facts_of

    facts = facts_of(params)
    if not facts.name:
        raise ActionError("The event needs a name.")
    if not facts.start:
        raise ActionError("The event needs a date (like 2027-03-14).")
    if facts.end < facts.start:
        raise ActionError("The event can't end before it starts.")
    if facts.time and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", facts.time):
        raise ActionError("The time looks like 09:30.")
    return facts


def _selling(params) -> bool:
    """Whether the card says he's selling there."""
    return str(params.get("selling") or "").lower() in ("yes", "true", "1")


def _going_describe(context, params) -> str:
    """The sentence the approval card shows for `event.going` (Propose); raises ActionError when it can't be done."""
    from core.event_intake import describe_plan

    _need(context, "calendar")
    return describe_plan(_event(params), _selling(params))


def _going(context, params) -> str:
    """Does `event.going` once approved (core/event_intake.apply_plan), and says what happened."""
    from core.event_intake import apply_plan

    try:
        return apply_plan(context, _event(params), _selling(params))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Adds the intake action kinds to ACTION_TYPES. Runs once, when this module is imported."""
    for kind in (
        ActionType("video.recipe_save", "Save Recipe",
                   {"name": "the recipe's name", "materials": "one material per line (\"2 pcs wooden spool\")",
                    "tools": "one tool per line", "steps": "one step per line, with its time in the video",
                    "est_hours": "about how long one takes (blank: unknown)", "notes": "where it came from, what's "
                    "unclear", "source": "the video", "as_project": "\"yes\" to start it as a project too"},
                   _recipe_save_describe, _recipe_save),
        ActionType("event.going", "Add To My Plans",
                   {"name": "the event", "start": "its first day", "end": "its last day (blank: one day)",
                    "time": "when it starts (HH:MM, blank: all day)", "place": "where", "url": "its page",
                    "selling": "\"yes\" when he's selling there", "how": "where each detail came from (JSON)"},
                   _going_describe, _going),
    ):
        ACTION_TYPES[kind.kind] = kind


KINDS = ("video.recipe_save", "event.going")

_register()
