"""A second compost and soil sweep (2026-12-13): forty compost and soil questions through whole turns; nineteen had gone to the model.

What it does: checks each now reaches its own answer: core/crop_growing.py's `SOIL_BASICS` (what goes in compost and
what stays out, how long manure ages, worm castings and which worms, composting in winter, healthy soil, what mulch
does, compacted soil, yellowing plants, when soil needs nitrogen) or its older soil rows, and fall cover crops and
no-till in core/land_rules.py; that a lawn, a houseplant and yellow jackets keep their own answers.
How: `_own_tool_for` for the route, `grow_rule` or `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

GROW = {
    'what can I put in my compost?': 'What goes in compost: greens (n',
    'what should not go in compost?': 'What stays out of compost: meat',
    'what is the carbon to nitrogen ratio for compost?': 'Greens to browns: about 3 parts',
    'how do I compost chicken manure?': 'Chicken manure is hot: fresh, i',
    'how long should manure age before using it?': 'Ageing manure: hot-compost it (',
    'how do I make worm castings?': 'Worm castings come from a worm ',
    'what worms are best for composting?': 'Worm castings come from a worm ',
    'how do I compost in winter?': 'Composting in winter: a pile sl',
    'how do I build healthy soil?': 'Building healthy soil: feed it ',
    'how do I build a lasagna garden?': 'Sheet mulching (lasagna gardeni',
    'how do I add organic matter to my soil?': 'Building organic matter: compos',
    'what is mulch good for?': 'Mulch keeps the soil under it m',
    'what mulch should I use in my garden?': 'Mulching the garden: once the s',
    'is cardboard good for sheet mulching?': 'Sheet mulching (lasagna gardeni',
    'how do I fix compacted soil?': 'Fixing compacted soil: loosen i',
    'why are my plants yellow?': 'Plants yellowing: look at where',
    'how do I know if my soil needs nitrogen?': 'Telling when soil needs nitroge',
}

LAND = {
    'what cover crop should I plant in fall?': 'Winter cover crops: cereal rye ',
    'what is no till gardening?': 'No-till farming plants straight',
}


@pytest.mark.parametrize("question", sorted(GROW))
def test_each_compost_and_soil_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert (grow_rule(None, question) or "").startswith(GROW[question])


@pytest.mark.parametrize("question", sorted(LAND))
def test_each_cover_crop_and_no_till_question_gets_the_land_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert (land_rule(None, question) or "").startswith(LAND[question])


def test_a_yellow_lawn_and_a_yellowing_houseplant_keep_their_own_answers():
    assert not (grow_rule(None, "why is my lawn turning yellow?") or "").startswith("Plants yellowing")
    assert not (grow_rule(None, "why are my houseplant leaves turning yellow?") or "").startswith("Plants yellowing")
    assert grow_rule(None, "how do I get rid of yellow jackets?") is None or "Plants yellowing" not in grow_rule(None, "how do I get rid of yellow jackets?")


def test_the_compost_answer_keeps_meat_pet_waste_and_sprayed_plants_out():
    said = grow_rule(None, "what should not go in compost?")
    for word in ("meat", "cat waste", "clopyralid"):
        assert word in said


def test_fresh_manure_is_never_called_ready():
    said = grow_rule(None, "how long should manure age before using it?")
    assert "120 days" in said and "burns plants" in said
