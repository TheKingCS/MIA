"""The hundred-and-eighteenth mixed day sweep: computer and phone troubles said as they are.

What it is: the tests for a hundred-and-eighteenth mixed sweep (2026-12-16), in which 13 of 30 computer and phone
troubles ("my phone got wet", "the tv has no signal", "the router lights are blinking orange") went to the model and
four got the wrong answer: a fake virus pop-up kept as something done ("Noted"), a phone call's sound given the
computer's speaker steps, a stuck Windows update given the frozen program's, and a hacked account given a virus scan.
What it does: checks that each has a route and its answer (core/tech_help.py's rows), that a virus or a hack said
with "I got" is never kept as done (core/did_it.py), and that nearby everyday sentences (a mouse in the pantry, a
cracked screen door, a trail camera, emailing someone about spam) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it, tech_help  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the screen is cracked on my phone': 'Back up the phone now (photos ',
    'the computer is making a loud fan noise': "A loud fan means it's working ",
    'I got a pop up saying I have a virus': 'A pop-up saying your computer ',
    'the tv has no signal': 'No signal usually means the wr',
    "the mouse isn't working": 'Wireless: change the batteries',
    'the keyboard is typing the wrong letters': 'Wrong letters or symbols usual',
    'my phone got wet': "Turn it off now and don't char",
    "I can't hear anyone on my phone calls": 'During a call, press the volum',
    'my email is full of spam': 'Mark them as spam (in Gmail, t',
    'windows is updating and stuck': 'Give it time first: a big Wind',
    "my phone won't ring": 'Check Do Not Disturb (swipe do',
    'the router lights are blinking orange': 'Orange, amber or red lights us',
    'I deleted a photo by accident': 'Look in the bin first. Google ',
    'my phone is hot': 'Take it out of the case, out o',
    "the webcam isn't working": "Check the camera's privacy shu",
    'my account got hacked': 'From a different device you tr',
    "the usb drive isn't showing up": 'Try another USB port (a back p',
}

# everyday sentences near the new rows, none of them computer or phone help
NEARBY = [
    "there's a mouse in the pantry",
    "the mouse trap caught one",
    "the screen door is cracked",
    "the keyboard is out of tune",
    "email Sam about the spam",
    "I deleted the old photos",
    "the windows are noisy in the wind",
    "my phone says rain tomorrow",
    "the phone is ringing",
    "the bank account is low",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_computer_or_phone_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("tech_help", True)
    assert tech_help.tech_help(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_computer_help_are_not_given_its_answer(said):
    assert tech_help.tech_help(None, said) is None


def test_a_virus_pop_up_said_with_i_got_is_never_kept_as_done():
    assert did_it.activities("I got a pop up saying I have a virus") == ([], False)
    assert did_it.activities("I got hacked") == ([], False)


def test_a_stuck_update_says_not_to_hold_the_power_button_first():
    assert "Don't hold the power button" in tech_help.tech_help(None, "windows is updating and stuck")


def test_a_wet_phone_is_never_told_to_go_in_rice():
    assert "skip the rice" in tech_help.tech_help(None, "my phone got wet")


def test_no_hundred_and_eighteenth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in tech_help.tech_help(None, said)
