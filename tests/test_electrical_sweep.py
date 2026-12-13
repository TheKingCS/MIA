"""The electrical sweep (2026-12-13): everyday home wiring questions answered in code.

16 of 40 went to the model before, and four got the wrong job: installing a GFCI got adding an outlet, a three-way
switch and a dimmer got a single-pole switch, and a 240 V outlet got replacing an ordinary one. Each question here
must reach its tool (house_fix: core/house_fixes.WIRING and older rows; shop_rule: a barn's wiring; offgrid_rule: an
interlock and a panel to a battery) and start with its answer. Wire burial depths are the US code's only where his
country is the US.
"""

from types import SimpleNamespace

import pytest

from core import house_fixes, offgrid_rules, shop_facts
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I replace a light switch?': ('house_fix', 'Wiring a single-pole light swit'),
    'how do I replace an outlet?': ('house_fix', 'Replacing an outlet: turn its b'),
    'how do I install a gfci outlet?': ('house_fix', 'Installing a GFCI outlet: break'),
    'why does my gfci keep tripping?': ('house_fix', "A GFCI outlet that won't reset:"),
    'why does my breaker keep tripping?': ('house_fix', 'A breaker that keeps tripping i'),
    'how do I reset a breaker?': ('house_fix', 'Resetting a tripped breaker: op'),
    'how do I install a ceiling fan?': ('house_fix', 'Installing a ceiling fan: break'),
    'how do I replace a light fixture?': ('house_fix', 'Replacing a light fixture: the '),
    'how do I wire a three way switch?': ('house_fix', 'Wiring a three-way switch (two '),
    'how do I install a dimmer switch?': ('house_fix', 'Installing a dimmer switch: bre'),
    'how do I run a new circuit?': ('house_fix', 'Running a new circuit: a permit'),
    'how do I add an outlet?': ('house_fix', 'Adding an outlet: the easiest i'),
    'how do I use a voltage tester?': ('house_fix', 'A non-contact voltage tester (a'),
    'why are my lights flickering?': ('house_fix', 'Flickering lights: one fixture '),
    'why is my outlet not working?': ('house_fix', 'An outlet with no power, easies'),
    'why is my outlet warm?': ('house_fix', 'Heat, burning smells, sparks or'),
    'what is a tripped gfci?': ('house_fix', "A GFCI outlet that won't reset:"),
    'how do I install a subpanel?': ('house_fix', 'Power to a shed or a subpanel: '),
    'how do I wire an outlet in my barn?': ('shop_rule', 'Wiring a barn: outlets GFCI-pro'),
    'how do I run power to my shed?': ('shop_rule', 'Running power to a shed needs a'),
    'how deep do I bury electrical wire?': ('house_fix', 'How deep to bury electrical wir'),
    'what wire do I use underground?': ('house_fix', 'Wire for underground: UF-B cabl'),
    'how do I install outdoor lighting?': ('house_fix', 'Installing outdoor lighting: fi'),
    'how do I install a motion sensor light?': ('house_fix', 'Installing a motion sensor ligh'),
    'what is a transfer switch?': ('offgrid_rule', 'A transfer switch connects a ge'),
    'what is an interlock kit?': ('offgrid_rule', 'A transfer switch connects a ge'),
    'how do I install a smoke detector?': ('house_fix', 'Smoke alarms: one inside every '),
    'how do I wire a 240 volt outlet?': ('house_fix', 'A 240 V outlet (a dryer, welder'),
    'how do I install an electric fence?': ('shop_rule', 'Installing an electric fence: a'),
    'how do I ground an electric fence?': ('shop_rule', 'Grounding an electric fence: mo'),
    'how do I wire a solar panel to a battery?': ('offgrid_rule', 'Wiring a solar panel to a batte'),
    'how do I install a doorbell?': ('house_fix', 'Installing a doorbell: the wire'),
    'do I need a permit for electrical work?': ('house_fix', 'An electrical permit: most plac'),
    'when should I call an electrician?': ('house_fix', 'Call an electrician for: a pane'),
}


def _answer(tool, question):
    """The answer the question's tool gives, called the way the turn calls it."""
    if tool == "house_fix":
        return house_fixes.house_fix(None, question)
    if tool == "shop_rule":
        return shop_facts.shop_rule(question)
    return offgrid_rules.offgrid_rule(None, question)


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_electrical_question_is_answered_in_code(question):
    """Each sweep question routes to its tool and gets its own answer, never the model's."""
    tool, start = ANSWERS[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert _answer(tool, question).startswith(start)


def test_a_three_way_switch_and_a_dimmer_are_not_a_single_pole_switch():
    """A three-way switch and a dimmer get their own wiring, and a plain switch still gets the single-pole steps."""
    assert house_fixes.house_fix(None, "how do I wire a three way switch?").startswith("Wiring a three-way switch")
    assert house_fixes.house_fix(None, "how do I install a dimmer switch?").startswith("Installing a dimmer switch")
    assert house_fixes.house_fix(None, "how do I replace a light switch?").startswith("Wiring a single-pole")


def test_a_240_volt_outlet_says_what_is_at_stake():
    """A 240 V outlet names its breaker and wire sizes and points to a permit and an electrician."""
    answer = house_fixes.house_fix(None, "how do I wire a 240 volt outlet?")
    assert "double-pole" in answer and "electrician" in answer


def test_a_panel_never_wires_straight_to_a_battery():
    """Wiring a solar panel to a battery always goes through a charge controller."""
    assert "never panel straight to battery" in offgrid_rules.offgrid_rule(None, "how do I wire a solar panel to a battery?")


def test_burial_depths_are_the_us_codes_only_in_the_us():
    """The US code's depths are said where his country is the US; elsewhere his own country's wiring code."""

    class _Config:
        """A device config holding only a country."""

        def __init__(self, country):
            """Keeps the country it answers for region.country."""
            self.country = country

        def get(self, key, default=None):
            """The country for region.country, else the default."""
            return self.country if key == "region.country" else default

    question = "how deep do I bury electrical wire?"
    assert "UF-B" in house_fixes.house_fix(SimpleNamespace(config=_Config("US")), question)
    elsewhere = house_fixes.house_fix(SimpleNamespace(config=_Config("GB")), question)
    assert "your country's wiring code" in elsewhere and "UF-B" not in elsewhere
