"""The forty-fifth mixed day sweep: weather and storm troubles said as they are.

What it is: the tests for a forty-fifth mixed sweep (2026-12-15), in which 23 of 30 weather and storm troubles said
as statements ("the power is out", "the creek is rising", "the generator is out of gas") went to the model, and "the
wind knocked down the power line" got no safety answer at all.
What it does: checks that first_aid_floor's shock floor now hears a power line knocked, blown or brought down (and
not everyday talk of power lines); that each other trouble has a route and its answer (new PREPARE rows in
core/offgrid_rules.py for a tree on the fence, a rising creek, hail coming, a freeze tonight, icy
roads, heavy snow on the roof, a flooded yard or garden, trees in ice, heat for the animals, a well pump without
power, refueling a generator, a coop or greenhouse blown over, storm-broken windows and a week of rain; house_fixes'
icy steps row widened; shop_facts' washed-out driveway and culvert rows routed); that a generator is refueled off and
cool; and that nearby sentences (prices rising, the power bill, a warm greenhouse) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor, house_fixes, offgrid_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w),
         "house_fix": lambda w: house_fixes.house_fix(None, w), "shop_rule": shop_facts.shop_rule}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the wind blew the shed roof off': ('offgrid_rule', 'A coop, greenhouse or shed blo'),
    'a tree fell on the fence': ('offgrid_rule', 'A tree down on the fence: get '),
    'the creek is rising': ('offgrid_rule', 'A creek rising: move animals, '),
    "there's hail coming": ('offgrid_rule', 'Hail on the way: cars and mach'),
    'the driveway washed out': ('shop_rule', 'Fixing a washed-out driveway: '),
    "it's going to freeze tonight": ('offgrid_rule', 'A freeze tonight, a quick roun'),
    'the roads are icy': ('offgrid_rule', 'Icy roads: stay home if you ca'),
    'the snow is too heavy on the roof': ('offgrid_rule', 'Too much snow on the roof: pul'),
    'the yard is flooded': ('offgrid_rule', 'A flooded yard or garden: stay'),
    'the trees are covered in ice': ('offgrid_rule', 'Trees covered in ice: stay out'),
    "it's too hot for the animals": ('offgrid_rule', 'A heat wave for the animals: s'),
    'the well pump lost power': ('offgrid_rule', 'A well pump without power: the'),
    'the generator is out of gas': ('offgrid_rule', 'Refueling a generator: turn it'),
    'the greenhouse blew over': ('offgrid_rule', 'A coop, greenhouse or shed blo'),
    'the hail broke the windows': ('offgrid_rule', 'Windows broken by hail or a st'),
    'the porch is covered in ice': ('house_fix', 'Keeping ice off the steps: sho'),
    "there's a heat wave coming": ('offgrid_rule', 'A heat wave for the animals: s'),
    'the garden flooded': ('offgrid_rule', 'A flooded yard or garden: stay'),
    'the chicken coop blew over': ('offgrid_rule', 'A coop, greenhouse or shed blo'),
    "it's been raining for a week": ('offgrid_rule', 'A week of rain, the things to '),
    'the culvert is overflowing': ('shop_rule', 'A clogged culvert: clear it in'),
}

# everyday sentences near the new routes, none a weather trouble
NEARBY = ["the power is on", "the power bill is high", "the power washer won't start", "a tree fell in the woods",
          "the creek is pretty", "the stock is rising", "prices are rising", "the hail was big",
          "it's going to rain tonight", "the road is long", "the snow is pretty", "the yard is mowed",
          "it's too hot in the house", "the heat is on", "the generator is running", "the greenhouse is warm",
          "it's been sunny for a week"]


@pytest.mark.parametrize("said", ["the wind knocked down the power line", "a tree took down the power lines",
                                  "the storm brought a power line down"])
def test_a_power_line_brought_down_gets_the_shock_floor(said):
    assert first_aid_floor.detect(said)


@pytest.mark.parametrize("said", ["the power line company came", "we are getting new power lines", "the power lines hum",
                                  "how far should a garden be from power lines"])
def test_everyday_talk_of_power_lines_stays_off_the_floor(said):
    assert not first_aid_floor.detect(said)


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_weather_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_weather_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_the_power_going_out_stays_the_models_for_its_outage_clock():
    assert _own_tool_for(SimpleNamespace(), "the power is out") is None


def test_a_generator_is_refueled_off_and_cool():
    answer = offgrid_rules.offgrid_rule(None, "the generator is out of gas")
    assert "turn it off and let it cool" in answer and "never run it indoors" in answer


def test_no_forty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
