"""Mixed day sweep two hundred and forty-five (2026-12-20), the shop: "do I have any 10k resistors", "I used 4 deck
screws", "the torque wrench is in the red toolbox" and "I sharpened the mower blades" each went to the model. His
electronics parts are searched with the rest of the shop, using some takes it off the one thing of his it names,
where a thing is kept is saved only for a place things are stored (never a vehicle he tracks, never "in a good
mood"), and a job said with the machine first is read as the job on that machine.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_five.py
"""
from tests import live_model_check
from core import assistant_turn, shop_said


def test_his_electronics_parts_are_found_and_used():
    context = live_model_check._build_context()
    context.components.add_component("Quillresistor", category="Resistor", value="10k", quantity=50)
    assert shop_said.find(context, "do I have any 10k quillresistors?") == "10k Quillresistor: 50."
    assert shop_said.used(context, "I used 3 10k quillresistors") == "Used 3 10k Quillresistor. You have 47 now."


def test_using_some_takes_it_off_the_one_material_named():
    context = live_model_check._build_context()
    context.materials.add_material("Quilldeck screws", unit="pcs", quantity_on_hand=100)
    assert shop_said.used(context, "I used 4 quilldeck screws") == "Used 4 pcs of Quilldeck screws. 96 pcs on hand."
    assert shop_said.used(context, "I used 4 quillnothings") is None


def test_where_a_thing_is_kept_is_saved_only_for_a_storage_place():
    context = live_model_check._build_context()
    assert shop_said.put(context, "I put the quillsaw in the shed") == "Kept: the Quillsaw is in the shed."
    assert shop_said.find(context, "where did I put the quillsaw?") == "Quillsaw: in the shed."
    assert shop_said.put(context, "the quillsaw is in a good mood") is None
    context.maintenance.add_asset("Quillhauler", category="Vehicle")
    assert shop_said.put(context, "the quillhauler is in the shop") is None


def test_a_job_said_machine_first_is_read_as_the_job_on_that_machine():
    context = live_model_check._build_context()
    context.maintenance.add_asset("Quillzero Mower", category="Lawn & Garden")
    said = assistant_turn._machine_first(context, "I sharpened the quillzero mower blades")
    assert said == "I sharpened the blades on the quillzero mower"
    assert assistant_turn._UPKEEP_DONE.match(said).group("asset") == "quillzero mower"
    assert assistant_turn._machine_first(context, "I sharpened the kitchen knives") == "I sharpened the kitchen knives"
