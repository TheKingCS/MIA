"""
tools.echo_setup
==================

Turns on MIA's Echo skill (core/alexa_skill.py, docs/ECHO_PLAN.md) on this computer: saves the skill's id from the
Alexa developer console and whose MIA the Echo talks to. With one person on this computer that's them; with more, name
one. "--off" turns it off again.

    .venv\\Scripts\\python -m tools.echo_setup amzn1.ask.skill.xxxx            (the one person here)
    .venv\\Scripts\\python -m tools.echo_setup amzn1.ask.skill.xxxx --person Sam
    .venv\\Scripts\\python -m tools.echo_setup --off
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def choose(people: list, name: str = ""):
    """Pure logic. The person the Echo talks as: the one named (any case), or the only one there is; else a
    ValueError saying what to do."""
    if name:
        named = [p for p in people if p.name.strip().lower() == name.strip().lower()]
        if not named:
            raise ValueError(f"No one here is called {name}. People here: {', '.join(p.name for p in people)}.")
        return named[0]
    if len(people) == 1:
        return people[0]
    if not people:
        raise ValueError("No one is set up on this computer yet: open MIA and sign in first.")
    raise ValueError(f"Say whose MIA the Echo talks to with --person: {', '.join(p.name for p in people)}.")


def setup(config, profiles, skill_id: str = "", name: str = "", off: bool = False) -> str:
    """Saves the Echo's settings in `config` and says what was done; "--off" clears them."""
    if off:
        config.set("alexa.skill_id", "")
        config.set("alexa.profile_id", "")
        config.save()
        return "The Echo skill is off."
    if not skill_id.startswith("amzn1.ask.skill."):
        raise ValueError("That isn't a skill id: copy it from the Alexa developer console (it starts amzn1.ask.skill.).")
    person = choose(profiles.list_profiles(), name)
    config.set("alexa.skill_id", skill_id)
    config.set("alexa.profile_id", person.profile_id)
    config.save()
    return f"The Echo skill is on: it talks to {person.name}'s MIA. Restart MIA if she's running."


def main(argv=None) -> int:
    """Reads the arguments and saves the settings."""
    parser = argparse.ArgumentParser(description="Turn on MIA's Echo skill on this computer.")
    parser.add_argument("skill_id", nargs="?", default="", help="the skill id from the Alexa developer console")
    parser.add_argument("--person", default="", help="whose MIA the Echo talks to, when there's more than one")
    parser.add_argument("--off", action="store_true", help="turn the Echo skill off")
    args = parser.parse_args(argv)
    from core.app_context import AppContext
    from core.config_manager import ConfigManager
    from core.event_bus import EventBus
    from core.profile_manager import ProfileManager

    config = ConfigManager()
    context = AppContext(config=config, events=EventBus())
    try:
        print(setup(config, ProfileManager(context), args.skill_id, args.person, args.off))
    except ValueError as problem:
        print(problem)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
