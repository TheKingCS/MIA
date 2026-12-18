"""A hundred-and-seventy-seventh mixed day (2026-12-18): the wood shop, asked about.

What it is: sixteen of thirty wood shop questions went to the model (eight with a core/craft_rules row, nine new in
`WOOD_SIX`: mineral oil's cure, a cracked bowl, squaring without a jointer, food-safe cherry, a fuzzy spoon, drying a
bowl blank, the glue for a board, a card scraper and a saw's burn marks), and "how do I stop burn marks on the table
saw" got the first aid for burns. What it does: checks each is routed and answered, that burn marks on wood are no
first aid while a burn on a person still is. How: through
`_own_tool_for`, `craft_rule` and core/first_aid_floor's `_NOT_FIRST_AID`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.craft_rules import craft_rule
from core.first_aid_floor import _NOT_FIRST_AID


@pytest.mark.parametrize("said, start", [
    ("how long does mineral oil take to cure", "Mineral oil never cures"),
    ("my bowl cracked after turning", "A turned bowl cracking"),
    ("how do I square up a board without a jointer", "Squaring a board with no jointer"),
    ("is cherry food safe", "Food-safe woods"),
    ("my spoon got fuzzy after washing", "Fuzzy after washing is raised grain"),
    ("how do I dry a bowl blank", "Drying a bowl blank"),
    ("what's the best glue for cutting boards", "Glue for a cutting board"),
    ("how do I sharpen a card scraper", "Sharpening a card scraper"),
    ("how do I stop burn marks on the table saw", "Burn marks from a saw"),
    ("how do I stop wood from cracking while it dries", "Keeping wood from cracking"),
    ("how do I glue up an end grain board", "An end-grain cutting board"),
    ("why is my finish blotchy", "Blotchy stain"),
    ("how long between coats of oil", "Time between coats"),
    ("what is wood movement", "Wood movement"),
    ("how do I remove dried glue", "Glue squeeze-out")])
def test_each_wood_shop_question_is_routed_and_answered(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(None, said).startswith(start)


def test_burn_marks_on_wood_are_no_first_aid_but_a_burn_on_a_person_still_is():
    assert _NOT_FIRST_AID.search("how do I stop burn marks on the table saw")
    assert not _NOT_FIRST_AID.search("how do I treat burn marks on my arm")
    assert not _NOT_FIRST_AID.search("how do I treat a burn")
