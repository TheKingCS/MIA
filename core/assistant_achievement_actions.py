"""
core.assistant_achievement_actions
====================================

Achievements by voice and from the screen (the game layer, 2026-11-24; DEC-0125, both ways). The tool
`my_achievements` says what the Achievements page shows (core/achievement_cards.say): how many he's unlocked, the
latest, and the next he's closest to. `my_homestead` and `homestead_next` say what My Homestead shows (the
self-reliance map, core/self_reliance.py, 2026-11-29): each area's tier, what's built, and what to work on next and
why. Closing a card isn't an action: marking it seen is bookkeeping
(POST /api/achievements/seen, core/achievement_cards.mark_seen), kept out of undo and Recent Changes.
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction


def _mine(context, arguments: dict) -> str:
    """Tool my_achievements: the achievements unlocked, the latest, and the next closest (core/achievement_cards)."""
    from core.achievement_cards import say

    return say(context)


def _homestead(context, arguments: dict) -> str:
    """Tool my_homestead: the self-reliance map in words (core/self_reliance.say), by his own clock's day."""
    from core import clock, self_reliance

    return self_reliance.say(context, clock.today(context))


def _homestead_next(context, arguments: dict) -> str:
    """Tool homestead_next: the best three steps across the homestead's areas, each with why
    (core/self_reliance.say_next)."""
    from core import clock, self_reliance

    return self_reliance.say_next(context, clock.today(context))


def _homestead_mission(context, arguments: dict) -> str:
    """Tool homestead_mission: a card to make an area's next tier a mission (`homestead.mission`), the area from his
    words; his press makes it."""
    from core import self_reliance
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't put that to you from here: it's on My Homestead, Make It A Mission."
    area = self_reliance.area_named(str((arguments or {}).get("area") or (arguments or {}).get("question") or ""))
    if area is None:
        return ("Which area? Grow food, greenhouse, animals, preserve, build, woodworking, water and power, make and "
                "sell, or wild skills.")
    try:
        card = actions.propose(context, "homestead.mission", {"area": area})
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _homestead_month(context, arguments: dict) -> str:
    """Tool homestead_month: this month across the homestead (core/self_reliance.month): the areas in season with their
    next steps, his records' items and the season's usual work; and a card to make it a mission when he asks (make,
    or his words "make this month a mission"), or what's in the way."""
    from core import clock, self_reliance
    from core.actions import ActionError

    got = self_reliance.month(context, clock.today(context))
    lines = [f"{r['icon']} {r['title']} ({r['why']})" for r in got["areas"]]
    said = f"{got['label'][:1].upper()}{got['label'][1:]}: " + ("; ".join(lines) if lines else "no area is in season "
                                                                "with a step")
    if got["records"]:
        said += ". From your records: " + "; ".join(got["records"])
    if got["usual"]:
        said += ". The season's usual work: " + "; ".join(got["usual"])
    said += "."
    import re

    asked = bool((arguments or {}).get("make")) or bool(re.search(r"\b(?:make|turn)\b.*\bmission\b",
                                                                   str((arguments or {}).get("question") or ""), re.I))
    if got["mission"]:
        said += f" \"{got['mission']}\" is in your Missions."
    elif asked and getattr(context, "actions", None) is None:
        said += " I can't put it to you from here: press Make This Month A Mission on My Homestead."
    elif asked:
        try:
            card = context.actions.propose(context, "homestead.month", {})
            said += f" {card.summary}. It's waiting for your yes."
        except ActionError as problem:
            said += f" {problem}"
    else:
        said += " Say \"make this month a mission\" to have it as one."
    return said


def register_achievement_actions(registry) -> None:
    """Registers my_achievements (reached by "my achievements", "which achievement am I closest to" and the like; a
    bare "achievement" isn't enough), and the self-reliance map's my_homestead, homestead_next, homestead_mission and
    homestead_month."""
    registry.register(AssistantAction(
        name="my_achievements", domain="skills",
        description="His achievements log: how many he's unlocked (harvest, eggs, jars, structures built, missions, "
                    "workouts...), the latest with their dates, and the next tier he's closest to.",
        parameters={"type": "object", "properties": {}},
        handler=_mine, trigger_phrases=("my achievements", "achievements have i", "achievements log",
                                        "what have i unlocked", "what achievements", "closest achievement",
                                        "next achievement", "my milestones", "achievement am i", "achievements am i",
                                        "which achievement", "close to unlocking", "closest to unlocking"),
    ))
    registry.register(AssistantAction(
        name="my_homestead", domain="skills",
        description="His self-reliance map: each of nine areas (grow food, greenhouse, animals, preserve, build, "
                    "woodworking, water and power, make and sell, wild skills) at its tier from his courses, the "
                    "structures he's built and his records (harvest, eggs, jars, sales), and the next step.",
        parameters={"type": "object", "properties": {}},
        handler=_homestead, trigger_phrases=("self-sufficient", "self sufficient", "self-reliant", "self reliant",
                                             "homestead progress", "my homestead map", "homestead level",
                                             "how developed is my homestead", "self-sufficiency", "self sufficiency"),
    ))
    registry.register(AssistantAction(
        name="homestead_next", domain="skills",
        description="What to work on next across his homestead's areas, the best three, each with why: the least "
                    "developed, in season, and what it opens (a coop before chickens, a garden before preserving).",
        parameters={"type": "object", "properties": {}},
        handler=_homestead_next, trigger_phrases=("next for the homestead",
                                                  "next for my homestead", "focus on the homestead",
                                                  "more self-sufficient", "more self sufficient", "more self-reliant",
                                                  "homestead skill next", "homestead skill should i learn"),
    ))
    registry.register(AssistantAction(
        name="homestead_mission", domain="skills",
        description="Puts a card to make one of his homestead's areas (grow food, greenhouse, animals, preserve, "
                    "build, woodworking, water and power, make and sell, wild skills) a mission toward its next tier: "
                    "the record's next mark, the course's open checks and the next structure; his press makes it.",
        parameters={"type": "object", "properties": {"area": {"type": "string",
                                                              "description": "the area, in his words"}},
                    "required": ["area"]},
        handler=_homestead_mission, trigger_phrases=("homestead mission", "a mission for my animals",
                                                     "mission for the greenhouse", "next tier a mission"),
    ))
    registry.register(AssistantAction(
        name="homestead_month", domain="skills",
        description="This month across his homestead: the areas in season with their next steps, his garden's dates "
                    "and upkeep this month, and the season's usual work; make=true puts a card to make it a mission.",
        parameters={"type": "object", "properties": {"make": {"type": "boolean",
                                                              "description": "true when he asks to make it a mission"}}},
        handler=_homestead_month, trigger_phrases=("this month on the homestead", "month a mission",
                                                   "homestead this month", "month's missions"),
    ))
