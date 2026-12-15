"""The eighty-second mixed day sweep: sanitation and drains said as they are.

What it is: the tests for an eighty-second mixed sweep (2026-12-15), in which 19 of 30 sanitation and drain troubles
said as statements ("the septic alarm is going off", "the urine diverter is clogged", "the vent stack is frozen")
went to the model, a few with an answer MIA already had (a smelly composting toilet, a full outhouse pit, a rain
barrel overflowing, cloudy cistern water), and "the UV light on the filter burned out" got the "do you want me to
just listen" menu meant for a person who is burned out.
What it does: checks that each has a route and its answer (new SEPTIC rows in core/house_fixes.py for a septic or
lift pump alarm, a soggy drain field, pumping the tank, a sewer smell in the basement and a frozen plumbing vent;
SANITATION rows in core/offgrid_rules.py for a urine diverter, cover material, flies in and a too-wet composting
toilet, a cold humanure pile and greywater clogs and smells; a WATER row for a UV lamp out); that a thing burning
out or draining no longer sounds heavy (core/support_choice.py) while a person still does; that a furnace's vent
and a musty basement keep their own answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes, offgrid_rules, support_choice, water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said),
    "house_fix": lambda said: house_fixes.house_fix(None, said),
    "water_rule": lambda said: water_system.water_rule(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the composting toilet smells': ('offgrid_rule', 'A smelly outhouse or compostin'),
    'the composting toilet has flies': ('offgrid_rule', 'Flies in a composting toilet c'),
    'the composting toilet is too wet': ('offgrid_rule', "A composting toilet that's too"),
    'the outhouse stinks': ('offgrid_rule', 'A smelly outhouse or compostin'),
    'the outhouse pit is almost full': ('offgrid_rule', 'An outhouse (a pit privy): ask'),
    'the urine diverter is clogged': ('offgrid_rule', 'A clogged urine diverter: urin'),
    'the sawdust bucket is empty': ('offgrid_rule', 'Out of cover material for the '),
    "the humanure pile isn't heating up": ('offgrid_rule', "A humanure pile that won't hea"),
    'the greywater line is clogged': ('offgrid_rule', 'A clogged greywater line: lint'),
    'the greywater smells': ('offgrid_rule', 'Greywater smells when it sits:'),
    'the septic alarm is going off': ('house_fix', 'A septic or lift pump alarm me'),
    'the drain field is soggy': ('house_fix', 'Soggy ground or greener grass '),
    'the septic tank needs pumping': ('house_fix', 'Pumping the septic tank: every'),
    'the toilet is gurgling': ('house_fix', 'A gurgling drain: air being pu'),
    'the grass is greener over the drain field': ('house_fix', 'Soggy ground or greener grass '),
    'the sink drains slowly': ('house_fix', 'A clogged drain, gentlest firs'),
    'the toilet keeps running': ('house_fix', 'A running toilet is almost alw'),
    'the toilet is clogged': ('house_fix', 'Unclogging a toilet: stop it o'),
    'the shower drain is clogged with hair': ('house_fix', 'A clogged drain, gentlest firs'),
    'the sewer smell is in the basement': ('house_fix', 'A sewer smell in the basement:'),
    'the vent stack is frozen': ('house_fix', 'A frozen plumbing vent: in har'),
    'the floor drain smells': ('house_fix', 'A smelly drain: pour 1/2 cup o'),
    'the sump pump is running constantly': ('house_fix', 'A sump pump that keeps running'),
    'the lift pump alarm is on': ('house_fix', 'A septic or lift pump alarm me'),
    'the rain barrel overflowed': ('water_rule', 'A rain barrel that overflows: '),
    'the cistern water is cloudy': ('water_rule', 'Cloudy water: fill a clear gla'),
    'the cistern is low': ('water_rule', 'A low cistern: cut back on use'),
    'the water filter is clogged': ('offgrid_rule', 'A clogged water filter: a cart'),
    'the UV light on the filter burned out': ('offgrid_rule', "A UV lamp that's out means the"),
}

# everyday sentences near the new routes, none a sanitation trouble
NEARBY = [
    'the toilet smells',
    'the bucket is empty',
    'the barrel is empty',
    'the alarm is going off',
    'the field is soggy',
    'the pasture is soggy',
    'the grass is greener on the other side',
    'the pump needs priming',
    'the smoke alarm is going off',
    "I'm burned out",
    "I'm so drained",
    'the battery is drained',
    'the nurses are burned out',
    'the kids have me drained',
    'the light burned out',
    'the hose is clogged',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_sanitation_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_sanitation_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the UV light on the filter burned out", "the bulb burned out",
                                  "the battery is drained", "the pond drained", "my battery is drained"])
def test_a_thing_burning_out_or_draining_does_not_sound_heavy(said):
    assert not support_choice.sounds_heavy(said)


@pytest.mark.parametrize("said", ["I'm burned out", "I feel drained", "the kids have me drained",
                                  "work has me burned out", "the nurses are burned out", "our team is burned out",
                                  "my motor burned out and I am so burned out"])
def test_a_person_burned_out_or_drained_still_sounds_heavy(said):
    assert support_choice.sounds_heavy(said)


def test_a_furnace_vent_and_a_musty_basement_keep_their_own_answers():
    assert not (house_fixes.house_fix(None, "the furnace vent pipe is frozen") or "").startswith("A frozen plumbing vent")
    assert house_fixes.house_fix(None, "the basement smells musty").startswith("A musty basement")
    assert house_fixes.house_fix(None, "my basement smells like sewage").startswith("A sewer smell in the basement")


def test_no_eighty_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
