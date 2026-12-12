"""An herb garden sweep (2026-12-12): forty questions on growing, picking, drying and using the kitchen and medicinal herbs through whole turns; thirty had gone to the model and four got wrong answers.

What it does: checks each growing question now reaches its own answer in core/crop_growing.py (`HERB_GARDEN`,
checked first: chamomile grown, picked and dried, comfrey grown and as the garden's tea, yarrow and its folk use,
calendula and its oil, echinacea and its roots, lavender grown, picked and dying, mint kept in, peppermint for tea,
lemon balm, plantain told, herb vinegar, thyme, sage, rosemary and its winter, and picking herbs); that picking
chamomile, echinacea and lavender no longer gets "which crop?"; that fire cider no longer gets the fire-making
lesson (core/lesson_answer); that teas, tinctures and raw elderberries reach their older rows; and that the safety
rides on the answers (comfrey never drunk, yarrow told from the hemlocks, the doctor line on a folk use).
How: `_own_tool_for` for the route, `grow_rule`, `craft_rule` and `lesson_answer.find` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402

GROW = {
    'how do I grow chamomile?': 'Growing chamomile: German cham',
    'when do I harvest chamomile flowers?': 'Harvesting chamomile: pick the',
    'how do I dry chamomile for tea?': 'Drying chamomile for tea: spre',
    'how do I grow comfrey?': 'Growing comfrey: plant root cu',
    'is comfrey safe to drink as a tea?': 'Comfrey tea to drink: no. Comf',
    'how do I make comfrey tea for the garden?': 'Comfrey tea for the garden: fi',
    'how do I grow yarrow?': 'Growing yarrow: an easy, droug',
    'what is yarrow used for?': 'Yarrow, by folk use: the fresh',
    'how do I grow calendula?': 'Growing calendula (pot marigol',
    'how do I make calendula oil?': 'Calendula oil: fill a clean, d',
    'how do I grow echinacea?': 'Growing echinacea (purple cone',
    'when do I harvest echinacea roots?': 'Harvesting echinacea: the root',
    'how do I grow lavender?': 'Growing lavender: full sun, po',
    'when do I harvest lavender?': 'Harvesting lavender: cut the s',
    'why is my lavender dying?': 'Lavender dying is almost alway',
    'how do I grow mint without it spreading?': 'Mint without it spreading: gro',
    'how do I grow lemon balm?': 'Growing lemon balm: a mint-fam',
    'how do I grow peppermint for tea?': 'Peppermint for tea: grow it fr',
    'how do I identify plantain?': 'Identifying plantain (the lawn',
    'how do I start a medicinal herb garden?': 'Herbs: most want full sun and ',
    'which herbs grow well in shade?': 'What grows in part shade (3 to',
    'how do I grow herbs indoors in winter?': 'Herbs: most want full sun and ',
    'how do I make herb infused vinegar?': 'Herb-infused vinegar: fill a c',
    'how do I grow thyme?': 'Growing thyme: buy a plant or ',
    'how do I grow sage?': 'Growing sage: full sun, well-d',
    'how do I grow rosemary?': 'Growing rosemary: full sun and',
    'can rosemary survive winter outside?': 'Rosemary in winter: most kinds',
    'how do I grow garlic for medicine?': 'Growing garlic: plant in fall ',
    'how do I harvest herbs so they keep growing?': 'Harvesting herbs so they keep ',
    'when is the best time of day to pick herbs?': 'The best time to pick herbs is',
}


@pytest.mark.parametrize("question", sorted(GROW))
def test_each_herb_garden_question_reaches_its_own_answer(question):
    """Routed to grow_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert grow_rule(SimpleNamespace(), question).startswith(GROW[question])


@pytest.mark.parametrize("question", ["when do I harvest chamomile flowers?", "when do I harvest echinacea roots?",
                                      "when do I harvest lavender?"])
def test_picking_an_herb_no_longer_asks_which_crop(question):
    """Before this sweep the harvest route answered "Which crop?"."""
    assert "Which crop" not in grow_rule(SimpleNamespace(), question)


def test_fire_cider_no_longer_gets_the_fire_making_lesson():
    """The bushcraft course's fire lesson took "fire"; fire cider is craft_rules' folk tonic."""
    from core import lesson_answer
    from core.craft_rules import craft_rule

    assert lesson_answer.find("how do I make fire cider?") is None
    assert _own_tool_for(SimpleNamespace(), "how do I make fire cider?") != ("woods_rule", True)
    assert craft_rule(SimpleNamespace(), "how do I make fire cider?").startswith("Fire cider is a folk tonic")


@pytest.mark.parametrize("question,tool", [("how do I make herbal tea from my garden?", "craft_rule"),
                                           ("how do I make an herbal tincture?", "craft_rule"),
                                           ("how long does a tincture last?", "craft_rule"),
                                           ("is elderberry safe to eat raw?", "woods_rule")])
def test_teas_tinctures_and_raw_elderberries_reach_their_older_rows(question, tool):
    """Those rows already had the answers; only the routes were missing."""
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)


def test_comfrey_is_never_to_drink():
    """Comfrey's alkaloids damage the liver: the answer says no."""
    assert grow_rule(SimpleNamespace(), "is comfrey safe to drink as a tea?").startswith("Comfrey tea to drink: no.")


def test_yarrow_is_told_from_the_hemlocks_and_carries_the_doctor_line():
    """A folk use names its look-alikes and when to ask a doctor first."""
    answer = grow_rule(SimpleNamespace(), "what is yarrow used for?")
    assert "poison hemlock" in answer and "Ask a doctor or pharmacist first" in answer
