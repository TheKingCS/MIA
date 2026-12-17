"""The hundred-and-fiftieth mixed day sweep: sheep, said as they are.

What it is: the tests for a hundred-and-fiftieth mixed sweep (2026-12-17), in which 9 of 30 sheep sentences went to the
model ("the sheep's tail is dirty", "the ewe has no milk", "the sheep have ticks").
What it does: checks that each reaches core/animal_facts' answer through the goat and sheep route (gated on `say`), the
new rows (`SHEEP_FOUR`, last of the herd's; cloudy eyes reusing the pinkeye answer through `_pig`), and that plain
statements, lamb as food, a due date and a ram at a person aren't routed.
How: `_own_tool_for` picks the tool and `say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the sheep are escaping': 'Sheep getting out: walk the fe',
    "the sheep's eyes are cloudy": 'Pinkeye in sheep or cattle (a ',
    'the sheep have ticks': 'Ticks on sheep are most often ',
    "the sheep's tail is dirty": 'A dirty tail end (dags): manur',
    'the sheep is too fat': 'A sheep too fat: feel along th',
    'the ewe has no milk': 'A ewe with no milk after lambi',
    "the sheep's fleece is full of burrs": 'Burrs in fleece: keep the shee',
    'the sheep is drooling': 'A sheep drooling: look in its ',
    'the sheep are panting': 'Sheep panting in heat: a sheep',
}

# plain statements, lamb as food, a due date and a ram at a person: none routed here
NEARBY = ["the sheep are in the pasture", "the lamb stew is ready", "the sheep are grazing", "the ewe is due in March",
          "the ram butted me"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_sheep_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_sheep_statements_are_never_given_a_sheep_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_cloudy_sheep_eyes_get_the_one_pinkeye_answer():
    assert say(None, "the sheep's eyes are cloudy") == say(None, "pinkeye in sheep")
