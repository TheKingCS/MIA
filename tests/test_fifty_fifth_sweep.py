"""
tests.test_fifty_fifth_sweep
==============================

A first-aid sweep (2026-12-02): "how do I treat a chainsaw cut?" gets the floor's own bleeding steps (the Red Cross's
and the AHA's) with the number to call, never the model's, while sharpening a chainsaw, a saw cut in lumber and an
animal's cut stay where they were (core/first_aid_floor's `_TOPIC`).
"""

from __future__ import annotations

from core import first_aid_floor


def test_a_tool_s_cut_gets_the_bleeding_steps():
    """A chainsaw's, an axe's or a knife's cut: press hard, a tourniquet on a limb, and the number."""
    for words in ("how do I treat a chainsaw cut?", "how do you treat an axe cut?", "how do I treat a knife cut?"):
        said = first_aid_floor.teach(words)
        assert said and "Press hard on the wound" in said and "call" in said, words


def test_its_lookalikes_stay_where_they_were():
    """Sharpening, lumber and an animal's cut are never a person's first aid."""
    for words in ("how do I sharpen my chainsaw?", "what causes saw cuts in lumber?", "how do I treat a saw cut on my "
                                                                                      "dog?"):
        assert first_aid_floor.teach(words) is None, words
