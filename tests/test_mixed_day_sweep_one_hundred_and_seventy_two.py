"""A hundred-and-seventy-second mixed day (2026-12-18): the truck and car, asked about.

What it is: "what does a serpentine belt do", "how do I get a dent out of the door", "what kind of oil does a diesel
take" and "my AC blows warm air in the car" went to the model. What it does: checks each goes to core/truck_facts
and gets its answer, and that a dent in a pot or a tractor's fan belt isn't taken. How: through `_own_tool_for` and
`truck_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.truck_facts import truck_rule


@pytest.mark.parametrize("said, start", [("what does a serpentine belt do", "A serpentine belt"),
                                         ("how do I get a dent out of the door", "A dent in a car or truck"),
                                         ("how do I fix a dent in my bumper", "A dent in a car or truck"),
                                         ("what kind of oil does a diesel take", "Your truck's oil"),
                                         ("my AC blows warm air in the car", "A car AC blowing warm")])
def test_each_truck_question_goes_to_its_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("truck_rule", True)
    assert truck_rule(said).startswith(start)


@pytest.mark.parametrize("said", ["how do I get a dent out of a pot", "what does the fan belt do on a tractor"])
def test_a_pot_or_a_tractor_is_not_taken_for_the_truck(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("truck_rule", True)
