"""
Computer and phone help in code (DEC-0314 part 1, core/tech_help.py): everyday troubles and how-tos get the usual
first steps, the phone's own where a phone is named; a vehicle's or an appliance's trouble and a pasted message are
never its; its route is last, so MIA's own features keep theirs; "Excel is not responding" gets the frozen program's
steps, never the reply for someone unconscious (core/calm_checks.py), while a person not responding keeps the floor;
a frozen phone gets the phone's force-restart steps first.
"""

from types import SimpleNamespace

from core import assistant_turn, calm_checks, first_aid_floor
from core import tech_help as th

ASKED = {
    "how do I take a screenshot on my computer": "Windows key + Shift + S",
    "how do i take a screenshot on my phone": "Power and Volume Down",
    "my computer is so slow": "Startup apps",
    "excel is not responding": "End task",
    "my phone is frozen": "Force a restart",
    "my wifi keeps dropping": "unplug the modem and router",
    "why is my internet so slow": "speed test",
    "what's the difference between a modem and a router": "The modem brings the internet",
    "my earbuds won't connect to my phone": "pairing mode",
    "my printer says offline": "Printers & scanners",
    "there's no sound on my computer": "output",
    "my phone storage is full": "Free up space",
    "my computer's hard drive is almost full": "Cleanup recommendations",
    "how do I back up my phone photos": "Google Photos",
    "how should I back up my computer": "File History",
    "how do I update windows": "Windows Update",
    "how do i update my phone": "Software update",
    "I think my computer has a virus": "Full scan",
    "a pop-up says my computer is infected and to call microsoft support": "is a scam",
    "I forgot my windows password": "I forgot my PIN",
    "should I use a password manager": "password manager",
    "what is two factor authentication": "authenticator app",
    "how do I find my lost phone": "Find My Device",
    "my phone won't charge": "toothpick",
    "my phone battery drains fast": "Battery saver",
    "how do I transfer photos from my phone to my computer": "File transfer",
    "how do I uninstall a program": "Installed apps",
    "my computer won't turn on": "power strip",
    "how do I clear my browser cache": "Ctrl+Shift+Delete",
    "what are the keyboard shortcuts for copy and paste": "Ctrl+C",
}


def test_everyday_computer_and_phone_questions_get_their_first_steps():
    for said, part in ASKED.items():
        answer = th.tech_help(None, said)
        assert answer and part in answer, said


def test_a_vehicle_an_appliance_or_a_pasted_message_is_never_tech_help():
    for said in ("my truck's computer light is on", "the fridge freezer is full", "the dryer won't turn on",
                 "is this a scam: your package is waiting, click here", "how do I make bread"):
        assert th.tech_help(None, said) is None, said


def _turn(said):
    """The reply to `said` through her own answers, with the tech help tool registered."""
    from core.assistant_actions import AssistantActionRegistry

    registry = AssistantActionRegistry()
    th.register_tech_help_actions(registry)
    return assistant_turn._own_tool_reply(SimpleNamespace(assistant_actions=registry), said)


def test_the_route_answers_from_the_table_and_is_the_last_route():
    assert "Find My Device" in _turn("how do I find my lost phone")
    assert assistant_turn._OWN_TOOLS[-1][0] == "tech_help"


def test_a_frozen_program_gets_its_steps_and_a_person_not_responding_keeps_the_floor():
    assert calm_checks.answer("excel is not responding", None) == th.FROZEN_PROGRAM
    assert calm_checks.answer("the browser stopped responding", None) == th.FROZEN_PROGRAM
    for said in ("my dad is not responding", "he is not responding",
                 "the app is not responding and my son is not responding"):
        assert calm_checks.answer(said, None) is None, said
        assert first_aid_floor.kinds(said), said


def test_a_waiting_package_with_a_link_is_worth_a_careful_look():
    from core import scam_check

    reply = scam_check.scam_check(None, "is this a scam: your package is waiting, click here")
    assert reply.startswith("Be careful with that one.")


def test_a_frozen_phone_gets_the_phone_steps_and_never_a_person():
    """A frozen phone gets the force-restart steps, not Task Manager; a person beside it keeps the emergency floor."""
    from core import calm_checks

    assert "Volume Down" in calm_checks.answer("my phone is frozen")
    assert "Task Manager" in calm_checks.answer("excel is not responding")
    assert calm_checks.answer("my husband is on the phone not responding") is None
