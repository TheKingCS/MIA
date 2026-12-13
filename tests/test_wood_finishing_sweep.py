"""A wood finishing sweep (2026-12-12): forty questions on polyurethane, oils, shellac, stain, fixes and refinishing through whole turns; thirty-seven had gone to the model and staining evenly got a lesson's danger step.

What it does: checks each now reaches its own answer in core/craft_rules.py (`FINISHING`, checked first; applying
polyurethane, grit, a glass-smooth finish, blotchy pine and oily rags stay the older rows'), that every drying-oil
answer carries the oily-rag fire warning, that the broad words stay narrow (coats of paint on a wall, refinishing a
floor and nail lacquer are no finishing rows), and that sealing a wood table is still the bench course's lesson.
How: `_own_tool_for` for the route, `craft_rule` for the answers, `lesson_answer.find` for the lesson.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, lesson_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

FINISHING = {
    'how do I apply polyurethane?': 'Applying polyurethane: a clean,',
    'oil based or water based polyurethane?': 'Oil- or water-based polyurethan',
    'how do I avoid brush marks in poly?': 'Avoiding brush marks: a good br',
    'how many coats of poly?': 'How many coats: 3 for most furn',
    'how do I sand between coats?': 'Sanding between coats: once the',
    'what grit should I sand to before finishing?': 'Which grit: 60 to 80 to shape o',
    'how do I apply danish oil?': 'Applying Danish oil: flood it o',
    'what is tung oil?': 'Tung oil (pure) is pressed from',
    'how long does tung oil take to dry?': 'Tung oil (pure) is pressed from',
    'how do I apply boiled linseed oil?': 'Applying boiled linseed oil: th',
    'what is shellac used for?': 'Shellac is a finish made from l',
    'how do I mix shellac?': 'Mixing shellac: flakes dissolve',
    'how do I french polish?': 'French polishing: a pad of cott',
    'how do I apply lacquer?': 'Applying lacquer: mostly spraye',
    'how do I spray finish?': 'Spraying a finish: an HVLP gun ',
    'what is wipe on poly?': 'Wipe-on poly is polyurethane th',
    'how do I stain wood evenly?': 'Staining evenly: sand everythin',
    'how do I stop blotchy stain on pine?': 'Blotchy stain: pine, cherry, ma',
    'what is a pre stain conditioner?': 'A pre-stain conditioner is a th',
    'gel stain or regular stain?': 'Gel stain or regular: gel sits ',
    'how do I stain cherry darker?': 'Darkening cherry: it darkens on',
    'how do I ebonize wood?': 'Ebonizing wood: steel wool soak',
    'what is a hardwax oil?': 'Hardwax oil (Osmo, Rubio Monoco',
    'how do I apply osmo?': 'Hardwax oil (Osmo, Rubio Monoco',
    'how do I fill wood grain?': 'Filling wood grain (for a glass',
    'how do I fix a finish that is tacky?': "A tacky finish that won't dry: ",
    'why is my finish not drying?': "A tacky finish that won't dry: ",
    'how do I fix fisheyes in finish?': 'Fisheyes (craters where finish ',
    'how do I get a glass smooth finish?': 'A glass-smooth finish: sand thr',
    'how do I rub out a finish?': 'Rubbing out a finish: let it cu',
    'what is the most durable wood finish?': 'The most durable wood finishes:',
    'what finish is best for outdoor furniture?': 'Finishing outdoor furniture: a ',
    'what finish is best for a tabletop?': 'A finish for a tabletop: oil-ba',
    'how do I refinish a table?': 'Refinishing a table: clean it f',
    'how do I strip old finish?': 'Stripping old finish: a chemica',
    'how do I remove water rings from wood?': 'White water rings are moisture ',
    'how do I fix a scratch in a wood finish?': 'A scratch in a wood finish: if ',
    'how do I apply wax to wood?': 'Waxing wood: a paste wax over a',
    'how do I dispose of oily rags?': 'Oily rags can catch fire by them',
    'what finish is food safe?': 'Food-safe finishes: almost ever',
}


@pytest.mark.parametrize("question", sorted(FINISHING))
def test_each_finishing_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(FINISHING[question])


@pytest.mark.parametrize("question", ["how do I apply danish oil?", "what is tung oil?", "how do I apply boiled linseed oil?",
                                      "what is a hardwax oil?", "what is wipe on poly?"])
def test_every_drying_oil_answer_warns_about_the_rags(question):
    assert "catch fire" in craft_rules.craft_rule(None, question)


@pytest.mark.parametrize("question", ["how many coats of paint on a wall?", "how do I refinish a floor?",
                                      "how do I remove nail lacquer?"])
def test_the_broad_words_are_no_finishing_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not said.startswith(("How many coats", "Refinishing a table", "Applying lacquer"))


def test_sealing_a_wood_table_is_still_the_bench_lesson():
    assert lesson_answer.find("how do I seal a wood table?") == ("woodworking", "finishes")
