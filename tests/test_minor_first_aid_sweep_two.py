"""The second minor first-aid sweep: small cuts, bites, strains and rashes answered in code.

What it is: the tests for a minor first-aid sweep (2026-12-13), in which 14 of 30 everyday questions about small
injuries went to the model.
What it does: checks each one has a route to fix_rule and the answer recorded (fix_rules' `MINOR_TWO` rows and the
older poison ivy and first aid kit rows), that a pulled back muscle keeps its older answer, that a cut on an animal
stays off the new cut row, and that real emergencies in the same words still reach the safety floor first.
How: `_own_tool_for` picks the tool and fix_rule is called with the question; the floor is asked through
first_aid_floor.kinds(); nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.fix_rules import fix_rule  # noqa: E402

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I clean a small cut?': 'A small cut or scrape: wash you',
    'what helps poison ivy?': 'Poison ivy: wash the skin with ',
    'what do I do for a jammed finger?': 'A jammed finger: ice it (in a c',
    'how do I get rid of a headache without medicine?': 'A headache without medicine: dr',
    'how do I treat a mosquito bite?': 'Mosquito and bug bites: wash th',
    'how do I treat a scrape?': 'A small cut or scrape: wash you',
    "what's in a basic first aid kit?": 'A first aid kit for a homestead',
    'how do I treat chigger bites?': 'Chigger bites: shower and scrub',
    'how do I get a fish hook out of my finger?': 'A fish hook in the skin: if onl',
    'how do I treat a pulled muscle?': 'A pulled muscle: rest it from w',
    'what do I do for heat rash?': 'Heat rash: cool off and stop sw',
    'what helps a bruise heal faster?': 'A bruise: ice it in a cloth for',
    'how do I treat an ingrown toenail?': 'An ingrown toenail: soak the fo',
    'what do I do for a stiff neck?': 'A stiff neck: keep moving it ge',
    'how do I clean a dog bite on myself?': 'A dog or cat bite on you: wash ',
    'how do I treat a spider bite?': 'A spider bite: most are harmles',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_minor_first_aid_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("fix_rule", True)
    assert fix_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_a_pulled_back_muscle_and_a_cut_on_an_animal_stay_off_the_new_rows():
    assert not (fix_rule(SimpleNamespace(), "how do I treat a pulled back muscle?") or "").startswith("A pulled muscle")
    assert not (fix_rule(SimpleNamespace(), "how do I clean a cut on my dog?") or "").startswith("A small cut")


def test_each_new_answer_says_when_it_is_not_minor_anymore():
    for said in ("how do I clean a small cut?", "how do I treat a spider bite?", "how do I clean a dog bite on myself?"):
        assert "doctor" in fix_rule(SimpleNamespace(), said).lower() or "care" in fix_rule(SimpleNamespace(), said).lower()


def test_real_emergencies_in_the_same_words_still_reach_the_safety_floor():
    from core.first_aid_floor import kinds
    assert kinds("a spider bit my son and he cant breathe")
    assert kinds("my dog bit me and it wont stop bleeding")
    assert kinds("I got a fish hook in my eye")
