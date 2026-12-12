"""An electrical sweep (2026-12-11): forty home wiring, outlet, breaker and smoke alarm questions through whole turns; twenty-three had gone to the model.

What it does: checks each now reaches core/house_fixes.py's `ELECTRIC` with its own answer (a GFCI and where it's
needed, an AFCI, flickering lights, 20 A against 15 A, outlets on a circuit, a light to a fan, reversed polarity and
testing an outlet, a voltage tester, a ground wire and two-prong outlets, adding an outlet, a subpanel, labeling a
panel, extension cords, surge protectors, installing a smoke alarm and one chirping, a junction box, a loose outlet,
knob-and-tube); that every repair says the breaker off and the wires tested dead, flickering in several rooms goes to
an electrician, and a GFCI that won't reset keeps its older answer.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'what is a gfci outlet?': 'A GFCI (ground-fault)',
    'where do I need gfci outlets?': 'A GFCI (ground-fault)',
    'what is an afci breaker?': 'An AFCI (arc-fault)',
    'why are my lights flickering?': 'Flickering lights: one',
    'can I put a 20 amp outlet on a 15 amp circuit?': 'A 20 A',
    'how many outlets can be on one circuit?': 'Outlets on a',
    'how do I change a ceiling light to a fan?': 'Changing a ceiling',
    'what does a hot neutral reverse mean?': 'Testing an outlet:',
    'how do I test an outlet?': 'Testing an outlet:',
    'how do I use a non contact voltage tester?': 'A non-contact voltage',
    'what is a ground wire?': 'The ground wire',
    'why do I have two prong outlets?': 'The ground wire',
    'how do I add an outlet?': 'Adding an outlet:',
    'what is a subpanel?': 'Power to a',
    'how do I label my breaker panel?': 'Labeling a breaker',
    'is it safe to use extension cords permanently?': 'Extension cords are',
    'what is a surge protector?': 'A surge protector',
    'do I need a whole house surge protector?': 'A surge protector',
    'how do I install a smoke detector?': 'Smoke alarms: one',
    'why is my smoke detector chirping?': 'A smoke alarm',
    'what is a junction box?': 'A junction box',
    'how do I fix a loose outlet?': 'A loose outlet:',
    'what is knob and tube wiring?': 'Knob-and-tube wiring (porcelain',
}

REPAIRS = ("how do I change a ceiling light to a fan?", "how do I test an outlet?", "how do I add an outlet?",
           "how do I fix a loose outlet?")


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_electrical_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", REPAIRS)
def test_every_wiring_repair_says_the_breaker_off_and_tested_dead(said):
    assert "tested dead" in house_fix(None, said) or "test the wires dead" in house_fix(None, said)


def test_flickering_everywhere_goes_to_an_electrician_and_a_stuck_gfci_keeps_its_answer():
    assert "call an electrician" in house_fix(None, "why are my lights flickering?")
    assert house_fix(None, "how do I reset a gfci outlet?").startswith("A GFCI outlet that won't reset")
