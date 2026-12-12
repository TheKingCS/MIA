"""A bicycle and cart sweep (2026-12-12): forty bike repair, riding, trailer, wheelbarrow and garden cart questions through whole turns; thirty-seven had gone to the model.

What it does: checks each now reaches its own answer in core/equipment_rules.py (`BIKE`, checked first: a flat, a
patched tube, a tire back on the rim, a valve, tire pressure, brake pads, squeaky and adjusted brakes, a derailleur, a
chain falling off, cleaned, oiled, worn and replaced, truing a wheel, a spoke, a bent rim, seat height, a bike's size,
a squeak, a home tool kit, a trailer made and what it carries, groceries, a lock, winter storage, riding in snow, a
wheelbarrow tire that won't hold air or replaced, a flat-free tire, rust, a handle, loading one, a garden cart, a
cart's bearing and a wagon wheel; a wheelbarrow's flat keeps its older row); that a person's pedalling watts reach
core/pedal_power instead of the device's battery; that brake answers end with a test before riding; and that a
chainsaw's chain and a truck's brakes don't get bike answers.
How: `_own_tool_for` for the route, `equipment_rule` and `rig_pedal` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.pedal_power import rig_pedal  # noqa: E402

ROUTED = {
    'how do I fix a flat bike tire?': 'A flat bike tire: open the bra',
    'how do I patch a bike tube?': 'Patching a tube: pump it up an',
    'how much air should be in my bike tires?': 'Bike tire pressure: the range ',
    'how do I adjust bike brakes?': 'Adjusting bike brakes: if the ',
    'why do my bike brakes squeak?': 'Squeaky bike brakes: on rim br',
    'how do I adjust a bike derailleur?': 'Adjusting a rear derailleur: s',
    'why does my bike chain keep falling off?': 'A chain that falls off: on the',
    'how do I clean a bike chain?': 'Cleaning a bike chain: wipe it',
    'how often should I oil my bike chain?': 'Oil a bike chain every 100 to ',
    'how do I replace a bike chain?': 'Replacing a bike chain: buy on',
    'how do I know if my bike chain is worn?': 'Checking chain wear: a chain c',
    'how do I true a bike wheel?': 'Truing a wheel: flip the bike ',
    'how do I fix a broken spoke?': 'A broken spoke: get one the sa',
    'how do I raise my bike seat?': 'Seat height: loosen the seat p',
    'what size bike do I need?': 'Bike size goes by your height ',
    'how do I fix a squeaky bike?': 'A squeaky or creaky bike: oil ',
    'how do I put a bike tire back on the rim?': 'Getting a tire back on the rim',
    'how do I replace bike brake pads?': 'New brake pads: rim brake pads',
    'how do I make a bike trailer?': 'A bike trailer: a frame of ste',
    'how much can a bike trailer carry?': 'A bike trailer: most store-bou',
    'how do I fix a wheelbarrow tire?': "A wheelbarrow's flat: find the",
    'how do I replace a wheelbarrow tire?': 'A new wheelbarrow tire: measur',
    "why won't my wheelbarrow tire hold air?": "A wheelbarrow tire that won't ",
    'should I get a flat-free wheelbarrow tire?': 'A flat-free wheelbarrow tire (',
    'how do I fix a rusty wheelbarrow?': 'A rusty wheelbarrow: wire-brus',
    'how do I replace a wheelbarrow handle?': 'A new wheelbarrow handle: buy ',
    'how do I load a wheelbarrow?': 'Loading a wheelbarrow: put the',
    'how do I make a garden cart?': 'A garden or hand cart: a box o',
    'how do I grease a wheel bearing on a cart?': "Greasing a cart's wheel bearin",
    'how do I fix a wagon wheel?': "A wagon wheel: a garden wagon'",
    'how do I make a hand cart?': 'A garden or hand cart: a box o',
    'how do I store a bike for winter?': 'Storing a bike for winter: cle',
    'how do I ride a bike in the snow?': 'Riding in snow: wider tires le',
    'how do I carry groceries on a bike?': 'Carrying groceries on a bike: ',
    "how do I lock a bike so it won't get stolen?": 'Locking a bike: a solid U-lock',
    'how do I fix a bent bike rim?': 'A bent rim: a small wobble tru',
    'what tools do I need to fix a bike?': 'A home bike kit: a floor pump ',
    'how do I fix a tire valve?': 'A leaking valve: on a Schrader',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_bike_and_cart_question_reaches_its_own_answer(question):
    """Routed to equipment_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("equipment_rule", True)
    assert equipment_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_pedalling_watts_go_to_pedal_power_not_the_battery():
    """Before this sweep "how much power can a person make pedaling?" got the device's battery status."""
    question = "how much power can a person make pedaling?"
    assert _own_tool_for(SimpleNamespace(), question) == ("rig_pedal", True)
    assert "75 W" in rig_pedal(question)


@pytest.mark.parametrize("question", ["how do I adjust bike brakes?", "why do my bike brakes squeak?",
                                      "how do I replace bike brake pads?"])
def test_every_brake_answer_ends_with_a_test_before_riding(question):
    """Brakes are a bike's safety: each brake answer asks for a squeeze-and-push test before riding."""
    assert equipment_rule(SimpleNamespace(), question).endswith("stop short of the bars.")


@pytest.mark.parametrize("question", ["how do I replace a chainsaw chain?", "how do I adjust the brakes on my truck?",
                                      "how often should I oil the chain on my chainsaw?"])
def test_a_chainsaw_or_a_truck_never_gets_a_bike_answer(question):
    """The bike rows need a bike in the words, so a saw's chain or a truck's brakes stay with their own rows."""
    answer = equipment_rule(SimpleNamespace(), question) or ""
    assert "bike" not in answer.lower()
