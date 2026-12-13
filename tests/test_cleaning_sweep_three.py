"""A third cleaning sweep (2026-12-13): forty everyday household cleaning questions through whole turns; twenty-six had gone to the model, a ceiling fan got installing one and a kettle the coffee maker.

What it does: checks each now reaches its own answer in core/house_fixes.py's `CLEANING_TWO` (soap scum,
stainless, hardwood, a burnt pot, a mug, baseboards, fans, blinds, a couch, pet odor, vomit and gum in carpet, a car's
inside and seats, walls, a stove top, a garbage can, a fridge, a deep-cleaned kitchen, a tub, a fireplace, a
humidifier, a vacuum filter, pillows, sheets, a kettle), and a water ring on wood in core/craft_rules.py; that a
skunk-sprayed dog and a glass stove top keep their own answers.
How: `_own_tool_for` for the route, `house_fix` or `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'how do I get rid of soap scum?': 'Soap scum: spray with equal par',
    'how do I clean stainless steel appliances?': 'Cleaning stainless steel: warm ',
    'how do I clean hardwood floors?': 'Cleaning hardwood floors: sweep',
    'how do I clean a burnt pot?': 'A burnt pot: cover the bottom w',
    'how do I clean a stained coffee mug?': 'Coffee or tea stains in a mug: ',
    'how do I clean baseboards?': 'Cleaning baseboards: vacuum wit',
    'how do I clean ceiling fans?': 'Cleaning a ceiling fan: switch ',
    'how do I clean blinds?': 'Cleaning blinds: close them one',
    'how do I clean a couch?': 'Cleaning a couch: check the tag',
    'how do I get rid of pet odor?': 'Pet odor: an enzyme cleaner (it',
    'how do I clean vomit out of carpet?': 'Vomit on carpet: gloves on, scr',
    'how do I get gum out of carpet?': 'Gum out of carpet or fabric: fr',
    'how do I clean the inside of my car?': "Cleaning a car's inside: everyt",
    'how do I clean car seats?': 'Cleaning car seats: vacuum firs',
    'how do I clean walls?': 'Cleaning walls: dust them first',
    'how do I clean a stove top?': 'Cleaning a stove top: cool firs',
    'how do I clean a garbage can?': 'Cleaning a garbage can: rinse i',
    'how do I clean a fridge?': 'Cleaning a fridge: everything o',
    'how do I deep clean a kitchen?': 'Deep-cleaning a kitchen, top to',
    'how do I clean a bathtub?': 'Cleaning a bathtub: spray it wi',
    'how do I clean a fireplace?': 'Cleaning a fireplace: the ashes',
    'how do I clean a humidifier?': 'Cleaning a humidifier, weekly: ',
    'how do I clean a vacuum filter?': 'Cleaning a vacuum filter: unplu',
    'how do I clean pillows?': 'Washing pillows: most down and ',
    'how often should I wash my sheets?': 'Washing sheets: once a week (ev',
    'how do I clean a kettle?': 'Descaling a kettle: fill it hal',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_cleaning_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_a_water_ring_on_wood_is_the_finishing_answer():
    question = "how do I remove a water ring from wood?"
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rule(None, question).startswith("White water rings")


def test_a_skunked_dog_and_a_glass_stove_top_keep_their_own_answers():
    assert not house_fix(None, "how do I get rid of a skunk smell on my dog").startswith("Pet odor")
    assert not house_fix(None, "how do I clean a glass stove top?").startswith("Cleaning a stove top")
