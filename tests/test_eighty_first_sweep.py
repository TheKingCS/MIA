"""
tests.test_eighty_first_sweep
===============================

A woods sweep (2026-12-02): felling a tree and its lean, a woodlot and its cords an acre, when to cut firewood,
tapping a maple, foraging's rules, ramps, dandelion tea, cleaning a rabbit, field dressing a deer, a deer cartridge,
seasons, sharpening a knife, storing ammunition, trapping and the rule of threes (core/woods_rules), each where the
model had answered; a mushroom never identified from words; and "how do I build a fire in the rain?", which the
emergency floor had answered "get out now", is bushcraft's (core/first_aid_floor._FIGURE), a real fire beside it
still the floor's.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, first_aid_floor, woods_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_subject_by_its_words():
    """Each by its subject, routed."""
    for words, start in (("how do I fell a tree safely?", "Felling a tree safely"),
                         ("which way will a tree fall?", "Reading which way a tree will fall"),
                         ("how do I manage my woodlot?", "Managing a woodlot"),
                         ("how many cords per acre of woods?", "Cords an acre"),
                         ("when is the best time to cut firewood?", "The best time to cut firewood"),
                         ("how do I tap a maple tree?", "Tapping a maple"),
                         ("what wild plants can I eat?", "Foraging safely"),
                         ("when do ramps come up?", "Ramps (wild leeks)"),
                         ("how do I make dandelion tea?", "Dandelion tea"),
                         ("how do I clean a rabbit?", "Cleaning a rabbit or squirrel"),
                         ("how do I field dress a deer?", "Field dressing a deer"),
                         ("what caliber for deer?", "A deer cartridge"),
                         ("when is deer season?", "Seasons are set each year"),
                         ("how do I sharpen a knife?", "Sharpening a knife"),
                         ("how do I store ammunition?", "Storing ammunition"),
                         ("how do I trap a rabbit?", "Trapping and snares are ruled by your state"),
                         ("how long can you survive without water?", "The rule of threes")):
        assert woods_rules.woods_rule(None, words).startswith(start), words
        assert _route(words) == ("woods_rule", True), words


def test_a_mushroom_and_the_lookalikes_never_and_a_fire_built_on_purpose():
    """A mushroom identified from words, sugar, travel, a mouse, a phone never these; building a fire in the rain is
    no emergency, a real fire said beside it still is."""
    for words in ("is this mushroom a morel?", "how do I identify morel mushrooms?", "how do I cut down on sugar?",
                  "what's the best season to visit Maine?", "how long can my phone go without charging?"):
        assert _route(words) is None, words
    assert woods_rules.woods_rule(None, "is this mushroom a morel?") is None
    assert first_aid_floor.detect("how do I build a fire in the rain?") is None
    assert first_aid_floor.detect("how do I start a fire without matches?") is None
    for words in ("how do I build a fire? the house is on fire", "there is a fire in the kitchen",
                  "we made a fire in the woods and it got out of control"):
        assert first_aid_floor.detect(words) == "fire", words
