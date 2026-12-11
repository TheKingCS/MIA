"""A well and septic sweep (2026-12-11): forty questions about wells, septic and plumbing through whole turns; thirty had gone to the model.

What it does: checks each now reaches code with its own answer: core/house_fixes.py (`SEPTIC`: what goes down it,
bleach, a leach field, trees over it, additives, a sewage smell outside; and the older septic lid and hard water
stains) and core/water_system.py (well testing, orange water, low pressure, the pressure tank and switch and resetting
it, a pump's life, softeners, sediment filters, winterizing a cabin, frost-free hydrants, an outdoor faucet, PEX, a
buried line's leak, check valves, priming a jet pump, what a cistern is; cleaning one stays core/offgrid_rules'). Also that frozen pipes get core/home_trouble's fixed
first steps, that a cistern and a septic tank are never to be entered, and that a pressure question about low
pressure isn't given the switch settings. How: `_own_tool_for` for the route, each module's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import home_trouble, house_fixes, offgrid_rules, water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ANSWER = {"house_fix": lambda said: house_fixes.house_fix(None, said), "water_rule": water_system.water_rule,
          "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said)}

ROUTED = {
    "what can I put down a septic system?": ("house_fix", "On a septic"),
    "is bleach bad for a septic tank?": ("house_fix", "Bleach and household"),
    "what is a leach field?": ("house_fix", "A leach field"),
    "can I plant trees over my septic field?": ("house_fix", "Over a septic"),
    "do septic additives work?": ("house_fix", "Septic additives: the"),
    "how do I find my septic tank lid?": ("house_fix", "Finding the septic"),
    "why does my yard smell like sewage?": ("house_fix", "A sewage smell"),
    "what should I test my well water for?": ("water_rule", "Test a well"),
    "why is my well water orange?": ("water_rule", "Orange or rust-colored"),
    "what causes low water pressure from a well?": ("water_rule", "Weak water pressure"),
    "how does a pressure tank work?": ("water_rule", "A pressure tank"),
    "what should my pressure tank be set at?": ("water_rule", "A pressure tank"),
    "how long should a well pump last?": ("water_rule", "A well pump"),
    "what is a pressure switch?": ("water_rule", "Most well pressure"),
    "how do I reset a well pump pressure switch?": ("water_rule", "Resetting a well"),
    "what does a water softener do?": ("water_rule", "A water softener"),
    "do I need a water softener?": ("water_rule", "A water softener"),
    "what is a sediment filter?": ("water_rule", "A sediment filter"),
    "how do I fix hard water stains?": ("house_fix", "Hard water stains:"),
    "how do I winterize a cabin's plumbing?": ("water_rule", "Winterizing a cabin's"),
    "what is a frost free hydrant?": ("water_rule", "A frost-free hydrant"),
    "why is my frost free hydrant leaking?": ("water_rule", "A frost-free hydrant"),
    "how do I fix a leaking outdoor faucet?": ("water_rule", "A leaking outdoor"),
    "what is pex pipe?": ("water_rule", "PEX is flexible"),
    "how do I find a leak in a buried water line?": ("water_rule", "Finding a leak"),
    "what is a check valve on a well?": ("water_rule", "A check valve"),
    "how do I prime a jet pump?": ("water_rule", "Priming a jet"),
    "what is a cistern?": ("water_rule", "A cistern is"),
    "how do I clean a water cistern?": ("offgrid_rule", "Cleaning a rain")
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_well_and_septic_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


def test_frozen_pipes_get_the_fixed_first_steps():
    assert home_trouble.reply("what do I do if my pipes freeze?").startswith("Open the faucet the frozen pipe feeds")


def test_a_cistern_and_a_septic_tank_are_never_to_be_entered():
    assert "Never climb into one" in water_system.water_rule("what is a cistern?")
    assert "Never climb into a tank or cistern" in offgrid_rules.offgrid_rule(None, "how do I clean a water cistern?")
    assert "Never go into a septic tank" in house_fixes.house_fix(None, "why does my yard smell like sewage?")


def test_low_pressure_never_gets_the_switch_settings():
    assert water_system.water_rule("what causes low water pressure from a well?").startswith("Weak water pressure")
    assert water_system.water_rule("what is a pressure switch?").startswith("Most well pressure switches")
