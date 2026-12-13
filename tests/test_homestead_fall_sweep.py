"""The fall sweep: a homestead's garden, stock, land, house and woodpile made ready for winter, in code.

What it is: the tests for a homestead fall sweep (2026-12-13), in which 17 of 30 everyday fall questions went to the
model and "when should I butcher my pigs?" got the meat birds' ages.
What it does: checks each one has a route and the answer recorded (the `FALL_GARDEN`, `FALL_STOCK`, `FALL_LAND`,
`FALL_HOUSE` and `FALL_WOODS` tables, an irrigation row in offgrid_rules' `WINTER`, and older rows widened: the
pig's butcher weight, sealing windows); that the bulbs row leaves onion and garlic bulbs alone; and that no answer
carries a sweep's own note.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

import re
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"grow_rule": grow_rule, "animal_facts": say, "land_rule": land_rule, "house_fix": house_fix,
         "offgrid_rule": offgrid_rule, "woods_rule": woods_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I get my garden ready for fall?': ('grow_rule', 'Getting the garden ready for fa'),
    'when should I butcher my pigs?': ('animal_facts', 'A pig takes about 6 months from'),
    'how do I know when to cull a hen?': ('animal_facts', 'When to cull a hen: most lay we'),
    'how do I collect leaves for compost?': ('land_rule', 'Composting leaves: shred them f'),
    'how do I clean my chimney before winter?': ('house_fix', 'Cleaning a chimney yourself: th'),
    'when should I get my firewood in?': ('woods_rule', 'Getting firewood in: cut and sp'),
    'how do I store my hoses for winter?': ('offgrid_rule', 'Winterizing garden hoses: befor'),
    'how do I drain my irrigation lines?': ('offgrid_rule', 'Draining irrigation lines befor'),
    'how do I prepare my chickens for winter?': ('animal_facts', 'Getting chickens ready for wint'),
    'how do I store carrots in the ground?': ('land_rule', 'Carrots, beets, parsnips and tu'),
    'when should I plant tulip bulbs?': ('grow_rule', 'Spring bulbs (tulips, daffodils'),
    'how do I dry beans on the vine?': ('grow_rule', 'Drying beans on the vine: leave'),
    'how do I put up hay for winter?': ('land_rule', 'Putting up hay for winter: buy '),
    'how do I check my furnace before winter?': ('house_fix', 'Checking the furnace before win'),
    'how do I seal my windows for fall?': ('house_fix', 'A drafty window: feel for the a'),
    'when should I take my rams out?': ('animal_facts', 'The ram in and out: a ewe comes'),
    'how do I store seed potatoes?': ('land_rule', 'Keeping seed potatoes: pick sou'),
    'how do I rake and use fallen leaves?': ('land_rule', 'Raking leaves: a light layer ca'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fall_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    answer = TOOLS[tool](SimpleNamespace(), said)
    assert answer.startswith(head)
    assert not re.search(r"sweep, 20\d\d", answer)  # a sweep's own note, never in what she says


def test_the_bulbs_row_leaves_onion_and_garlic_bulbs_alone():
    for said in ("when do I plant onion bulbs?", "when should I plant garlic bulbs?"):
        assert not (grow_rule(SimpleNamespace(), said) or "").startswith("Spring bulbs")


def test_a_chicken_waterer_in_winter_keeps_its_own_answer():
    assert not say(SimpleNamespace(), "how do I winterize a chicken waterer?").startswith("Getting chickens ready")
