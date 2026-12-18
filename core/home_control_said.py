"""
core.home_control_said
======================

What it is: "turn off the lights", "lock the doors", "turn up the heat" (sweep 196: each went to the model, which
could say it had done it). MIA has nothing that switches the house: sensors only send her readings (core/sensors).
What it does: answers in code that she can't do it from here, and what she can (a reminder), never a claim that
it's done. "Did I lock the shop?" says she can't know it and offers a reminder.
How: `answer(said)` returns the words, or None for anything else ("how do I turn off the water to the house" is a
how-to, never this).
"""

import re

_SWITCH = re.compile(
    r"^\s*(?:hey mia,?\s+)?(?:(?:can|could|would|will) you\s+)?(?:please\s+)?"
    r"(?:turn|switch|shut|flip|cut)\s+(?:(?:on|off|out|up|down)\s+(?:the|my|our|all the)\s+(?P<a>lights?|lamps?|heat|"
    r"heater|furnace|ac|air|air conditioning|thermostat|fans?|tv|television)|(?:the|my|our|all the)\s+(?P<b>lights?|"
    r"lamps?|heat|heater|furnace|ac|air|air conditioning|thermostat|fans?|tv|television)\s+(?:on|off|out|up|down))"
    r"(?:\s+in\s+the\s+[a-z ]{2,20})?(?:\s+please)?\s*[?.!]*\s*$"
    r"|^\s*(?:hey mia,?\s+)?(?:(?:can|could|would|will) you\s+)?(?:please\s+)?(?:lock|unlock)\s+(?:the|my|our)\s+"
    r"(?P<c>(?:front |back |side |shop |garage |barn )?doors?|house|shop|garage|barn|car|truck)(?:\s+please)?\s*[?.!]*\s*$"
    r"|^\s*(?:hey mia,?\s+)?(?:please\s+)?set\s+the\s+(?P<d>thermostat|heat)\s+to\s+\d{2}\b.{0,12}$", re.I)
_DID_I = re.compile(r"^\s*(?:hey mia,?\s+)?did\s+(?:i|we)\s+(?:remember to\s+)?(?:lock|close|shut)\s+(?:up\s+)?(?:the|my|"
                    r"our)\s+(?P<what>[a-z ]{2,25}?)\s*\??\s*$", re.I)


def answer(said: str):
    """The plain answer to switching or locking something in the house, or to "did I lock X?"; None otherwise."""
    said = str(said or "").replace("’", "'").strip()
    if _SWITCH.match(said):
        return ("I can't switch or lock anything in the house from here: nothing in MIA is wired to do that yet (the "
                "sensors you add only send me readings). I can remind you, like \"remind me to lock up at 9pm\".")
    found = _DID_I.match(said)
    if found:
        what = found.group("what").strip()
        return (f"I can't tell from here: nothing in MIA watches the {what}. If you'd like, I'll remind you each "
                f"night, like \"remind me every night at 9 to lock the {what}\".")
    return None
