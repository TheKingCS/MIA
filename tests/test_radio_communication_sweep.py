"""A radio and communication sweep (2026-12-12): forty ham, GMRS, CB, antenna, Morse, weather radio and staying-in-touch questions through whole turns; thirty-six had gone to the model, and four got the wrong tool ("Compliance isn't kept on this MIA" for a GMRS licence, a town for a NOAA radio).

What it does: checks each now reaches its own answer in core/offgrid_rules.py's `RADIO` (licences, FRS and GMRS,
a first radio, range, dipoles and J-poles, SWR, grounding, repeaters, programming, CB channels and antennas, 73, the
phonetic alphabet, talking, simplex, weather radios, a crystal radio, shortwave, emergency frequencies, a family
plan, Morse, Winlink, off-grid power, the 2 m band, APRS, satellite messengers, cell signal and boosters), or the
woods' Faraday row for an EMP; and that US rules are said as US rules, antennas keep clear of power lines, and a
life-or-death call needs no licence.
How: `_own_tool_for` for the route, each tool's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ANSWER = {"offgrid_rule": offgrid_rule, "woods_rule": woods_rule}

ROUTED = {
    'how do I get a ham radio license?': ('offgrid_rule', 'A ham radio license (US): the '),
    'what is the difference between GMRS and FRS?': ('offgrid_rule', 'FRS and GMRS share the same 22'),
    'do I need a license for GMRS?': ('offgrid_rule', 'GMRS needs a license in the US'),
    'what ham radio should I buy first?': ('offgrid_rule', 'A first ham radio: a dual-band'),
    'how far can a handheld radio reach?': ('offgrid_rule', "A handheld radio's reach is ab"),
    'how do I make a dipole antenna?': ('offgrid_rule', 'A dipole antenna: two equal le'),
    'how long should a dipole antenna be?': ('offgrid_rule', "A dipole's length: total lengt"),
    'what is a repeater?': ('offgrid_rule', 'A repeater is a radio station '),
    'how do I program a Baofeng?': ('offgrid_rule', 'Programming a handheld (a Baof'),
    'what is the emergency channel on CB?': ('offgrid_rule', "CB's emergency channel is 9, k"),
    'how do I make a J-pole antenna?': ('offgrid_rule', 'A J-pole antenna: a half-wave '),
    'what is SWR?': ('offgrid_rule', 'SWR (standing wave ratio) says'),
    'how do I check SWR?': ('offgrid_rule', 'Checking SWR: put an SWR meter'),
    'how do I ground a radio antenna?': ('offgrid_rule', 'Grounding a radio antenna: run'),
    'how do I make a Faraday cage?': ('woods_rule', 'A Faraday cage is a closed met'),
    'what does 73 mean on the radio?': ('offgrid_rule', '73 on the radio means "best re'),
    'how do I use the phonetic alphabet?': ('offgrid_rule', 'The phonetic alphabet: Alfa, B'),
    'what is the NATO phonetic alphabet?': ('offgrid_rule', 'The phonetic alphabet: Alfa, B'),
    'how do I talk on a ham radio?': ('offgrid_rule', 'Talking on a ham radio: listen'),
    'what is simplex?': ('offgrid_rule', 'Simplex is radio to radio on o'),
    'what is a NOAA weather radio?': ('offgrid_rule', 'A NOAA weather radio receives '),
    'how do I set up a weather radio?': ('offgrid_rule', 'Setting up a weather radio: pu'),
    'how do I make a crystal radio?': ('offgrid_rule', 'A crystal radio needs no batte'),
    'how do I listen to shortwave?': ('offgrid_rule', 'Listening to shortwave: a shor'),
    'what frequencies should I monitor in an emergency?': ('offgrid_rule', 'Frequencies to monitor in an e'),
    'how do I set up a communication plan for my family?': ('offgrid_rule', 'A family communication plan: o'),
    'how do I send morse code?': ('offgrid_rule', 'Sending Morse code: a dah is t'),
    'how do I learn morse code?': ('offgrid_rule', 'Learning Morse code: by sound,'),
    'what is winlink?': ('offgrid_rule', 'Winlink is email over ham radi'),
    'how do I power a radio off grid?': ('offgrid_rule', 'Powering a radio off-grid: mob'),
    'how far does a CB radio reach?': ('offgrid_rule', "A CB's reach: about 3 to 20 mi"),
    'what is the best antenna for a CB?': ('offgrid_rule', 'A CB antenna: the longest you '),
    'how do I improve my walkie talkie range?': ('offgrid_rule', "Improving a walkie-talkie's ra"),
    'what is the 2 meter band?': ('offgrid_rule', 'The 2-meter band is 144 to 148'),
    'can I talk on ham radio without a license?': ('offgrid_rule', 'Without a license, anyone may '),
    'what is APRS?': ('offgrid_rule', 'APRS (Automatic Packet Reporti'),
    'how do I protect electronics from an EMP?': ('woods_rule', 'A Faraday cage is a closed met'),
    'how do I use a satellite messenger?': ('offgrid_rule', 'A satellite messenger sends te'),
    'how do I get cell signal in a remote area?': ('offgrid_rule', 'Getting a cell signal in a rem'),
    'how do I make a cell signal booster work?': ('offgrid_rule', 'Making a cell booster work: it'),
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_radio_and_communication_question_reaches_its_own_answer(question):
    """Routed to its own tool, and answered by its own row."""
    tool, start = ROUTED[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert ANSWER[tool](SimpleNamespace(), question).startswith(start)


@pytest.mark.parametrize("question", ["how do I make a dipole antenna?", "how do I make a J-pole antenna?",
                                      "how do I ground a radio antenna?", "what is the best antenna for a CB?"])
def test_antenna_answers_keep_clear_of_power_lines(question):
    """Putting up an antenna near a power line kills: every antenna answer says to keep clear."""
    assert "power lines" in offgrid_rule(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["how do I get a ham radio license?", "do I need a license for GMRS?",
                                      "can I talk on ham radio without a license?"])
def test_licence_answers_say_they_are_us_rules(question):
    """Licences differ by country: each says it's the FCC's, and points elsewhere to the country's authority."""
    assert "your country's radio authority" in offgrid_rule(SimpleNamespace(), question)


def test_a_life_or_death_call_needs_no_licence():
    """Anyone may use any radio to call for help when nothing else works."""
    assert "life-or-death emergency" in offgrid_rule(SimpleNamespace(), "can I talk on ham radio without a license?")
