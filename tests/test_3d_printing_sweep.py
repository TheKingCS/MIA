"""A 3D printing sweep (2026-12-12): forty questions on leveling, adhesion, filament, slicing, fixes, design and selling through whole turns; thirty-nine had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py (`PRINTING`, checked first; pricing a
print stays core/print_shop's own answer), that the answers say an auto-calibrating printer levels itself, that
selling others' designs is only by their license, that PLA isn't called food safe for repeated use, and that the
broad words stay narrow (guitar strings, lactose tolerance, a meat slicer, a clogged hose nozzle, a sprayer's
nozzle, a logo's software, art prints, a house's walls and car parts are no printing rows).
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

PRINTING = {
    'how do I level my 3d printer bed?': 'Leveling a 3D printer bed: on a',
    'why is my first layer not sticking?': "A first layer that won't stick:",
    'what is z offset?': 'Z offset is the small gap betwe',
    'how do I fix stringing?': 'Stringing (fine hairs between p',
    'how do I fix warping on my prints?': 'Prints warping (corners lifting',
    'what temperature should I print PLA at?': 'PLA temperature: nozzle about 2',
    'what is the difference between PLA and PETG?': 'PLA or PETG: PLA is easiest, st',
    'what filament is strongest?': 'The strongest filaments: for to',
    'how do I dry filament?': 'Drying filament: a filament dry',
    'how do I store filament?': 'Storing filament: sealed in bag',
    'what infill should I use?': 'Infill: 10 to 20% for most prin',
    'how many walls should a print have?': 'Walls (perimeters): 2 for model',
    'what layer height should I use?': 'Layer height: 0.2 mm is the sta',
    'how do I add supports?': 'Supports: turn them on in the s',
    'how do I remove supports cleanly?': 'Removing supports cleanly: let ',
    'what is a brim?': 'A brim is a flat skirt of lines',
    'what is a raft?': 'A raft is a thick lattice print',
    'why is my print layer shifting?': 'Layer shifting: the head or bed',
    'how do I fix under extrusion?': 'Under-extrusion (thin, gappy li',
    'how do I fix a clogged nozzle?': 'A clogged nozzle: heat it, push',
    'how do I change the nozzle?': 'Changing a nozzle: follow your ',
    'how do I calibrate e-steps?': 'Calibrating e-steps (on printer',
    'what is retraction?': 'Retraction pulls filament back ',
    'how do I tune retraction?': 'Retraction pulls filament back ',
    'what slicer should I use?': 'A slicer: the one for your prin',
    'how do I design something to print?': 'Designing things to print: Tink',
    'what CAD software should I use for 3d printing?': 'Designing things to print: Tink',
    'how do I make a print stronger?': 'A stronger print: more walls (4',
    'how do I print threads?': 'Printing threads: coarse thread',
    'how do I make parts fit together?': 'Parts that fit: leave clearance',
    'what tolerance should I use for parts?': 'Parts that fit: leave clearance',
    'how do I smooth a 3d print?': 'Smoothing a 3D print: sand up t',
    'how do I paint a 3d print?': 'Painting a 3D print: sand, then',
    'is PLA food safe?': 'Is PLA food safe: plain PLA its',
    'can I print outdoors parts?': 'Printing parts for outdoors: AS',
    'how do I print with TPU?': 'Printing TPU (flexible): slow (',
    'how do I print ASA?': 'Printing ASA: nozzle about 240 ',
    'how do I sell 3d prints?': 'Selling 3D prints: your own des',
    "can I sell prints of other people's designs?": "Selling prints of other people'",
}


@pytest.mark.parametrize("question", sorted(PRINTING))
def test_each_printing_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(PRINTING[question])


def test_an_auto_calibrating_printer_levels_itself():
    assert "auto-leveling printer" in craft_rules.craft_rule(None, "how do I level my 3d printer bed?")


def test_others_designs_are_sold_only_by_their_license():
    assert "only if the license allows it" in craft_rules.craft_rule(None, "can I sell prints of other people's designs?")


def test_pla_is_not_called_food_safe_for_repeated_use():
    assert "not for repeated use" in craft_rules.craft_rule(None, "is PLA food safe?")


@pytest.mark.parametrize("question", ["how do I fix stringing on the guitar?", "what is lactose tolerance?",
                                      "what meat slicer should I buy?", "how do I fix a clogged hose nozzle?",
                                      "how do I change the nozzle on my sprayer?",
                                      "what software should I use to design a logo?", "how do I sell art prints?",
                                      "how many walls does a house need?", "do these car parts fit together?"])
def test_the_broad_words_are_no_printing_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not any(said.startswith(row[1][:20]) for row in craft_rules.PRINTING if isinstance(row[1], str))
